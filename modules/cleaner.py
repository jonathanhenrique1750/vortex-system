
import os
import tempfile
from datetime import datetime


def find_temporary_files():
    temp_dir = tempfile.gettempdir()
    found_files = []

    for root, dirs, files in os.walk(temp_dir):
        dirs[:] = [
            directory for directory in dirs
            if not os.path.islink(os.path.join(root, directory))
        ]

        for filename in files:
            path = os.path.join(root, filename)

            try:
                if os.path.isfile(path) and not os.path.islink(path):
                    found_files.append(path)
            except (PermissionError, OSError):
                continue

    return found_files


def calculate_size(files):
    total_size = 0

    for path in files:
        try:
            total_size += os.path.getsize(path)
        except (PermissionError, OSError):
            continue

    return total_size


def scan_temporary_files():
    files = find_temporary_files()
    total = calculate_size(files)

    return {
        "files": files,
        "count": len(files),
        "size_mb": total / (1024 * 1024),
        "size_gb": total / (1024 ** 3)
    }


def get_scan_date():
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")

