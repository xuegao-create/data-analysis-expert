#!/usr/bin/env python3
"""Full table inspection for data-analysis-expert workflows.

Usage:
  python3 scripts/dump_table.py <file> [--dump]

Always prints exact shape, missing counts, dtypes, head/tail samples, and a
COVERAGE banner. This is an inspection tool, not an analysis substitute.
"""
from __future__ import annotations

import csv
import os
import sys
import zipfile
from pathlib import Path


TABLE_EXTS = {".csv", ".tsv", ".xlsx", ".xlsm", ".xls", ".parquet"}


def import_pandas():
    try:
        import pandas as pd  # type: ignore

        return pd
    except Exception as exc:
        print(f"ERROR: pandas is required for this file type: {exc}", file=sys.stderr)
        sys.exit(1)


def inspect_xlsx_media(path: Path) -> None:
    if path.suffix.lower() not in {".xlsx", ".xlsm"}:
        return
    try:
        with zipfile.ZipFile(path) as zf:
            media = [n for n in zf.namelist() if n.startswith("xl/media/")]
        if media:
            print(f"WARNING: embedded media files: {len(media)} under xl/media/")
    except Exception as exc:
        print(f"WARNING: could not inspect xlsx media: {exc}")


def report_df(name: str, df, dump_dir: Path | None = None) -> tuple[int, int]:
    rows, cols = df.shape
    print(f"\n## {name}")
    print(f"shape: {rows} rows x {cols} columns")
    print("\n### columns")
    for col in df.columns:
        nulls = int(df[col].isna().sum())
        print(f"- {col}: dtype={df[col].dtype}, nulls={nulls}")
    print("\n### head(5)")
    print(df.head(5).to_string(index=False))
    print("\n### tail(5)")
    print(df.tail(5).to_string(index=False))
    if dump_dir is not None:
        dump_dir.mkdir(parents=True, exist_ok=True)
        out = dump_dir / f"{safe_name(name)}.parquet"
        df.to_parquet(out, index=False)
        print(f"\ndump: {out}")
    return rows, cols


def safe_name(s: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in s)[:120] or "sheet"


def csv_shape_stdlib(path: Path, sep: str) -> tuple[int, int]:
    rows = 0
    cols = 0
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, delimiter=sep)
        for row in reader:
            if rows == 0:
                cols = len(row)
            rows += 1
    return max(rows - 1, 0), cols


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    path = Path(argv[1]).expanduser()
    dump = "--dump" in argv[2:]
    if not path.exists():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 1
    ext = path.suffix.lower()
    if ext not in TABLE_EXTS:
        print(f"ERROR: unsupported table extension: {ext}", file=sys.stderr)
        return 1

    print(f"# TABLE INSPECTION: {path}")
    print(f"size_bytes: {path.stat().st_size}")
    inspect_xlsx_media(path)
    dump_dir = Path(os.environ.get("TABLE_DUMP_DIR", "/tmp/table-dumps")) if dump else None
    banner: list[str] = []

    if ext in {".csv", ".tsv"}:
        sep = "\t" if ext == ".tsv" else ","
        pd = import_pandas()
        try:
            df = pd.read_csv(path, sep=sep)
        except Exception:
            rows, cols = csv_shape_stdlib(path, sep)
            print(f"shape: {rows} rows x {cols} columns")
            print(f"COVERAGE: {path.name}={rows}x{cols} full-scan-stdlib")
            raise
        rows, cols = report_df(path.name, df, dump_dir)
        banner.append(f"{path.name}={rows}x{cols}")
    elif ext in {".xlsx", ".xlsm", ".xls"}:
        pd = import_pandas()
        sheets = pd.read_excel(path, sheet_name=None)
        for name, df in sheets.items():
            rows, cols = report_df(str(name), df, dump_dir)
            banner.append(f"{name}={rows}x{cols}")
    elif ext == ".parquet":
        pd = import_pandas()
        df = pd.read_parquet(path)
        rows, cols = report_df(path.name, df, dump_dir)
        banner.append(f"{path.name}={rows}x{cols}")

    print("\nCOVERAGE: " + " | ".join(banner) + " full-loaded")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
