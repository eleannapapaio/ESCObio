<p align="center"><img src="assets/graphical_abstract.jpg" alt="ESCOBio graphical abstract" width="100%"></p>

<h1 align="center">ESCOBio</h1>

<p align="center"><b>An AI agent for skill gap analysis and real-time monitoring of skill demand in the healthcare workforce</b></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-blue.svg" alt="MIT licence"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-blue.svg" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/ESCO-v1.2.1-2fbf9a.svg" alt="ESCO v1.2.1">
</p>

This repository contains the code of **ESCOBio**, the framework presented in the paper *ESCOBio: An AI agent for
skill gap analysis and real-time monitoring of skill demand in the healthcare workforce* (Papaioannou, Kavargyris and
Angelis). ESCOBio compares the skills that employers ask for in online job advertisements with the skills that
professionals report in their profiles, at the level of individual skills of the EU's
[ESCO](https://esco.ec.europa.eu) taxonomy. It finds the skills that are demanded but not visible in the workforce,
and an agent then follows the demand for them as new advertisements arrive.

> **Data.** The job advertisements and profiles of the study are confidential and are **not** included. The code
> runs on any data with the same structure; see [`data/README.md`](data/README.md).

## How it works

```mermaid
flowchart LR
    A[Job advertisements<br/>and profiles] --> B[ESCOX<br/>skill extraction]
    B --> C[Sentence encoder<br/>fine-tuned on ESCO]
    C --> D[Demand-supply<br/>skill graph]
    D --> E[Manual review<br/>of the gaps]
    E --> F[Agent: sliding window<br/>and alert rule]
    F -->|alert with gap status| G[Planners and<br/>educators]
```

The pipeline answers the three research questions of the paper:

| | Question | Where |
|---|---|---|
| **RQ1** | Does fine-tuning a sentence encoder on ESCO improve skill matching compared with off-the-shelf encoders? | `scripts/3_encoders` |
| **RQ2** | Which healthcare skills are demanded by employers but not visible in candidate profiles? | `scripts/4_skill_graph` |
| **RQ3** | Can the changes in demand for these skills be detected as new advertisements arrive? | `scripts/5_agent` |

## Repository structure

```
escobio/
├── src/escobio/              shared code
│   ├── paths.py              where data are read and written (data/ or $ESCOBIO_DATA)
│   └── healthcare_vocabulary.py   the 106 healthcare occupations and 868 healthcare skills of ESCO
├── scripts/
│   ├── 1_data/               collect profiles, build the analysis set, descriptive statistics
│   ├── 2_skill_extraction/   ESCOX extraction, threshold, vocabularies, extraction quality
│   ├── 3_encoders/           ESCO pairs, encoder benchmark, fine-tuning                (RQ1)
│   ├── 4_skill_graph/        skill graph, choice of tau, gaps, themes                  (RQ2)
│   ├── 5_agent/              the agent, drift evaluation, synthetic postings, live runs (RQ3)
│   └── 6_figures/            figures of the paper
├── data/README.md            the data folder and the expected input format
├── requirements.txt
├── pyproject.toml
├── CITATION.cff
└── LICENSE
```

Every script starts with a short header (what it does, which section of the paper it belongs to) and a docstring
with its inputs, outputs and the command to run it. All scripts are run from the repository root.

## Installation

```bash
git clone https://github.com/<your-account>/escobio.git
cd escobio
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .                                        # makes src/escobio importable by the scripts
```

Then download the ESCO v1.2.1 CSV files into `data/esco/` and place your own data in `data/raw/`
(see [`data/README.md`](data/README.md)).

## Running the pipeline

The steps follow the sections of the paper. Each command writes into `data/work/`.

### 1. Data (Section 3.1)

| Script | What it does |
|---|---|
| `collect_profiles.py` | downloads healthcare profiles from the SKILLAB tracker (restricted access; credentials from environment variables) |
| `balance_profiles.py` | selects the profiles kept for the study |
| `build_analysis_set.py` | deduplicates the advertisements, filters the profiles, drops personal fields, writes the analysis set |
| `merge_profile_skills.py` | adds the skills ESCOX finds in profile text to the skills listed in the profile |
| `data_stats.py`, `health_share.py` | the descriptive statistics of Table 2 |

```bash
python scripts/1_data/build_analysis_set.py
python scripts/1_data/merge_profile_skills.py
python scripts/1_data/data_stats.py --demand data/work/analysis_set/demand_analysis.jsonl \
       --supply data/work/analysis_set/profiles_merged_t0.60.jsonl --occ-field occupation_blocks
```

### 2. Skill extraction (Section 3.2)

| Script | What it does |
|---|---|
| `extract_with_scores.py` | runs [ESCOX](https://github.com/KonstantinosPetrakis/esco-skill-extractor) once and stores the score of every skill |
| `apply_threshold.py` | applies the threshold of 0.6 to the stored scores |
| `escox_threshold_sweep.py`, `escox_quality.py` | the threshold check: ESCOX at 0.4–0.7, compared with the skills ESCO lists for each occupation |
| `build_vocabularies.py` | the demand and supply vocabularies of healthcare skills (501 and 401 skills) |
| `make_annotation_sheet.py`, `match_esco_labels.py`, `annotation_results.py` | manual check of the extraction precision |
| `ppi_sample.py`, `ppi_estimate.py` | manual check of how often ESCOX finds the most demanded gap skills |

```bash
python scripts/2_skill_extraction/extract_with_scores.py --kind profiles
python scripts/2_skill_extraction/extract_with_scores.py --kind ads
python scripts/2_skill_extraction/apply_threshold.py --threshold 0.6
python scripts/2_skill_extraction/build_vocabularies.py --rule occupations      # 501 demand, 401 supply skills
```

### 3. Skill matching with sentence encoders – RQ1 (Sections 3.3, 4.1)

| Script | What it does |
|---|---|
| `build_esco_pairs.py` | synonym and relatedness pairs from ESCO, with train/dev/test split by skill |
| `evaluate_baselines.py` | BM25 and six off-the-shelf encoders: hit@k, MRR, average precision |
| `finetune_encoder.py` | fine-tunes all-MiniLM-L6-v2 on ESCO synonyms (and, optionally, relatedness) |

```bash
python scripts/3_encoders/build_esco_pairs.py
python scripts/3_encoders/evaluate_baselines.py
python scripts/3_encoders/finetune_encoder.py --no-related --seed 13     # synonyms only
python scripts/3_encoders/finetune_encoder.py --seed 13                  # synonyms + relatedness
python scripts/6_figures/plot_embedding_panels.py                        # Figure 2
```

The paper repeats each fine-tuning with seeds 13, 14 and 15 and reports the mean and standard deviation.

### 4. Skill gaps – RQ2 (Sections 3.4, 3.5, 4.2)

| Script | What it does |
|---|---|
| `build_skill_graph.py` | the demand–supply skill graph (τ = 0.75, encoder fine-tuned on synonyms) and the annotation sheet |
| `analyze_annotation.py`, `tau_for_model.py` | precision of each method on the judged pairs (Table 3) and the choice of τ |
| `gap_analysis.py` | ranks the candidate gaps and applies the manual review (Table 5) |
| `skill_map.py` | groups the 501 demand skills into themes and draws the skill map (Figure 3, Table 4) |

```bash
python scripts/4_skill_graph/build_skill_graph.py \
       --demand data/work/skills_vocabulary_demand.csv --supply data/work/skills_vocabulary_supply.csv \
       --model-full data/work/models/minilm_ft_s13 --model-syn data/work/models/minilm_ft_syn_s13 \
       --graph-model syn --n-annotate 100 --out-dir data/work/graph_results_occ
python scripts/4_skill_graph/analyze_annotation.py --dir data/work/graph_results_occ     # after judging the sheet: Table 3
python scripts/4_skill_graph/gap_analysis.py --dir data/work/graph_results_occ \
       --reviewed data/work/graph_results_occ/gap_ranking_reviewed.csv
python scripts/4_skill_graph/skill_map.py --cluster-encoder data/work/models/minilm_ft_s13 \
       --gap-review data/work/graph_results_occ/gap_ranking_reviewed.csv \
       --k 3 --names "clinical knowledge;patient care tasks;organisational and transversal skills"
```

`gap_ranking_reviewed.csv` is `gap_ranking.csv` with one column added by the reviewer: `covered` = 1 if the same
skill was found in the profiles under another label, 0 if the gap is confirmed.

### 5. Monitoring demand – RQ3 (Sections 3.6, 4.3)

| Script | What it does |
|---|---|
| `drift_agent.py` | the agent: sliding window of 500 advertisements, alert rule, gap status of each alert, saved state |
| `count_dated_ads.py`, `period_source_mix.py` | choice of the baseline and test periods of each stream |
| `drift_eval.py` | injects increases into real streams and compares the rule with CUSUM, Kleinberg bursts, a count test and ADWIN |
| `make_synthetic_postings.py` | synthetic postings with a known increase and a skill that is new to the vocabulary |
| `agent_live.py` | runs the agent on a stream with live ESCOX extraction and measures the time per advertisement |

```bash
python scripts/5_agent/drift_eval.py --jsonl data/work/analysis_set/demand_analysis.jsonl \
       --vocab data/work/skills_vocabulary_demand.csv --out data/work/graph_results_occ/drift_v3 --sensitivity
python scripts/5_agent/drift_eval.py --jsonl data/work/analysis_set/demand_analysis.jsonl \
       --vocab data/work/skills_vocabulary_demand.csv --out data/work/graph_results_occ/drift_gaps_v3 \
       --gaps data/work/graph_results_occ/gap_ranking_reviewed.csv --confirmed-only
python scripts/6_figures/plot_drift_grid.py --all-dir data/work/graph_results_occ/drift_v3 \
       --gaps-dir data/work/graph_results_occ/drift_gaps_v3 --out data/work/figures/fig_drift_grid   # Figure 4
```

The agent itself has no language model inside: its decisions come from a transparent rule, so every alert can be
traced back to the advertisements behind it.

## Example output

The numbers below are aggregated results reported in the paper; they show what the pipeline produces.

**Data.** 188,427 deduplicated healthcare job advertisements and 18,323 professional profiles from Germany, France,
Sweden, the Netherlands, Spain and Greece (August 2024 – April 2026).

**Skill graph.** Of the 501 healthcare skills demanded in the advertisements, 257 have an identical skill in the
profiles, 26 a closely related one, and 218 none. A manual review confirmed 165 of these 218 gaps.

**Most demanded confirmed gaps**

| Skill | Ads | % of ads |
|---|---:|---:|
| provide basic support to patients | 14,715 | 7.8 |
| distribute meals to patients | 11,685 | 6.2 |
| implement fundamentals of nursing | 2,890 | 1.5 |
| assist the dentist during the dental treatment procedure | 2,735 | 1.5 |
| take referred patients | 2,443 | 1.3 |

**Encoders.** all-MiniLM-L6-v2 reaches a synonym hit@1 of 0.866 on ESCO; fine-tuning on ESCO synonyms raises it to
0.901.

**Agent.** At the same alert rate as standard change detectors, the rule detects 54.6% of threefold increases across
all skills (89.7% for frequently mentioned skills). With live skill extraction, the agent handles six to eight
advertisements per second.

## Citation

If you use this code, please cite the paper (GitHub's *Cite this repository* button gives the same reference):

```bibtex
@article{papaioannou_escobio,
  title   = {ESCOBio: An AI agent for skill gap analysis and real-time monitoring of skill demand
             in the healthcare workforce},
  author  = {Papaioannou, Eleanna and Kavargyris, Dimitrios Christos and Angelis, Lefteris},
  note    = {Submitted}
}
```

## Licence

The code is released under the [MIT licence](LICENSE). ESCO is © European Union, licensed under CC BY 4.0.

## Contact

Eleanna Papaioannou, School of Informatics, Aristotle University of Thessaloniki – epapaib@csd.auth.gr
