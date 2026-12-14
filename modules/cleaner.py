
import os
import tempfile

def find_temporary_files():
    temp_dir = tempfile.gettempdir()
    found_files = []

    for root, dirs, files in os.walk(temp_dir):
        for filename in files:
            path = os.path.join(root, filename)

            try:
                if os.path.isfile(path):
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
