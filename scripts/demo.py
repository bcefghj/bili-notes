#!/usr/bin/env python3
"""Rebuild the TIM example in a new directory from the public input archive."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="A new directory for this build")
    parser.add_argument("--inputs", type=Path, default=ROOT / "demo/tim-inputs.zip")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    with ZipFile(args.inputs) as archive:
        archive.extractall(args.output)
    episode = args.output / "tim"
    (episode / "source").mkdir()
    metadata = json.loads((episode / "raw/metadata.json").read_text(encoding="utf-8"))
    commands = [
        ["transcript.py", episode / "raw/excerpt.json", episode / "deliverables/字幕节选.md",
         "--duration", str(metadata["duration"]), "--title", "TIM｜字幕节选",
         "--source-note", "B站中文 AI 字幕节选。", "--source-url",
         f"https://www.bilibili.com/video/{metadata['bvid']}/"],
        ["render_notes.py", episode],
        ["build.py", episode, "--discover-layout"],
    ]
    for name, *arguments in commands:
        subprocess.run([sys.executable, ROOT / "scripts" / name, *arguments], check=True)
    print(f"Markdown: {episode / 'deliverables'}\nPDFs: {episode / 'output/pdf'}")


if __name__ == "__main__":
    main()
