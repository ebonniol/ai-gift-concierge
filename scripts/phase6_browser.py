"""Run the consumer journey against disposable data from the repository root."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

from scripts.phase5_smoke import server

if __name__ == "__main__":
    with TemporaryDirectory() as tmp, server(Path(tmp)/"test.sqlite3"):
        subprocess.run(["node","phase6.mjs"],cwd="frontend",check=True)
