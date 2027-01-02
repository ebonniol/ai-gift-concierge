"""Exercise the production build privately, with independent shopper and reviewer contexts."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

from scripts.phase5_smoke import server

if __name__ == "__main__":
    with TemporaryDirectory() as tmp, server(Path(tmp)/"test.sqlite3"):
        subprocess.run(["node","phase7.mjs"],cwd="frontend",check=True)
