
import getpass
import psutil


PROTECTED_PROCESSES = {
    "system",
    "registry",
    "smss.exe",
    "csrss.exe",
    "wininit.exe",
    "winlogon.exe",
    "services.exe",
    "lsass.exe",
    "svchost.exe",
    "explorer.exe",
    "dwm.exe",
    "fontdrvhost.exe",
    "secure system",
    "system idle process"
}


def get_process_list(limit=None):
    processes = []

    for process in psutil.process_iter(
        ["pid", "name", "username", "memory_info", "create_time"]
    ):
        try:
            info = process.info
            memory_info = info.get("memory_info")

            if memory_info is None:
                continue

            processes.append({
                "pid": info["pid"],
                "name": info.get("name") or "Desconhecido",
                "username": info.get("username") or "Desconhecido",
                "memory_mb": memory_info.rss / (1024 ** 2),
                "create_time": info.get("create_time")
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

    if limit is not None:
        return processes[:max(1, limit)]

    return processes


def get_process_details(pid):
    try:
        process = psutil.Process(int(pid))

        with process.oneshot():
            return {
                "pid": process.pid,
                "name": process.name(),
                "username": process.username(),
                "memory_mb": process.memory_info().rss / (1024 ** 2),
                "status": process.status(),
                "create_time": process.create_time()
            }

    except (
        psutil.NoSuchProcess,
        psutil.AccessDenied,
        psutil.ZombieProcess,
        ValueError,
        TypeError
    ):
        return None


def is_protected_process(process_name):
    name = (process_name or "").lower().strip()

    return name in PROTECTED_PROCESSES


def terminate_process(pid, expected_name=None, expected_create_time=None):
    try:
        pid = int(pid)

        if pid <= 0 or pid == psutil.Process().pid:
            return {
                "success": False,
                "message": "Este processo não pode ser encerrado."
            }

        process = psutil.Process(pid)

        with process.oneshot():
            current_name = process.name()
            current_username = process.username()
            current_create_time = process.create_time()

        if is_protected_process(current_name):
            return {
                "success": False,
                "message": "Processo protegido do Windows."
            }

        if expected_name and current_name != expected_name:
            return {
                "success": False,
                "message": "O processo mudou. Atualize a lista."
            }

        if (
            expected_create_time is not None
            and abs(current_create_time - expected_create_time) > 0.01
        ):
            return {
                "success": False,
                "message": "O processo mudou. Atualize a lista."
            }

        current_user = getpass.getuser()

        if current_username.split("\\")[-1].lower() != current_user.lower():
            return {
                "success": False,
                "message": "Não é permitido encerrar processos de outros usuários."
            }

        process.terminate()

        try:
            process.wait(timeout=3)

            return {
                "success": True,
                "message": f"{current_name} foi encerrado."
            }

        except psutil.TimeoutExpired:
            return {
                "success": False,
                "message": (
                    "O programa não encerrou no tempo esperado. "
                    "Nenhum encerramento forçado foi realizado."
                )
            }

    except psutil.NoSuchProcess:
        return {
            "success": False,
            "message": "O processo já não está em execução."
        }

    except psutil.AccessDenied:
        return {
            "success": False,
            "message": "O Windows não permitiu encerrar este processo."
        }

    except (ValueError, TypeError):
        return {
            "success": False,
            "message": "Identificação de processo inválida."
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Erro inesperado: {error}"
        }
