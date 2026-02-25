#!/usr/bin/env python3
"""Generate a Tampermonkey userscript scaffold."""

from __future__ import annotations

import argparse
from pathlib import Path
import re


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = re.sub(r"-{2,}", "-", value).strip("-")
    return value or "userscript"


def build_metadata(args: argparse.Namespace) -> list[str]:
    grants = args.grant or ["none"]
    lines = [
        "// ==UserScript==",
        f"// @name         {args.name}",
        f"// @namespace    {args.namespace}",
        f"// @version      {args.version}",
        f"// @description  {args.description}",
        f"// @author       {args.author}",
    ]
    for item in args.match:
        lines.append(f"// @match        {item}")
    for item in args.include:
        lines.append(f"// @include      {item}")
    for item in grants:
        lines.append(f"// @grant        {item}")
    lines.append(f"// @run-at       {args.run_at}")
    lines.append("// ==/UserScript==")
    return lines


def build_body(script_name: str) -> str:
    return f"""(function () {{
  "use strict";

  function main() {{
    console.log("[{script_name}] loaded");
    // TODO: implement userscript logic.
  }}

  try {{
    main();
  }} catch (err) {{
    console.error("[{script_name}] failed:", err);
  }}
}})();
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a userscript scaffold")
    parser.add_argument("--name", required=True, help="Script display name")
    parser.add_argument("--namespace", default="codex.local", help="Metadata namespace")
    parser.add_argument("--version", default="0.1.0", help="Metadata version")
    parser.add_argument(
        "--description",
        default="Auto-generated userscript",
        help="Metadata description",
    )
    parser.add_argument("--author", default="Codex", help="Metadata author")
    parser.add_argument(
        "--match",
        action="append",
        default=[],
        required=True,
        help="Match pattern (repeatable)",
    )
    parser.add_argument(
        "--include",
        action="append",
        default=[],
        help="Include pattern (repeatable)",
    )
    parser.add_argument(
        "--grant",
        action="append",
        default=[],
        help="Grant capability (repeatable, default: none)",
    )
    parser.add_argument("--run-at", default="document-idle", help="run-at value")
    parser.add_argument("--out", required=True, help="Output .user.js file")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    output_path = Path(args.out)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    metadata = "\n".join(build_metadata(args))
    body = build_body(slugify(args.name))
    content = f"{metadata}\n\n{body}"
    output_path.write_text(content, encoding="utf-8")

    print(f"[OK] Generated userscript: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
