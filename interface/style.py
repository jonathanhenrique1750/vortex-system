

def get_theme_style(theme="Escuro"):

    if theme == "Claro":
        return """
        QWidget {
            background-color: #edf4ff;
            color: #14233b;
            font-family: Segoe UI;
            font-size: 13px;
        }

        QFrame {
            background-color: #ffffff;
            border: 1px solid #c7dcf7;
            border-radius: 12px;
        }

        QLabel {
            color: #14233b;
        }

        QPushButton {
            background-color: #087cff;
            color: white;
            border: 1px solid #2494ff;
            border-radius: 8px;
            padding: 10px 14px;
            font-weight: bold;
        }

        QPushButton:hover {
            background-color: #0064d8;
        }

        QLineEdit, QTextEdit, QListWidget,
        QTableWidget, QComboBox {
            background-color: #ffffff;
            color: #14233b;
            border: 1px solid #b8d2f2;
            border-radius: 8px;
            padding: 7px;
        }

        QHeaderView::section {
            background-color: #dcecff;
            color: #14233b;
            padding: 8px;
            border: none;
        }

        QProgressBar {
            background-color: #d4e4f8;
            border: none;
            border-radius: 6px;
            text-align: center;
        }

        QProgressBar::chunk {
            background-color: #087cff;
            border-radius: 6px;
        }
        """

    # VORTEX NEON BLUE

    return """
    QWidget {
        background-color: #050b18;
        color: #e8f4ff;
        font-family: Segoe UI;
        font-size: 13px;
    }

    QMainWindow, QDialog {
        background-color: #050b18;
    }

    QFrame {
        background-color: #0b1730;
        border: 1px solid #123b70;
        border-radius: 12px;
    }

    QLabel {
        color: #e8f4ff;
        background: transparent;
    }

    QPushButton {
        background-color: #075bd8;
        color: #ffffff;
        border: 1px solid #078cff;
        border-radius: 8px;
        padding: 10px 14px;
        font-weight: bold;
    }

    QPushButton:hover {
        background-color: #087dff;
        border: 1px solid #35c5ff;
    }

    QPushButton:pressed {
        background-color: #0647a8;
    }

    QPushButton:disabled {
        background-color: #17253d;
        color: #71839d;
        border: 1px solid #263852;
    }

    QLineEdit, QTextEdit, QListWidget,
    QTableWidget, QComboBox {
        background-color: #071225;
        color: #e8f4ff;
        border: 1px solid #174477;
        border-radius: 8px;
        padding: 7px;
        selection-background-color: #087dff;
        selection-color: white;
    }

    QLineEdit:focus, QTextEdit:focus,
    QTableWidget:focus, QComboBox:focus {
        border: 1px solid #00baff;
    }

    QHeaderView::section {
        background-color: #10294b;
        color: #55caff;
        padding: 9px;
        border: none;
        border-bottom: 1px solid #087dff;
        font-weight: bold;
    }

    QTableWidget {
        gridline-color: #173454;
        alternate-background-color: #0c1c34;
    }

    QTableWidget::item:selected {
        background-color: #075bd8;
        color: white;
    }

    QProgressBar {
        background-color: #142541;
        border: 1px solid #174477;
        border-radius: 6px;
        text-align: center;
        color: white;
        min-height: 12px;
    }

    QProgressBar::chunk {
        background-color: #00aaff;
        border-radius: 5px;
    }

    QScrollBar:vertical {
        background-color: #071225;
        width: 10px;
        margin: 0;
    }

    QScrollBar::handle:vertical {
        background-color: #126bd0;
        border-radius: 5px;
        min-height: 25px;
    }

    QScrollBar::handle:vertical:hover {
        background-color: #00aaff;
    }

    QScrollBar::add-line:vertical,
    QScrollBar::sub-line:vertical {
        height: 0;
    }

    QToolTip {
        background-color: #10294b;
        color: white;
        border: 1px solid #00aaff;
        padding: 5px;
    }
    """
