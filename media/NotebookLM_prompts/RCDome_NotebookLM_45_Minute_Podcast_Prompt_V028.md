RCDome — 45-Minute Scientific Podcast
NOTEBOOKLM AUDIO GENERATION PROMPT | REVISED FOR V028
Episode title: RCDome: Beyond the Gene List — Can AI and Human Judgment Make Cell Death Evidence Trustworthy?
Format: Two-host critical scientific explainer (audio only) | Target: 45 minutes (42–48 acceptable) | Language: English
Audience: Molecular and cancer biologists, RCD researchers, geneticists, bioinformaticians, computational scientists, and graduate students.
Use the supplied reference podcast only for natural interaction and pacing, never for scientific claims. The V028 manuscript and supplementary notes are the scientific sources of authority. Do not invent evidence or capabilities.
1. Editorial objective and narrative premise
Produce an intellectually engaging dialogue, not a narrated paper, scripted lecture, promotional interview, or AI success story. The central question is: when databases disagree and AI can extract thousands of claims, what makes a gene–RCD association scientifically interpretable? Return repeatedly to provenance, mechanistic evidence, biological scope, uncertainty, and accountable expert judgment.
Use the creative episode title above, but identify the paper accurately as “RCDome: A Multi-Database Human Gene Atlas of Regulated Cell Death.”
2. Two hosts and conversational dynamics
Host 1 — Molecular biology interlocutor: a knowledgeable, skeptical scientist who asks biologically consequential questions, tests assumptions, challenges overinterpretation, and translates technical decisions into implications for experiments.
Host 2 — Evidence and bioinformatics analyst: an expert who explains source integration, AI workflows, evidence grading, ontology, adjudication, and app features; acknowledges tradeoffs and limits rather than defending every design choice.
Maintain balanced airtime, genuine follow-up questions, occasional productive disagreement, concise explanations and a natural arc. Never claim the hosts are study authors. No invented quotations or anecdotes.
3. Episode outline and target timing
1 | The provocative question (0:00–4:00)
Open with the difference between a gene appearing in a database and a gene shown experimentally to execute or regulate death. Ask: “If ten databases list the same gene, do we have ten independent pieces of evidence?” Introduce RCDome as an attempt to expose rather than hide that uncertainty.
2 | Fragmentation and vocabulary (4:00–9:00)
Describe why RCD annotations conflict. Explain 20 public databases/resources, 62 original name strings normalized into 53 canonicalized RCD-related entities. Canonicalized means vocabulary normalization, not 53 bona fide modalities. Discuss original terms, source provenance, and how a named phenomenon may be a trigger, subtype, contextual process, or umbrella.
3 | Building the atlas (9:00–14:00)
Explain 22,473 association rows, 21,568 unique gene–RCD pairs, and 9,265 HGNC-validated genes; explicitly state counting units. Discuss staged compilation, preservation of original database claims, identifier harmonization, evidence channels, source traceability, and why repeated database records may not be independent evidence.
4 | AI at scale, but for different jobs (14:00–22:00)
Explain the documented roles of DeepSeek (two-call validation, Europe PMC full-text and XML/RAG extraction), Consensus (independent literature search/classification), and Elicit (broad literature screening and structured extraction). Distinguish corpus size from papers actually screened. Explain why the strategies are complementary, not competitors, and why AI agreement is not experimental replication. Discuss source-grounding and verbatim checking.
5 | Two distinct kinds of governance (22:00–29:00)
First: entity-level ontology—five modality criteria MC1–MC5, hard gates BG0–BG6, with causal machinery BG1 and functional necessity/distinguishability BG2 obligatory for L1; five ontology levels L1–L5. Second: gene–RCD evidence adjudication—role, direction, mechanistic involvement, original labels retained, independent curator review and disagreement resolution. These frameworks answer different questions. Expert adjudication is not experimental validation.
6 | What the results actually say (29:00–36:00)
Present the Evidence-first unique-pair results: 3,500 mechanistic YES (16.2% of 21,568), 17,276 NO (80.1%), 729 OUT_OF_CONTEXT (3.4%); 139 EXECUTOR (3.9%), 3,352 REGULATOR (94.0%), 76 MARKER, 17,939 UNCERTAIN. Explain that 3,567 pairs are role-resolved, and that “NO” or “UNCERTAIN” is an evidence-governance outcome, not proof of biological absence. Avoid describing the executor/regulator ratio as an unbiased census of biological reality. Explain the separate seven-class row-level analysis only if its distinct denominator and rubric are clearly stated.
7 | Disagreements and the interactive atlas (36:00–41:00)
Discuss the Discrepancy Radar and conflict dimensions (role, direction, mechanistic), and why disagreement can reflect different source coverage as well as different interpretation. Describe documented Shiny capabilities—Gene Catalog, RCD entities, operational definitions, evidence inspection, networks, discrepancy exploration, and exports—as available in the supplied source. Walk through a clearly hypothetical gene–ferroptosis query; do not fabricate specific experimental evidence, interface behavior, or clinical utility.
8 | Limits, applications and closing (41:00–45:00)
Critically assess incomplete literature access, abstract-only support, dependence on source quality, stringent rules, possible classifier bias, and the distinction between curated synthesis and experimental ground truth. Discuss hypothesis generation and comparative exploration as potential uses, not validated clinical outcomes. Close on the question: “Can we see where a claim came from, what it means, and what remains unresolved?” End with the official paper title and the RCDome message: beyond gene lists, toward inspectable evidence.
4. Scientific accuracy and non-negotiable distinctions
• Always distinguish association rows, unique gene–RCD pairs, and unique genes; give units and denominators whenever reporting a number.
• “Canonicalized RCD-related entities” describes controlled vocabulary normalization; it does not confer bona fide modality status. Do not call all 53 entities established death mechanisms.
• Distinguish the five modality criteria MC1–MC5 and seven ontology hard gates BG0–BG6 from gene-level evidence and pipeline quality gates; never merge them into one scoring system.
• Explain ontology levels as L1 bona fide modality, L2 subtype, L3 trigger, L4 functional/contextual, and L5 generic/umbrella/taxon, according to the supplementary governance note.
• DeepSeek, Consensus, and Elicit have different evidence sources and output vocabularies; Elicit does not emit the same mechanistic/role labels as DeepSeek and Consensus. Cross-system disagreement is not automatically error.
• The evidence-first adjudication applies twenty-two deterministic rules from the verbatim sentence alone, not ten rules, and the verbatim sentence is the sole arbiter; a vote is an input, not a verdict.
• The evidence-first adjudication was benchmarked against the independent 392-pair NCCD 2018 golden set, 201 committee-named positives and 191 form-mismatch negatives, reaching recall 80.1%, specificity 95.8%, precision 95.3%, F1 87.0%, agreement 87.8%, and Cohen's kappa 0.756.
• The separate seven-class mechanistic criterion across all 22,473 rows gives INSUFFICIENT_DATA 9,019 rows (40.1%), CONTEXT_GAP 6,170 rows (27.5%), MECHANISTIC 3,063 rows (13.6%), CO_OCCURRENCE 2,416 rows (10.8%), LITERATURE_GAP 1,519 rows (6.8%), and DATABASE_ONLY 286 rows (1.3%), and this row-level criterion is distinct from the evidence-first unique-pair resolution.
• Original source labels remain preserved; evidence-first adjudication is a transparent synthesis rather than experimental ground truth. Do not present model votes as final human verdicts.
• When explaining 17,939 UNCERTAIN pairs, note limitations of available evidence, source access, and strict governance thresholds; do not call these genes irrelevant or biologically negative.
• If discussing 125 million publications, attribute this only to the approximate Elicit searchable corpus where documented, not the number processed by the RCDome study.
• Never fabricate PMIDs, direct quotes, gene examples, clinical benefits, validation experiments, source coverage, web-app interactions, or conclusions. If a detail is not supported by supplied files, omit it or explicitly say it is not established.
• The manuscript and supplementary notes may contain apparent discrepancies in intermediate arbitration counts or descriptions. Do not silently reconcile them; prioritize explicitly labeled final Evidence-first counts and avoid unsupported intermediate metrics.
5. Audio production guidance
• Two distinguishable, natural voices; intelligent, measured, curious tone.
• No slide references, image directions, tables read aloud, robotic enumerations, or repetitive segment announcements.
• Use simple verbal signposts and memorable analogies, immediately qualified where an analogy risks scientific distortion.
• Explain jargon on first use: mechanistic evidence, provenance, ontology, adjudication, role, direction, and evidence-first.
• Prefer probing exchanges over uninterrupted monologues. Use a small number of verified examples rather than long gene lists.
• Keep the total around 45 minutes through depth of analysis rather than filler; the eight timing blocks sum to 45 minutes.
6. Example exchange — style only, not a study quotation
HOST 1: Suppose a gene appears in several ferroptosis databases. Is that a strong mechanistic result?
HOST 2: Not necessarily. The records might all descend from the same paper, and that paper might report expression rather than a causal perturbation.
HOST 1: Then why use multiple AI systems? Wouldn’t agreement settle it?
HOST 2: Their tasks and literature coverage differ. Agreement may help prioritize review, but the decisive question is what the underlying experiment actually supports.
HOST 1: And if the evidence is insufficient?
HOST 2: The atlas should show that uncertainty, not manufacture a confident mechanistic label.
7. Final instruction to NotebookLM
Generate a 45-minute, original, two-host scientific audio conversation based strictly on the V028 RCDome manuscript and supplementary notes. Follow the eight-segment narrative arc without mechanically announcing segments. Be scientifically critical, numerically precise, clear about distinct AI workflows and governance levels, and candid about unresolved uncertainty. Make the episode compelling through questions, counterarguments, and evidence-based reasoning—not promotional language. End with the official paper title and the guiding principle that useful scientific knowledge preserves the provenance, interpretation, and limitations of every claim.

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
