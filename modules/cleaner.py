
import os
import tempfile

def scan_temp_files():
    temp_dir = tempfile.gettempdir()
    total_size = 0
    total_files = 0

    for root, dirs, files in os.walk(temp_dir):
        for filename in files:
            path = os.path.join(root, filename)

            try:
                if os.path.isfile(path):
                    total_size += os.path.getsize(path)
                    total_files += 1
            except (PermissionError, OSError):
                continue

    return {
        "total_files": total_files,
        "total_size": total_size
    }
