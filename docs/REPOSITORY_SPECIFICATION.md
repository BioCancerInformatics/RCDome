# RCDome — GitHub Repository Specification

## Purpose

This repository is the functional, reproducible artifact of the RCDome study as submitted after the Round 1 and Round 2 revisions. It exists so that an independent researcher can clone it, run the analysis pipeline, and run the RCDome Shiny application locally.

This repository is a registry, not a cemetery. It carries no development history. The complete historical provenance lives in the local project folders, primarily `HISTORICAL_ARCHIVE`, and in the git commit history.

## The distinction

| Location | Role | Contents |
|---|---|---|
| GitHub repository | Functional registry | Truth files, final source code, final data, final results, final figures, governance contracts |
| Local project folders | Historical archive | Dated audits, traceability logs, internal emails, intermediate versions, abandoned features, development scaffolding, secrets |

## Must contain

### app/
The complete Shiny application, installable and runnable locally.

- `global.R`, `server.R`, `ui.R`, `run.R`
- `modules/` (all twelve module files)
- `R/` (all helper files)
- `www/` (web assets, media, prompts, infographic, cite files)
- `data/` (the truth matrix V028 RDS and CSV, the 53-entity decoder CSV, the adjudication frames, the discovery, about, omic, and discrepancy data, and the lookup files the modules reference)
- `board/` (the Board benchmark scripts and reports)

The app data contains only what the running app loads. Abandoned features and unused duplicate files are excluded.

### code/
The final analysis source code, grouped into six folders.

- `extraction/` — the final compilation and merge pipeline (channels A, B, C, E, merge engine, governance synthesis, Phase 2B RAG, Phase 3B reintegration)
- `validation/` — the final 22-rule evidence-first adjudication and the final CoT and Consensus runs
- `benchmarks/` — the final benchmark scripts only (CoT v11, Consensus v7, golden 392 NCCD, board, external consistency, held-out, reference discipline, context fidelity)
- `classification/` — the stage-2 classification scripts
- `adjudication/` — the ontology adjudication and discrepancy precompute scripts
- `figure_code/` — the final figure generation scripts

Intermediate versions (v1 through v10, v2 through v6), audit scripts, manuscript manipulation scripts, and development scaffolding are excluded.

### data/
The five reference data files: the 53-entity decoder CSV and XLSX, the MSigDB manual curation workbook, the NCCD 2018 definitions, and the PMID title lookup.

### results/
- `revision_R1/` — the R1 provenance and result files referenced in the response letters
- `changelogs/CHANGELOG.md` — the single unversioned changelog

### docs/
- The governance contracts: `RCDome_Code_Amendment_Contract.md`, `RCDome_Traceability_Contract.md`, `GOVERNANCE_the_highlander_rule_2026-10-27.md`
- `README_DISTRIBUTION.md`
- `revision_R1_provenance.md`
- `REPOSITORY_SPECIFICATION.md` (this file)
- `figures/` — the eight final A4 figures only (Figures 1 through 5 and S1 through S3, in PDF, PNG, and TIFF)

### media/
`NotebookLM_prompts/` — the four final V028 prompts.

### tests/
The three functional tests: `test_benchmark_scoring.py`, `test_governance_rules.py`, `test_mechanistic_class.py`.

### Root
`README.md`, `LICENSE`, `.env.example`, `.gitignore`, `.github/workflows/ci.yml`, `mirror_manifest.txt`.

## Must not contain

- Internal co-author emails or correspondence
- Dated audit, traceability, decision, deferral, pending, or procedure logs
- Intermediate script versions superseded by a final version
- Abandoned features, such as the RCD entity videos
- Development scaffolding: audit scripts, manuscript manipulation scripts, capture tools, one-off scripts
- Duplicate copies of files that already exist in `data/` or another canonical location
- Secrets: `.env`, `.Renviron`, `email_creds.txt`, or any hardcoded API key
- Runtime artifacts: `__pycache__`, `.pyc`, `.log`, `.Rhistory`, `_progress.json`, `.tmp`

## Verification

Before any release, the working tree is verified file by file against this specification. Every kept file must be referenced by the app or the pipeline or be a documented deliverable. Every excluded file must remain recoverable from git history and the local `HISTORICAL_ARCHIVE`.

The mirror manifest, `mirror_manifest.txt`, records the SHA-256 and size of every tracked file at release time.
