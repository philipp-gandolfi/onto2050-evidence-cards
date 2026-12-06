"""Read the indicator folders of a local clone of CMAP-REPOS/ONTO2050-indicators."""

from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Any

SKIP = {"01_scripts", "02_script_outputs", "docs"}
TITLE = re.compile(r"^#\s*\[(?P<title>[^\]]+)\]\((?P<url>[^)]+)\)")
FIELD = re.compile(r"^\*\*(?P<key>Source|Geography):\*\*\s*(?P<value>.+)$")
COLUMN = re.compile(r"^`(?P<name>[A-Z0-9_]+)`\s*\|\s*(?P<definition>.+)$")


def first_sentence(text: str) -> str:
    match = re.match(r"(.+?\.)(\s|$)", text.strip())
    return (match.group(1) if match else text.strip())[:400]


def parse_readme(folder: Path) -> dict[str, Any]:
    lines = (folder / "readme.md").read_text(encoding="utf-8").splitlines()
    record: dict[str, Any] = {"folder": folder.name, "columns": []}
    for i, line in enumerate(lines):
        m = TITLE.match(line)
        if m and "title" not in record:
            record["title"] = m.group("title").strip()
            record["url"] = m.group("url").strip()
            for nxt in lines[i + 1 :]:
                if nxt.strip():
                    record["summary"] = first_sentence(nxt)
                    break
        f = FIELD.match(line.strip())
        if f and f.group("key").lower() not in record:
            record[f.group("key").lower()] = f.group("value").strip()
        c = COLUMN.match(line.strip())
        if c:
            record["columns"].append(c.group("name"))
    record["has_target"] = any(
        row.get("ACTUAL_OR_TARGET", "").strip().lower() == "target"
        for csv_path in sorted(folder.glob("*.csv"))
        for row in csv.DictReader(csv_path.open(encoding="utf-8-sig"))
    )
    record.setdefault("source", "")
    record.setdefault("geography", "")
    record.setdefault("summary", "")
    if "title" not in record:
        raise ValueError(f"{folder.name}: no linked title line")
    return record


def parse_clone(root: Path) -> list[dict[str, Any]]:
    folders = sorted(
        p
        for p in root.iterdir()
        if p.is_dir() and p.name not in SKIP and (p / "readme.md").exists()
    )
    return [parse_readme(p) for p in folders]
