
import sys
import platform
import psutil

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QLabel, QPushButton,
    QProgressBar, QMessageBox
)
from PySide6.QtCore import Qt


class VortexSystem(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Vortex System")
        self.resize(850, 600)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #10131c;
            }
            QLabel {
                color: white;
                font-size: 16px;
            }
            QPushButton {
                background-color: #2563eb;
                color: white;
                padding: 12px;
                border-radius: 8px;
                font-size: 14px;
            }
            QProgressBar {
                color: white;
                background: #252b3a;
                border-radius: 5px;
                height: 20px;
            }
        """)

        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)

        title = QLabel("VORTEX SYSTEM")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 30px; font-weight: bold;")

        self.system = QLabel(
            f"Sistema operacional: {platform.system()} "
            f"{platform.release()}"
        )

        self.ram = QLabel()
        self.cpu = QLabel()
        self.disk = QLabel()

        self.ram_bar = QProgressBar()
        self.cpu_bar = QProgressBar()
        self.disk_bar = QProgressBar()

        scan_button = QPushButton("ANALISAR COMPUTADOR")
        scan_button.clicked.connect(self.update_status)

        layout.addWidget(title)
        layout.addWidget(self.system)
        layout.addWidget(self.ram)
        layout.addWidget(self.ram_bar)
        layout.addWidget(self.cpu)
        layout.addWidget(self.cpu_bar)
        layout.addWidget(self.disk)
        layout.addWidget(self.disk_bar)
        layout.addWidget(scan_button)

        self.update_status()

    def update_status(self):
        ram = psutil.virtual_memory()
        cpu = psutil.cpu_percent(interval=0.3)
        disk = psutil.disk_usage("/" if platform.system() != "Windows" else "C:\\")

        self.ram.setText(f"Memória RAM: {ram.percent}% utilizada")
        self.ram_bar.setValue(int(ram.percent))

        self.cpu.setText(f"Processador: {cpu}% utilizado")
        self.cpu_bar.setValue(int(cpu))

        self.disk.setText(f"Armazenamento: {disk.percent}% utilizado")
        self.disk_bar.setValue(int(disk.percent))


app = QApplication(sys.argv)
window = VortexSystem()
window.show()
sys.exit(app.exec())
