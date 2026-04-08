APP_STYLESHEET = """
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
    background-color: white;
    font-size: 22px;
    font-weight: 500;
    color: #111827;
}

#randomModeCheckbox {
    background-color: white;
    color: #111827;
    font-size: 18px;
}

#hintLabel {
    color: #6b7280;
    font-size: 16px;
}

#selectedVideoTitle {
    background-color: white;
    color: #111827;
    font-size: 22px;
    font-weight: 600;
}

#selectedVideoValue {
    background-color: white;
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
