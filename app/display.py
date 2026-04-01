import os
import shutil
import subprocess
from typing import Callable, Tuple

from .config import AppConfig


LogCallback = Callable[[str], None]


class BaseOutputBackend:
    name = "none"

    def __init__(self, log_message: LogCallback):
        self.log_message = log_message

    def can_control(self) -> bool:
        return False

    def set_output_state(self, output_name: str, enabled: bool):
        _ = output_name
        _ = enabled


class XrandrBackend(BaseOutputBackend):
    name = "xrandr"

    def can_control(self) -> bool:
        return shutil.which("xrandr") is not None

    def set_output_state(self, output_name: str, enabled: bool):
        state_arg = "--auto" if enabled else "--off"
        try:
            subprocess.run(
                ["xrandr", "--output", output_name, state_arg],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
        except Exception as exc:
            self.log_message(f"No se pudo cambiar estado de {output_name} con xrandr: {exc}")


class WlrRandrBackend(BaseOutputBackend):
    name = "wlr-randr"

    def can_control(self) -> bool:
        return shutil.which("wlr-randr") is not None

    def set_output_state(self, output_name: str, enabled: bool):
        state_arg = "--on" if enabled else "--off"
        try:
            subprocess.run(
                ["wlr-randr", "--output", output_name, state_arg],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
        except Exception as exc:
            self.log_message(f"No se pudo cambiar estado de {output_name} con wlr-randr: {exc}")


class DisplayController:
    def __init__(self, config: AppConfig, log_message: LogCallback):
        self.config = config
        self.log_message = log_message
        self.backend, self.outputs = self._select_backend()

    def _session_type(self) -> str:
        return os.getenv("XDG_SESSION_TYPE", "").strip().lower()

    def _default_outputs_for_session(self, session_type: str) -> Tuple[str, ...]:
        if session_type == "wayland":
            return self.config.wayland_outputs
        return self.config.x11_outputs

    def _select_backend(self):
        session_type = self._session_type()
        forced = self.config.display_backend

        if forced in {"none", "disabled"}:
            return BaseOutputBackend(self.log_message), self._default_outputs_for_session(session_type)

        if forced in {"wayland", "wlr", "wlr-randr"}:
            backend = WlrRandrBackend(self.log_message)
            if backend.can_control():
                return backend, self.config.wayland_outputs
            self.log_message("VRA_DISPLAY_BACKEND=wayland pero no se encontro wlr-randr")
            return BaseOutputBackend(self.log_message), self.config.wayland_outputs

        if forced in {"x11", "xrandr"}:
            backend = XrandrBackend(self.log_message)
            if backend.can_control():
                return backend, self.config.x11_outputs
            self.log_message("VRA_DISPLAY_BACKEND=x11 pero no se encontro xrandr")
            return BaseOutputBackend(self.log_message), self.config.x11_outputs

        if forced != "auto":
            self.log_message(f"Backend desconocido '{forced}', se usara deteccion automatica")

        if session_type == "wayland":
            candidates = [
                (WlrRandrBackend(self.log_message), self.config.wayland_outputs),
                (XrandrBackend(self.log_message), self.config.x11_outputs),
            ]
        elif session_type == "x11":
            candidates = [
                (XrandrBackend(self.log_message), self.config.x11_outputs),
                (WlrRandrBackend(self.log_message), self.config.wayland_outputs),
            ]
        else:
            candidates = [
                (WlrRandrBackend(self.log_message), self.config.wayland_outputs),
                (XrandrBackend(self.log_message), self.config.x11_outputs),
            ]

        for backend, outputs in candidates:
            if backend.can_control():
                return backend, outputs

        self.log_message("No se encontro backend de control de salidas. Se usara modo sin control HDMI")
        return BaseOutputBackend(self.log_message), self._default_outputs_for_session(session_type)

    def prepare_outputs_for_playback(self, target_output: str):
        # Solo encender el output objetivo, no apagar los demás
        self.backend.set_output_state(target_output, enabled=True)

        # Apagar solo los outputs explícitamente deshabilitados
        for output_name in self.config.disabled_outputs:
            self.backend.set_output_state(output_name, enabled=False)

    def blackout_all_outputs(self):
        for output_name in self.outputs:
            self.backend.set_output_state(output_name, enabled=False)

        for output_name in self.config.disabled_outputs:
            self.backend.set_output_state(output_name, enabled=False)

    def describe_backend(self) -> str:
        session_type = self._session_type() or "desconocida"
        outputs = ", ".join(self.outputs) if self.outputs else "sin salidas"
        return f"{self.backend.name} en sesion {session_type} ({outputs})"
