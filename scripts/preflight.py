#!/usr/bin/env python3
"""Read-only local capability inventory. Does not test host-native tools or services."""
import importlib.util
import json
import os
import platform
from pathlib import Path
import shutil
import subprocess
import sys


def available_module(name):
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def main():
    def locate(name):
        sibling = Path(sys.executable).parent / name
        return str(sibling) if sibling.is_file() and os.access(sibling, os.X_OK) else shutil.which(name)

    binaries = {name: locate(name) for name in (
        "ffmpeg", "ffprobe", "xelatex", "tectonic", "latexmk", "kpsewhich",
        "weasyprint", "pdftoppm", "fc-match", "yt-dlp",
    )}
    packages = {}
    if binaries["kpsewhich"]:
        for name in ("ctexart.cls", "fontspec.sty", "biblatex.sty", "tcolorbox.sty"):
            try:
                result = subprocess.run([binaries["kpsewhich"], name], capture_output=True,
                                        text=True, timeout=2, check=False)
                packages[name] = result.returncode == 0 and bool(result.stdout.strip())
            except (OSError, subprocess.TimeoutExpired):
                packages[name] = None
    print(json.dumps({
        "os": platform.system(), "architecture": platform.machine(),
        "python": platform.python_version(), "logical_cpus": os.cpu_count(),
        "binaries": binaries,
        "python_modules": {name: available_module(name) for name in
                           ("fitz", "PIL", "weasyprint", "reportlab", "mlx_whisper", "faster_whisper")},
        "tex_packages": packages,
        "unverified": ["native_transcription", "native_video_tools", "service_credentials_and_quota",
                       "gpu", "chinese_font_rendering", "cross_session_skill_persistence"],
        "scope": "Current Python environment and PATH only; other environments not scanned. Presence is not execution success. No installation, model import, network, or environment-variable output.",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
