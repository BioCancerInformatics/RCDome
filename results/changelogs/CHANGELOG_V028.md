# RCDome — CHANGELOG V028

Version V028 corresponds to the Round 1 revision of the RCDome manuscript and app.

## Evidence-first adjudication re-run (22 rules)

The evidence-first adjudication was re-run with a twenty-two-rule rulebook whose sole arbiter is the verbatim source sentence. The final matrix resolves 3,500 of 21,568 unique gene-RCD pairs as mechanistically involved, 16.2 percent, with 139 executors, 3,352 regulators, and 76 markers.

## Matrix V028

The matrix expanded from 100 to 108 columns, adding final_mechanistic_v22, final_role_v22, final_direction_v22, decision_status_v22, deciding_evidence_v22, reason_v22, verbatim_ok, and final_verdict_v22. The old ten-rule columns are retained for provenance only and are never shown to users.

## Independent golden benchmark

A 392-pair NCCD 2018 golden set was built with 201 committee-named positives and 191 form-mismatch negatives, never used for model or prompt selection. The evidence-first adjudication reaches recall 80.1 percent, specificity 95.8 percent, precision 95.3 percent, F1 87.0 percent, agreement 87.8 percent, and Cohen's kappa 0.756.

## External consistency validation

The evidence-first labels were checked against GO direct-experimental annotations and the PMID-backed RCDdb subset, reaching recall 41.7 percent with zero false positives.

## App

The app reads the V028 matrix and the v22 columns throughout, the Gene Catalog Death core filters to 139 executors, the 53 cartoons carry the AI-generated badge, and the RCD Entity Deep Dive module carries the AI-generated provenance note. The Board benchmark was extended to the full statistical run with fact-stability and governance rates.

## Repository

The R1 revision source code was merged into the topical folders, code/validation for the 22-rule classifier, code/benchmarks for the golden benchmark and the board, and code/figure_code for the revised figure generators. The manuscript files were purged from the public repository. The mirror manifest was regenerated for the V028 snapshot.
