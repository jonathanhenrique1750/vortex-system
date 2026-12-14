
import os

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTextEdit, QFrame, QStackedWidget,
    QListWidget, QListWidgetItem, QMessageBox,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QProgressBar
)

from PySide6.QtCore import Signal, QTimer, Qt

from modules.monitor import get_system_monitor

from modules.ram_manager import (
    get_ram_information,
    get_top_memory_processes,
    generate_ram_report
)

from interface.settings import SettingsPage


class Dashboard(QWidget):
    analyze_requested = Signal()
    scan_requested = Signal()
    theme_changed = Signal(str)

    cleaner_scan_requested = Signal()
    clean_selected_requested = Signal(list)
    empty_recycle_bin_requested = Signal()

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

            QLabel#Subtitle, QLabel#Muted {
                color: #8296b5;
            }

            QLabel#SectionTitle {
                color: white;
                font-size: 27px;
                font-weight: bold;
            }

            QFrame#Card {
                background-color: #101c30;
                border: 1px solid #1d3b62;
                border-radius: 13px;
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
                padding: 12px;
                font-weight: bold;
            }

            QPushButton#SecondaryButton {
                background-color: #142642;
                color: #dceaff;
                border: 1px solid #29466f;
                border-radius: 8px;
                padding: 12px;
                font-weight: bold;
            }

            QPushButton#DangerButton {
                background-color: #a83242;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-weight: bold;
            }

            QTextEdit, QListWidget, QTableWidget {
                background-color: #0b1526;
                color: #dceaff;
                border: 1px solid #203b62;
                border-radius: 9px;
                padding: 8px;
            }

            QProgressBar {
                background-color: #17243a;
                border: 1px solid #29466f;
                border-radius: 6px;
                height: 17px;
                text-align: center;
            }

            QProgressBar::chunk {
                background-color: #0878e8;
                border-radius: 5px;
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

        for index, item in enumerate(menu_items):
            button = QPushButton(item)
            button.setObjectName("MenuButton")
            button.clicked.connect(
                lambda checked=False, i=index: self.open_page(i)
            )
            side_layout.addWidget(button)

        side_layout.addStretch()

        version = QLabel("VORTEX SYSTEM • v1.0")
        version.setObjectName("Subtitle")
        side_layout.addWidget(version)

        # PÁGINAS
        self.stack = QStackedWidget()

        self.dashboard_page = self.create_dashboard_page()
        self.cleaner_page = self.create_cleaner_page()
        self.ram_page = self.create_ram_page()
        self.settings_page = SettingsPage()

        self.stack.addWidget(self.dashboard_page)
        self.stack.addWidget(self.cleaner_page)
        self.stack.addWidget(self.ram_page)
        self.stack.addWidget(self.settings_page)

        self.settings_page.theme_changed.connect(
            self.theme_changed.emit
        )

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.stack)

        # MONITORAMENTO DO PAINEL
        self.monitor_timer = QTimer(self)
        self.monitor_timer.timeout.connect(self.update_monitor)
        self.monitor_timer.start(2000)

        # ATUALIZAÇÃO DA RAM
        self.ram_timer = QTimer(self)
        self.ram_timer.timeout.connect(self.update_ram_page)
        self.ram_timer.start(3000)

        self.update_monitor()

    # PAINEL INICIAL
    def create_dashboard_page(self):
        content = QWidget()
        layout = QVBoxLayout(content)

        layout.setContentsMargins(30, 28, 30, 25)
        layout.setSpacing(20)

        title = QLabel("Painel inicial")
        title.setObjectName("SectionTitle")

        description = QLabel(
            "Monitore e analise o desempenho do seu computador."
        )
        description.setObjectName("Muted")

        layout.addWidget(title)
        layout.addWidget(description)

        cards_layout = QHBoxLayout()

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

        for name, value, detail in card_data:
            card = QFrame()
            card.setObjectName("Card")
            card.setMinimumHeight(125)

            card_layout = QVBoxLayout(card)

            label = QLabel(name)
            label.setObjectName("Muted")

            value.setStyleSheet(
                "font-size: 24px; font-weight: bold;"
            )

            card_layout.addWidget(label)
            card_layout.addWidget(value)
            card_layout.addWidget(detail)

            cards_layout.addWidget(card)

        layout.addLayout(cards_layout)

        actions_title = QLabel("Ferramentas do sistema")
        actions_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )
        layout.addWidget(actions_title)

        actions_layout = QHBoxLayout()

        analyze_button = QPushButton("ANALISAR COMPUTADOR")
        analyze_button.setObjectName("PrimaryButton")

        scan_button = QPushButton(
            "VERIFICAR ARQUIVOS TEMPORÁRIOS"
        )
        scan_button.setObjectName("SecondaryButton")

        analyze_button.clicked.connect(
            self.analyze_requested.emit
        )

        scan_button.clicked.connect(
            self.scan_requested.emit
        )

        actions_layout.addWidget(analyze_button)
        actions_layout.addWidget(scan_button)

        layout.addLayout(actions_layout)

        self.results = QTextEdit()
        self.results.setReadOnly(True)
        self.results.setPlaceholderText(
            "Os resultados das análises aparecerão aqui..."
        )

        layout.addWidget(self.results, 1)

        return content

    # PÁGINA DE LIMPEZA
    def create_cleaner_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        layout.setContentsMargins(30, 28, 30, 25)
        layout.setSpacing(15)

        title = QLabel("Vortex Cleaner")
        title.setObjectName("SectionTitle")

        description = QLabel(
            "Verifique arquivos temporários e a Lixeira do Windows."
        )
        description.setObjectName("Muted")

        layout.addWidget(title)
        layout.addWidget(description)

        self.cleaner_summary = QLabel(
            "Clique em verificar para procurar arquivos."
        )
        self.cleaner_summary.setWordWrap(True)
        layout.addWidget(self.cleaner_summary)

        self.recycle_summary = QLabel(
            "Lixeira: ainda não verificada."
        )
        self.recycle_summary.setWordWrap(True)
        layout.addWidget(self.recycle_summary)

        self.cleaner_list = QListWidget()
        self.cleaner_list.setSelectionMode(
            QListWidget.SelectionMode.NoSelection
        )

        layout.addWidget(self.cleaner_list, 1)

        buttons = QHBoxLayout()

        scan_button = QPushButton("VERIFICAR ARQUIVOS")
        scan_button.setObjectName("PrimaryButton")
        scan_button.clicked.connect(
            self.cleaner_scan_requested.emit
        )

        clean_button = QPushButton("LIMPAR SELECIONADOS")
        clean_button.setObjectName("DangerButton")
        clean_button.clicked.connect(
            self.confirm_clean_selected
        )

        recycle_button = QPushButton("ESVAZIAR LIXEIRA")
        recycle_button.setObjectName("SecondaryButton")
        recycle_button.clicked.connect(
            self.confirm_empty_recycle_bin
        )

        buttons.addWidget(scan_button)
        buttons.addWidget(clean_button)
        buttons.addWidget(recycle_button)

        layout.addLayout(buttons)

        return page

    # PÁGINA DE RAM
    def create_ram_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        layout.setContentsMargins(30, 28, 30, 25)
        layout.setSpacing(15)

        title = QLabel("Vortex RAM Manager")
        title.setObjectName("SectionTitle")

        description = QLabel(
            "Monitore o consumo de memória do computador."
        )
        description.setObjectName("Muted")

        layout.addWidget(title)
        layout.addWidget(description)

        self.ram_usage_label = QLabel("0%")
        self.ram_usage_label.setStyleSheet(
            "font-size: 34px; font-weight: bold; color: #168cff;"
        )

        self.ram_progress = QProgressBar()
        self.ram_progress.setRange(0, 100)
        self.ram_progress.setValue(0)

        layout.addWidget(QLabel("Utilização da memória RAM"))
        layout.addWidget(self.ram_usage_label)
        layout.addWidget(self.ram_progress)

        self.ram_total_label = QLabel("Total: -- GB")
        self.ram_used_label = QLabel("Utilizada: -- GB")
        self.ram_available_label = QLabel("Disponível: -- GB")

        layout.addWidget(self.ram_total_label)
        layout.addWidget(self.ram_used_label)
        layout.addWidget(self.ram_available_label)

        process_title = QLabel("Programas com maior consumo")
        process_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )

        layout.addWidget(process_title)

        self.ram_table = QTableWidget()
        self.ram_table.setColumnCount(3)
        self.ram_table.setHorizontalHeaderLabels([
            "Programa",
            "PID",
            "Memória (MB)"
        ])

        self.ram_table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )

        self.ram_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.ram_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        layout.addWidget(self.ram_table, 1)

        buttons = QHBoxLayout()

        refresh_button = QPushButton("ATUALIZAR")
        refresh_button.setObjectName("PrimaryButton")
        refresh_button.clicked.connect(self.update_ram_page)

        report_button = QPushButton("GERAR RELATÓRIO")
        report_button.setObjectName("SecondaryButton")
        report_button.clicked.connect(self.show_ram_report)

        buttons.addWidget(refresh_button)
        buttons.addWidget(report_button)

        layout.addLayout(buttons)

        return page

    # NAVEGAÇÃO
    def open_page(self, index):
        if index == 0:
            self.stack.setCurrentWidget(self.dashboard_page)

        elif index == 1:
            self.stack.setCurrentWidget(self.cleaner_page)

        elif index == 2:
            self.stack.setCurrentWidget(self.ram_page)
            self.update_ram_page()

        elif index == 5:
            self.stack.setCurrentWidget(self.settings_page)

        else:
            QMessageBox.information(
                self,
                "Vortex System",
                "Esta ferramenta ainda está em desenvolvimento."
            )

    # RESULTADOS DA LIMPEZA
    def show_cleaner_scan(self, files, recycle_info):
        self.cleaner_list.clear()
        total_size = 0
        displayed_count = 0

        for path in files:
            try:
                size = os.path.getsize(path)
            except OSError:
                continue

            total_size += size
            displayed_count += 1

            item = QListWidgetItem(
                f"{path} • {size / 1024:.1f} KB"
            )

            item.setData(Qt.ItemDataRole.UserRole, path)

            item.setFlags(
                item.flags() | Qt.ItemFlag.ItemIsUserCheckable
            )

            item.setCheckState(Qt.CheckState.Unchecked)
            self.cleaner_list.addItem(item)

        self.cleaner_summary.setText(
            f"Arquivos encontrados: {displayed_count}\n"
            f"Espaço ocupado: {total_size / (1024 * 1024):.2f} MB"
        )

        if recycle_info.get("success"):
            size_mb = recycle_info["size_bytes"] / (1024 * 1024)

            self.recycle_summary.setText(
                f"Lixeira: {recycle_info['items']} itens • "
                f"{size_mb:.2f} MB ocupados."
            )
        else:
            self.recycle_summary.setText(
                "Não foi possível consultar a Lixeira: "
                + str(recycle_info.get("error"))
            )

    # CONFIRMAÇÃO DA LIMPEZA
    def confirm_clean_selected(self):
        selected = []

        for index in range(self.cleaner_list.count()):
            item = self.cleaner_list.item(index)

            if item.checkState() == Qt.CheckState.Checked:
                path = item.data(Qt.ItemDataRole.UserRole)

                if path:
                    selected.append(path)

        if not selected:
            QMessageBox.information(
                self,
                "Vortex Cleaner",
                "Selecione pelo menos um arquivo."
            )
            return

        answer = QMessageBox.question(
            self,
            "Confirmar limpeza",
            f"Deseja excluir os {len(selected)} arquivos selecionados?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer == QMessageBox.StandardButton.Yes:
            self.clean_selected_requested.emit(selected)

    # CONFIRMAÇÃO DA LIXEIRA
    def confirm_empty_recycle_bin(self):
        answer = QMessageBox.warning(
            self,
            "Esvaziar Lixeira",
            "Esta ação excluirá permanentemente os itens da Lixeira. "
            "Eles poderão não ser recuperáveis. Deseja continuar?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer == QMessageBox.StandardButton.Yes:
            self.empty_recycle_bin_requested.emit()

    # ATUALIZAR MONITORAMENTO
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

    # ATUALIZAR GERENCIADOR DE RAM
    def update_ram_page(self):
        if self.stack.currentWidget() != self.ram_page:
            return

        try:
            memory = get_ram_information()
            processes = get_top_memory_processes(10)

            percentage = int(memory["percent"])

            self.ram_usage_label.setText(
                f"{percentage}%"
            )

            self.ram_progress.setValue(percentage)

            self.ram_total_label.setText(
                f"Total: {memory['total']:.2f} GB"
            )

            self.ram_used_label.setText(
                f"Utilizada: {memory['used']:.2f} GB"
            )

            self.ram_available_label.setText(
                f"Disponível: {memory['available']:.2f} GB"
            )

            self.ram_table.setRowCount(len(processes))

            for row, process in enumerate(processes):
                self.ram_table.setItem(
                    row, 0,
                    QTableWidgetItem(process["name"])
                )

                self.ram_table.setItem(
                    row, 1,
                    QTableWidgetItem(str(process["pid"]))
                )

                self.ram_table.setItem(
                    row, 2,
                    QTableWidgetItem(
                        f"{process['memory_mb']:.1f} MB"
                    )
                )

        except Exception as error:
            self.show_result(
                f"Erro no Gerenciador de RAM: {error}"
            )

    # RELATÓRIO DE RAM
    def show_ram_report(self):
        try:
            report = generate_ram_report()

            QMessageBox.information(
                self,
                "Relatório de RAM",
                report
            )

        except Exception as error:
            QMessageBox.warning(
                self,
                "Erro",
                str(error)
            )

    # MOSTRAR RESULTADOS
    def show_result(self, message):
        self.results.append(str(message))
