
import os
import tempfile
import ctypes
from ctypes import wintypes
from datetime import datetime


def get_temp_directory():
    return os.path.realpath(tempfile.gettempdir())


def find_temporary_files():
    temp_dir = get_temp_directory()
    found_files = []

    for root, dirs, files in os.walk(temp_dir):
        dirs[:] = [
            directory for directory in dirs
            if not os.path.islink(
                os.path.join(root, directory)
            )
        ]

        for filename in files:
            path = os.path.join(root, filename)

            try:
                if (
                    os.path.isfile(path)
                    and not os.path.islink(path)
                ):
                    found_files.append(path)

            except (PermissionError, OSError):
                continue

    return found_files


def calculate_size(files):
    total_size = 0

    for path in files:
        try:
            if os.path.isfile(path) and not os.path.islink(path):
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


def clean_temporary_files(selected_files):
    temp_dir = get_temp_directory()

    deleted = 0
    failed = 0
    freed_bytes = 0

    for path in selected_files:
        try:
            if os.path.islink(path):
                failed += 1
                continue

            real_path = os.path.realpath(path)

            if os.path.commonpath(
                [temp_dir, real_path]
            ) != temp_dir:
                failed += 1
                continue

            if not os.path.isfile(real_path):
                failed += 1
                continue

            size = os.path.getsize(real_path)

            os.remove(real_path)

            deleted += 1
            freed_bytes += size

        except (PermissionError, OSError, ValueError):
            failed += 1

    return {
        "deleted": deleted,
        "failed": failed,
        "freed_mb": freed_bytes / (1024 * 1024)
    }


def get_recycle_bin_info():
    if os.name != "nt":
        return {
            "success": False,
            "items": 0,
            "size_bytes": 0,
            "error": "Disponível somente no Windows."
        }

    class SHQUERYRBINFO(ctypes.Structure):
        _fields_ = [
            ("cbSize", wintypes.DWORD),
            ("i64Size", ctypes.c_longlong),
            ("i64NumItems", ctypes.c_longlong)
        ]

    info = SHQUERYRBINFO()
    info.cbSize = ctypes.sizeof(SHQUERYRBINFO)

    try:
        shell32 = ctypes.WinDLL("shell32", use_last_error=True)

        query = shell32.SHQueryRecycleBinW
        query.argtypes = [
            wintypes.LPCWSTR,
            ctypes.POINTER(SHQUERYRBINFO)
        ]
        query.restype = ctypes.c_long

        result = query(None, ctypes.byref(info))

        if result != 0:
            raise OSError("Não foi possível consultar a Lixeira.")

        return {
            "success": True,
            "items": info.i64NumItems,
            "size_bytes": info.i64Size,
            "size_mb": info.i64Size / (1024 * 1024),
            "error": None
        }

    except (OSError, AttributeError) as error:
        return {
            "success": False,
            "items": 0,
            "size_bytes": 0,
            "error": str(error)
        }


def empty_recycle_bin():
    if os.name != "nt":
        return {
            "success": False,
            "error": "Disponível somente no Windows."
        }

    try:
        shell32 = ctypes.WinDLL("shell32", use_last_error=True)

        empty = shell32.SHEmptyRecycleBinW
        empty.argtypes = [
            wintypes.HWND,
            wintypes.LPCWSTR,
            wintypes.DWORD
        ]
        empty.restype = ctypes.c_long

        # A confirmação deve ser feita pela interface
        # antes de chamar esta função.
        flags = 0x00000001 | 0x00000002 | 0x00000004

        result = empty(None, None, flags)

        if result != 0:
            raise OSError("Não foi possível esvaziar a Lixeira.")

        return {
            "success": True,
            "error": None
        }

    except (OSError, AttributeError) as error:
        return {
            "success": False,
            "error": str(error)
        }


def get_scan_date():
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")
