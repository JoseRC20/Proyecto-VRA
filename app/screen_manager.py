from pathlib import Path
from typing import Dict, Optional

from PySide6.QtGui import QGuiApplication

from .stimulus_screen import StimulusScreen


class ScreenManager:
    """
    Gestiona múltiples pantallas estímulo en los monitores conectados al sistema.
    Detecta pantallas automáticamente y crea StimulusScreen para cada una.
    """

    def __init__(self):
        self.screens: Dict[int, StimulusScreen] = {}
        self.detect_screens()

    def detect_screens(self):
        """Detecta pantallas conectadas y crea StimulusScreen para cada una."""
        app_instance = QGuiApplication.instance()
        if not app_instance:
            raise RuntimeError("QApplication no está inicializada")

        app = app_instance  # Type hint: QGuiApplication
        # Obtener pantallas del sistema
        qt_screens = list(app.screens())  # type: ignore
        primary_screen = app.primaryScreen()  # type: ignore

        # Excluir la pantalla DSI-2
        qt_screens = [screen for screen in qt_screens if screen.name() != "DSI-2"]  # type: ignore

        # Solo usar dos pantallas estímulo. Si hay 3+ monitores, evitar la primaria
        # para no ocupar la pantalla donde suele estar la UI principal.
        if len(qt_screens) > 2 and primary_screen in qt_screens:
            target_screens = [screen for screen in qt_screens if screen is not primary_screen]
        else:
            target_screens = qt_screens

        target_screens = target_screens[:2]

        for idx, qt_screen in enumerate(target_screens):
            screen = StimulusScreen(side=f"pantalla_{idx}")
            screen.move_to_screen(qt_screen)
            screen.set_fullscreen(True)
            self.screens[idx] = screen

    def get_screen(self, index: int) -> Optional[StimulusScreen]:
        """Obtiene una StimulusScreen por índice (0=izquierda, 1=derecha, etc)."""
        return self.screens.get(index)

    def show_video(self, screen_index: int, video_path: str | Path):
        """Reproduce video en una pantalla específica."""
        screen = self.get_screen(screen_index)
        if screen:
            screen.show_video(video_path)

    def show_black(self, screen_index: int):
        """Muestra pantalla negra en una pantalla específica."""
        screen = self.get_screen(screen_index)
        if screen:
            screen.show_black()

    def blackout_all(self):
        """Apaga todos los videos (pantalla negra en todas)."""
        for screen in self.screens.values():
            screen.show_black()

    def close_all(self):
        """Detiene y cierra todas las ventanas de estímulo."""
        for screen in self.screens.values():
            try:
                screen.player.stop()
            except Exception:
                pass
            screen.close()
        self.screens.clear()

    def get_screen_count(self) -> int:
        """Retorna el número de pantallas detectadas."""
        return len(self.screens)
