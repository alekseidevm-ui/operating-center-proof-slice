#!/usr/bin/env python3
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache"}
SKIP_FILES = {
    "audit.jsonl",
    # Deterministically generated from public-safe strings in the adjacent Python source.
    "reliability_case_card.png",
    "reliability_control_flow.png",
}

MAIL_MARK = chr(64)

PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("mail_like", re.compile(rf"\b[A-Z0-9._%+-]+{MAIL_MARK}[A-Z0-9.-]+\.[A-Z]{{2,}}\b", re.I)),
    ("tel_like", re.compile(r"(?<![A-Za-z0-9])\+?\d[\d .()/\-]{7,}\d(?![A-Za-z0-9])")),
    ("secret_assignment", re.compile(r"\b(api[_-]?key|secret|token|password)\s*[:=]", re.I)),
    ("private_remote", re.compile(r"github\.com/[^/\s]+/private", re.I)),
    ("formal_ref_phrase", re.compile(r"\b(formal|reference)\s*(no\.|number|id)\b", re.I)),
]


def iter_files() -> list[Path]:
    files: list[Path] = []
    for path in ROOT.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if not path.is_file():
            continue
        if path.name in SKIP_FILES:
            continue
        if path.name == ".gitignore":
            continue
        files.append(path)
    return files


def main() -> int:
    findings: list[str] = []
    for path in iter_files():
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            findings.append(f"binary_or_non_utf8: {path.relative_to(ROOT)}")
            continue
        for label, pattern in PATTERNS:
            for match in pattern.finditer(text):
                line = text.count("\n", 0, match.start()) + 1
                snippet = match.group(0)
                findings.append(f"{label}: {path.relative_to(ROOT)}:{line}: {snippet}")

    if findings:
        print("FAIL")
        print("\n".join(findings))
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
