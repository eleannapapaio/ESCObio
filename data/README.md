# Data

The job advertisements and the professional profiles used in the paper are **confidential and are not part of this
repository**. This folder only describes where the scripts expect their files, so that the pipeline can be run on
other data with the same structure.

The scripts look for the data in this folder. To keep the data somewhere else, set the environment variable
`ESCOBIO_DATA` to that folder (see `src/escobio/paths.py`).

```
data/
├── raw/      exports of job advertisements and profiles          (confidential, never committed)
├── esco/     ESCO v1.2.1 CSV files                               (public, download below)
└── work/     everything the scripts write                        (created by the scripts)
```

## `esco/` – the ESCO taxonomy

Download the ESCO v1.2.1 classification in English as CSV from the
[ESCO portal](https://esco.ec.europa.eu/en/use-esco/download) and put these files here:

| File | Used for |
|---|---|
| `skills_en.csv` | skill labels, alternative labels and descriptions |
| `occupationSkillRelations_en.csv` | which skills ESCO links to each occupation |
| `broaderRelationsSkillPillar_en.csv` | the skill hierarchy (ESCO pairs, step 3) |

ESCO is published by the European Commission under the CC BY 4.0 licence.

## `raw/` – job advertisements and profiles

Both files are JSON lists of *occupation blocks*. Each block holds the records collected for one ESCO occupation:

```json
[
  {"occupation_id": "http://data.europa.eu/esco/occupation/…",
   "records": [ { … one advertisement or profile … }, … ]},
  …
]
```

**Job advertisements** – `raw/raw/healthcare_occupations_jobs_full.json`

| Field | Meaning |
|---|---|
| `source`, `source_id` | portal and its identifier of the advertisement (together they identify an ad) |
| `location_code` | country (ISO code or name) |
| `upload_date` | date of publication |
| `title`, `organization`, `description` | text of the advertisement |
| `occupations` | ESCO occupation URIs of the advertisement |
| `skills` | ESCO skill URIs (optional; the pipeline re-extracts them with ESCOX) |

**Professional profiles** – `raw/processed/*.json` (written by `scripts/1_data/collect_profiles.py`)

| Field | Meaning |
|---|---|
| `source`, `source_id` | identifier of the profile |
| `country` or `user_country` | country |
| `occupation`, `company`, `content` | job title, employer and free-text biography |
| `occupation_uris` | ESCO occupation URIs |
| `skills` | ESCO skill URIs listed in the profile |

Names, profile addresses and any predicted personal attributes (such as gender or ethnicity) are dropped when the
analysis set is built (`scripts/1_data/build_analysis_set.py`) and are never written to `work/`.

## `work/` – produced by the scripts

The main intermediate files, in the order they are created:

| Folder / file | Written by | Content |
|---|---|---|
| `analysis_set/demand_analysis.jsonl` | `build_analysis_set.py` | one deduplicated advertisement per line |
| `analysis_set/profiles_analysis.jsonl` | `build_analysis_set.py` | one healthcare profile per line |
| `analysis_set/*_scores.jsonl` | `extract_with_scores.py` | ESCOX skills with their similarity scores |
| `skills_vocabulary_demand.csv`, `skills_vocabulary_supply.csv` | `build_vocabularies.py` | the 501 demand and 401 supply skills |
| `esco_pairs/` | `build_esco_pairs.py` | synonym and relatedness pairs, split by skill |
| `esco_results/` | `evaluate_baselines.py` | encoder benchmark |
| `models/` | `finetune_encoder.py` | fine-tuned MiniLM models |
| `graph_results_occ/` | `build_skill_graph.py`, `gap_analysis.py`, `drift_eval.py`, `agent_live.py` | skill graph, gaps, drift evaluation, agent runs |
| `figures/` | `skill_map.py` and `scripts/6_figures/` | figures of the paper |
