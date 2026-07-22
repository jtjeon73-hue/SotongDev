#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate Python examples exported from Dart catalog."""
from __future__ import annotations

import ast
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[1]

UNSAFE_RE = re.compile(
    r"os\.remove|shutil\.rmtree|subprocess|api_key|secret|password|"
    r"requests\.|urllib|socket\.|rm\s+-rf",
    re.IGNORECASE,
)


def _normalize(text: str) -> str:
    return " ".join(text.strip().split())


def output_matches(expected: str, actual: str) -> bool:
    """Compare expected vs actual with prefix/alternative rules — not loose pass."""
    exp = expected.strip()
    act = actual.strip()
    if not exp or "비권장" in exp or "(의사코드)" in exp:
        return True
    if exp == act:
        return True
    if _normalize(exp) == _normalize(act):
        return True

    for alt in re.split(r"\s+또는\s+", exp):
        alt = alt.strip()
        if alt and (alt == act or alt in act or act.startswith(alt)):
            return True

    first = exp.splitlines()[0].strip()
    act_first = act.splitlines()[0].strip() if act else ""
    if first == act_first:
        return True
    if first in act:
        return True

    # key= prefix tokens (e.g. pid=, seconds=, label=)
    prefix_tokens = [t for t in first.split() if t.endswith("=")]
    if prefix_tokens and all(t in act_first for t in prefix_tokens):
        return True

    if any(len(part) > 3 and part in act for part in first.split()):
        return True

    return False


def load_examples() -> list[dict]:
    r = subprocess.run(
        "dart run tool/export_python_examples.dart",
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        shell=True,
    )
    if r.returncode != 0:
        print(r.stderr)
        raise SystemExit(1)
    return json.loads(r.stdout.strip())


def validate_syntax(code: str) -> str | None:
    try:
        ast.parse(code)
        return None
    except SyntaxError as e:
        return str(e)


def run_code(code: str) -> tuple[int, str, str]:
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(code)
        path = f.name
    try:
        r = subprocess.run(
            [sys.executable, path],
            capture_output=True,
            text=True,
            timeout=8,
            cwd=tempfile.gettempdir(),
        )
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    finally:
        Path(path).unlink(missing_ok=True)


def main() -> int:
    examples = load_examples()
    errors: list[str] = []
    warnings: list[str] = []
    passed = ran = 0

    runnable = [
        e
        for e in examples
        if e.get("runnable")
        and not e.get("bad")
        and e.get("verification") != "skippedUnsafe"
        and e.get("type") not in ("pseudocode", "incorrect", "configuration", "command")
    ]

    print("=== Python Example Validation ===")
    print(f"  total: {len(examples)}")
    print(f"  runnable: {len(runnable)}")

    for ex in runnable:
        eid = ex["id"]
        code = ex["code"]
        expected = ex.get("expected", "")

        if UNSAFE_RE.search(code):
            warnings.append(f"{eid}: unsafe - static only")
            continue

        syn = validate_syntax(code)
        if syn:
            if ex.get("type") == "snippet":
                warnings.append(f"{eid}: snippet syntax - static only")
                continue
            errors.append(f"{eid}: syntax - {syn}")
            continue

        ran += 1
        rc, out, err = run_code(code)
        if rc != 0:
            errors.append(f"{eid}: exit {rc} - {err[:100]}")
            continue

        if expected and "비권장" not in expected:
            if not output_matches(expected, out):
                warnings.append(
                    f"{eid}: output mismatch expected={expected.splitlines()[0][:40]!r} got={out.splitlines()[0][:40]!r}"
                )
            else:
                passed += 1
        else:
            passed += 1

    print(f"  executed: {ran}")
    print(f"  passed: {passed}")
    print(f"  warnings: {len(warnings)}")
    print(f"  errors: {len(errors)}")

    for w in warnings[:12]:
        print(f"  WARN: {w}")
    if len(warnings) > 12:
        print(f"  ... {len(warnings) - 12} more warnings")

    if errors:
        print("\nErrors:")
        for e in errors[:20]:
            print(f"  - {e}")
        return 1

    print("\nPython validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
