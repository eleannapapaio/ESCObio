"""Where the scripts read and write their files.

All data live outside the code, in one folder (default: ``data/`` next to this repository; set the environment
variable ``ESCOBIO_DATA`` to use another place):

    data/
    ├── raw/    exports of job advertisements and profiles (confidential, never committed)
    ├── esco/   ESCO v1.2.1 CSV files (skills_en.csv, occupationSkillRelations_en.csv, ...)
    └── work/   everything the scripts produce: analysis set, vocabularies, ESCO pairs, models, graph, figures
"""
import os
from pathlib import Path

ROOT = Path(os.environ.get("ESCOBIO_DATA", Path(__file__).resolve().parents[2] / "data"))
RAW = ROOT / "raw"
ESCO = ROOT / "esco"
WORK = ROOT / "work"
