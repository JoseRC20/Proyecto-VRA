from pathlib import Path
from typing import Optional

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QColor, QPalette
from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtWidgets import QMainWindow, QVBoxLayout, QWidget


class StimulusScreen(QMainWindow):
    """
    Pantalla estímulo: QMainWindow con fondo negro y QVideoWidget.
    Se puede mover a un monitor específico y reproducir videos.
    """

    def __init__(self, side: str = "izquierdo", parent=None):
        super().__init__(parent)
        self.side = side
        self.setWindowTitle(f"Estímulo - {side}")

        # Setup de la ventana central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Fondo negro
        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window, QColor("black"))
        self.setPalette(palette)

        # Video widget
        self.video_widget = QVideoWidget()
        self.video_widget.setStyleSheet("background-color: black;")
        layout.addWidget(self.video_widget)

        # Media player
        self.player = QMediaPlayer()
        self.player.setVideoOutput(self.video_widget)

        self.setMinimumSize(400, 300)

    def show_video(self, video_path: str | Path):
        """Reproduce un video en la pantalla."""
        if isinstance(video_path, str):
            video_path = Path(video_path)

        if not video_path.exists():
            raise FileNotFoundError(f"Video no encontrado: {video_path}")

        self.video_widget.show()
        self.player.setSource(QUrl.fromLocalFile(str(video_path)))
        self.player.play()

    def show_black(self):
        """Detiene la reproducción y muestra pantalla negra."""
        self.player.stop()
        self.video_widget.hide()

    def is_playing(self) -> bool:
        """Retorna True si hay un video reproduciéndose."""
        return self.player.isPlaying()

    def move_to_screen(self, screen):
        """Mueve la ventana al monitor especificado."""
        geometry = screen.geometry()
        self.move(geometry.topLeft())

    def set_fullscreen(self, fullscreen: bool = True):
        """Pone/saca la ventana a pantalla completa."""
        if fullscreen:
            self.showFullScreen()
        else:
            self.showNormal()
