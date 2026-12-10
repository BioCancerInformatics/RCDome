# Legacy V026 / V027 scripts (archived, not part of the running app)

These scripts read the superseded `unified_gene_rcd_matrix_V026.csv/.rds` or
belong to the V027-era pipeline. They are kept for provenance only and are not
part of the V028 application. The active V028 pipeline lives in `code/`,
`app/`, and the `RCDome_distribution` working tree.

| File | Why it is archived |
|---|---|
| `adjudication/adjudication_53.py` | Reads the V026 matrix; superseded by the V028 22-rule adjudication. |
| `adjudication/fix_vcd_rds.R` | Repairs V026 RDS files; superseded. |
| `benchmarks/benchmark_heldout_20260919.R` | Reads the V026 matrix; superseded. |
| `benchmarks/benchmark_reference_discipline.R` | Reads the V026 matrix; superseded. |
| `benchmarks/benchmark_t06_context_fidelity.R` | Reads the V026 matrix; superseded. |

The remaining V027-era history is preserved in the git history and in the
local `HISTORICAL_ARCHIVE` (not committed to this repository).
