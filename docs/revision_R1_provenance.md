# RCDome R1 Revision — Provenance

This document records the source code and data added during the Round 1 revision, what each item answers, and where it lives in the repository.

## 1. Evidence-first 22-rule classifier

Answers R1.C1, R1.C4, R1.C5, R1.C7, and R1.C11. The evidence-first adjudication was re-run with a twenty-two-rule rulebook whose sole arbiter is the verbatim source sentence.

- Prompt (tuned v6): `code/validation/evidence_first_22rule_prompt.md`
- Full-matrix runner: `code/validation/evidence_first_22rule_matrix_runner.py`
- Full-text reclassifier: `code/validation/evidence_first_fulltext_reclassify.py`
- Three-way comparison: `code/validation/evidence_first_threeway_comparison.py`
- Rule ablation (R1.B3): `code/validation/rule_ablation.py`

## 2. NCCD 392-pair golden benchmark

Answers R1.C1, R1.C2, R1.D1, and R1.B4. The independent golden set was built from the Nomenclature Committee on Cell Death 2018 committee consensus, 201 positives and 191 form-mismatch negatives, never used for model or prompt selection.

- Golden set builder: `code/benchmarks/golden_392_nccd/build_golden_392.py`
- Golden benchmark runner: `code/benchmarks/golden_392_nccd/run_golden_392.py`
- NCCD benchmark: `code/benchmarks/golden_392_nccd/run_nccd_benchmark.py`
- Entity benchmark: `code/benchmarks/golden_392_nccd/run_nccd_entity_benchmark.py`
- Profile sweeps: `code/benchmarks/golden_392_nccd/sweep_*.py`
- Baselines: `code/benchmarks/golden_392_nccd/run_baselines.py`

## 3. External consistency validation (GO and RCDdb)

Answers R1.C10. The evidence-first labels were checked against GO direct-experimental annotations and the PMID-backed RCDdb subset.

- Runner: `code/benchmarks/external_consistency/run_go_rcddb.py`

## 4. Digital Molecular RCD Board benchmark

Documents Supplementary Note S6 and the full statistical board benchmark.

- Canonical audit: `code/benchmarks/board/audit_canonical.py`
- Board benchmark: `code/benchmarks/board/run_board_benchmark.py`
- Q&A benchmark: `code/benchmarks/board/run_qa_benchmark.py`
- Smoke test: `code/benchmarks/board/smoke_test.py`

## 5. Figures

Answers R1.B1 and R1.H3.

- Revised Figure 1 (six phases, 108 columns): `code/figure_code/make_figure1_flowchart_revised.R`
- Figure 4 regeneration: `code/figure_code/make_figure4_regenerate.py`
- Supplementary Figure S2 regeneration: `code/figure_code/make_figureS2_regenerate.py`

## 6. Data outputs

- V028 matrix: `data/unified_gene_rcd_matrix_V028.rds` and `.csv`
- Dataset S1: `data/Dataset_S1.csv` and `.rds`
- Discrepancy frames: `data/adjudication/disc_df.rds` and `disc_html.rds`
- Golden set: `results/revision_R1/golden_392_nccd.csv`
- Per-layer table: `results/revision_R1/per_layer_performance.csv`
- GO/RCDdb results: `results/revision_R1/go_rcddb_consistency.csv`

## 7. Key numbers

The headline evidence-first result is 3,500 of 21,568 unique pairs mechanistically involved, 16.2 percent, with 139 executors, 3,352 regulators, and 76 markers. The golden benchmark reaches recall 80.1 percent, specificity 95.8 percent, precision 95.3 percent, F1 87.0 percent, agreement 87.8 percent, and Cohen's kappa 0.756, 95 percent CI 0.69 to 0.82.
