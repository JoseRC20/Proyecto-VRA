import os
from dataclasses import dataclass
from pathlib import Path
from typing import Tuple


def _env_bool(name: str, default: bool) -> bool:
    raw_value = os.getenv(name)
    if raw_value is None:
        return default

    return raw_value.strip().lower() in {"1", "true", "yes", "on"}


def _env_outputs(name: str, default: Tuple[str, ...]) -> Tuple[str, ...]:
    raw_value = os.getenv(name)
    if raw_value is None:
        return default

    parsed = tuple(part.strip() for part in raw_value.split(",") if part.strip())
    return parsed or default


def _env_path(name: str, default: Path) -> Path:
    raw_value = os.getenv(name)
    if not raw_value:
        return default

    return Path(raw_value).expanduser().resolve()


BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = Path(__file__).resolve().parents[2]


def _default_videos_dir() -> Path:
    # Prefer the current repository structure, then keep legacy fallbacks.
    candidates = (
        PROJECT_DIR / "data" / "videos_predeterminados",
        PROJECT_DIR / "videos_predeterminados",
        BASE_DIR / "videos_predeterminados",
    )

    for path in candidates:
        if path.exists():
            return path

    return candidates[0]


@dataclass(frozen=True)
class AppConfig:
    display_backend: str
    wayland_outputs: Tuple[str, ...]
    x11_outputs: Tuple[str, ...]
    disabled_outputs: Tuple[str, ...]
    default_output: str
    use_stimulus_screens: bool
    fullscreen: bool
    videos_dir: Path


def load_config() -> AppConfig:
    wayland_outputs = _env_outputs("VRA_WAYLAND_OUTPUTS", ("HDMI-A-1", "HDMI-A-2"))
    x11_outputs = _env_outputs("VRA_X11_OUTPUTS", ("HDMI-1", "HDMI-2"))
    disabled_outputs = _env_outputs("VRA_DISABLE_OUTPUTS", ())

    return AppConfig(
        display_backend=(os.getenv("VRA_DISPLAY_BACKEND", "auto").strip().lower() or "auto"),
        wayland_outputs=wayland_outputs,
        x11_outputs=x11_outputs,
        disabled_outputs=disabled_outputs,
        default_output=os.getenv("VRA_DEFAULT_OUTPUT", wayland_outputs[0] if wayland_outputs else "HDMI-A-1"),
        use_stimulus_screens=_env_bool("VRA_USE_STIMULUS_SCREENS", False),
        fullscreen=_env_bool("VRA_FULLSCREEN", os.name != "nt"),
        videos_dir=_env_path("VRA_VIDEOS_DIR", _default_videos_dir()),
    )


APP_CONFIG = load_config()
