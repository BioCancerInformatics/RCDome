# R1.D1 — Cohen's kappa estimation provenance

**Purpose.** Record exactly how the independent Cohen's kappa reported in R1.D1 was estimated, so the figure is traceable and reproducible.

## Data source
- File: `golden_benchmark/_work_R1_C1_golden_392_tuned_v6_results.csv`
- Rows: 392 unique gene-RCD pairs (201 POSITIVE + 191 NEGATIVE), deduplicated, no duplicates.
- Columns: `gene`, `form`, `true_label` (NCCD 2018 committee label), `mech` (evidence-first adjudication), `role`, `direction`.

## Binarization rule
- Rater 1 (independent NCCD committee): `true_label` POSITIVE = mechanistically involved, NEGATIVE = not.
- Rater 2 (evidence-first adjudication): `mech` YES = mechanistically involved; NO and OUT_OF_CONTEXT = not mechanistically involved.
- Justification for treating OUT_OF_CONTEXT as not involved: OUT_OF_CONTEXT means the verbatim evidence was judged out of context for the queried form, so it does not support a mechanistic claim for that form in a binary benchmark.

## Contingency table
| | NCCD POSITIVE | NCCD NEGATIVE |
|---|---|---|
| Evidence YES | TP = 161 | FP = 8 |
| Evidence non-YES | FN = 40 | TN = 183 |

n = 392.

## Agreement statistics
- Observed agreement Po = (161 + 183) / 392 = 0.87755 = 87.76%.
- Chance agreement Pe = p1_pos * p2_pos + p1_neg * p2_neg, where p1_pos = 201/392, p2_pos = 169/392, giving Pe = 0.49824 = 49.82%.
- Cohen's kappa = (Po - Pe) / (1 - Pe) = 0.75596, rounded 0.756.

## Uncertainty
- Analytic SE(kappa) = 0.0330, 95% CI = [0.6913, 0.8206].
- Bootstrap 95% CI (20,000 resamples, seed 42) = [0.6901, 0.8171].
- Reported in the response as kappa 0.756, 95% CI 0.69 to 0.82.

## Interpretation
- Landis and Koch scale: 0.61-0.80 = substantial agreement; 0.756 falls in this band.
- This is a genuine independent-rater reliability measure, the evidence-first adjudication against the NCCD 2018 committee of 169 specialists, not a same-team acceptance rate.

## Consistency check
The same binarization reproduces the C1 benchmark exactly: recall 0.8010 (80.1%), specificity 0.9581 (95.8%), precision 0.9527 (95.3%), false-positive rate 0.0419 (4.2%), F1 0.8703 (87.0%).
