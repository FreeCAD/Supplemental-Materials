#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-3.0-or-later
# SPDX-FileNotice: Part of the Supplemental Materials addons.
"""
Make index.json, the manifest of all material and model files.

A content provider consumer reads index.json to list the materials and to
download single files. Run this script after you add or change a file:

    python tools/build_index.py          # write index.json
    python tools/build_index.py --check  # fail if index.json is not current
    python tools/build_index.py --validate  # fail if a file cannot be indexed

The script uses only the Python standard library.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESOURCES = ROOT / "freecad" / "Supplemental_Materials" / "Resources"
INDEX = ROOT / "index.json"
# Top-level keys of the "General:" block (.FCMat) or the "Model:" block (.yml).
_BLOCKS = ("General:", "Model:")
_KEY_RE = re.compile(r"""^  (UUID|Name|License|Author):\s*["']?(.*?)["']?\s*$""")
# The UUID of an entry in the Inherits, Models or AppearanceModels block of a .FCMat.
_ENTRY_UUID_RE = re.compile(r"""^    UUID:\s*["']?([0-9A-Fa-f-]+)["']?\s*$""")
_MODEL_BLOCKS = ("Models:", "AppearanceModels:")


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


def _links(path: Path) -> dict:
    """Read the parent material and the model UUIDs of a .FCMat.

    A consumer uses them to filter the materials by model before it downloads them.
    """
    parent = ""
    models: list[str] = []
    block = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line and not line.startswith(" "):
            block = line.strip()
        elif m := _ENTRY_UUID_RE.match(line):
            if block == "Inherits:":
                parent = m.group(1)
            elif block in _MODEL_BLOCKS and m.group(1) not in models:
                models.append(m.group(1))
    return {"parent": parent, "models": models}


def _git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def _history(rel: str, current: str) -> list[dict]:
    """Return the SHA-256 of each earlier version of a file and the commit it was in,
    oldest first, following the file through renames.

    A consumer that finds one of them installed knows that it is an old version, which it
    can update, and not a copy changed by the user. Needs the full git history.
    """
    found: list[dict] = []
    seen = {current}
    try:
        log = _git("log", "--follow", "--format=%H", "--name-only", "-z", "--", rel).decode()
    except (OSError, subprocess.CalledProcessError):
        return found
    # With -z, each commit is its hash and the file's name there, each ended by a NUL.
    tokens = [t.strip("\n") for t in log.split("\0") if t.strip("\n")]
    for commit, name in reversed(list(zip(tokens[::2], tokens[1::2]))):
        try:
            digest = hashlib.sha256(_git("show", f"{commit}:{name}")).hexdigest()
        except subprocess.CalledProcessError:
            continue
        if digest not in seen:
            seen.add(digest)
            found.append({"sha256": digest, "commit": commit})
    return found


def _item(path: Path, kind: str) -> dict:
    raw = path.read_bytes()
    meta = _general(path)
    rel = path.relative_to(ROOT).as_posix()
    item = {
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
    if kind == "material":
        item.update(_links(path))
    item["history"] = _history(rel, item["sha256"])
    return item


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


def problems(index: dict) -> list[str]:
    """Return what keeps the files from being indexed: a file with no UUID, name or
    license, or a UUID used by two files."""
    found = []
    seen: dict[str, str] = {}
    for item in index["items"]:
        if item["id"] == item["file"]:
            found.append(f"{item['file']}: no UUID")
        if not item["name"]:
            found.append(f"{item['file']}: no name")
        if item["license"] == "NOASSERTION":
            found.append(f"{item['file']}: no license")
        if item["id"] in seen:
            found.append(f"{item['file']}: same UUID as {seen[item['id']]}")
        seen.setdefault(item["id"], item["file"])
    return found


def render(index: dict) -> str:
    return json.dumps(index, indent=2, ensure_ascii=False) + "\n"


def main(argv: list[str]) -> int:
    index = build()
    if "--validate" in argv:
        found = problems(index)
        for problem in found:
            print(problem, file=sys.stderr)
        if not found:
            print(f"All {len(index['items'])} files can be indexed")
        return 1 if found else 0
    text = render(index)
    if "--check" in argv:
        if not INDEX.exists() or INDEX.read_text(encoding="utf-8") != text:
            print("index.json is not current. Run: python tools/build_index.py", file=sys.stderr)
            return 1
        print("index.json is current")
        return 0
    INDEX.write_text(text, encoding="utf-8")
    print(f"Wrote {INDEX.name} with {len(index['items'])} items")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
