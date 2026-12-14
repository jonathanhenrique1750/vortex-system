
import psutil
from datetime import datetime


def get_ram_information():
    memory = psutil.virtual_memory()

    return {
        "total": memory.total / (1024 ** 3),
        "used": memory.used / (1024 ** 3),
        "available": memory.available / (1024 ** 3),
        "percent": memory.percent,
        "free": memory.free / (1024 ** 3)
    }


def get_top_memory_processes(limit=10):
    processes = []

    for process in psutil.process_iter(
        ["pid", "name", "memory_info"]
    ):
        try:
            info = process.info
            memory_info = info.get("memory_info")

            if memory_info is None:
                continue

            memory_mb = memory_info.rss / (1024 ** 2)

            processes.append({
                "pid": info["pid"],
                "name": info.get("name") or "Desconhecido",
                "memory_mb": memory_mb
            })

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            continue

    processes.sort(
        key=lambda item: item["memory_mb"],
        reverse=True
    )

    return processes[:limit]


def analyze_ram():
    memory = get_ram_information()

    return (
        "ANÁLISE DE MEMÓRIA RAM\n\n"
        f"Memória total: {memory['total']:.2f} GB\n"
        f"Memória utilizada: {memory['used']:.2f} GB\n"
        f"Memória disponível: {memory['available']:.2f} GB\n"
        f"Memória livre: {memory['free']:.2f} GB\n"
        f"Uso atual: {memory['percent']:.1f}%\n\n"
        "Análise concluída."
    )


def generate_ram_report():
    memory = get_ram_information()
    processes = get_top_memory_processes()

    report = [
        "RELATÓRIO DO VORTEX RAM MANAGER",
        f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
        "",
        f"RAM total: {memory['total']:.2f} GB",
        f"RAM utilizada: {memory['used']:.2f} GB",
        f"RAM disponível: {memory['available']:.2f} GB",
        f"Utilização: {memory['percent']:.1f}%",
        "",
        "PROGRAMAS COM MAIOR CONSUMO DE RAM",
        ""
    ]

    for process in processes:
        report.append(
            f"{process['name']} | "
            f"PID: {process['pid']} | "
            f"{process['memory_mb']:.1f} MB"
        )

    return "\n".join(report)
