
import os
import sys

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
                background-color: #0b1220;
                color: #e5e7eb;
                font-family: Segoe UI;
                font-size: 13px;
            }

            QFrame {
                background-color: #111c30;
                border: 1px solid #1e3150;
                border-radius: 10px;
            }

            QPushButton {
                background-color: #1769e0;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 10px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #2782ff;
            }

            QPushButton:pressed {
                background-color: #104da8;
            }

            QListWidget, QTextEdit, QTableWidget {
                background-color: #0d1729;
                border: 1px solid #263b5c;
                border-radius: 7px;
                color: #e5e7eb;
                padding: 5px;
            }

            QHeaderView::section {
                background-color: #172944;
                color: white;
                padding: 7px;
                border: none;
            }

            QProgressBar {
                background-color: #1b2a42;
                border: none;
                border-radius: 5px;
                text-align: center;
                color: white;
            }

            QProgressBar::chunk {
                background-color: #1685ff;
                border-radius: 5px;
            }
        """)

        self.main_layout = QHBoxLayout(self)

        self.create_sidebar()

        self.pages = QStackedWidget()

        self.dashboard_page = self.create_dashboard_page()
        self.cleaner_page = self.create_cleaner_page()
        self.ram_page = self.create_ram_page()
        self.process_page = self.create_process_page()
        self.settings_page = SettingsPage()

        self.pages.addWidget(self.dashboard_page)
        self.pages.addWidget(self.cleaner_page)
        self.pages.addWidget(self.ram_page)
        self.pages.addWidget(self.process_page)
        self.pages.addWidget(self.settings_page)

        self.main_layout.addWidget(self.pages)

        self.settings_page.theme_changed.connect(
            self.theme_changed.emit
        )

        self.monitor_timer = QTimer(self)
        self.monitor_timer.timeout.connect(self.update_monitor)
        self.monitor_timer.start(2000)

        self.ram_timer = QTimer(self)
        self.ram_timer.timeout.connect(self.update_ram_page)
        self.ram_timer.start(3000)

        self.process_timer = QTimer(self)
        self.process_timer.timeout.connect(self.update_process_page)
        self.process_timer.start(5000)

        self.update_monitor()

    # SIDEBAR

    def create_sidebar(self):

        sidebar = QFrame()
        sidebar.setFixedWidth(210)

        layout = QVBoxLayout(sidebar)

        logo = QLabel("VORTEX SYSTEM")
        logo.setStyleSheet("""
            font-size: 19px;
            font-weight: bold;
            color: #278cff;
            padding: 15px;
        """)

        layout.addWidget(logo)

        menu_items = [
            "Painel inicial",
            "Limpeza",
            "Memória RAM",
            "Gerenciador de Processos",
            "Diagnóstico",
            "Armazenamento",
            "Configurações",
        ]

        for index, name in enumerate(menu_items):

            button = QPushButton(name)
            button.setCursor(Qt.CursorShape.PointingHandCursor)

            button.clicked.connect(
                lambda checked=False, i=index: self.open_page(i)
            )

            layout.addWidget(button)

        layout.addStretch()

        version = QLabel("Vortex System")
        version.setStyleSheet("color: #718096; padding: 10px;")

        layout.addWidget(version)

        self.main_layout.addWidget(sidebar)

    # NAVEGAÇÃO

    def open_page(self, index):

        if index == 0:
            self.pages.setCurrentWidget(self.dashboard_page)

        elif index == 1:
            self.pages.setCurrentWidget(self.cleaner_page)

        elif index == 2:
            self.pages.setCurrentWidget(self.ram_page)
            self.update_ram_page()

        elif index == 3:
            self.pages.setCurrentWidget(self.process_page)
            self.update_process_page()

        elif index == 6:
            self.pages.setCurrentWidget(self.settings_page)

        else:
            QMessageBox.information(
                self,
                "Em desenvolvimento",
                "Esta função será adicionada em uma próxima etapa."
            )

    # PAINEL INICIAL

    def create_dashboard_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel("Painel de Controle")
        title.setStyleSheet("font-size: 23px; font-weight: bold;")

        layout.addWidget(title)

        cards_layout = QHBoxLayout()

        self.cpu_label = QLabel("CPU: 0%")
        self.ram_label = QLabel("RAM: 0%")
        self.disk_label = QLabel("Disco: 0%")

        for label in (
            self.cpu_label,
            self.ram_label,
            self.disk_label,
        ):
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setMinimumHeight(90)
            label.setStyleSheet("""
                background-color: #132541;
                border: 1px solid #23446e;
                border-radius: 10px;
                font-size: 17px;
                font-weight: bold;
                padding: 15px;
            """)

            cards_layout.addWidget(label)

        layout.addLayout(cards_layout)

        analyze_button = QPushButton("Analisar sistema")
        analyze_button.clicked.connect(
            self.analyze_requested.emit
        )

        scan_button = QPushButton("Verificar arquivos temporários")
        scan_button.clicked.connect(
            self.scan_requested.emit
        )

        layout.addWidget(analyze_button)
        layout.addWidget(scan_button)

        results_title = QLabel("Resultados")
        results_title.setStyleSheet(
            "font-size: 17px; font-weight: bold;"
        )

        layout.addWidget(results_title)

        self.results = QTextEdit()
        self.results.setReadOnly(True)

        layout.addWidget(self.results)

        return page

    # LIMPEZA

    def create_cleaner_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel("Vortex Cleaner")
        title.setStyleSheet("font-size: 23px; font-weight: bold;")

        layout.addWidget(title)

        description = QLabel(
            "Verifique arquivos temporários antes de removê-los."
        )

        layout.addWidget(description)

        self.cleaner_list = QListWidget()
        layout.addWidget(self.cleaner_list)

        self.cleaner_status = QLabel(
            "Aguardando verificação."
        )

        layout.addWidget(self.cleaner_status)

        self.recycle_bin_status = QLabel(
            "Informações da Lixeira não carregadas."
        )

        layout.addWidget(self.recycle_bin_status)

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

        layout.addWidget(scan_button)
        layout.addWidget(clean_button)
        layout.addWidget(recycle_button)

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

        total_mb = total_size / (1024 ** 2)

        self.cleaner_status.setText(
            f"Arquivos encontrados: {len(files)} | "
            f"Espaço ocupado: {total_mb:.2f} MB"
        )

        self.recycle_bin_status.setText(
            str(recycle_info)
        )

    def confirm_clean_selected(self):

        selected_files = []

        for index in range(self.cleaner_list.count()):

            item = self.cleaner_list.item(index)

            if item.checkState() == Qt.CheckState.Checked:

                file_path = item.data(
                    Qt.ItemDataRole.UserRole
                )

                if file_path:
                    selected_files.append(file_path)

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
            "que estão na Lixeira.\n\nDeseja continuar?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer == QMessageBox.StandardButton.Yes:
            self.empty_recycle_bin_requested.emit()

    # GERENCIADOR DE RAM

    def create_ram_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel("Vortex RAM Manager")
        title.setStyleSheet("font-size: 23px; font-weight: bold;")

        layout.addWidget(title)

        self.ram_percentage = QLabel("Uso da RAM: 0%")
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

        process_title = QLabel("Programas com maior consumo de RAM")
        layout.addWidget(process_title)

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

        refresh_button = QPushButton("Atualizar RAM")
        refresh_button.clicked.connect(self.update_ram_page)

        report_button = QPushButton("Gerar relatório")
        report_button.clicked.connect(self.show_ram_report)

        layout.addWidget(refresh_button)
        layout.addWidget(report_button)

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
                        f"{process['memory_mb']:.1f}"
                    )
                )

        except Exception as error:

            self.show_result(
                f"Erro ao atualizar RAM:\n{error}"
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

    # GERENCIADOR DE PROCESSOS

    def create_process_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel("Vortex Process Manager")
        title.setStyleSheet(
            "font-size: 23px; font-weight: bold;"
        )

        layout.addWidget(title)

        description = QLabel(
            "Visualize os programas em execução e o consumo de memória."
        )

        layout.addWidget(description)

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

        refresh_button = QPushButton("Atualizar processos")
        refresh_button.clicked.connect(
            self.update_process_page
        )

        close_button = QPushButton("Encerrar programa selecionado")
        close_button.clicked.connect(
            self.confirm_terminate_process
        )

        layout.addWidget(refresh_button)
        layout.addWidget(close_button)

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

                pid_item = QTableWidgetItem(
                    str(process["pid"])
                )

                memory_item = QTableWidgetItem(
                    f"{process['memory_mb']:.1f}"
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
                    row, 1, pid_item
                )

                self.process_table.setItem(
                    row, 2, memory_item
                )

            self.process_count_label.setText(
                f"Processos encontrados: {len(processes)}"
            )

        except Exception as error:

            QMessageBox.warning(
                self,
                "Gerenciador de Processos",
                f"Não foi possível carregar os processos:\n{error}"
            )

    def confirm_terminate_process(self):

        row = self.process_table.currentRow()

        if row < 0:

            QMessageBox.information(
                self,
                "Gerenciador de Processos",
                "Selecione um programa na lista."
            )

            return

        item = self.process_table.item(row, 0)

        if item is None:
            return

        process_data = item.data(
            Qt.ItemDataRole.UserRole
        )

        if not process_data:
            return

        name = process_data["name"]
        pid = process_data["pid"]
        create_time = process_data["create_time"]

        answer = QMessageBox.warning(
            self,
            "Confirmar encerramento",
            f"Deseja encerrar este programa?\n\n"
            f"Programa: {name}\n"
            f"PID: {pid}\n\n"
            "Você pode perder trabalhos que ainda não foram salvos.",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        result = terminate_process(
            pid,
            expected_name=name,
            expected_create_time=create_time
        )

        if result["success"]:

            QMessageBox.information(
                self,
                "Process Manager",
                result["message"]
            )

            self.update_process_page()

        else:

            QMessageBox.warning(
                self,
                "Não foi possível encerrar",
                result["message"]
            )

            self.update_process_page()

    # MONITORAMENTO

    def update_monitor(self):

        try:

            result = get_system_monitor()

            self.cpu_label.setText(
                f"CPU: {result['cpu']:.1f}%"
            )

            self.ram_label.setText(
                f"RAM: {result['ram_percent']:.1f}%"
            )

            self.disk_label.setText(
                f"Disco: {result['disk_percent']:.1f}%"
            )

        except Exception as error:

            self.show_result(
                f"Erro no monitoramento:\n{error}"
            )

    # RESULTADOS

    def show_result(self, message):

        self.results.append(str(message))
