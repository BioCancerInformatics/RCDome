# RCDome Application — Exhaustive V027 / V028 and 10-rule / 22-rule Source Audit

## Audit criteria

A violation is defined as any application source file that either:

1. References the V027 matrix (`unified_gene_rcd_matrix_V027` or `V027`) as a runtime data source, or
2. Reads the old ten-rule evidence-first columns `final_role`, `final_direction`, `final_mechanistic`, `final_verdict`, `deciding_evidence`, or `decision_status` without the `_v22` suffix, where the intended semantics are the twenty-two-rule evidence-first result.

Historical changelogs and provenance attributions are not violations, because they do not feed runtime data.

## Scan method

Every file under the distribution with an extension .R, .py, .html, .md, .txt, .json, .yml, .sh, or .bat was scanned line by line with regular expressions for `V027` and for each old ten-rule column name followed by a negative lookahead for `_v22`. The scan is file based, not memory based.

## Result

Total raw hits: 37. After classification, the number of functional violations is 0.

### Hits classified as historical or provenance (not violations)

- `CHANGELOG_V027.md`: 28 `V027` references and 2 old-column references. This is the historical V027 changelog and does not feed the running app.
- `README_DISTRIBUTION.md`: 1 `V027` reference, the phrase "Victor V027 auditoria", a provenance attribution for the adjudication origin.

### Hits classified as false positives (not violations)

- `modules/mod_discrepancy.R:189`, `R/disc_html_build.R:150,169,175`: 4 references to `decision_status` and `deciding_evidence`. These are the discrepancy frame's own column names. That frame, `data/adjudication/disc_df.rds`, was regenerated with the v22 values from `decision_status_v22` and `deciding_evidence_v22`. Verified directly: its `decision_status` column holds v22 values (REJECTED, ACCEPTED, RULED, NO_EVIDENCE, and the rest), and its `deciding_evidence` column holds 7,905 non-empty verbatim sentences.

### Positive verification: files that consume the v22 columns

Nine functional files read the twenty-two-rule columns:

- global.R (matrix loader)
- server.R (board payload)
- modules/mod_gene_catalog.R
- modules/mod_network.R
- modules/mod_board.R
- modules/mod_board_qa.R
- board/audit_canonical.py
- board/run_board_benchmark.py
- generate_detail_page.py

## Verdict

Every functional application component reads the authoritative V028 matrix and the v22 evidence-first columns. No functional component references the V027 matrix or the old ten-rule evidence-first columns. The only remaining V027 references are the historical changelog and a provenance attribution, neither of which affects runtime data.
