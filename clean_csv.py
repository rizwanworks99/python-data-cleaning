#!/usr/bin/env python3
"""Clean a messy CSV file using only the Python standard library.

What it does
------------
- Normalises column headers (``" Customer Name "`` -> ``customer_name``)
- Trims whitespace in every cell and collapses repeated spaces
- Lower-cases values in columns whose name contains ``email``
- Drops fully-empty rows
- Removes exact duplicate rows (after cleaning), keeping the first copy
- Writes a short Markdown report of everything that changed

Usage
-----
    python clean_csv.py sample/messy_customers.csv
    python clean_csv.py in.csv -o out.csv --report report.md

Beginner portfolio project by Mohammed Rizwan (github.com/rizwanworks99).
Sample data is fictional practice data, not client data.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path


def normalise_header(header: str) -> str:
    """Turn a messy header into snake_case: ' Customer Name ' -> 'customer_name'."""
    cleaned = re.sub(r"[^a-z0-9]+", "_", header.strip().lower())
    return cleaned.strip("_") or "column"


def clean_cell(value: str, header: str) -> str:
    """Trim/collapse whitespace; lower-case emails."""
    cleaned = re.sub(r"\s+", " ", value.strip())
    if "email" in header:
        cleaned = cleaned.lower()
    return cleaned


def clean_rows(rows: list[dict[str, str]]) -> tuple[list[str], list[dict[str, str]], dict]:
    """Clean parsed CSV rows. Returns (headers, cleaned_rows, stats)."""
    if not rows:
        return [], [], {"rows_in": 0, "rows_out": 0, "empty_removed": 0,
                          "duplicates_removed": 0, "cells_changed": 0}

    raw_headers = list(rows[0].keys())
    headers: list[str] = []
    for raw in raw_headers:  # keep headers unique after normalising
        name = normalise_header(raw or "")
        base, n = name, 2
        while name in headers:
            name = f"{base}_{n}"
            n += 1
        headers.append(name)

    stats = {"rows_in": len(rows), "rows_out": 0, "empty_removed": 0,
             "duplicates_removed": 0, "cells_changed": 0}
    seen: set[tuple[str, ...]] = set()
    cleaned_rows: list[dict[str, str]] = []

    for row in rows:
        cleaned = {}
        for raw, header in zip(raw_headers, headers):
            original = row.get(raw) or ""
            value = clean_cell(original, header)
            if value != original:
                stats["cells_changed"] += 1
            cleaned[header] = value

        if not any(cleaned.values()):
            stats["empty_removed"] += 1
            continue
        key = tuple(cleaned[h] for h in headers)
        if key in seen:
            stats["duplicates_removed"] += 1
            continue
        seen.add(key)
        cleaned_rows.append(cleaned)

    stats["rows_out"] = len(cleaned_rows)
    return headers, cleaned_rows, stats


def clean_file(input_path: Path, output_path: Path, report_path: Path | None) -> dict:
    with input_path.open(newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))

    headers, cleaned, stats = clean_rows(rows)

    with output_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=headers)
        writer.writeheader()
        writer.writerows(cleaned)

    if report_path:
        report_path.write_text(
            "# Cleaning report\n\n"
            f"- Input: `{input_path.name}`\n"
            f"- Output: `{output_path.name}`\n"
            f"- Rows in: {stats['rows_in']}\n"
            f"- Rows out: {stats['rows_out']}\n"
            f"- Empty rows removed: {stats['empty_removed']}\n"
            f"- Duplicate rows removed: {stats['duplicates_removed']}\n"
            f"- Cells changed (trim/case): {stats['cells_changed']}\n"
            f"- Columns: {', '.join(headers)}\n",
            encoding="utf-8",
        )
    return stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Clean a messy CSV file.")
    parser.add_argument("input", type=Path, help="Input CSV file")
    parser.add_argument("-o", "--output", type=Path,
                        help="Output CSV (default: <input>_cleaned.csv)")
    parser.add_argument("--report", type=Path,
                        help="Markdown report path (default: <input>_report.md)")
    parser.add_argument("--no-report", action="store_true", help="Skip the report")
    args = parser.parse_args(argv)

    if not args.input.exists():
        print(f"error: {args.input} not found", file=sys.stderr)
        return 1

    output = args.output or args.input.with_name(args.input.stem + "_cleaned.csv")
    report = None if args.no_report else (
        args.report or args.input.with_name(args.input.stem + "_report.md"))

    stats = clean_file(args.input, output, report)
    print(f"{stats['rows_in']} rows in -> {stats['rows_out']} rows out "
          f"({stats['duplicates_removed']} duplicates, "
          f"{stats['empty_removed']} empty removed) -> {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
