
DARK_STYLE = """
QWidget {
    background-color: #0b1120;
    color: #e2e8f0;
    font-family: Segoe UI;
    font-size: 10pt;
}

QMainWindow {
    background-color: #0b1120;
}

QFrame {
    background-color: #111c30;
    border: 1px solid #243550;
    border-radius: 10px;
}

QPushButton {
    background-color: #1264db;
    color: white;
    border: none;
    border-radius: 7px;
    padding: 10px 15px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #287cf0;
}

QLineEdit, QTextEdit, QComboBox {
    background-color: #17243a;
    color: #e2e8f0;
    border: 1px solid #30435f;
    border-radius: 6px;
    padding: 8px;
}

QLabel {
    color: #e2e8f0;
}
"""

LIGHT_STYLE = """
QWidget {
    background-color: #f1f5f9;
    color: #172033;
    font-family: Segoe UI;
    font-size: 10pt;
}

QMainWindow {
    background-color: #f1f5f9;
}

QFrame {
    background-color: #ffffff;
    border: 1px solid #d5deea;
    border-radius: 10px;
}

QPushButton {
    background-color: #1264db;
    color: white;
    border: none;
    border-radius: 7px;
    padding: 10px 15px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #287cf0;
}

QLineEdit, QTextEdit, QComboBox {
    background-color: #ffffff;
    color: #172033;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 8px;
}

QLabel {
    color: #172033;
}
"""


def get_theme_style(theme="Escuro"):
    if theme == "Claro":
        return LIGHT_STYLE

    return DARK_STYLE


# Mantém compatibilidade com o main.py atual
APP_STYLE = DARK_STYLE
