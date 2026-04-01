import os
import random
import re
import subprocess
import time
from pathlib import Path
from threading import Thread
from typing import Optional

from .config import APP_CONFIG
from .display import DisplayController
from .screen_manager import ScreenManager


class SystemController:
    """Controla reproduccion de videos y envio de senales a las salidas HDMI."""

    LEFT_OUTPUT_NAME = "HDMI-A-1"
    RIGHT_OUTPUT_NAME = "HDMI-A-2"

    def __init__(self):
        self.current_process = None
        self.video_page = None
        self.error_callback = None
        self.success_callback = None
        self.playback_state_callback = None
        self.is_playing = False
        self.display = DisplayController(APP_CONFIG, self.log_info)
        self.hdmi_outputs = self.display.outputs
        self.target_output = APP_CONFIG.default_output
        self.screen_manager = None  # Se inicializa cuando QApplication está listo
        self.use_stimulus_screens = False  # Flag para controlar modo de reproducción
        self.last_played_video: Optional[Path] = None
        self.last_played_by_output: dict[str, Path] = {}

        if self.hdmi_outputs and self.target_output not in self.hdmi_outputs:
            self.target_output = self.hdmi_outputs[0]

        self.log_info(f"Backend de pantalla activo: {self.display.describe_backend()}")

    def initialize_stimulus_screens(self):
        """
        Inicializa las pantallas estímulo con PySide6.
        Debe llamarse después de que QApplication esté listo.
        """
        if not APP_CONFIG.use_stimulus_screens:
            self.log_info("Pantallas estímulo deshabilitadas por configuración")
            self.use_stimulus_screens = False
            self.screen_manager = None
            return

        try:
            self.screen_manager = ScreenManager()
            self.use_stimulus_screens = True
            screen_count = self.screen_manager.get_screen_count()
            self.log_info(f"Pantallas estímulo inicializadas: {screen_count} detectadas")
        except Exception as exc:
            self.log_error(f"No se pudieron inicializar pantallas estímulo: {exc}")
            self.use_stimulus_screens = False

    def set_ui_references(self, video_controls_page):
        """Vincula la instancia de VideoControlsPage para acceder dinamicamente a sus atributos."""
        self.video_page = video_controls_page

    def set_callbacks(self, error_callback, success_callback):
        """Configura callbacks para mensajes de estado (error/exito)."""
        self.error_callback = error_callback
        self.success_callback = success_callback

    def set_playback_state_callback(self, callback):
        """Configura callback para notificar inicio/fin de reproduccion."""
        self.playback_state_callback = callback

    def _notify_playback_state(self, is_playing: bool):
        if self.is_playing == is_playing:
            return

        self.is_playing = is_playing
        if self.playback_state_callback:
            try:
                self.playback_state_callback(is_playing)
            except Exception as exc:
                self.log_error(f"Error notificando estado de reproduccion: {exc}")

    def log_info(self, message: str):
        print(f"[INFO] {message}")

    def log_error(self, message: str):
        """Registra un error y lo notifica al UI."""
        print(f"[ERROR] {message}")
        if self.error_callback:
            self.error_callback(message)

    def log_success(self, message: str):
        """Registra un exito y lo notifica al UI."""
        print(f"[OK] {message}")
        if self.success_callback:
            self.success_callback(message)

    def blackout_all_outputs(self):
        """Apaga todas las salidas (pantallas estímulo + backend de display)."""
        # Obscurecer StimulusScreens si están activas
        if self.screen_manager:
            self.screen_manager.blackout_all()
        
        # Apagar backend de display (xrandr, wlr-randr)
        self.display.blackout_all_outputs()

    def prepare_outputs_for_playback(self, target_output: str):
        """Activa solo la salida objetivo y apaga las demas."""
        self.display.prepare_outputs_for_playback(target_output)

    def shutdown(self):
        """Cierre completo: detiene reproducción y cierra pantallas estímulo."""
        self.stop_video()
        if self.screen_manager:
            self.screen_manager.close_all()

    def stop_video(self):
        """Detiene la reproduccion actual (VLC/MPV o StimulusScreen)."""
        # Terminar VLC/MPV si está corriendo
        if self.current_process and isinstance(self.current_process, subprocess.Popen):
            if self.current_process.poll() is None:
                try:
                    self.current_process.terminate()
                    self.current_process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    self.current_process.kill()
                except Exception as exc:
                    self.log_error(f"Error al detener video: {exc}")

        # Detener playback en StimulusScreen sin apagar salidas/pantallas
        if self.current_process == "stimulus_screen" and self.screen_manager:
            try:
                for screen in self.screen_manager.screens.values():
                    screen.player.stop()
            except Exception as exc:
                self.log_error(f"Error al detener StimulusScreen: {exc}")
        
        self.current_process = None
        self._notify_playback_state(False)

    def _watch_playback_end(self, watched_process):
        """Espera al proceso de video y vuelve pantallas a negro al finalizar."""
        try:
            watched_process.wait()
            # Solo actuar si este es el proceso actual (no fue detenido manualmente)
            if self.current_process is watched_process:
                self.stop_video()
        except Exception as exc:
            self.log_error(f"Error monitoreando fin de reproduccion: {exc}")

    def _open_with_system_player(self, filepath: Path) -> bool:
        """Fallback para Windows: abre el archivo con el reproductor predeterminado."""
        if os.name != "nt":
            return False

        try:
            os.startfile(str(filepath))  # type: ignore[attr-defined]
            self.current_process = None
            return True
        except Exception as exc:
            self.log_error(f"No se pudo abrir con el reproductor del sistema: {exc}")
            return False

    def get_selected_file(self) -> Optional[Path]:
        """Obtiene el archivo de video seleccionado en el UI."""
        if not self.video_page:
            self.log_error("VideoControlsPage no vinculada al controlador")
            return None

        video_list = self.video_page.video_list
        current_folder = self.video_page.current_folder

        if not video_list or not current_folder:
            self.log_error("No hay carpeta seleccionada o lista de videos vacia")
            return None

        if self._is_random_mode_enabled():
            return self._get_random_file(current_folder)

        selected_items = video_list.selectedItems()
        if not selected_items:
            self.log_error("No hay video seleccionado")
            return None

        filename = selected_items[0].text()
        filepath = current_folder / filename

        if not filepath.exists():
            self.log_error(f"Archivo no encontrado: {filepath}")
            return None

        return filepath

    def _is_random_mode_enabled(self) -> bool:
        """Indica si está activo el modo de selección aleatoria."""
        if not self.video_page:
            return False

        checkbox = getattr(self.video_page, "random_mode_checkbox", None)
        return bool(checkbox and checkbox.isChecked())

    def _get_random_file(self, current_folder: Path) -> Optional[Path]:
        """Selecciona un video aleatorio evitando repetir el último reproducido."""
        if not self.video_page:
            self.log_error("VideoControlsPage no vinculada al controlador")
            return None

        try:
            video_files = sorted(
                [
                    f for f in current_folder.iterdir()
                    if f.is_file() and f.suffix.lower() in self.video_page.VIDEO_EXTENSIONS
                ],
                key=lambda x: x.name.lower(),
            )
        except Exception:
            self.log_error("No se pudieron leer los videos para selección aleatoria")
            return None

        if not video_files:
            self.log_error("No hay videos disponibles para selección aleatoria")
            return None

        excluded = set()
        if self.last_played_video:
            excluded.add(self.last_played_video)

        last_for_target = self.last_played_by_output.get(self.target_output)
        if last_for_target:
            excluded.add(last_for_target)

        candidates = [video for video in video_files if video not in excluded]
        if not candidates:
            candidates = video_files

        selected = random.choice(candidates)

        # Mantener sincronizada la lista visual con el video elegido aleatoriamente.
        if self.video_page and self.video_page.video_list:
            for row in range(self.video_page.video_list.count()):
                item = self.video_page.video_list.item(row)
                if item and item.text() == selected.name:
                    self.video_page.video_list.setCurrentRow(row)
                    break

        return selected

    def _register_played_video(self, filepath: Path, output_name: str):
        """Registra último video para reducir repeticiones en modo aleatorio."""
        self.last_played_video = filepath
        self.last_played_by_output[output_name] = filepath

    def play_file_on_output(self, filepath: Path, output_name: str, duration: Optional[int] = None):
        """
        Reproduce un archivo de video en un output especifico.
        Intenta usar StimulusScreen primero, fallback a VLC/MPV.

        Args:
            filepath: Ruta al archivo de video
            output_name: Nombre del output HDMI
            duration: Duracion de reproduccion en segundos (opcional)
        """
        if not filepath:
            self.log_error("Archivo de video no valido")
            return

        self.stop_video()

        # Intentar usar StimulusScreen si está disponible
        if self.use_stimulus_screens and self.screen_manager:
            # Mapear nombre de output a índice de pantalla
            screen_index = self._output_to_screen_index(output_name)

            try:
                self.screen_manager.show_video(screen_index, filepath)
                self.current_process = "stimulus_screen"  # Marca que se está usando StimulusScreen
                self._notify_playback_state(True)
                
                if duration and duration > 0:
                    Thread(target=self._stop_stimulus_with_timeout, args=(duration,), daemon=True).start()

                self._register_played_video(filepath, output_name)
                self.log_success(f"Reproduciendo: {filepath.name} (PySide6 StimulusScreen) en pantalla {screen_index}")
                return
            except Exception as exc:
                self.log_error(f"Error con StimulusScreen: {exc}, fallback a VLC/MPV")
                self.use_stimulus_screens = False
                if self.screen_manager:
                    self.screen_manager.close_all()
                    self.screen_manager = None

        # Si hay ventanas de estímulo abiertas, cerrarlas antes de usar VLC/MPV
        if self.screen_manager and not self.use_stimulus_screens:
            self.screen_manager.close_all()
            self.screen_manager = None

        # Fallback a VLC/MPV
        self.prepare_outputs_for_playback(output_name)

        try:
            screen_index = self._vlc_screen_number_for_output(output_name)

            try:
                cmd = [
                    "mpv",
                    "--fs",
                    f"--fs-screen-name={output_name}",
                    "--no-border",
                    "--ontop",
                    "--keep-open=no",
                    str(filepath),
                ]
                self.current_process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                reproductor = "MPV"
            except FileNotFoundError:
                cmd = [
                    "vlc",
                    "--fullscreen",
                    f"--qt-fullscreen-screennumber={screen_index}",
                    "--no-loop",
                    "--play-and-exit",
                    str(filepath),
                ]
                vlc_env = os.environ.copy()
                if os.getenv("XDG_SESSION_TYPE", "").strip().lower() == "wayland":
                    vlc_env.setdefault("QT_QPA_PLATFORM", "xcb")
                self.current_process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    env=vlc_env,
                )
                reproductor = "VLC"

            self._notify_playback_state(True)

            watched_process = self.current_process
            Thread(target=self._watch_playback_end, args=(watched_process,), daemon=True).start()

            if duration and duration > 0:
                Thread(target=self._play_with_timeout, args=(watched_process, duration), daemon=True).start()

            self._register_played_video(filepath, output_name)
            self.log_success(f"Reproduciendo: {filepath.name} ({reproductor}) en {output_name}")

        except FileNotFoundError:
            if self._open_with_system_player(filepath):
                self.log_success(
                    "Reproduciendo con el reproductor del sistema. "
                    "Instala VLC o MPV para control completo desde la app."
                )
            else:
                self.log_error(
                    "No se encontro VLC ni MPV. Instala uno de estos reproductores:\n"
                    "  - VLC: https://www.videolan.org (recomendado)\n"
                    "  - MPV: https://mpv.io"
                )
        except Exception as exc:
            self.log_error(f"Error al reproducir video: {exc}")

    def _play_with_timeout(self, watched_process, duration: int):
        """Detiene solo el proceso observado cuando se cumple el timeout."""
        try:
            time.sleep(duration)
            if self.current_process is watched_process and watched_process.poll() is None:
                self.stop_video()
        except Exception as exc:
            self.log_error(f"Error durante reproduccion con timeout: {exc}")

    def _stop_stimulus_with_timeout(self, duration: int):
        """Detiene StimulusScreen después del timeout especificado."""
        try:
            time.sleep(duration)
            if self.current_process == "stimulus_screen":
                self.stop_video()
        except Exception as exc:
            self.log_error(f"Error durante timeout de StimulusScreen: {exc}")

    def _resolve_target_output(self, preferred_output: str, fallback_index: int) -> str:
        """Resuelve salida objetivo por nombre explícito con fallback seguro."""
        if preferred_output in self.hdmi_outputs:
            return preferred_output
        if 0 <= fallback_index < len(self.hdmi_outputs):
            return self.hdmi_outputs[fallback_index]
        return preferred_output

    def _output_to_screen_index(self, output_name: str) -> int:
        """Convierte nombre de output HDMI a índice de pantalla."""
        if output_name in self.hdmi_outputs:
            return self.hdmi_outputs.index(output_name)
        if output_name == self.RIGHT_OUTPUT_NAME:
            return 1
        return 0

    def _vlc_screen_number_for_output(self, output_name: str) -> int:
        """Resuelve índice real de monitor para VLC usando xrandr --listmonitors."""
        try:
            result = subprocess.run(
                ["xrandr", "--listmonitors"],
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                check=False,
            )
            if result.returncode == 0 and result.stdout:
                for line in result.stdout.splitlines():
                    match = re.match(r"^\s*(\d+):.*\s([A-Za-z0-9._-]+)\s*$", line)
                    if match and match.group(2) == output_name:
                        return int(match.group(1))
        except Exception:
            pass

        return self._output_to_screen_index(output_name)

    def play_left(self, duration: Optional[int] = None):
        """Reproduce video seleccionado en el HDMI izquierdo."""
        self.target_output = self._resolve_target_output(self.LEFT_OUTPUT_NAME, 0)

        filepath = self.get_selected_file()
        if filepath:
            self.play_file_on_output(filepath, self.target_output, duration)

    def play_right(self, duration: Optional[int] = None):
        """Reproduce video seleccionado en el HDMI derecho."""
        self.target_output = self._resolve_target_output(self.RIGHT_OUTPUT_NAME, 1)

        filepath = self.get_selected_file()
        if filepath:
            self.play_file_on_output(filepath, self.target_output, duration)

    def play_selected(self, duration: Optional[int] = None):
        """Reproduce video seleccionado en output actual."""
        filepath = self.get_selected_file()
        if filepath:
            self.play_file_on_output(filepath, self.target_output, duration)


controller = SystemController()
