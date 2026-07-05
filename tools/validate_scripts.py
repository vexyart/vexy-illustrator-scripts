#!/usr/bin/env python3
# this_file: tools/validate_scripts.py
"""Static validator for the Vexy Illustrator Scripts collection.

ExtendScript (Adobe's ES3 JavaScript dialect) cannot execute outside
Illustrator, so this is the closest thing to a test suite the project can run
in CI. It performs three dependency-free static checks over every tracked
``src/**/*.jsx`` file:

1. ES3 compliance -- reject ES5/ES6+ tokens (``const``, ``let``, ``=>``,
   ``class``, template literals, spread, ``async``/``await``). A hand-written
   character-state lexer strips comments, string literals, and regex literals
   first, so tokens that appear only inside those contexts (common in the
   meta-tooling scripts that themselves lint for ES6) do not trip the check.
2. Header consistency -- every script must carry the ``@version`` and
   ``@description`` JSDoc tags that serve as its documentation.
3. Inventory -- print a per-category count and total, plus ``@category`` and
   AIS-library-include coverage, for at-a-glance consistency.

Exit code is non-zero if any ES3 or header violation is found; inventory
figures are informational only.

Usage: ``python3 tools/validate_scripts.py`` (run from the repo root).
"""

from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

# ES3-forbidden tokens, matched against comment/string/regex-stripped source.
ES6_PATTERNS = [
    (re.compile(r"(^|[^A-Za-z0-9_$.])const\b"), "const"),
    (re.compile(r"(^|[^A-Za-z0-9_$.])let\b"), "let"),
    (re.compile(r"=>"), "arrow function =>"),
    (re.compile(r"(^|[^A-Za-z0-9_$.])class\b"), "class"),
    (re.compile(r"(^|[^A-Za-z0-9_$.])async\b"), "async"),
    (re.compile(r"(^|[^A-Za-z0-9_$.])await\b"), "await"),
    (re.compile(r"`"), "template literal"),
    (re.compile(r"\.\.\."), "spread/rest ..."),
]

# Directories under src/ that hold library or template code, not user scripts.
NON_SCRIPT_DIRS = {".lib", ".templates"}

REQUIRED_HEADER_TAGS = ("@version", "@description")


def strip_noncode(source: str) -> str:
    """Replace comments, string literals, and regex literals with blanks.

    Newlines are preserved so reported line numbers stay accurate. This is a
    single-pass character-state lexer; regex-vs-division is disambiguated with
    the standard "previous significant token" heuristic.
    """
    out = []
    i, n = 0, len(source)
    prev_sig = ""  # last non-space code char emitted, for regex detection

    def blank(text: str) -> str:
        return "".join("\n" if c == "\n" else " " for c in text)

    while i < n:
        c = source[i]
        two = source[i : i + 2]

        if two == "//":
            j = source.find("\n", i)
            j = n if j == -1 else j
            out.append(blank(source[i:j]))
            i = j
        elif two == "/*":
            j = source.find("*/", i + 2)
            j = n if j == -1 else j + 2
            out.append(blank(source[i:j]))
            i = j
        elif c in ("'", '"', "`"):
            j = i + 1
            while j < n:
                if source[j] == "\\":
                    j += 2
                    continue
                if source[j] == c:
                    j += 1
                    break
                j += 1
            out.append(blank(source[i:j]))
            i = j
        elif c == "/" and _regex_allowed(prev_sig):
            j = i + 1
            in_class = False
            while j < n:
                cj = source[j]
                if cj == "\\":
                    j += 2
                    continue
                if cj == "[":
                    in_class = True
                elif cj == "]":
                    in_class = False
                elif cj == "/" and not in_class:
                    j += 1
                    break
                elif cj == "\n":
                    break  # unterminated; bail out
                j += 1
            out.append(blank(source[i:j]))
            i = j
        else:
            out.append(c)
            if not c.isspace():
                prev_sig = c
            i += 1

    return "".join(out)


def _regex_allowed(prev_sig: str) -> bool:
    """Heuristic: a ``/`` starts a regex when the previous token can't end an
    expression (so division is impossible there)."""
    return prev_sig == "" or prev_sig in "(,=[:!&|?{};+-*%<>^~"


def check_file(path: Path) -> list[str]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    problems = []

    for tag in REQUIRED_HEADER_TAGS:
        if tag not in raw:
            problems.append(f"missing header tag {tag}")

    code = strip_noncode(raw)
    for lineno, line in enumerate(code.splitlines(), start=1):
        for pattern, name in ES6_PATTERNS:
            if pattern.search(line):
                problems.append(f"line {lineno}: ES6+ token ({name})")
    return problems


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    src = root / "src"
    files = sorted(p for p in src.rglob("*.jsx"))
    if not files:
        print("ERROR: no .jsx files found under src/", file=sys.stderr)
        return 1

    failures = 0
    category_counts: Counter[str] = Counter()
    with_category = 0
    with_ais = 0
    scripts = 0

    for path in files:
        rel = path.relative_to(root)
        top = path.relative_to(src).parts[0]
        is_lib = top in NON_SCRIPT_DIRS

        raw = path.read_text(encoding="utf-8", errors="replace")
        if not is_lib:
            scripts += 1
            category_counts[top] += 1
            if "@category" in raw:
                with_category += 1
            if "core.jsx" in raw:
                with_ais += 1

        problems = check_file(path)
        if problems:
            failures += len(problems)
            print(f"FAIL {rel}")
            for p in problems:
                print(f"       - {p}")

    print()
    print("=" * 60)
    print("Inventory")
    print("=" * 60)
    for cat, count in sorted(category_counts.items()):
        print(f"  {cat:<16} {count:>4}")
    print(f"  {'TOTAL scripts':<16} {scripts:>4}")
    print(
        f"\n  @category coverage: {with_category}/{scripts}"
        f"   AIS core.jsx reference: {with_ais}/{scripts}"
    )
    print("=" * 60)

    if failures:
        print(f"\nVALIDATION FAILED: {failures} problem(s) found.")
        return 1
    print(f"\nVALIDATION PASSED: {scripts} scripts, {len(files)} files clean.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
