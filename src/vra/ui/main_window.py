from pathlib import Path
import subprocess

from PySide6.QtCore import Qt
from PySide6.QtCore import QSize, QPoint, Signal
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QHBoxLayout,
    QMainWindow,
    QPushButton,
    QMessageBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from src.vra.ui.pages.controls_page import ControlsPage
from src.vra.ui.pages.video_controls_page import VideoControlsPage
from src.vra.ui.styles import APP_STYLESHEET
from src.vra.controllers.playback_controller import SystemController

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
        if hasattr(self, "controller") and self.controller:
            self.controller.shutdown()
        super().closeEvent(event)

    def connect_logic(self):
        """Conecta la logica del sistema con los widgets del UI."""
        self.controller = SystemController()
        self.controller.set_ui_references(self.video_page)
        self.controller.set_playback_state_callback(self.playback_state_changed.emit)

        self.control_page.btn_right.clicked.connect(self.request_play_right)
        self.control_page.btn_left.clicked.connect(self.request_play_left)

        self.video_page.video_list.itemDoubleClicked.connect(
            lambda _item: self.controller.play_selected()
        )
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
        self.setStyleSheet(APP_STYLESHEET)

