from pathlib import Path
import subprocess
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtCore import QSize, QPoint, Signal
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QCheckBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QMessageBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from .config import APP_CONFIG


class SectionCard(QFrame):
    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        self.setObjectName("sectionCard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("sectionTitle")
        layout.addWidget(self.title_label)
        if not title.strip():
            self.title_label.hide()

        self.body_layout = QVBoxLayout()
        self.body_layout.setSpacing(12)
        layout.addLayout(self.body_layout)


class ControlsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(18)

        title = QLabel("")
        title.setObjectName("pageTitle")
        root.addWidget(title)

        control_card = SectionCard("")
        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(16)

        self.btn_right = QPushButton("Right")
        self.btn_left = QPushButton("Left")
        self.btn_right.setObjectName("btnRight")
        self.btn_left.setObjectName("btnLeft")

        self.btn_right.setMinimumHeight(70)
        self.btn_left.setMinimumHeight(70)

        grid.addWidget(self.btn_right, 0, 0)
        grid.addWidget(self.btn_left, 0, 1)

        control_card.body_layout.addLayout(grid)
        root.addWidget(control_card)

        selected_card = SectionCard("")
        selected_row = QHBoxLayout()
        selected_row.setSpacing(10)
        selected_row.setContentsMargins(6, 2, 6, 2)

        self.selected_video_title = QLabel("Video seleccionado")
        self.selected_video_title.setObjectName("selectedVideoTitle")
        self.selected_video_label = QLabel("Ninguno")
        self.selected_video_label.setObjectName("selectedVideoValue")
        self.selected_video_label.setWordWrap(True)

        selected_row.addWidget(self.selected_video_title)
        selected_row.addStretch()
        selected_row.addWidget(self.selected_video_label, 1)

        selected_card.body_layout.addLayout(selected_row)
        root.addWidget(selected_card, 0, Qt.AlignmentFlag.AlignHCenter)

        root.addStretch()

    def set_selected_video(self, video_name: Optional[str]):
        self.selected_video_label.setText(video_name if video_name else "Ninguno")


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


class MainWindow(QMainWindow):
    playback_state_changed = Signal(bool)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Controlador Raspberry")
        self.resize(1024, 600)

        container = QWidget()
        self.setCentralWidget(container)

        main_layout = QVBoxLayout(container)
        main_layout.setContentsMargins(24, 16, 24, 16)
        main_layout.setSpacing(12)

        nav_bar = QWidget()
        nav_bar.setObjectName("navBar")
        nav_layout = QHBoxLayout(nav_bar)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(12)

        self.btn_control_page = QPushButton("")
        self.btn_videos_page = QPushButton("")
        self.btn_poweroff = QPushButton("")
        self.btn_exit = QPushButton("Salir")
        self.btn_control_page.setFixedSize(56, 56)
        self.btn_videos_page.setFixedSize(56, 56)
        self.btn_poweroff.setFixedSize(44, 44)
        self.btn_exit.setFixedSize(96, 42)
        self.btn_control_page.setCheckable(True)
        self.btn_videos_page.setCheckable(True)
        self.btn_control_page.setChecked(True)
        self.btn_control_page.setIcon(self._build_control_icon())
        self.btn_control_page.setIconSize(QSize(32, 32))
        self.btn_control_page.setToolTip("Controles")
        self.btn_videos_page.setIcon(self._build_video_icon())
        self.btn_videos_page.setIconSize(QSize(32, 32))
        self.btn_videos_page.setToolTip("Videos")
        self.btn_poweroff.setObjectName("btnPowerOff")
        self.btn_poweroff.setToolTip("Apagar equipo")
        self.btn_poweroff.setIcon(self._build_power_icon())
        self.btn_poweroff.setIconSize(QSize(22, 22))
        self.btn_exit.setObjectName("btnExit")

        nav_layout.addWidget(self.btn_control_page)
        nav_layout.addWidget(self.btn_videos_page)
        nav_layout.addStretch()
        nav_layout.addWidget(self.btn_poweroff)
        nav_layout.addWidget(self.btn_exit)

        self.stack = QStackedWidget()
        self.control_page = ControlsPage()
        self.video_page = VideoControlsPage()
        self.stack.addWidget(self.control_page)
        self.stack.addWidget(self.video_page)

        main_layout.addWidget(nav_bar)
        main_layout.addWidget(self.stack, 1)

        self.btn_control_page.clicked.connect(lambda: self.change_page(0))
        self.btn_videos_page.clicked.connect(lambda: self.change_page(1))
        self.btn_poweroff.clicked.connect(self.request_shutdown)
        self.btn_exit.clicked.connect(self.close)
        self.playback_state_changed.connect(self._on_playback_state_changed)

        self.apply_styles()
        self.connect_logic()

    def _build_control_icon(self) -> QIcon:
        assets_dir = Path(__file__).resolve().parent.parent / "assets"
        svg_path = assets_dir / "home-angle.svg"
        if svg_path.exists():
            return QIcon(str(svg_path))
        # Fallback: draw if SVG not found
        size = 40
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        pen = QPen(QColor("#ffffff"))
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawLine(size // 2, 6, size // 2, size - 6)
        painter.drawLine(6, size // 2, size - 6, size // 2)
        painter.drawEllipse(8, 8, size - 16, size - 16)
        painter.end()
        return QIcon(pixmap)

    def _build_video_icon(self) -> QIcon:
        assets_dir = Path(__file__).resolve().parent.parent / "assets"
        svg_path = assets_dir / "video-play.svg"
        if svg_path.exists():
            return QIcon(str(svg_path))
        # Fallback: draw if SVG not found
        size = 40
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        pen = QPen(QColor("#ffffff"))
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawRect(6, 10, size - 12, size - 16)
        triangle = [(size // 2 + 2, size // 2 - 6), (size // 2 + 2, size // 2 + 6), (size // 2 + 10, size // 2)]
        painter.drawPolygon([QPoint(x, y) for x, y in triangle])
        painter.end()
        return QIcon(pixmap)

    def _build_power_icon(self) -> QIcon:
        assets_dir = Path(__file__).resolve().parent.parent / "assets"
        svg_path = assets_dir / "power-off.svg"
        if svg_path.exists():
            return QIcon(str(svg_path))
        # Fallback: draw if SVG not found
        size = 22
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        pen = QPen(QColor("#ffffff"))
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawArc(3, 3, size - 6, size - 6, -40 * 16, 260 * 16)
        painter.drawLine(size // 2, 2, size // 2, size // 2 + 2)
        painter.end()
        return QIcon(pixmap)

    def change_page(self, index: int):
        self.stack.setCurrentIndex(index)
        self.btn_control_page.setChecked(index == 0)
        self.btn_videos_page.setChecked(index == 1)

    def closeEvent(self, event):
        from .controller import controller

        controller.shutdown()
        super().closeEvent(event)

    def connect_logic(self):
        """Conecta la logica del sistema con los widgets del UI."""
        from .controller import controller

        self.controller = controller
        controller.set_ui_references(self.video_page)
        controller.set_playback_state_callback(self.playback_state_changed.emit)

        self.control_page.btn_right.clicked.connect(self.request_play_right)
        self.control_page.btn_left.clicked.connect(self.request_play_left)

        self.video_page.video_list.itemDoubleClicked.connect(lambda _item: controller.play_selected())
        self.video_page.video_list.itemSelectionChanged.connect(self.sync_selected_video)
        self.sync_selected_video()

    def _on_playback_state_changed(self, is_playing: bool):
        self.control_page.btn_left.setEnabled(not is_playing)
        self.control_page.btn_right.setEnabled(not is_playing)

    def request_play_left(self):
        if not self.control_page.btn_left.isEnabled():
            return
        self.controller.play_left()

    def request_play_right(self):
        if not self.control_page.btn_right.isEnabled():
            return
        self.controller.play_right()

    def request_shutdown(self):
        confirmation = QMessageBox.question(
            self,
            "Apagar equipo",
            "Se apagará el equipo. ¿Deseas continuar?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        commands = (
            ["loginctl", "poweroff"],
            ["systemctl", "poweroff"],
            ["sudo", "-n", "/usr/sbin/shutdown", "-h", "now"],
        )

        errors = []
        for cmd in commands:
            try:
                result = subprocess.run(cmd, check=False, capture_output=True, text=True)
                if result.returncode == 0:
                    return

                stderr = (result.stderr or "").strip()
                stdout = (result.stdout or "").strip()
                details = stderr or stdout or f"codigo {result.returncode}"
                errors.append(f"{' '.join(cmd)} -> {details}")
            except Exception as exc:
                errors.append(f"{' '.join(cmd)} -> {exc}")
                continue

        QMessageBox.warning(
            self,
            "No se pudo apagar",
            "No se pudo ejecutar el apagado.\n"
            "Verifica permisos de loginctl/systemctl o sudo sin password.\n\n"
            + "\n".join(errors[:3]),
        )

    def sync_selected_video(self):
        selected_items = self.video_page.video_list.selectedItems()
        selected_name = selected_items[0].text() if selected_items else None
        self.control_page.set_selected_video(selected_name)

    def apply_styles(self):
        self.setStyleSheet(
            """
            QMainWindow, QWidget {
                background-color: #dbe0e4;
                color: #1f2937;
                font-size: 18px;
            }

            #appTitle {
                color: #111827;
                font-size: 15px;
                font-weight: 700;
                margin-bottom: 4px;
            }

            #pageTitle {
                font-size: 30px;
                font-weight: 700;
                color: #111827;
            }

            #sectionCard {
                background-color: white;
                border: 1px solid #e5e7eb;
                border-radius: 18px;
            }

            #sectionTitle {
                font-size: 22px;
                font-weight: 500;
                color: #111827;
            }

            #hintLabel {
                color: #6b7280;
                font-size: 16px;
            }

            #selectedVideoTitle {
                color: #111827;
                font-size: 22px;
                font-weight: 600;
            }

            #selectedVideoValue {
                color: #0f172a;
                font-size: 18px;
                font-weight: 500;
            }

            QLabel#statusMessage {
                border: 1px solid #bfdbfe;
                border-radius: 12px;
                background-color: #eff6ff;
                color: #1e3a8a;
                font-size: 16px;
                padding: 10px 12px;
            }

            QLabel#statusMessage[statusType="error"] {
                border: 1px solid #fecaca;
                background-color: #fef2f2;
                color: #991b1b;
            }

            QLabel#statusMessage[statusType="success"] {
                border: 1px solid #a7f3d0;
                background-color: #ecfdf5;
                color: #065f46;
            }

            QLabel#statusMessage[statusType="neutral"] {
                border: 1px solid #bfdbfe;
                background-color: #eff6ff;
                color: #1e3a8a;
            }

            #navBar {
                background-color: #1e3757;
                border-radius: 14px;
                padding: 6px;
            }

            QPushButton {
                background-color: #1e3757;
                color: white;
                border: none;
                border-radius: 16px;
                padding: 12px 16px;
                font-size: 20px;
                font-weight: 600;
            }

            QPushButton:hover {
                background-color: #1d4ed8;
            }

            QPushButton:pressed {
                background-color: #1e40af;
            }

            QPushButton:checked {
                background-color: #0f172a;

            }

            #btnLeft {
                background-color: #2563eb;
            }

            #btnLeft:hover {
                background-color: #1d4ed8;
            }

            #btnLeft:pressed {
                background-color: #1e40af;
            }

            #btnRight {
                background-color: #dc2626;
            }

            #btnRight:hover {
                background-color: #b91c1c;
            }

            #btnRight:pressed {
                background-color: #991b1b;
            }

            #btnExit {
                background-color: #374151;
            }

            #btnExit:hover {
                background-color: #1f2937;
            }

            #btnExit:pressed {
                background-color: #111827;
            }

            #btnPowerOff {
                background-color: #b91c1c;
                padding: 0;
                border-radius: 22px;
            }

            #btnPowerOff:hover {
                background-color: #991b1b;
            }

            #btnPowerOff:pressed {
                background-color: #7f1d1d;
            }

            QListWidget {
                background-color: #f9fafb;
                border: 1px solid #cbd5e1;
                border-radius: 14px;
                padding: 10px;
                font-size: 18px;
            }

            QListWidget::item {
                padding: 12px;
                border-radius: 10px;
            }

            QListWidget::item:selected {
                background-color: #dbeafe;
                color: #111827;
            }
            """
        )
