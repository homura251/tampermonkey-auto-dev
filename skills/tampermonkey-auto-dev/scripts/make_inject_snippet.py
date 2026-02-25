#!/usr/bin/env python3
"""Convert a .user.js script into a browser-injectable JavaScript snippet."""

from __future__ import annotations

import argparse
from pathlib import Path
import re


def strip_metadata(script_text: str) -> str:
    pattern = re.compile(
        r"^\s*//\s*==UserScript==\s*\n.*?^\s*//\s*==/UserScript==\s*\n?",
        re.MULTILINE | re.DOTALL,
    )
    return pattern.sub("", script_text, count=1).strip()


def build_inject_snippet(raw_code: str) -> str:
    return f"""(() => {{
  window.__userscript_inject_result__ = {{ ok: false, error: null }};
  try {{
{indent(raw_code, 4)}
    window.__userscript_inject_result__ = {{ ok: true, error: null }};
  }} catch (err) {{
    const msg = String(err && err.stack ? err.stack : err);
    window.__userscript_inject_result__ = {{ ok: false, error: msg }};
    throw err;
  }}
}})();
"""


def indent(text: str, spaces: int) -> str:
    prefix = " " * spaces
    return "\n".join(prefix + line if line else "" for line in text.splitlines())


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate userscript injection snippet")
    parser.add_argument("--input", required=True, help="Path to .user.js script")
    parser.add_argument("--output", required=True, help="Output snippet .js file")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    script_text = input_path.read_text(encoding="utf-8")
    raw_code = strip_metadata(script_text)
    snippet = build_inject_snippet(raw_code)
    output_path.write_text(snippet, encoding="utf-8")

    print(f"[OK] Generated injection snippet: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
