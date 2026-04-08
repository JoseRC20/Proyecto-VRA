from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.vra.config import APP_CONFIG
from src.vra.ui.widgets.section_card import SectionCard

class VideoControlsPage(QWidget):
    VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}
    DEFAULT_VIDEOS_DIR = APP_CONFIG.videos_dir

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_folder = None

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(18)

        title = QLabel("")
        title.setObjectName("pageTitle")
        root.addWidget(title)

        list_card = SectionCard("Videos disponibles")
        self.random_mode_checkbox = QCheckBox("Aleatorio (sin repetir consecutivamente)")
        self.random_mode_checkbox.setObjectName("randomModeCheckbox")
        self.random_mode_checkbox.setChecked(True)
        list_card.body_layout.addWidget(self.random_mode_checkbox)

        self.video_list = QListWidget()
        self.video_list.setMinimumHeight(260)
        list_card.body_layout.addWidget(self.video_list)
        root.addWidget(list_card)

        root.addStretch()

        self.ensure_default_videos_folder()
        self.load_default_videos()

    def ensure_default_videos_folder(self):
        self.DEFAULT_VIDEOS_DIR.mkdir(parents=True, exist_ok=True)

    def load_default_videos(self):
        self.load_videos(str(self.DEFAULT_VIDEOS_DIR))

    def load_videos(self, folder_path: str):
        folder = Path(folder_path)
        if not folder.exists() or not folder.is_dir():
            self.current_folder = None
            self.video_list.clear()
            empty = QListWidgetItem("No se encontro la carpeta de videos")
            empty.setFlags(Qt.ItemFlag.NoItemFlags)
            self.video_list.addItem(empty)
            return

        self.current_folder = folder
        self.video_list.clear()

        try:
            video_files = sorted(
                [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in self.VIDEO_EXTENSIONS],
                key=lambda x: x.name.lower(),
            )
        except Exception:
            empty = QListWidgetItem("No se pudieron leer los videos de la carpeta")
            empty.setFlags(Qt.ItemFlag.NoItemFlags)
            self.video_list.addItem(empty)
            return

        if not video_files:
            if folder.resolve() == self.DEFAULT_VIDEOS_DIR.resolve():
                message = "No hay videos predeterminados. Copia videos en videos_predeterminados."
            else:
                message = "No se encontraron videos en la carpeta"

            empty = QListWidgetItem(message)
            empty.setFlags(Qt.ItemFlag.NoItemFlags)
            self.video_list.addItem(empty)
            return

        for video in video_files:
            self.video_list.addItem(video.name)

        self.video_list.setCurrentRow(0)
