import subprocess
from pathlib import Path
import sys

def get_aria2c_path():
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "tools" / "aria2c.exe"
    return Path(__file__).parent / "tools" / "aria2c.exe"

def download_with_aria2c(download_dir, link_file):
    aria2c_path = get_aria2c_path()
    if not aria2c_path.exists():
        raise FileNotFoundError(f"aria2c not found at {aria2c_path}")

    Path(download_dir).mkdir(parents=True, exist_ok=True)

    cmd = [
        str(aria2c_path),
        f"--input-file={link_file}",
        f"--dir={download_dir}",
        "--continue=true",
        "--split=16",
        "--min-split-size=5M",
        "--max-connection-per-server=16",
        "--auto-file-renaming=false",
        "--file-allocation=trunc",
        "--summary-interval=1",
        "--console-log-level=notice",
    ]

    return subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )
