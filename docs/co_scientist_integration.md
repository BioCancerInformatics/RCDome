# RCDome × Co-Scientist — Integration Blueprint

Design for importing Google DeepMind Co-Scientist-style multi-agent features into
RCDome's **evidence-first 22-rule adjudication** and the **RCDome Scout**
(discovery/novelty) layer.

Status: **conceptual blueprint** (no code). Co-Scientist blog:
https://deepmind.google/blog/co-scientist-a-multi-agent-ai-partner-to-accelerate-research/

## The three additions

### 1. Tournament Ranking (replaces single-model arbitration)

**Today:** each of the 7,905 Discrepancy-Radar disagreements gets **one GPT-4o vote**
plus two curator votes, then the evidence-first rules resolve the verdict.

**Proposal:** replace the single GPT-4o vote with a **pairwise "idea tournament"** —
several reviewer personas debate each (role, direction, mechanistic) candidate and
an **Elo rating** emerges from pairwise comparisons. The tournament verdict feeds the
evidence-first rules exactly as the GPT-4o vote does today.

**Benefit:** reproducible, less single-model-dependent arbitration; a defensible
confidence score (Elo) instead of a single point vote.

### 2. Rule Evolution (benchmarked 22-rule variants)

**Today:** the 22-rule rulebook is fixed; C1 measured it once (recall 80.1%,
specificity 95.8%, precision 95.3%, F1 87.0%, κ 0.756 on 392 golden pairs).

**Proposal:** an **Evolution agent** proposes rulebook variants (e.g., relax the
causal gate, reweight source-selection rules, add identity-rule refinements), and
each variant is scored against the same 392 golden pairs. Only variants that improve
recall/specificity/F1/κ are retained.

**Benefit:** the rulebook becomes a *benchmarked, self-improving* instrument; every
change is traceable to a golden-pair delta.

### 3. Proximity / Novelty (per-pair literature novelty)

**Today:** the RCDome Scout computes discovery/novelty flags on its own schedule.

**Proposal:** a **Proximity agent** scores every gene–RCD pair for how well it is
already covered in the literature (mapping/clustering against PubMed/NCCD/DecodeR
references). The score feeds the Scout's discovery matrix and the manuscript's
"unproven genes" narrative.

**Benefit:** a continuous, defensible novelty score per pair rather than a binary
flag.

## Governance guard (non-negotiable)

Co-Scientist is a **hypothesis-discovery** engine; RCDome is a **verification**
engine. Therefore:

- Generation/Evolution outputs live only in the labeled **"Hypothesis:" (P4)** layer.
- The **database evidence-first verdicts are never rewritten** by an agent.
- The 22-rule causal gate, provenance chain, and PMID discipline remain the source of
  truth.

## Architecture

```mermaid
flowchart TB
    subgraph INPUT["Inputs"]
        PAIRS["22,473 gene–RCD pairs"]
        ENT["53 canonical entities"]
        GOLD["392 golden pairs (NCCD)"]
    end

    subgraph EXIST["Existing evidence-first pipeline (unchanged core)"]
        RULES["22-rule rulebook<br/>source → identity → causal gate → role → direction"]
        CHANNELS["Channels: DeepSeek CoT · Consensus · Elicit"]
        VERDICT["Evidence-first verdict<br/>final_role_v22 · final_direction_v22 · final_mechanistic_v22"]
    end

    subgraph COSCI["Co-Scientist-inspired additions"]
        TOURN["Tournament Ranking agent<br/>pairwise Elo + simulated debates"]
        EVO["Rule Evolution agent<br/>22-rule variants → golden-pair benchmark"]
        PROX["Proximity / Novelty agent<br/>literature coverage score per pair"]
        META["Meta-review agent<br/>synthesis of debates"]
    end

    subgraph GUARD["Governance guard"]
        HYP["Labeled Hypothesis: layer (P4)<br/>never contaminates verdicts"]
    end

    INPUT --> EXIST
    GOLD --> EVO
    RULES <-->|"only golden-improving variants"| EVO
    CHANNELS --> TOURN
    TOURN --> VERDICT
    PROX --> PAIRS
    TOURN --> META
    EVO --> META
    PROX --> META
    META --> HYP

    VERDICT --> DB["Database: evidence-first verdicts (immutable)"]
    HYP --> PROPOSAL["Research proposal / hypothesis report (new)"]
    PROX --> SCOUT["RCDome Scout discovery matrix (enhanced novelty)"]
```

## Where each piece lives

| Piece | Location | Note |
|---|---|---|
| Tournament Ranking | `code/adjudication/` (new) | replaces GPT-4o vote in `precompute_disc_*` |
| Rule Evolution | `code/benchmarks/` (new) | reuses `_work_R1_C1_run_golden_392_*` |
| Proximity / Novelty | Scout pipeline (Zima) | extends the existing discovery flags |
| Meta-review | Board governance | post-generation synthesis layer |

## Implementation order (if pursued)

1. **Proximity/Novelty** first — lowest risk, complements the existing Scout.
2. **Tournament Ranking** — offline benchmark vs the current GPT-4o arbitration on the
   7,905 disagreements; adopt only if Elo ranking ≥ current agreement quality.
3. **Rule Evolution** — last; offline, benchmarked against the 392 golden pairs, with
   every retained variant logged for provenance.
