# RCDome — Project-wide code catalog (V028)

Functional analysis source code, grouped by folder under `code/`. The superseded V027 pipeline and all development history are archived in git history and in the local HISTORICAL_ARCHIVE.

## adjudication/

Ontology adjudication and discrepancy precompute scripts: `adjudication_53.py`, `append_pmids_to_references.py`, `fix_vcd_rds.R`, `precompute_disc_html.R`.

## benchmarks/

Final benchmark scripts: `cot_benchmark_v11.py`, `consensus_benchmark_v7_neutral_query.py`, `golden_392_nccd/`, `board/`, `external_consistency/`, and the held-out, reference-discipline, and context-fidelity benchmarks.

## classification/

Stage-2 classification scripts: `stage2_classify.py`, `stage2_pass2.py`, `stage2_pass3_semantic.py`, `phase2ad_mini_2pairs.py`.

## extraction/

The compilation and merge pipeline: channel A (Rodrigues 2025), channel B (12 databases), channel C (evidence tier + Europe PMC recovery), channel E (Elicit), the merge engine, the governance theme synthesis, Phase 2B RAG, and Phase 3B reintegration. See `code/extraction/README.md`.

## figure_code/

Final figure generation scripts for Figures 1, 2, and 4 and Supplementary Figure S2.

## validation/

Final 22-rule evidence-first adjudication (`evidence_first_22rule_matrix_runner.py`, `evidence_first_22rule_prompt.md`), the final chain-of-thought run (`deepseek_cot_v11_full.py`), the Consensus run (`consensus_cot_full.py`), and the rule-ablation script.
