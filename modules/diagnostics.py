
import platform
import psutil
import shutil


def get_system_info():
    return {
        "system": platform.system(),
        "version": platform.version(),
        "architecture": platform.machine(),
        "processor": platform.processor()
    }


def get_cpu_usage():
    return psutil.cpu_percent(interval=1)


def get_memory_usage():
    memory = psutil.virtual_memory()

    return {
        "total": memory.total,
        "available": memory.available,
        "percent": memory.percent
    }


def get_storage_usage():
    path = "C:\\" if platform.system() == "Windows" else "/"
    disk = shutil.disk_usage(path)

    return {
        "total": disk.total,
        "used": disk.used,
        "free": disk.free,
        "percent": (disk.used / disk.total) * 100
    }


def run_diagnostics():
    return {
        "system": get_system_info(),
        "cpu": get_cpu_usage(),
        "memory": get_memory_usage(),
        "storage": get_storage_usage()
    }
