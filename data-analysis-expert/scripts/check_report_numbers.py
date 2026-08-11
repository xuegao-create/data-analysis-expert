#!/usr/bin/env python3
"""Check that numbers in a report appear in current evidence artifacts.

This is intentionally conservative. It catches ungrounded report numbers, but
it cannot prove that a matching number has the correct semantic meaning.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path


NUMBER_RE = re.compile(
    r"(?<![\w/.-])-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?%?(?![\w/.-])"
)


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8-sig")


def normalize_number(token: str) -> set[str]:
    raw = token.strip()
    pct = raw.endswith("%")
    core = raw[:-1] if pct else raw
    core = core.replace(",", "")

    values = {raw, core}
    if pct:
        values.add(core + "%")

    try:
        dec = Decimal(core)
    except InvalidOperation:
        return values

    normalized = format(dec.normalize(), "f")
    if "." in normalized:
        normalized = normalized.rstrip("0").rstrip(".")
    if normalized == "-0":
        normalized = "0"

    values.add(normalized)
    if pct:
        values.add(normalized + "%")
    return values


def extract_numbers(text: str) -> list[str]:
    return [match.group(0) for match in NUMBER_RE.finditer(text)]


def evidence_number_set(paths: list[Path]) -> set[str]:
    numbers: set[str] = set()
    for path in paths:
        text = read_text(path)
        for token in extract_numbers(text):
            numbers.update(normalize_number(token))
    return numbers


def is_allowed(token: str, allowed: set[str], ignore_years: bool) -> bool:
    variants = normalize_number(token)
    if variants & allowed:
        return True
    if ignore_years:
        for variant in variants:
            if variant.isdigit() and 1900 <= int(variant) <= 2099:
                return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check whether report numbers appear in evidence artifacts."
    )
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--evidence", action="append", type=Path, required=True)
    parser.add_argument("--allow", action="append", default=[])
    parser.add_argument("--ignore-years", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    missing_paths = [p for p in [args.report, *args.evidence] if not p.exists()]
    if missing_paths:
        for path in missing_paths:
            print(f"missing file: {path}", file=sys.stderr)
        return 2

    allowed: set[str] = set()
    for token in args.allow:
        allowed.update(normalize_number(token))

    report_text = read_text(args.report)
    report_numbers = extract_numbers(report_text)
    evidence_numbers = evidence_number_set(args.evidence)

    unmatched: list[str] = []
    seen: set[str] = set()
    for token in report_numbers:
        if token in seen:
            continue
        seen.add(token)
        variants = normalize_number(token)
        if variants & evidence_numbers:
            continue
        if is_allowed(token, allowed, args.ignore_years):
            continue
        unmatched.append(token)

    result = {
        "report": str(args.report),
        "evidence": [str(p) for p in args.evidence],
        "report_number_count": len(report_numbers),
        "unique_report_number_count": len(seen),
        "unmatched": unmatched,
        "passed": not unmatched,
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if unmatched:
            print("UNMATCHED report numbers:")
            for token in unmatched:
                print(f"- {token}")
        else:
            print("PASS: all report numbers were found in evidence or allowed.")

    return 1 if unmatched else 0


if __name__ == "__main__":
    raise SystemExit(main())
