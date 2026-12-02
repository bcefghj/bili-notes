#!/usr/bin/env python3
"""Convert a saved Bilibili BCC subtitle into timed segments for transcript.py."""
import argparse
import json
import math
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("subtitle", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--duration", type=float, required=True)
    args = parser.parse_args()
    if args.subtitle.resolve() == args.output.resolve():
        parser.error("Choose a different output path to preserve the source.")
    if not math.isfinite(args.duration) or args.duration <= 0:
        parser.error("Duration must be positive and finite.")
    segments = []
    for row in json.loads(args.subtitle.read_text(encoding="utf-8-sig"))["body"]:
        start, end = float(row["from"]), float(row["to"])
        if not 0 <= start <= end <= args.duration or segments and start < segments[-1]["start"]:
            raise ValueError(f"Invalid subtitle interval {start}–{end}")
        if row["content"].strip():
            segments.append({"start": start, "end": end, "text": row["content"]})
    if not segments:
        raise ValueError("Empty subtitle")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"segments": segments}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
