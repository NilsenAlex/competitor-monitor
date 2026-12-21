"""Сборка Windows GUI-клиента. Запускать из desktop/ на Windows."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent


def main():
    command = [
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed",
        "--name", "CompetitorMonitor", "--onefile",
        "--add-data", f"{PROJECT / 'data' / 'competitors.json'};data",
        str(HERE / "main.py"),
    ]
    subprocess.run(command, cwd=HERE, check=True)
    print(f"Готово: {HERE / 'dist' / 'CompetitorMonitor.exe'}")
    print("Перед запуском .exe отдельно запустите backend через run.py.")


if __name__ == "__main__":
    main()
