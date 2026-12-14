
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTextEdit, QFrame, QSizePolicy
)
from PySide6.QtCore import Signal, QTimer
from modules.monitor import get_system_monitor


class Dashboard(QWidget):
    analyze_requested = Signal()
    scan_requested = Signal()

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Vortex System")
        self.setMinimumSize(1000, 650)

        self.setStyleSheet("""
            QWidget {
                background-color: #080e1b;
                color: #e8f1ff;
                font-family: Segoe UI;
                font-size: 13px;
            }
            QFrame#Sidebar {
                background-color: #060b15;
                border-right: 1px solid #172b49;
            }
            QLabel#Logo {
                color: #168cff;
                font-size: 25px;
                font-weight: bold;
            }
            QLabel#Subtitle { color: #7188aa; font-size: 11px; }
            QLabel#SectionTitle {
                color: white;
                font-size: 27px;
                font-weight: bold;
            }
            QLabel#Muted { color: #8296b5; }
            QFrame#Card {
                background-color: #101c30;
                border: 1px solid #1d3b62;
                border-radius: 13px;
            }
            QLabel#CardTitle {
                color: #91a9ca;
                font-size: 12px;
                font-weight: bold;
            }
            QLabel#CardValue {
                color: #ffffff;
                font-size: 24px;
                font-weight: bold;
            }
            QPushButton#MenuButton {
                background-color: transparent;
                color: #a8bbd8;
                border: none;
                border-radius: 7px;
                padding: 12px;
                text-align: left;
            }
            QPushButton#MenuButton:hover {
                background-color: #142b49;
                color: #39a7ff;
            }
            QPushButton#PrimaryButton {
                background-color: #0878e8;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 14px;
                font-weight: bold;
            }
            QPushButton#PrimaryButton:hover {
                background-color: #168cff;
            }
            QPushButton#SecondaryButton {
                background-color: #142642;
                color: #dceaff;
                border: 1px solid #29466f;
                border-radius: 8px;
                padding: 14px;
                font-weight: bold;
            }
            QPushButton#SecondaryButton:hover {
                background-color: #203b61;
            }
            QTextEdit {
                background-color: #0b1526;
                color: #dceaff;
                border: 1px solid #203b62;
                border-radius: 9px;
                padding: 12px;
            }
        """)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # MENU LATERAL
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(225)

        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(18, 25, 18, 20)
        side_layout.setSpacing(10)

        logo = QLabel("VORTEX")
        logo.setObjectName("Logo")

        subtitle = QLabel("SYSTEM • CONTROL CENTER")
        subtitle.setObjectName("Subtitle")

        side_layout.addWidget(logo)
        side_layout.addWidget(subtitle)
        side_layout.addSpacing(30)

        menu_items = [
            "▣   Painel inicial",
            "✦   Limpeza",
            "▤   Memória RAM",
            "◉   Diagnóstico",
            "▰   Armazenamento",
            "⚙   Configurações"
        ]

        for item in menu_items:
            button = QPushButton(item)
            button.setObjectName("MenuButton")
            side_layout.addWidget(button)

        side_layout.addStretch()

        version = QLabel("VORTEX SYSTEM • v1.0")
        version.setObjectName("Subtitle")
        side_layout.addWidget(version)

        # CONTEÚDO PRINCIPAL
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(30, 28, 30, 25)
        content_layout.setSpacing(20)

        header = QHBoxLayout()
        title_area = QVBoxLayout()

        title = QLabel("Painel inicial")
        title.setObjectName("SectionTitle")

        description = QLabel(
            "Monitore e analise o desempenho do seu computador."
        )
        description.setObjectName("Muted")

        title_area.addWidget(title)
        title_area.addWidget(description)

        status = QLabel("● SISTEMA ONLINE")
        status.setStyleSheet("""
            color: #42d99a;
            background-color: #102c29;
            border: 1px solid #1c5145;
            border-radius: 8px;
            padding: 9px;
            font-weight: bold;
        """)

        header.addLayout(title_area)
        header.addStretch()
        header.addWidget(status)
        content_layout.addLayout(header)

        # CARTÕES DE MONITORAMENTO
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(15)

        self.cpu_value = QLabel("Aguardando...")
        self.ram_value = QLabel("Aguardando...")
        self.disk_value = QLabel("Aguardando...")

        self.cpu_detail = QLabel("CPU")
        self.ram_detail = QLabel("RAM")
        self.disk_detail = QLabel("DISCO")

        card_data = [
            ("PROCESSADOR", self.cpu_value, self.cpu_detail),
            ("MEMÓRIA RAM", self.ram_value, self.ram_detail),
            ("ARMAZENAMENTO", self.disk_value, self.disk_detail)
        ]

        for card_title, number, detail in card_data:
            card = QFrame()
            card.setObjectName("Card")
            card.setMinimumHeight(125)

            card_layout = QVBoxLayout(card)

            name = QLabel(card_title)
            name.setObjectName("CardTitle")

            number.setObjectName("CardValue")
            number.setWordWrap(True)

            detail.setObjectName("Muted")

            card_layout.addWidget(name)
            card_layout.addWidget(number)
            card_layout.addWidget(detail)

            cards_layout.addWidget(card)

        content_layout.addLayout(cards_layout)

        # FERRAMENTAS
        actions_title = QLabel("Ferramentas do sistema")
        actions_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )
        content_layout.addWidget(actions_title)

        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(12)

        analyze_button = QPushButton("ANALISAR COMPUTADOR")
        analyze_button.setObjectName("PrimaryButton")
        analyze_button.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        scan_button = QPushButton("VERIFICAR ARQUIVOS TEMPORÁRIOS")
        scan_button.setObjectName("SecondaryButton")
        scan_button.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        analyze_button.clicked.connect(self.analyze_requested.emit)
        scan_button.clicked.connect(self.scan_requested.emit)

        actions_layout.addWidget(analyze_button)
        actions_layout.addWidget(scan_button)

        content_layout.addLayout(actions_layout)

        # RESULTADOS
        results_title = QLabel("Resultados e atividades")
        results_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )
        content_layout.addWidget(results_title)

        self.results = QTextEdit()
        self.results.setReadOnly(True)
        self.results.setPlaceholderText(
            "Os resultados das análises aparecerão aqui..."
        )

        content_layout.addWidget(self.results, 1)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content)

        # ATUALIZAÇÃO AUTOMÁTICA
        self.monitor_timer = QTimer(self)
        self.monitor_timer.timeout.connect(self.update_monitor)
        self.monitor_timer.start(2000)

        self.update_monitor()

    def update_monitor(self):
        try:
            data = get_system_monitor()

            self.cpu_value.setText(
                f"{data['cpu']:.1f}%"
            )
            self.cpu_detail.setText("Uso do processador")

            self.ram_value.setText(
                f"{data['ram_percent']:.1f}%"
            )
            self.ram_detail.setText(
                f"{data['ram_used']:.1f} GB de "
                f"{data['ram_total']:.1f} GB"
            )

            self.disk_value.setText(
                f"{data['disk_percent']:.1f}%"
            )
            self.disk_detail.setText(
                f"{data['disk_used']:.1f} GB de "
                f"{data['disk_total']:.1f} GB"
            )

        except Exception as error:
            self.show_result(
                f"Erro no monitoramento: {error}"
            )

    def show_result(self, message):
        self.results.append(str(message))
