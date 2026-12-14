
import shutil
import platform


def get_storage_status():
    """Obtém informações sobre o armazenamento."""

    if platform.system() == "Windows":
        path = "C:\\"
    else:
        path = "/"

    disk = shutil.disk_usage(path)

    return {
        "total": disk.total,
        "used": disk.used,
        "free": disk.free,
        "percent": round((disk.used / disk.total) * 100, 2)
    }


def format_storage(size):
    """Converte bytes para GB ou TB."""

    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024

    return f"{size:.2f} PB"
