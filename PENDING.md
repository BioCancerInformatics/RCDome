# Pending Items — RCDome

**Updated:** 2026-12-13
**Purpose:** Consolidated log of deferred/pending work items. Nothing here is forgotten; each item has a trigger or target date.

## UX / app

| # | Item | Status | Trigger / target |
|---|---|---|---|
| U1 | Server-side selectize for large catalog dropdowns (performance; kills "large options" warnings) | **rejected — leave as-is (warning is server-log only, no user impact, no feature loss)** | — |
| U2 | Accessibility pass (keyboard tooltips + contrast `#a8a29e`) | **deferred indefinitely** | — |
| U3 | Full mobile/responsive pass | **deferred indefinitely** | — |

## Anti-abuse / security

| # | Item | Status | Trigger / target |
|---|---|---|---|
| S1 | Phase 2 anti-bot enforcement (signals, tiers, budget gate, unblock) | deferred | ~mid-February 2027 (4 weeks post-publication data) |

## Data / analysis

| # | Item | Status | Trigger / target |
|---|---|---|---|
| D1 | Q&A matcher alias resolution (currently exact HUGO symbols only) — reuse the search alias map | **closed — implemented and verified (MTABC3 → ABCB6)** | — |
| D2 | Table S20: decide whether to report distinct 4-tuple count vs row count (287 exact-duplicate rows) | **closed — post-submission dedup to 2,875 distinct (original submitted files retain 3,162)** | — |
| D3 | DeepSeek/cost sub-audits (deterministic wording vs Thinking Mode temperature; per-model/per-step token/cost discrimination) | **closed — optional/not required (G1 already satisfied by the LLM step settings table)** | — |

## Scout / discovery

| # | Item | Status | Trigger / target |
|---|---|---|---|
| SC1 | **Replace the Scout's original 22-rule v2 runner** (`EVIDENCE_FIRST_RULEBOOK_v2.md`) **with the tuned evidence-first 22-rule runner from the amended V028 manuscript** — required so the Scout's association phase matches the manuscript (3,500 YES / 139 executors / 3,352 regulators / κ 0.756) | pending — design in progress | when Scout Co-Scientist development begins |
| SC2 | Develop the tuned 22-rule runner into the **Evolution agent** (rule mutation + golden-pair benchmark + overfitting guard) | design-only — no code | after SC1, per `RCDome Scout/CoScout_Design/RCDome_CoScout_Design.md` |

## Cross-cutting engineering contract

- **Propagation contract:** any fix that applies to multiple modules (e.g., permissive
  alias resolution, canonical/non-canonical RCD forms, gene aliases) MUST be propagated
  to **all** affected modules in the same change — never left partially applied.
  Audit checklist: global search, Board, Gene Catalog, Network, Discrepancy, RCD
  entities (Deep Dive), RCD grid, OD Comparator, Board Q&A gene matcher.

## Manuscript / publication

| # | Item | Status | Trigger / target |
|---|---|---|---|
| M1 | Manuscript em-dash revisions (paragraphs 199, 251, 286, 398) | **closed — already applied before resubmission (superseded)** | — |
| M2 | The four R2 cross-reference sections (vague) | **deferred — revisit after manuscript publication (3–6 months)** | manuscript publication |
| M3 | Replace English email in `R1 submission folder` with Portuguese v2 email | **closed — resubmission already done, not needed** | — |

## Distribution / release

| # | Item | Status | Trigger / target |
|---|---|---|---|
| R1 | Regenerate distribution ZIP to bundle latest app fixes | **closed — regenerated 2026-12-13 (761 files, 907.3 MB)** | — |
| R2 | v2.0 re-tag/re-archive (Zenodo archive predates recent app changes) | **deferred — next release update in 3–6 months** | — |
