

import os
import psutil

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QFrame,
    QStackedWidget,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QProgressBar,
)

from modules.monitor import get_system_monitor

from modules.ram_manager import (
    get_ram_information,
    get_top_memory_processes,
    generate_ram_report,
)

from modules.process_manager import (
    get_process_list,
    terminate_process,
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
                background-color: #050b18;
                color: #e8f4ff;
                font-family: Segoe UI;
                font-size: 13px;
            }

            QFrame#Sidebar {
                background-color: #071225;
                border: 1px solid #123b70;
                border-radius: 12px;
            }

            QFrame#Panel {
                background-color: #0b1730;
                border: 1px solid #123b70;
                border-radius: 12px;
            }

            QLabel {
                background: transparent;
            }

            QPushButton {
                background-color: #075bd8;
                color: white;
                border: 1px solid #078cff;
                border-radius: 8px;
                padding: 10px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #087dff;
                border: 1px solid #35c5ff;
            }

            QPushButton:pressed {
                background-color: #0647a8;
            }

            QPushButton#MenuButton {
                background-color: transparent;
                border: 1px solid transparent;
                color: #c5d9f2;
                text-align: left;
                padding: 12px;
            }

            QPushButton#MenuButton:hover {
                background-color: #10294b;
                border: 1px solid #087dff;
            }

            QPushButton#MenuButton:checked {
                background-color: #075bd8;
                border: 1px solid #35c5ff;
                color: white;
            }

            QTextEdit, QListWidget, QTableWidget {
                background-color: #071225;
                color: #e8f4ff;
                border: 1px solid #174477;
                border-radius: 8px;
                padding: 7px;
            }

            QHeaderView::section {
                background-color: #10294b;
                color: #55caff;
                padding: 9px;
                border: none;
                border-bottom: 1px solid #087dff;
                font-weight: bold;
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
                min-height: 13px;
            }

            QProgressBar::chunk {
                background-color: #00aaff;
                border-radius: 5px;
            }

            QScrollBar:vertical {
                background-color: #071225;
                width: 9px;
            }

            QScrollBar::handle:vertical {
                background-color: #126bd0;
                border-radius: 4px;
                min-height: 25px;
            }
        """)

        self.main_layout = QHBoxLayout(self)
        self.main_layout.setContentsMargins(12, 12, 12, 12)
        self.main_layout.setSpacing(12)

        self.create_sidebar()

        self.content_layout = QVBoxLayout()
        self.content_layout.setSpacing(12)

        self.create_header()

        self.pages = QStackedWidget()

        self.dashboard_page = self.create_dashboard_page()
        self.cleaner_page = self.create_cleaner_page()
        self.ram_page = self.create_ram_page()
        self.process_page = self.create_process_page()
        self.diagnostics_page = self.create_diagnostics_page()
        self.storage_page = self.create_storage_page()
        self.settings_page = SettingsPage()

        self.pages.addWidget(self.dashboard_page)
        self.pages.addWidget(self.cleaner_page)
        self.pages.addWidget(self.ram_page)
        self.pages.addWidget(self.process_page)
        self.pages.addWidget(self.diagnostics_page)
        self.pages.addWidget(self.storage_page)
        self.pages.addWidget(self.settings_page)

        self.content_layout.addWidget(self.pages)
        self.main_layout.addLayout(self.content_layout)

        self.settings_page.theme_changed.connect(
            self.theme_changed.emit
        )

        self.monitor_timer = QTimer(self)
        self.monitor_timer.timeout.connect(self.update_monitor)
        self.monitor_timer.start(3000)

        self.ram_timer = QTimer(self)
        self.ram_timer.timeout.connect(self.update_ram_page)
        self.ram_timer.start(4000)

        self.process_timer = QTimer(self)
        self.process_timer.timeout.connect(self.update_process_page)
        self.process_timer.start(5000)

        self.storage_timer = QTimer(self)
        self.storage_timer.timeout.connect(self.update_storage_page)
        self.storage_timer.start(10000)

        self.update_monitor()

    # ================================================
    # COMPONENTES VISUAIS
    # ================================================

    def create_panel(self):

        panel = QFrame()
        panel.setObjectName("Panel")

        return panel

    def create_title(self, text):

        label = QLabel(text)

        label.setStyleSheet("""
            font-size: 23px;
            font-weight: bold;
            color: #f1f8ff;
            padding: 5px;
        """)

        return label

    def create_metric_card(self, title, value):

        panel = self.create_panel()
        layout = QVBoxLayout(panel)

        name = QLabel(title)

        name.setStyleSheet(
            "color: #8fb8e8; font-size: 13px;"
        )

        number = QLabel(value)

        number.setStyleSheet("""
            color: #42caff;
            font-size: 25px;
            font-weight: bold;
        """)

        layout.addWidget(name)
        layout.addWidget(number)

        return panel, number

    # ================================================
    # CABEÇALHO
    # ================================================

    def create_header(self):

        header = self.create_panel()
        header.setMaximumHeight(85)

        layout = QHBoxLayout(header)

        logo = QLabel("VORTEX SYSTEM")

        logo.setStyleSheet("""
            color: #22baff;
            font-size: 21px;
            font-weight: bold;
        """)

        subtitle = QLabel(
            "Sistema inteligente de manutenção e desempenho"
        )

        subtitle.setStyleSheet("color: #9bb9dc;")

        text_layout = QVBoxLayout()
        text_layout.addWidget(logo)
        text_layout.addWidget(subtitle)

        layout.addLayout(text_layout)
        layout.addStretch()

        self.header_status = QLabel("● Sistema ativo")

        self.header_status.setStyleSheet("""
            color: #00e58b;
            font-size: 14px;
            font-weight: bold;
        """)

        layout.addWidget(self.header_status)

        self.content_layout.addWidget(header)

    # ================================================
    # MENU LATERAL
    # ================================================

    def create_sidebar(self):

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(220)

        layout = QVBoxLayout(sidebar)

        layout.setContentsMargins(10, 15, 10, 15)
        layout.setSpacing(8)

        logo = QLabel("V")

        logo.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        logo.setStyleSheet("""
            color: #00baff;
            font-size: 48px;
            font-weight: bold;
            border: 2px solid #087dff;
            border-radius: 15px;
            padding: 8px;
        """)

        layout.addWidget(logo)

        brand = QLabel("VORTEX SYSTEM")

        brand.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        brand.setStyleSheet("""
            color: #38c5ff;
            font-size: 16px;
            font-weight: bold;
        """)

        layout.addWidget(brand)
        layout.addSpacing(15)

        menu_items = [
            ("⌂", "Painel inicial"),
            ("✦", "Limpeza"),
            ("▥", "Memória RAM"),
            ("▣", "Gerenciador de Processos"),
            ("⌕", "Diagnóstico"),
            ("▤", "Armazenamento"),
            ("⚙", "Configurações"),
        ]

        self.menu_buttons = []

        for index, (symbol, name) in enumerate(menu_items):

            button = QPushButton(f"{symbol}   {name}")

            button.setObjectName("MenuButton")
            button.setCheckable(True)

            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            button.clicked.connect(
                lambda checked=False, i=index: self.open_page(i)
            )

            layout.addWidget(button)
            self.menu_buttons.append(button)

        self.menu_buttons[0].setChecked(True)

        layout.addStretch()

        version = QLabel("Vortex System\nVersão 1.0")

        version.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        version.setStyleSheet("color: #718ba9;")

        layout.addWidget(version)

        self.main_layout.addWidget(sidebar)

    # ================================================
    # NAVEGAÇÃO
    # ================================================

    def open_page(self, index):

        self.pages.setCurrentIndex(index)

        for i, button in enumerate(self.menu_buttons):
            button.setChecked(i == index)

        if index == 2:
            self.update_ram_page()

        elif index == 3:
            self.update_process_page()

        elif index == 4:
            pass

        elif index == 5:
            self.update_storage_page()

    # ================================================
    # PAINEL INICIAL
    # ================================================

    def create_dashboard_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(15)

        layout.addWidget(
            self.create_title("Painel de Controle")
        )

        cards = QHBoxLayout()

        self.cpu_card, self.cpu_value = (
            self.create_metric_card("PROCESSADOR", "0%")
        )

        self.ram_card, self.ram_value = (
            self.create_metric_card("MEMÓRIA RAM", "0%")
        )

        self.disk_card, self.disk_value = (
            self.create_metric_card("ARMAZENAMENTO", "0%")
        )

        cards.addWidget(self.cpu_card)
        cards.addWidget(self.ram_card)
        cards.addWidget(self.disk_card)

        layout.addLayout(cards)

        status_panel = self.create_panel()
        status_layout = QVBoxLayout(status_panel)

        status_title = QLabel("STATUS DO SISTEMA")

        status_title.setStyleSheet("""
            color: #39c5ff;
            font-size: 17px;
            font-weight: bold;
        """)

        status_layout.addWidget(status_title)

        self.system_status = QLabel(
            "Aguardando monitoramento..."
        )

        status_layout.addWidget(self.system_status)

        layout.addWidget(status_panel)

        actions_title = QLabel("AÇÕES RÁPIDAS")

        actions_title.setStyleSheet("""
            font-size: 17px;
            font-weight: bold;
            color: #39c5ff;
        """)

        layout.addWidget(actions_title)

        actions = QHBoxLayout()

        quick_actions = [
            ("Limpeza", 1),
            ("Memória RAM", 2),
            ("Processos", 3),
            ("Armazenamento", 5),
        ]

        for text, index in quick_actions:

            button = QPushButton(text)
            button.setMinimumHeight(65)

            button.clicked.connect(
                lambda checked=False, i=index: self.open_page(i)
            )

            actions.addWidget(button)

        layout.addLayout(actions)

        self.dashboard_results = QTextEdit()
        self.dashboard_results.setReadOnly(True)

        self.dashboard_results.setMaximumHeight(130)

        self.dashboard_results.setPlaceholderText(
            "Os resultados das análises aparecerão aqui."
        )

        # Compatibilidade com main.py
        self.results = self.dashboard_results

        layout.addWidget(self.dashboard_results)

        return page

    # ================================================
    # LIMPEZA
    # ================================================

    def create_cleaner_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        layout.addWidget(
            self.create_title("Vortex Cleaner")
        )

        description = QLabel(
            "Analise arquivos temporários antes de removê-los."
        )

        layout.addWidget(description)

        self.cleaner_status = QLabel(
            "Aguardando verificação."
        )

        layout.addWidget(self.cleaner_status)

        self.cleaner_list = QListWidget()

        layout.addWidget(self.cleaner_list)

        self.recycle_bin_status = QLabel(
            "Informações da Lixeira não carregadas."
        )

        layout.addWidget(self.recycle_bin_status)

        buttons = QHBoxLayout()

        scan_button = QPushButton("Verificar arquivos")

        scan_button.clicked.connect(
            self.cleaner_scan_requested.emit
        )

        clean_button = QPushButton("Limpar selecionados")

        clean_button.clicked.connect(
            self.confirm_clean_selected
        )

        recycle_button = QPushButton("Esvaziar Lixeira")

        recycle_button.clicked.connect(
            self.confirm_empty_recycle_bin
        )

        buttons.addWidget(scan_button)
        buttons.addWidget(clean_button)
        buttons.addWidget(recycle_button)

        layout.addLayout(buttons)

        return page

    def show_cleaner_scan(self, files, recycle_info):

        self.cleaner_list.clear()

        total_size = 0

        for file_path in files:

            item = QListWidgetItem(
                os.path.basename(file_path)
            )

            item.setCheckState(
                Qt.CheckState.Unchecked
            )

            item.setData(
                Qt.ItemDataRole.UserRole,
                file_path
            )

            self.cleaner_list.addItem(item)

            try:
                total_size += os.path.getsize(file_path)
            except OSError:
                pass

        self.cleaner_status.setText(
            f"Candidatos encontrados: {len(files)} | "
            f"Espaço: {total_size / (1024 ** 2):.2f} MB"
        )

        self.recycle_bin_status.setText(
            str(recycle_info)
        )

    def confirm_clean_selected(self):

        selected_files = []

        for index in range(self.cleaner_list.count()):

            item = self.cleaner_list.item(index)

            if item.checkState() == Qt.CheckState.Checked:

                path = item.data(
                    Qt.ItemDataRole.UserRole
                )

                if path:
                    selected_files.append(path)

        if not selected_files:

            QMessageBox.information(
                self,
                "Vortex Cleaner",
                "Selecione pelo menos um arquivo."
            )

            return

        answer = QMessageBox.question(
            self,
            "Confirmar limpeza",
            f"Deseja excluir {len(selected_files)} arquivo(s)?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer == QMessageBox.StandardButton.Yes:
            self.clean_selected_requested.emit(selected_files)

    def confirm_empty_recycle_bin(self):

        answer = QMessageBox.warning(
            self,
            "Esvaziar Lixeira",
            "Esta ação excluirá permanentemente os arquivos "
            "da Lixeira.\n\nDeseja continuar?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer == QMessageBox.StandardButton.Yes:
            self.empty_recycle_bin_requested.emit()

    # ================================================
    # MEMÓRIA RAM
    # ================================================

    def create_ram_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        layout.addWidget(
            self.create_title("Vortex RAM Manager")
        )

        self.ram_percentage = QLabel("Uso da RAM: 0%")

        self.ram_percentage.setStyleSheet(
            "font-size: 18px; color: #39c5ff;"
        )

        layout.addWidget(self.ram_percentage)

        self.ram_progress = QProgressBar()
        self.ram_progress.setRange(0, 100)

        layout.addWidget(self.ram_progress)

        self.ram_total = QLabel("Total: 0 GB")
        self.ram_used = QLabel("Utilizada: 0 GB")
        self.ram_available = QLabel("Disponível: 0 GB")

        layout.addWidget(self.ram_total)
        layout.addWidget(self.ram_used)
        layout.addWidget(self.ram_available)

        layout.addWidget(
            QLabel("Programas com maior consumo de memória")
        )

        self.ram_table = QTableWidget()
        self.ram_table.setColumnCount(3)

        self.ram_table.setHorizontalHeaderLabels([
            "Programa",
            "PID",
            "Memória (MB)",
        ])

        self.ram_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        layout.addWidget(self.ram_table)

        buttons = QHBoxLayout()

        refresh = QPushButton("Atualizar RAM")
        refresh.clicked.connect(self.update_ram_page)

        report = QPushButton("Gerar relatório")
        report.clicked.connect(self.show_ram_report)

        buttons.addWidget(refresh)
        buttons.addWidget(report)

        layout.addLayout(buttons)

        return page

    def update_ram_page(self):

        if self.pages.currentWidget() != self.ram_page:
            return

        try:

            memory = get_ram_information()

            self.ram_percentage.setText(
                f"Uso da RAM: {memory['percent']:.1f}%"
            )

            self.ram_progress.setValue(
                int(memory["percent"])
            )

            self.ram_total.setText(
                f"Total: {memory['total']:.2f} GB"
            )

            self.ram_used.setText(
                f"Utilizada: {memory['used']:.2f} GB"
            )

            self.ram_available.setText(
                f"Disponível: {memory['available']:.2f} GB"
            )

            processes = get_top_memory_processes(10)

            self.ram_table.setRowCount(len(processes))

            for row, process in enumerate(processes):

                values = [
                    process["name"],
                    str(process["pid"]),
                    f"{process['memory_mb']:.1f}",
                ]

                for column, value in enumerate(values):

                    self.ram_table.setItem(
                        row,
                        column,
                        QTableWidgetItem(value)
                    )

        except Exception as error:

            self.show_result(
                f"Erro ao atualizar RAM: {error}"
            )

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

    # ================================================
    # GERENCIADOR DE PROCESSOS
    # ================================================

    def create_process_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        layout.addWidget(
            self.create_title("Vortex Process Manager")
        )

        layout.addWidget(
            QLabel("Programas em execução no computador.")
        )

        self.process_count_label = QLabel(
            "Processos encontrados: 0"
        )

        layout.addWidget(self.process_count_label)

        self.process_table = QTableWidget()
        self.process_table.setColumnCount(3)

        self.process_table.setHorizontalHeaderLabels([
            "Programa",
            "PID",
            "RAM utilizada (MB)",
        ])

        self.process_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.process_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.process_table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        self.process_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        layout.addWidget(self.process_table)

        buttons = QHBoxLayout()

        refresh = QPushButton("Atualizar processos")

        refresh.clicked.connect(
            self.update_process_page
        )

        close = QPushButton("Encerrar selecionado")

        close.clicked.connect(
            self.confirm_terminate_process
        )

        buttons.addWidget(refresh)
        buttons.addWidget(close)

        layout.addLayout(buttons)

        return page

    def update_process_page(self):

        if self.pages.currentWidget() != self.process_page:
            return

        try:

            processes = get_process_list(limit=100)

            self.process_table.setRowCount(len(processes))

            for row, process in enumerate(processes):

                name_item = QTableWidgetItem(
                    process["name"]
                )

                name_item.setData(
                    Qt.ItemDataRole.UserRole,
                    {
                        "pid": process["pid"],
                        "name": process["name"],
                        "create_time": process["create_time"],
                    }
                )

                self.process_table.setItem(
                    row, 0, name_item
                )

                self.process_table.setItem(
                    row, 1,
                    QTableWidgetItem(str(process["pid"]))
                )

                self.process_table.setItem(
                    row, 2,
                    QTableWidgetItem(
                        f"{process['memory_mb']:.1f}"
                    )
                )

            self.process_count_label.setText(
                f"Processos encontrados: {len(processes)}"
            )

        except Exception as error:

            QMessageBox.warning(
                self,
                "Process Manager",
                str(error)
            )

    def confirm_terminate_process(self):

        row = self.process_table.currentRow()

        if row < 0:

            QMessageBox.information(
                self,
                "Process Manager",
                "Selecione um programa."
            )

            return

        item = self.process_table.item(row, 0)

        if item is None:
            return

        data = item.data(
            Qt.ItemDataRole.UserRole
        )

        if not data:
            return

        answer = QMessageBox.warning(
            self,
            "Confirmar encerramento",
            f"Programa: {data['name']}\n"
            f"PID: {data['pid']}\n\n"
            "Você pode perder trabalhos não salvos. "
            "Deseja continuar?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        result = terminate_process(
            data["pid"],
            expected_name=data["name"],
            expected_create_time=data["create_time"]
        )

        if result["success"]:

            QMessageBox.information(
                self,
                "Process Manager",
                result["message"]
            )

        else:

            QMessageBox.warning(
                self,
                "Process Manager",
                result["message"]
            )

        self.update_process_page()

    # ================================================
    # DIAGNÓSTICO
    # ================================================

    def create_diagnostics_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        layout.addWidget(
            self.create_title("Vortex Diagnostics")
        )

        layout.addWidget(
            QLabel(
                "Verifique informações e condições do sistema."
            )
        )

        run_button = QPushButton("Iniciar diagnóstico")

        run_button.clicked.connect(
            self.analyze_requested.emit
        )

        layout.addWidget(run_button)

        self.diagnostics_results = QTextEdit()
        self.diagnostics_results.setReadOnly(True)

        self.diagnostics_results.setPlaceholderText(
            "Os resultados do diagnóstico aparecerão aqui."
        )

        layout.addWidget(self.diagnostics_results)

        return page

    # ================================================
    # ARMAZENAMENTO
    # ================================================

    def create_storage_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        layout.addWidget(
            self.create_title("Vortex Storage")
        )

        layout.addWidget(
            QLabel(
                "Visão geral das unidades de armazenamento."
            )
        )

        self.storage_table = QTableWidget()
        self.storage_table.setColumnCount(4)

        self.storage_table.setHorizontalHeaderLabels([
            "Unidade",
            "Total (GB)",
            "Usado (GB)",
            "Livre (GB)",
        ])

        self.storage_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        layout.addWidget(self.storage_table)

        self.storage_progress = QProgressBar()
        self.storage_progress.setRange(0, 100)

        layout.addWidget(self.storage_progress)

        self.storage_status = QLabel(
            "Aguardando análise."
        )

        layout.addWidget(self.storage_status)

        refresh = QPushButton("Atualizar armazenamento")

        refresh.clicked.connect(
            self.update_storage_page
        )

        layout.addWidget(refresh)

        self.storage_note = QLabel(
            "Análise detalhada de pastas ainda está em desenvolvimento."
        )

        self.storage_note.setStyleSheet(
            "color: #8fb8e8;"
        )

        layout.addWidget(self.storage_note)

        return page

    def update_storage_page(self):

        if self.pages.currentWidget() != self.storage_page:
            return

        try:

            partitions = psutil.disk_partitions()
            rows = []

            for partition in partitions:

                try:

                    usage = psutil.disk_usage(
                        partition.mountpoint
                    )

                    rows.append({
                        "drive": (
                            partition.device
                            or partition.mountpoint
                        ),
                        "total": usage.total / (1024 ** 3),
                        "used": usage.used / (1024 ** 3),
                        "free": usage.free / (1024 ** 3),
                        "percent": usage.percent,
                    })

                except (PermissionError, OSError):
                    continue

            self.storage_table.setRowCount(len(rows))

            for row, drive in enumerate(rows):

                values = [
                    drive["drive"],
                    f"{drive['total']:.2f}",
                    f"{drive['used']:.2f}",
                    f"{drive['free']:.2f}",
                ]

                for column, value in enumerate(values):

                    self.storage_table.setItem(
                        row,
                        column,
                        QTableWidgetItem(value)
                    )

            if rows:

                main_drive = rows[0]

                self.storage_progress.setValue(
                    int(main_drive["percent"])
                )

                self.storage_status.setText(
                    f"Unidade: {main_drive['drive']} | "
                    f"Utilização: {main_drive['percent']:.1f}%"
                )

            else:

                self.storage_status.setText(
                    "Nenhuma unidade disponível para consulta."
                )

        except Exception as error:

            self.storage_status.setText(
                f"Erro ao analisar armazenamento: {error}"
            )

    # ================================================
    # CONFIGURAÇÕES
    # ================================================

    # A página de configurações é fornecida por
    # interface/settings.py. O sinal theme_changed
    # é conectado no __init__.

    # ================================================
    # MONITORAMENTO DO SISTEMA
    # ================================================

    def update_monitor(self):

        try:

            result = get_system_monitor()

            self.cpu_value.setText(
                f"{result['cpu']:.1f}%"
            )

            self.ram_value.setText(
                f"{result['ram_percent']:.1f}%"
            )

            self.disk_value.setText(
                f"{result['disk_percent']:.1f}%"
            )

            self.system_status.setText(
                "Monitoramento atualizado.\n"
                f"CPU: {result['cpu']:.1f}% | "
                f"RAM: {result['ram_percent']:.1f}% | "
                f"Disco: {result['disk_percent']:.1f}%"
            )

        except Exception as error:

            self.header_status.setText(
                "● Erro no monitoramento"
            )

            self.show_result(
                f"Erro no monitoramento: {error}"
            )

    # ================================================
    # RESULTADOS
    # ================================================

    def show_result(self, message):

        message = str(message)

        self.dashboard_results.append(message)

        self.diagnostics_results.append(message)
