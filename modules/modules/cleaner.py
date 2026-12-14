
import os
import tempfile
from pathlib import Path


def find_temporary_files():
    """Identifica arquivos temporários sem removê-los."""

    temp_directory = Path(tempfile.gettempdir())
    found_files = []

    try:
        for item in temp_directory.iterdir():
            if item.is_file() and not item.is_symlink():
                try:
                    if os.access(item, os.W_OK):
                        found_files.append(item)
                except OSError:
                    continue
    except OSError:
        pass

    return found_files


def calculate_size(files):
    """Calcula o tamanho dos arquivos encontrados."""

    total = 0

    for file in files:
        try:
            if file.is_file() and not file.is_symlink():
                total += file.stat().st_size
        except OSError:
            continue

    return total
