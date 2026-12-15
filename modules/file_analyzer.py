
import os
import tempfile
import time


# Arquivos com menos de 7 dias serão preservados.
MINIMUM_AGE_DAYS = 7


def get_temp_directory():
    return os.path.realpath(tempfile.gettempdir())


def is_inside_temp_directory(path, temp_directory):
    try:
        real_path = os.path.realpath(path)
        return os.path.commonpath(
            [real_path, temp_directory]
        ) == temp_directory
    except (ValueError, OSError):
        return False


def analyze_and_clean_files():
    temp_directory = get_temp_directory()
    current_time = time.time()
    minimum_age = MINIMUM_AGE_DAYS * 24 * 60 * 60

    result = {
        "analyzed": 0,
        "deleted": 0,
        "protected": 0,
        "failed": 0,
        "freed_bytes": 0,
        "deleted_files": [],
        "protected_files": [],
        "errors": []
    }

    try:
        entries = os.scandir(temp_directory)
    except OSError as error:
        result["errors"].append(str(error))
        result["failed"] += 1
        return result

    with entries:
        for entry in entries:
            result["analyzed"] += 1

            try:
                # Não seguir links simbólicos.
                if entry.is_symlink():
                    result["protected"] += 1
                    result["protected_files"].append(entry.name)
                    continue

                # Somente arquivos diretamente na pasta temporária.
                if not entry.is_file(follow_symlinks=False):
                    result["protected"] += 1
                    result["protected_files"].append(entry.name)
                    continue

                file_path = os.path.join(
                    temp_directory,
                    entry.name
                )

                if not is_inside_temp_directory(
                    file_path,
                    temp_directory
                ):
                    result["protected"] += 1
                    result["protected_files"].append(entry.name)
                    continue

                file_age = current_time - entry.stat(
                    follow_symlinks=False
                ).st_mtime

                # Preservar arquivos recentes.
                if file_age < minimum_age:
                    result["protected"] += 1
                    result["protected_files"].append(entry.name)
                    continue

                file_size = entry.stat(
                    follow_symlinks=False
                ).st_size

                # Excluir somente o arquivo elegível.
                os.remove(file_path)

                result["deleted"] += 1
                result["freed_bytes"] += file_size
                result["deleted_files"].append(entry.name)

            except PermissionError:
                result["failed"] += 1
                result["errors"].append(
                    f"Sem permissão: {entry.name}"
                )

            except OSError as error:
                result["failed"] += 1
                result["errors"].append(
                    f"{entry.name}: {error}"
                )

            except Exception as error:
                result["failed"] += 1
                result["errors"].append(
                    f"{entry.name}: {error}"
                )

    result["freed_mb"] = (
        result["freed_bytes"] / (1024 * 1024)
    )

    return result
