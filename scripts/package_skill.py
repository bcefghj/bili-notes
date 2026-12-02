#!/usr/bin/env python3
"""Package the runtime and one runnable example, independently of Git metadata."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ["SKILL.md", "WEB.md", "agents", "assets", "environments", "references", "scripts", "demo/tim-inputs.zip"]


def main():
    dist = ROOT / "downloads"
    dist.mkdir(exist_ok=True)
    artifact = dist / "bili-notes.zip"
    paths = []
    for name in INPUTS:
        src = ROOT / name
        paths.extend(src.rglob("*") if src.is_dir() else [src])
    with ZipFile(artifact, "w", compression=ZIP_DEFLATED) as out:
        for p in sorted(paths):
            if not p.is_file() or any(s.startswith(".") or s == "__pycache__" for s in p.relative_to(ROOT).parts):
                continue
            member = ZipInfo("bili-notes/" + p.relative_to(ROOT).as_posix())
            member.external_attr = 0o100644 << 16
            out.writestr(member, p.read_bytes(), compress_type=ZIP_DEFLATED)
    digest = sha256(artifact.read_bytes()).hexdigest()
    (dist / "SHA256SUMS").write_text(f"{digest}  {artifact.name}\n", encoding="ascii")
    print(artifact.name, artifact.stat().st_size, digest)


if __name__ == "__main__":
    main()
