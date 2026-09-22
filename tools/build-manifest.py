#!/usr/bin/env python3
"""Build clink-fonts/manifest.json from the checked-in font assets."""
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = os.environ.get("GITHUB_REPOSITORY", "anti-ltd/clink-fonts")

METADATA = {
    "Basic-Regular.ttf": {
        "id": "basic",
        "name": "Basic",
        "version": "latest",
        "license": "OFL-1.1",
        "attribution": "Copyright (c) 2011-2014, Sorkin Type Co (www.sorkintype.com), with Reserved Font Name 'Basic'. Licensed under the SIL Open Font License 1.1.",
        "postScriptName": "Basic-Regular",
    },
}

# Each distinct set of bytes gets a permanent release URL. A cached manifest
# must never point at a newer file with a different checksum: a client that
# read the catalog before a release still installs the bytes it was promised.
VERSION = "fonts-" + hashlib.sha256(json.dumps(
    [(p.name, hashlib.sha256(p.read_bytes()).hexdigest())
     for p in sorted((ROOT / "Fonts").iterdir())
     if p.suffix.lower() in {".ttf", ".otf"}],
    separators=(",", ":")).encode()).hexdigest()

fonts = []
for path in sorted((ROOT / "Fonts").iterdir()):
    if path.suffix.lower() not in {".ttf", ".otf"}:
        continue
    metadata = METADATA.get(path.name)
    if metadata is None:
        raise SystemExit(f"missing metadata for {path.name}")
    raw = path.read_bytes()
    fonts.append({
        **metadata,
        "version": VERSION,
        "asset": {
            "path": f"Fonts/{path.name}",
            "url": f"https://github.com/{REPOSITORY}/releases/download/{VERSION}/{path.name}",
            "sha256": hashlib.sha256(raw).hexdigest(),
            "byteCount": len(raw),
        },
    })

if not fonts:
    raise SystemExit("no .ttf or .otf assets found")

(ROOT / "manifest.json").write_text(
    json.dumps({"version": VERSION, "fonts": fonts}, indent=2) + "\n",
    encoding="utf-8",
)
