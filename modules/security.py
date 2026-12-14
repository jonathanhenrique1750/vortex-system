
import os


def is_safe_path(path):
    """
    Verifica se o caminho existe e se é um arquivo.
    """
    if not isinstance(path, str) or not path.strip():
        return False

    try:
        absolute_path = os.path.abspath(path)

        if os.path.islink(absolute_path):
            return False

        return os.path.isfile(absolute_path)

    except (OSError, ValueError):
        return False


def get_file_information(path):
    """
    Retorna informações básicas de um arquivo.
    Não modifica nem exclui arquivos.
    """
    if not is_safe_path(path):
        return None

    try:
        return {
            "name": os.path.basename(path),
            "size": os.path.getsize(path),
            "extension": os.path.splitext(path)[1]
        }

    except OSError:
        return None
