#!/usr/bin/env python3
# ESCOBio -- add ESCO labels and descriptions to the sheet.
# Paper section: 5.5.  Part of step 2 of the pipeline (see README.md).
"""
Fill the skill label + description into annotation_sheet.csv by matching the
ESCO skill URI (column "skill") against ESCO's skills_en.csv.

Run (from the repository root):
  python scripts/2_skill_extraction/match_esco_labels.py
  python scripts/2_skill_extraction/match_esco_labels.py --input path/to/raw_annotation_sheet.csv

Result: the sheet keeps all 7 columns. "skill_description" is filled with
"<preferredLabel> | <description>" so the annotator sees what each URI means.
"""
import argparse
import csv
import sys
from pathlib import Path

import pandas as pd
from escobio.paths import ESCO, WORK

ESCO_PATH = ESCO / "skills_en.csv"
OUT_PATH = WORK / "analysis_set" / "annotation" / "annotation_sheet.csv"


def read_table(path: Path) -> pd.DataFrame:
    """Read a CSV/TSV, auto-detecting the delimiter. Everything stays a string."""
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        sample = f.read(20000)
    try:
        delim = csv.Sniffer().sniff(sample, delimiters=",;\t").delimiter
    except csv.Error:
        delim = ","
    return pd.read_csv(path, sep=delim, dtype=str, encoding="utf-8-sig",
                       keep_default_na=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--esco", type=Path, default=ESCO_PATH)
    ap.add_argument("--input", type=Path, default=OUT_PATH,
                    help="annotation sheet with ESCO URIs in 'skill' "
                         "(default: the output path, i.e. update in place)")
    ap.add_argument("--output", type=Path, default=OUT_PATH)
    args = ap.parse_args()

    esco = read_table(args.esco)
    # ESCO columns: conceptUri, preferredLabel, description, ...
    needed = {"conceptUri", "preferredLabel"}
    if not needed.issubset(esco.columns):
        sys.exit(f"ESCO file lacks columns {needed - set(esco.columns)}; "
                 f"found: {list(esco.columns)}")
    if "description" not in esco.columns:
        esco["description"] = ""

    esco["conceptUri"] = esco["conceptUri"].str.strip()
    label = dict(zip(esco["conceptUri"], esco["preferredLabel"]))
    desc = dict(zip(esco["conceptUri"], esco["description"]))

    sheet = read_table(args.input)
    uri = sheet["skill"].str.strip()

    def build(u):
        if u not in label:
            return ""
        d = " ".join(desc[u].split())  # collapse newlines
        return f"{label[u]} | {d}" if d else label[u]

    sheet["skill_description"] = uri.map(build)

    missing = sorted(set(uri[~uri.isin(label)]))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sheet.to_csv(args.output, index=False, encoding="utf-8-sig")

    print(f"Rows: {len(sheet)} | unique URIs: {uri.nunique()} | "
          f"unmatched URIs: {len(missing)}")
    for m in missing:
        print("  NOT FOUND:", m)
    print("Written to:", args.output)


if __name__ == "__main__":
    main()