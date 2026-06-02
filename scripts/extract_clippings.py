#!/usr/bin/env python3
"""Extract cleaned excerpts for one book from a Kindle My Clippings.txt file."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


EXPORT_ARTIFACT_PATTERNS = [
    re.compile(r"\s*EPUB\.\.\.[^>\s]*\">"),
    re.compile(r"\s*EPUB\.\.\."),
]


def read_text(path: Path) -> str:
    for encoding in ("utf-8-sig", "utf-8", "utf-16"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeError:
            continue
    return path.read_text(encoding="utf-8", errors="replace")


def clean_body(text: str) -> str:
    cleaned = text
    for pattern in EXPORT_ARTIFACT_PATTERNS:
        cleaned = pattern.sub("", cleaned)
    cleaned = re.sub(r"[ \t]+\n", "\n", cleaned)
    return cleaned.strip()


def extract_clippings(source_text: str, title: str) -> list[str]:
    clips: list[str] = []
    for entry in source_text.split("=========="):
        lines = entry.strip("\ufeff\r\n ").splitlines()
        if not lines or title not in lines[0]:
            continue

        if len(lines) >= 4 and lines[2].strip() == "":
            body_lines = lines[3:]
        else:
            body_lines = lines[2:]

        body = clean_body("\n".join(body_lines))
        if body:
            clips.append(body)
    return clips


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract original excerpt bodies for one book from Kindle My Clippings.txt."
    )
    parser.add_argument("--source", required=True, type=Path, help="Path to My Clippings.txt")
    parser.add_argument("--title", required=True, help="Book title substring to match")
    parser.add_argument("--output", type=Path, help="Optional path for cleaned output")
    parser.add_argument(
        "--include-notes",
        action="store_true",
        help="Accepted for workflow clarity; matching note entries are kept by default.",
    )
    args = parser.parse_args()

    source_text = read_text(args.source)
    clips = extract_clippings(source_text, args.title)
    output = "\n\n".join(clips)
    if output:
        output += "\n"

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
        print(f"Wrote {len(clips)} excerpts to {args.output}", file=sys.stderr)
    else:
        sys.stdout.write(output)
        print(f"\nExtracted {len(clips)} excerpts", file=sys.stderr)

    return 0 if clips else 1


if __name__ == "__main__":
    raise SystemExit(main())
