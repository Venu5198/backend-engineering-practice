import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
processes = []

try:
    for port in range(8000, 8005):
        python = ROOT / f".venv-{port}" / "Scripts" / "python.exe"

        if not python.exists():
            raise FileNotFoundError(f"Virtual environment missing: {python}")

        process = subprocess.Popen(
            [
                str(python),
                "-m",
                "uvicorn",
                f"instances.app_{port}:app",
                "--host",
                "127.0.0.1",
                "--port",
                str(port),
            ],
            cwd=ROOT,
        )

        processes.append(process)
        print(f"Started API on port {port}")

    for process in processes:
        process.wait()

except KeyboardInterrupt:
    print("Stopping API instances...")

finally:
    for process in processes:
        if process.poll() is None:
            process.terminate()
