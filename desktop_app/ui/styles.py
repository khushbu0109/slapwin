APP_STYLESHEET = """
QWidget {
    background-color: #FFF9F2;
    color: #2A2A2A;
    font-family: Segoe UI;
    font-size: 14px;
}
QMainWindow {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #FFF6E7, stop:1 #FFFDF9);
}
QPushButton {
    border: none;
    border-radius: 16px;
    padding: 12px 18px;
    background-color: #FF7A00;
    color: #FFFFFF;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #FF8A1E;
}
QPushButton#UpgradeButton {
    background-color: #FFD600;
    color: #4B3A00;
}
QPushButton#UpgradeButton:hover {
    background-color: #FFDE2F;
}
QPushButton#ToggleButton {
    font-size: 20px;
    min-height: 74px;
    border-radius: 37px;
}
QLabel#StatusBadge {
    background-color: #FFFFFF;
    border: 2px solid #FFD600;
    border-radius: 14px;
    padding: 8px 14px;
    font-weight: 600;
}
QFrame#Card {
    background-color: #FFFFFF;
    border-radius: 22px;
    border: 1px solid rgba(255, 122, 0, 0.18);
}
QComboBox, QLineEdit, QSlider {
    background-color: #FFFFFF;
}
QComboBox, QLineEdit {
    border: 1px solid #F6C56D;
    border-radius: 12px;
    padding: 10px 12px;
}
"""
