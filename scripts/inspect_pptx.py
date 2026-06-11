#!/usr/bin/env python3
"""Inspect a PPTX package for basic editability signals.

This script intentionally uses only Python's standard library so it can run in
restricted Codex environments.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET


NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
}


def _slide_sort_key(name: str) -> int:
    match = re.search(r"slide(\d+)\.xml$", name)
    return int(match.group(1)) if match else 0


def _parse_slide(xml_bytes: bytes) -> dict:
    root = ET.fromstring(xml_bytes)
    text_nodes = [node.text or "" for node in root.findall(".//a:t", NS)]
    visible_text = [text for text in text_nodes if text.strip()]
    return {
        "text_runs": len(visible_text),
        "text_preview": visible_text[:30],
        "tables": len(root.findall(".//a:tbl", NS)),
        "pictures": len(root.findall(".//p:pic", NS)),
        "shapes": len(root.findall(".//p:sp", NS)),
        "graphic_frames": len(root.findall(".//p:graphicFrame", NS)),
    }


def inspect_pptx(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(path)
    if path.suffix.lower() != ".pptx":
        raise ValueError(f"Expected a .pptx file, got {path}")

    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        slide_names = sorted(
            [name for name in names if re.match(r"ppt/slides/slide\d+\.xml$", name)],
            key=_slide_sort_key,
        )
        media_names = [name for name in names if name.startswith("ppt/media/")]
        media_exts = Counter(Path(name).suffix.lower().lstrip(".") for name in media_names)

        slides = []
        for slide_name in slide_names:
            info = _parse_slide(zf.read(slide_name))
            info["name"] = slide_name
            slides.append(info)

    return {
        "file": str(path),
        "size_bytes": path.stat().st_size,
        "slide_count": len(slides),
        "media_count": len(media_names),
        "media_extensions": dict(sorted(media_exts.items())),
        "total_text_runs": sum(slide["text_runs"] for slide in slides),
        "total_tables": sum(slide["tables"] for slide in slides),
        "total_pictures": sum(slide["pictures"] for slide in slides),
        "slides": slides,
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Inspect a PPTX for basic editability signals.")
    parser.add_argument("pptx", type=Path, help="PPTX file to inspect")
    parser.add_argument("--out", type=Path, help="Write JSON report to this path")
    args = parser.parse_args(argv)

    report = inspect_pptx(args.pptx)
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
