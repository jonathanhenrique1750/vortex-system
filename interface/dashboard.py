
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit
)
from PySide6.QtCore import Signal


class Dashboard(QWidget):
    analyze_requested = Signal()
    scan_requested = Signal()

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Vortex System")
        self.setMinimumSize(850, 550)

        layout = QVBoxLayout(self)

        title = QLabel("VORTEX SYSTEM")
        title.setStyleSheet(
            "font-size: 28px; font-weight: bold; padding: 15px;"
        )
        layout.addWidget(title)

        subtitle = QLabel(
            "Central de manutenção e diagnóstico"
        )
        layout.addWidget(subtitle)

        buttons = QHBoxLayout()

        analyze_button = QPushButton(
            "ANALISAR COMPUTADOR"
        )

        scan_button = QPushButton(
            "VERIFICAR ARQUIVOS TEMPORÁRIOS"
        )

        analyze_button.clicked.connect(
            self.analyze_requested.emit
        )

        scan_button.clicked.connect(
            self.scan_requested.emit
        )

        buttons.addWidget(analyze_button)
        buttons.addWidget(scan_button)

        layout.addLayout(buttons)

        self.results = QTextEdit()
        self.results.setReadOnly(True)

        self.results.setPlaceholderText(
            "Os resultados das análises aparecerão aqui."
        )

        layout.addWidget(self.results)

    def show_result(self, message):
        self.results.setPlainText(str(message))
