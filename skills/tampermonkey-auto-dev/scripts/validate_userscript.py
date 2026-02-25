#!/usr/bin/env python3
"""Validate a Tampermonkey userscript metadata header."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys


REQUIRED_FIELDS = {"name", "namespace", "version", "description", "run-at"}
WIDE_MATCH_PATTERNS = {"*://*/*", "http*://*/*"}


def parse_header(text: str) -> tuple[dict[str, list[str]], list[str]]:
    pattern = re.compile(
        r"^\s*//\s*==UserScript==\s*\n(?P<body>.*?)^\s*//\s*==/UserScript==\s*$",
        re.MULTILINE | re.DOTALL,
    )
    match = pattern.search(text)
    if not match:
        return {}, ["Missing metadata block: // ==UserScript== ... // ==/UserScript=="]

    fields: dict[str, list[str]] = {}
    errors: list[str] = []
    for raw_line in match.group("body").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        key_match = re.match(r"^//\s*@([A-Za-z0-9_-]+)\s+(.+)$", line)
        if not key_match:
            errors.append(f"Invalid metadata line: {raw_line}")
            continue
        key = key_match.group(1).strip()
        value = key_match.group(2).strip()
        fields.setdefault(key, []).append(value)
    return fields, errors


def validate_fields(fields: dict[str, list[str]]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    for field in sorted(REQUIRED_FIELDS):
        if field not in fields:
            errors.append(f"Missing required metadata: @{field}")

    if "match" not in fields and "include" not in fields:
        errors.append("At least one of @match or @include is required")

    if "grant" not in fields:
        errors.append("Missing required metadata: @grant (use @grant none if no APIs needed)")

    if "version" in fields:
        version = fields["version"][0]
        semver = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")
        if not semver.match(version):
            errors.append(f"Invalid @version: {version} (expected semantic version, e.g. 1.2.3)")

    for item in fields.get("match", []):
        if item in WIDE_MATCH_PATTERNS:
            warnings.append(f"Overly broad @match pattern: {item}")

    return errors, warnings


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate userscript metadata")
    parser.add_argument("script", help="Path to .user.js")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    script_path = Path(args.script)

    if not script_path.exists():
        print(f"[ERROR] File not found: {script_path}")
        return 2

    text = script_path.read_text(encoding="utf-8")
    fields, parse_errors = parse_header(text)
    validate_errors, warnings = validate_fields(fields) if not parse_errors else ([], [])

    errors = parse_errors + validate_errors

    if errors:
        print("[ERROR] userscript validation failed:")
        for err in errors:
            print(f"  - {err}")
        return 2

    print("[OK] userscript metadata is valid.")
    if warnings:
        print("[WARN] review suggested:")
        for warning in warnings:
            print(f"  - {warning}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
