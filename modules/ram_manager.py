
import psutil


def get_ram_information():
    memory = psutil.virtual_memory()

    return {
        "total": memory.total / (1024 ** 3),
        "used": memory.used / (1024 ** 3),
        "available": memory.available / (1024 ** 3),
        "percent": memory.percent
    }


def analyze_ram():
    memory = get_ram_information()

    return (
        "ANÁLISE DE MEMÓRIA RAM\n\n"
        f"Memória total: {memory['total']:.2f} GB\n"
        f"Memória utilizada: {memory['used']:.2f} GB\n"
        f"Memória disponível: {memory['available']:.2f} GB\n"
        f"Uso atual: {memory['percent']:.1f}%\n\n"
        "Análise concluída."
    )
