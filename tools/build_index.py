#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-3.0-or-later
# SPDX-FileNotice: Part of the Supplemental Materials addons.
"""
Make index.json, the manifest of all material and model files.

A content provider consumer reads index.json to list the materials and to
download single files. Run this script after you add or change a file:

    python tools/build_index.py          # write index.json
    python tools/build_index.py --check  # fail if index.json is not current

The script uses only the Python standard library.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESOURCES = ROOT / "freecad" / "Supplemental_Materials" / "Resources"
INDEX = ROOT / "index.json"
# Top-level keys of the "General:" block (.FCMat) or the "Model:" block (.yml).
_BLOCKS = ("General:", "Model:")
_KEY_RE = re.compile(r"""^  (UUID|Name|License|Author):\s*["']?(.*?)["']?\s*$""")


def _header_license(text: str) -> str:
    """Get the license from a comment header when the file has no License key."""
    if m := re.search(r"SPDX-License-Identifier:\s*(\S+)", text):
        return m.group(1)
    if "GNU Lesser General Public License" in text and "version 2" in text and "any later" in text:
        return "LGPL-2.0-or-later"
    return "NOASSERTION"


def _general(path: Path) -> dict[str, str]:
    """Read the simple keys of the General block. No YAML library is needed."""
    found: dict[str, str] = {}
    inside = False
    text = path.read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.startswith(_BLOCKS):
            inside = True
            continue
        if inside and line and not line.startswith(" "):
            break
        if inside and (m := _KEY_RE.match(line)):
            found[m.group(1).lower()] = m.group(2)
    found.setdefault("license", _header_license(text))
    return found


def _item(path: Path, kind: str) -> dict:
    raw = path.read_bytes()
    meta = _general(path)
    rel = path.relative_to(ROOT).as_posix()
    return {
        "id": meta.get("uuid") or rel,
        "kind": kind,
        "name": meta.get("name", path.stem),
        "file": rel,
        "category": path.parent.relative_to(RESOURCES / ("Materials" if kind == "material" else "Models")).as_posix(),
        "size": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "license": meta["license"],
        "author": meta.get("author", ""),
    }


def build() -> dict:
    items = [_item(p, "material") for p in sorted((RESOURCES / "Materials").rglob("*.FCMat"))]
    items += [_item(p, "model") for p in sorted((RESOURCES / "Models").rglob("*.yml"))]
    return {
        "format": 1,
        "schema": "freecad:material:library",
        "materials": (RESOURCES / "Materials").relative_to(ROOT).as_posix(),
        "models": (RESOURCES / "Models").relative_to(ROOT).as_posix(),
        "items": items,
    }


def render(index: dict) -> str:
    return json.dumps(index, indent=2, ensure_ascii=False) + "\n"


def main(argv: list[str]) -> int:
    text = render(build())
    if "--check" in argv:
        if not INDEX.exists() or INDEX.read_text(encoding="utf-8") != text:
            print("index.json is not current. Run: python tools/build_index.py", file=sys.stderr)
            return 1
        print("index.json is current")
        return 0
    INDEX.write_text(text, encoding="utf-8")
    print(f"Wrote {INDEX.name} with {len(build()['items'])} items")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
