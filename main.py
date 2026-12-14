
import sys

from PySide6.QtWidgets import QApplication

from interface.dashboard import Dashboard
from interface.style import get_theme_style

from modules.diagnostics import run_diagnostics
from modules.cleaner import (
    scan_temporary_files,
    clean_temporary_files,
    get_recycle_bin_info,
    empty_recycle_bin
)


def main():
    app = QApplication(sys.argv)

    current_theme = "Escuro"
    app.setStyleSheet(get_theme_style(current_theme))

    window = Dashboard()

    # ALTERAÇÃO DO TEMA
    def change_theme(theme):
        nonlocal current_theme

        if theme == "Automático":
            theme = "Escuro"

        current_theme = theme
        app.setStyleSheet(get_theme_style(current_theme))

    # DIAGNÓSTICO DO COMPUTADOR
    def analyze():
        try:
            result = run_diagnostics()
            window.show_result(result)

        except Exception as error:
            window.show_result(
                f"Erro durante o diagnóstico:\n{error}"
            )

    # VERIFICAÇÃO DE ARQUIVOS TEMPORÁRIOS
    def scan_files():
        try:
            result = scan_temporary_files()

            window.show_result(
                "VERIFICAÇÃO CONCLUÍDA\n\n"
                f"Arquivos encontrados: {result['count']}\n"
                f"Espaço ocupado: {result['size_mb']:.2f} MB\n\n"
                "Nenhum arquivo foi excluído."
            )

        except Exception as error:
            window.show_result(
                f"Erro durante a verificação:\n{error}"
            )

    # VERIFICAÇÃO DA TELA DE LIMPEZA
    def scan_cleaner():
        try:
            result = scan_temporary_files()
            recycle_info = get_recycle_bin_info()

            window.show_cleaner_scan(
                result["files"],
                recycle_info
            )

        except Exception as error:
            window.show_result(
                f"Erro ao verificar arquivos:\n{error}"
            )

    # EXCLUSÃO DOS ARQUIVOS SELECIONADOS
    def clean_selected(files):
        try:
            result = clean_temporary_files(files)

            window.show_result(
                "LIMPEZA CONCLUÍDA\n\n"
                f"Arquivos excluídos: {result['deleted']}\n"
                f"Falhas: {result['failed']}\n"
                f"Espaço liberado: {result['freed_mb']:.2f} MB"
            )

            scan_cleaner()

        except Exception as error:
            window.show_result(
                f"Erro durante a limpeza:\n{error}"
            )

    # ESVAZIAR A LIXEIRA
    def clean_recycle_bin():
        try:
            result = empty_recycle_bin()

            if result["success"]:
                window.show_result(
                    "LIXEIRA ESVAZIADA COM SUCESSO."
                )
            else:
                window.show_result(
                    "Não foi possível esvaziar a Lixeira:\n"
                    + str(result["error"])
                )

            scan_cleaner()

        except Exception as error:
            window.show_result(
                f"Erro ao esvaziar a Lixeira:\n{error}"
            )

    # CONEXÕES DOS BOTÕES
    window.analyze_requested.connect(analyze)
    window.scan_requested.connect(scan_files)
    window.theme_changed.connect(change_theme)

    window.cleaner_scan_requested.connect(scan_cleaner)
    window.clean_selected_requested.connect(clean_selected)
    window.empty_recycle_bin_requested.connect(clean_recycle_bin)

    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
