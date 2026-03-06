#!/usr/bin/env python3
"""Build a Chrome DevTools evaluate_script function for a userscript."""

from __future__ import annotations

import argparse
from pathlib import Path

from make_inject_snippet import build_inject_snippet, strip_metadata


def indent(text: str, spaces: int) -> str:
    prefix = " " * spaces
    return "\n".join(prefix + line if line else "" for line in text.splitlines())


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig").strip()


def build_eval_function(raw_code: str, assertion_code: str | None) -> str:
    inject_snippet = build_inject_snippet(raw_code).strip()
    assertion_block = ""
    final_block = """
  result.ok = true;
  result.stage = "done";
  return result;
"""

    if assertion_code:
        assertion_block = f"""
  const __tampermonkey_assert__ = {assertion_code};
"""
        final_block = """
  result.stage = "assert";
  try {
    const assertionValue = await __tampermonkey_assert__();
    result.assertion = normalizeAssertion(assertionValue);
  } catch (error) {
    result.assertion = {
      ok: false,
      checks: [],
      error: normalizeError(error),
      details: null,
    };
  }

  result.ok = result.inject.ok && result.assertion.ok;
  result.error = result.assertion.error;
  result.stage = "done";
  return result;
"""

    return f"""async () => {{
  const normalizeError = (error) =>
    String(error && error.stack ? error.stack : error);
  const normalizeAssertion = (value) => {{
    if (value && typeof value === "object" && !Array.isArray(value)) {{
      const checks = Array.isArray(value.checks) ? value.checks : [];
      const fallbackOk = checks.length > 0 ? checks.every((item) => item && item.pass === true) : true;
      return {{
        ok: typeof value.ok === "boolean" ? value.ok : fallbackOk,
        checks,
        error: value.error ?? null,
        details: value.details ?? null,
      }};
    }}

    return {{
      ok: Boolean(value),
      checks: [],
      error: null,
      details: value ?? null,
    }};
  }};

  const result = {{
    ok: false,
    stage: "inject",
    inject: {{ ok: false, error: null }},
    assertion: null,
    error: null,
  }};
{assertion_block}
  try {{
{indent(inject_snippet, 4)}
    result.inject = window.__userscript_inject_result__ || {{ ok: true, error: null }};
  }} catch (error) {{
    result.inject = window.__userscript_inject_result__ || {{
      ok: false,
      error: normalizeError(error),
    }};
    result.error = result.inject.error;
    return result;
  }}

  if (!result.inject.ok) {{
    result.error = result.inject.error;
    return result;
  }}
{final_block}}}
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build a Chrome DevTools evaluate_script function for a userscript"
    )
    parser.add_argument("--input", required=True, help="Path to .user.js script")
    parser.add_argument(
        "--output",
        required=True,
        help="Output path for the DevTools evaluate function",
    )
    parser.add_argument(
        "--assert-file",
        help="Optional JS file containing a sync or async assertion function declaration",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    raw_code = strip_metadata(read_text(input_path))
    assertion_code = None
    if args.assert_file:
        assertion_code = read_text(Path(args.assert_file))

    function_text = build_eval_function(raw_code, assertion_code)
    output_path.write_text(function_text, encoding="utf-8")

    print(f"[OK] Generated DevTools evaluate function: {output_path}")
    if args.assert_file:
        print(f"[OK] Included assertion function: {args.assert_file}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
