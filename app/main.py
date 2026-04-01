import sys
import time
import os
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPixmap
from PySide6.QtWidgets import QApplication
from PySide6.QtWidgets import QSplashScreen

from .config import APP_CONFIG


DEFAULT_SPLASH_MIN_SECONDS = 3.0


def _wait_with_event_pump(app: QApplication, seconds: float) -> None:
    if seconds <= 0:
        return

    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        app.processEvents()
        time.sleep(0.01)


def _get_splash_min_seconds() -> float:
    raw_value = os.getenv("VRA_SPLASH_MIN_SECONDS", str(DEFAULT_SPLASH_MIN_SECONDS))
    try:
        return max(0.0, float(raw_value))
    except ValueError:
        return DEFAULT_SPLASH_MIN_SECONDS


def _select_splash_screen(app: QApplication):
    screens = app.screens()
    for screen in screens:
        if "DSI" in screen.name().upper():
            return screen

    return app.primaryScreen()


def _load_logo_pixmap(max_width: int) -> QPixmap | None:
    assets_dir = Path(__file__).resolve().parent.parent / "assets"
    candidates = [
        assets_dir / "Audometrics Oficial Letra Blanca.png",
        assets_dir / "Audometrics Oficial.png",
    ]

    for logo_path in candidates:
        if not logo_path.exists():
            continue

        logo = QPixmap(str(logo_path))
        if logo.isNull():
            continue

        return logo.scaledToWidth(max_width, Qt.TransformationMode.SmoothTransformation)

    return None


def _build_splash(width: int, height: int) -> QSplashScreen:
    pixmap = QPixmap(width, height)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    gradient = QLinearGradient(0, 0, width, height)
    gradient.setColorAt(0.0, QColor("#060606"))
    gradient.setColorAt(1.0, QColor("#000000"))
    painter.fillRect(0, 0, width, height, gradient)

    logo = _load_logo_pixmap(max_width=min(700, int(width * 0.6)))
    if logo is not None:
        logo_x = (width - logo.width()) // 2
        logo_y = max(60, int(height * 0.26))
        painter.drawPixmap(logo_x, logo_y, logo)
    else:
        painter.setPen(QColor("#040404"))
        painter.setFont(QFont("Sans Serif", 12))
        painter.drawText(40, 60, "VRA")

        painter.setPen(QColor("#ffffff"))
        painter.setFont(QFont("Sans Serif", 28, QFont.Weight.Bold))
        painter.drawText(40, 130, "Iniciando controlador")

    painter.setPen(QColor("#cbd5e1"))
    painter.setFont(QFont("Sans Serif", 13))
    painter.drawText(40, height - 48, "Preparando salidas y reproductor...")
    painter.end()

    splash = QSplashScreen(pixmap)
    splash.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)
    return splash


def main():
    app = QApplication(sys.argv)
    splash_min_seconds = _get_splash_min_seconds()

    splash_screen = _select_splash_screen(app)
    if splash_screen is not None:
        geometry = splash_screen.geometry()
        splash_width = max(720, geometry.width())
        splash_height = max(360, geometry.height())
    else:
        splash_width, splash_height = 1280, 720

    splash = _build_splash(splash_width, splash_height)
    splash.setWindowFlags(
        splash.windowFlags()
        | Qt.WindowType.WindowStaysOnTopHint
        | Qt.WindowType.SplashScreen
    )
    if splash_screen is not None:
        splash.setGeometry(splash_screen.geometry())
    splash.show()
    splash.raise_()
    splash_start = time.monotonic()
    splash.showMessage(
        "Cargando interfaz...",
        Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom,
        QColor("#ffffff"),
    )
    app.processEvents()

    # Cargar dependencias principales con el splash ya visible.
    from .controller import controller
    from .ui import MainWindow

    remaining = splash_min_seconds - (time.monotonic() - splash_start)
    _wait_with_event_pump(app, remaining)

    window = MainWindow()

    if APP_CONFIG.fullscreen:
        window.showFullScreen()
    else:
        window.show()

    # Asegurar que la ventana esté en primer plano y tenga el foco
    window.raise_()
    window.activateWindow()
    window.setFocus()

    splash.finish(window)

    # Inicializar pantallas estímulo sin bloquear la aparición de la UI.
    QTimer.singleShot(0, controller.initialize_stimulus_screens)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
