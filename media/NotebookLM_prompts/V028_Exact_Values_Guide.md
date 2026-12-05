# RCDome V028 — Exact Values Guide (fixed, for NotebookLM generation)

Every value below is FIXED and must be printed EXACTLY as written. Do not recompute, round, reorder, substitute, or approximate any of them.

## Structure

- 22,473 association rows.
- 21,568 unique gene-RCD pairs.
- 9,265 HGNC-validated human genes.
- 53 canonicalized RCD-related entities.
- 20 public databases and resources.

## Evidence-first adjudication (21,568 unique gene-RCD pairs)

- 3,500 mechanistically involved (16.2%).
- 17,276 not mechanistically involved (80.1%).
- 729 out of context (3.4%).

## Role distribution (3,567 role-resolved pairs)

- 139 executors (3.9%).
- 3,352 regulators (94.0%).
- 76 markers (2.1%).
- 17,939 unresolved role.

## Seven-class mechanistic criterion (22,473 rows)

- INSUFFICIENT_DATA: 9,019 rows (40.1%).
- CONTEXT_GAP: 6,170 rows (27.5%).
- MECHANISTIC: 3,063 rows (13.6%).
- CO_OCCURRENCE: 2,416 rows (10.8%).
- LITERATURE_GAP: 1,519 rows (6.8%).
- DATABASE_ONLY: 286 rows (1.3%).

## Five-level ontology (53 entities)

- 19 L1 bona fide modalities.
- 7 L2 mechanistic subtypes.
- 2 L3 initiating triggers.
- 13 L4 contextual programs.
- 12 L5 umbrella concepts.

## 392-pair NCCD golden benchmark

- 201 committee-named positives.
- 191 form-mismatch negatives.
- recall 80.1%, specificity 95.8%, precision 95.3%, F1 87.0%, agreement 87.8%, Cohen's kappa 0.756.

## Protections

1. Print every value exactly. Never write 138 for 139, 3,062 for 3,063, or 56.8 for 94.0.
2. Never recompute a percentage from a count, and never recompute a count from a percentage. Use the paired count and percentage exactly as given.
3. Never round 3.9% to 4%, 94.0% to 94%, or 2.1% to 2%. Keep the decimals.
4. Keep every denominator with its value. Do not mix the 21,568-pair denominator with the 3,567 role-resolved denominator or the 22,473-row denominator.
5. If a value is not in this list, write "not established" rather than inventing one.
6. If the layout cannot fit a value, omit it entirely rather than altering its digits.
