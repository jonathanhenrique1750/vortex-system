
import psutil
import platform


def get_system_monitor():
    cpu_usage = psutil.cpu_percent(interval=0.5)

    memory = psutil.virtual_memory()

    disk = psutil.disk_usage("/" if platform.system() != "Windows" else "C:\\")

    return {
        "cpu": cpu_usage,
        "ram_used": memory.used / (1024 ** 3),
        "ram_total": memory.total / (1024 ** 3),
        "ram_percent": memory.percent,
        "disk_used": disk.used / (1024 ** 3),
        "disk_total": disk.total / (1024 ** 3),
        "disk_percent": disk.percent
    }
