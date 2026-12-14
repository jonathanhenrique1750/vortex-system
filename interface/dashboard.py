
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame
)
from PySide6.QtCore import Qt


class Dashboard(QWidget):

    def __init__(self):
        super().__init__()

        self.setStyleSheet("""
            QWidget {
                background-color: #10131c;
                color: white;
                font-family: Arial;
            }

            QPushButton {
                background-color: #2563eb;
                color: white;
                padding: 12px;
                border-radius: 8px;
                font-size: 14px;
            }

            QFrame {
                background-color: #1c2230;
                border-radius: 12px;
            }
        """)

        main_layout = QHBoxLayout(self)

        sidebar = QVBoxLayout()

        logo = QLabel("VORTEX SYSTEM")
        logo.setStyleSheet(
            "font-size: 23px; font-weight: bold;"
        )

        sidebar.addWidget(logo)

        for name in [
            "Painel inicial",
            "Limpeza",
            "Memória RAM",
            "Diagnóstico",
            "Armazenamento",
            "Configurações"
        ]:
            button = QPushButton(name)
            sidebar.addWidget(button)

        sidebar.addStretch()

        content = QVBoxLayout()

        title = QLabel("Painel de controle")
        title.setStyleSheet(
            "font-size: 28px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Bem-vindo ao Vortex System"
        )

        content.addWidget(title)
        content.addWidget(subtitle)

        cards = QHBoxLayout()

        for name in [
            "Processador",
            "Memória RAM",
            "Armazenamento"
        ]:
            card = QFrame()
            card_layout = QVBoxLayout(card)

            label = QLabel(name)
            label.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            card_layout.addWidget(label)
            cards.addWidget(card)

        content.addLayout(cards)
        content.addStretch()

        main_layout.addLayout(sidebar, 1)
        main_layout.addLayout(content, 4)
