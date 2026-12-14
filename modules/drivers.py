
import json
import platform
import shutil
import subprocess


def get_driver_inventory():
    if platform.system() != "Windows":
        return {
            "success": False,
            "drivers": [],
            "error": "Esta ferramenta está disponível no Windows."
        }

    powershell = shutil.which("powershell")

    if not powershell:
        return {
            "success": False,
            "drivers": [],
            "error": "PowerShell não encontrado."
        }

    command = (
        "Get-CimInstance Win32_PnPSignedDriver | "
        "Select-Object DeviceName, Manufacturer, "
        "DriverVersion, InfName, IsSigned | "
        "ConvertTo-Json -Depth 3"
    )

    try:
        result = subprocess.run(
            [
                powershell,
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                command
            ],
            capture_output=True,
            text=True,
            timeout=40,
            check=True
        )

        output = result.stdout.strip()

        if not output:
            return {
                "success": True,
                "drivers": [],
                "error": None
            }

        data = json.loads(output)

        if isinstance(data, dict):
            data = [data]

        drivers = []

        for item in data:
            drivers.append({
                "name": item.get("DeviceName") or "Dispositivo desconhecido",
                "manufacturer": item.get("Manufacturer") or "Não informado",
                "version": item.get("DriverVersion") or "Não informada",
                "inf": item.get("InfName") or "Não informado",
                "signed": item.get("IsSigned", False)
            })

        return {
            "success": True,
            "drivers": drivers,
            "error": None
        }

    except subprocess.TimeoutExpired:
        error = "A verificação demorou demais e foi interrompida."

    except subprocess.CalledProcessError:
        error = "Não foi possível consultar os drivers do Windows."

    except (json.JSONDecodeError, OSError) as exception:
        error = str(exception)

    return {
        "success": False,
        "drivers": [],
        "error": error
    }
