
import sys

from PySide6.QtWidgets import QApplication

from interface.dashboard import Dashboard
from interface.style import APP_STYLE
from modules.diagnostics import run_diagnostics
from modules.cleaner import find_temporary_files, calculate_size


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(APP_STYLE)

    window = Dashboard()

    def analyze():
        try:
            result = run_diagnostics()
            window.show_result(result)
        except Exception as error:
            window.show_result(
                f"Erro durante o diagnóstico:\n{error}"
            )

    def scan_files():
        try:
            files = find_temporary_files()
            total = calculate_size(files)

            result = (
                "VERIFICAÇÃO CONCLUÍDA\n\n"
                f"Arquivos temporários encontrados: {len(files)}\n"
                f"Espaço ocupado: {total / (1024 * 1024):.2f} MB\n\n"
                "Nenhum arquivo foi excluído."
            )

            window.show_result(result)

        except Exception as error:
            window.show_result(
                f"Erro durante a verificação:\n{error}"
            )

    window.analyze_requested.connect(analyze)
    window.scan_requested.connect(scan_files)

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
