from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from src.vra.ui.widgets.section_card import SectionCard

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
