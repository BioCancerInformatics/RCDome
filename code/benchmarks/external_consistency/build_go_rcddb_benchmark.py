"""build_go_rcddb_benchmark.py — Rebuild the C10 GO/RCDdb external-consistency benchmark
========================================================================================
PROVENANCE REPAIR (2026-12-09). The original GO-arm build script was not saved.
This script reconstructs that step faithfully from the surviving artifacts, with
rules reverse-engineered from the surviving outputs and documented below.

Reconstructed pipeline
----------------------
1. GO positive pairs: apply the Table S20 gene-symbol audit mapping to the saved
   ``_work_R1_C10_go_positive_pairs.csv`` and re-deduplicate on (gene, form).

   Merge rule (only for collisions created by symbol corrections): keep the row
   whose original gene was already a valid HGNC symbol; if every row in the group
   is a correction (e.g. two mature-miRNA strands of one MIR gene), keep the row
   with the lowest numeric PMID. In all cases the go_terms and codes are unioned.

2. Negatives (form mismatch). For every positive (gene, form) in the GO and RCDdb
   arms, the candidate mismatch form is ``Alkaliptosis`` unless the gene is
   associated with Alkaliptosis anywhere in the V028 matrix, in which case it is
   ``Ammonia-induced cell death``. Candidates are deduplicated on (gene, mismatch)
   across both arms, GO processed first so its abstract wins the tie.

   Historical note: the saved negative set had 2,448 rows; the rule above yields
   2,450 candidates. Two genes (TRIM25 and CDSN) produced a candidate in the
   original that was dropped for an unrecorded reason. This script keeps them so
   the rule is self-consistent, which changes the negative count by +2.

3. benchmark_dedup assembly. RCDdb positives are emitted first with source
   ``RCDdb`` and evidence = verbatim. GO positives are then added: if the
   (gene, form) already exists it becomes source ``GO;RCDdb`` keeping the RCDdb
   verbatim, otherwise it is source ``GO`` with evidence = abstract. Negatives
   are emitted with source ``NEGATIVE`` and evidence = the generating verbatim.

Inputs (read-only)
------------------
- ``03_analyses/c10_go_rcddb/_work_R1_C10_go_positive_pairs.csv``  (old, 1852 rows)
- ``03_analyses/c10_go_rcddb/_work_R1_C10_rcddb_positive_pairs.csv`` (2357 rows)
- ``01_manuscript/extracts/unified_gene_rcd_matrix_V028.csv``       (mismatch rule)
- HGNC ``hgnc_complete_set.txt``                                     (audit mapping)

Outputs (written to the c10_go_rcddb folder, V2 names)
-------------------------------------------------------
- ``_work_R1_C10_go_positive_pairs_V2.csv``
- ``_work_R1_C10_negative_pairs_V2.csv``
- ``_work_R1_C10_benchmark_dedup_V2.csv``
"""
import csv
import os
import re
from collections import defaultdict, OrderedDict

BASE = r"D:\Pré-artigo 5-optosis model\Cellular_Spatial_RCD_manuscript\RCDome_manuscript"
REV = os.path.join(BASE, "Submission FAI", "Round R1 reviews")
C10 = os.path.join(REV, "03_analyses", "c10_go_rcddb")
EXTRACTS = os.path.join(REV, "01_manuscript", "extracts")
HGNC = os.path.join(BASE, "RCDome_distribution", "data", "hgnc_complete_set.txt")
MATRIX = os.path.join(EXTRACTS, "unified_gene_rcd_matrix_V028.csv")

GO2FORM = {
    "GO:0006914": "Autophagy", "GO:0006915": "Apoptosis",
    "GO:0043276": "Anoikis", "GO:0048102": "Autophagy-dependent cell death",
    "GO:0070266": "Necroptosis", "GO:0070268": "Cornification",
    "GO:0070269": "Pyroptosis", "GO:0090398": "Cellular senescence",
    "GO:0097191": "Apoptosis (extrinsic)", "GO:0097193": "Apoptosis (intrinsic)",
    "GO:0097194": "Apoptosis", "GO:0097300": "Necrosis",
    "GO:0097527": "Necroptosis", "GO:0097528": "Necroptosis",
    "GO:0097707": "Ferroptosis", "GO:0140644": "NETotic cell death",
    "GO:0141201": "Pyroptosis",
}

# Table S20 audit: explicit single-gene / descriptive-name corrections.
EXPLICIT = {
    "casp2_human-1": "CASP2", "casp3_human-1": "CASP3", "casp6_human-1": "CASP6",
    "casp7_human-1": "CASP7", "casp8_human-1": "CASP8", "casp9_human-1": "CASP9",
    "emilin2_human": "EMILIN2", "hpse_human-1": "HPSE", "vegfa_human-1": "VEGFA",
    "survivin_human": "BIRC5", "galectin-1_human": "LGALS1", "galectin-2_human": "LGALS2",
    "bclxl_human dimer": "BCL2L1",
    "Homo sapiens (human) H19 imprinted maternally expressed transcript": "H19",
    "Homo sapiens (human) myocardial infarction associated transcript (MIAT)": "MIAT",
    "Homo sapiens (human) telomerase RNA component (TERC)": "TERC",
    "Homo sapiens (human) hsa-miR-451a": "MIR451A",
}


def load_hgnc():
    symbols = set()
    alias_map = {}
    with open(HGNC, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            s = row["symbol"]
            symbols.add(s)
            for a in (row.get("alias_symbol") or "").split("|"):
                if a.strip():
                    alias_map.setdefault(a.strip().lower(), s)
    return symbols, alias_map


def audit_map_gene(g, symbols, alias_map):
    """Return ("keep"|"correct"|"remove", new_symbol_or_None) for one gene value."""
    if g in symbols:
        return "keep", g
    if g in EXPLICIT:
        return "correct", EXPLICIT[g]
    if g.startswith("Homo sapiens (human) hsa-"):
        rest = g[len("Homo sapiens (human) "):]
        base = re.sub(r"-[35]p$", "", rest).lower()
        if base in alias_map:
            return "correct", alias_map[base]
        return "remove", None
    return "remove", None


def load_matrix_gene_forms():
    forms = defaultdict(set)
    with open(MATRIX, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            g = (row.get("gene_symbol") or "").strip()
            e = (row.get("rcd_form_canonical") or "").strip()
            if g and e:
                forms[g].add(e)
    return forms


def mismatch_form(gene, matrix_forms):
    if "Alkaliptosis" in matrix_forms.get(gene, set()):
        return "Ammonia-induced cell death"
    return "Alkaliptosis"


def rebuild_go_positives(old_gp, symbols, alias_map):
    """Apply the audit mapping to the saved GO positive pairs and re-deduplicate."""
    groups = OrderedDict()
    for r in old_gp:
        action, newg = audit_map_gene(r["gene"], symbols, alias_map)
        if action == "remove":
            continue
        gene = newg if newg else r["gene"]
        key = (gene, r["form"])
        groups.setdefault(key, []).append((r, action))

    out = []
    for (gene, form), rows in groups.items():
        if len(rows) == 1:
            r, _ = rows[0]
            out.append({"gene": gene, "form": form, "pmid": r["pmid"],
                        "go_terms": r["go_terms"], "codes": r["codes"],
                        "abstract": r["abstract"]})
            continue
        # merge rule: prefer a keep row; else lowest numeric PMID
        keeps = [(r, a) for r, a in rows if a == "keep"]
        chosen, _ = keeps[0] if keeps else min(rows, key=lambda x: int(x[0]["pmid"].replace("PMID:", "")))
        go_terms = sorted({t.strip() for r, _ in rows for t in r["go_terms"].split(";") if t.strip()})
        codes = sorted({c.strip() for r, _ in rows for c in r["codes"].split(";") if c.strip()})
        out.append({"gene": gene, "form": form, "pmid": chosen["pmid"],
                    "go_terms": ";".join(go_terms), "codes": ";".join(codes),
                    "abstract": chosen["abstract"]})
    return out


def build_negatives(go_pos, rcddb_pos, matrix_forms):
    """Form-mismatch negatives across both arms, deduplicated on (gene, mismatch).

    GO is processed first so its abstract wins ties, matching the saved
    negative set (2447 of 2448 verbatims agree; the one exception, GAA, is a
    row whose GO abstract is empty)."""
    neg = OrderedDict()
    for r in go_pos:
        mm = mismatch_form(r["gene"], matrix_forms)
        neg.setdefault((r["gene"], mm), {
            "gene": r["gene"], "form": mm, "true_form": r["form"],
            "verbatim": r["abstract"], "arm": "GO"})
    for r in rcddb_pos:
        mm = mismatch_form(r["gene"], matrix_forms)
        neg.setdefault((r["gene"], mm), {
            "gene": r["gene"], "form": mm, "true_form": r["form"],
            "verbatim": r["verbatim"], "arm": "RCDdb"})
    return list(neg.values())


def build_benchmark_dedup(go_pos, rcddb_pos, negatives):
    """Assemble the classifier input: positives (RCDdb then GO) plus negatives."""
    rows = []
    rcddb_by_gf = {(r["gene"], r["form"]): r for r in rcddb_pos}
    seen_pos = set()
    for r in rcddb_pos:
        seen_pos.add((r["gene"], r["form"]))
        rows.append({"gene": r["gene"], "form": r["form"], "true_label": "POSITIVE",
                     "evidence": r["verbatim"], "source": "RCDdb"})
    for r in go_pos:
        key = (r["gene"], r["form"])
        if key in seen_pos:
            continue
        seen_pos.add(key)
        rows.append({"gene": r["gene"], "form": r["form"], "true_label": "POSITIVE",
                     "evidence": r["abstract"], "source": "GO"})
    # add GO;RCDdb overlap marker back: rows whose key is in both
    for row in rows:
        key = (row["gene"], row["form"])
        if key in rcddb_by_gf and row["source"] == "RCDdb":
            pass  # RCDdb rows stay; overlap flagged below by marking GO rows
    # re-label overlap: a GO;RCDdb row exists when key in rcddb and in go_pos
    go_by_gf = {(r["gene"], r["form"]): r for r in go_pos}
    for row in rows:
        key = (row["gene"], row["form"])
        if key in rcddb_by_gf and key in go_by_gf:
            row["source"] = "GO;RCDdb"
            row["evidence"] = rcddb_by_gf[key]["verbatim"]
    for n in negatives:
        rows.append({"gene": n["gene"], "form": n["form"], "true_label": "NEGATIVE",
                     "evidence": n["verbatim"], "source": "NEGATIVE"})
    return rows


def write_csv(path, fieldnames, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in fieldnames})


def main():
    symbols, alias_map = load_hgnc()
    matrix_forms = load_matrix_gene_forms()

    old_gp = list(csv.DictReader(open(os.path.join(C10, "_work_R1_C10_go_positive_pairs.csv"), encoding="utf-8-sig")))
    rcddb_pos = list(csv.DictReader(open(os.path.join(C10, "_work_R1_C10_rcddb_positive_pairs.csv"), encoding="utf-8-sig")))

    go_pos = rebuild_go_positives(old_gp, symbols, alias_map)
    negatives = build_negatives(go_pos, rcddb_pos, matrix_forms)
    bench = build_benchmark_dedup(go_pos, rcddb_pos, negatives)

    write_csv(os.path.join(C10, "_work_R1_C10_go_positive_pairs_V2.csv"),
              ["gene", "form", "pmid", "go_terms", "codes", "abstract"], go_pos)
    write_csv(os.path.join(C10, "_work_R1_C10_negative_pairs_V2.csv"),
              ["gene", "form", "true_form", "verbatim", "arm"], negatives)
    write_csv(os.path.join(C10, "_work_R1_C10_benchmark_dedup_V2.csv"),
              ["gene", "form", "true_label", "evidence", "source"], bench)

    from collections import Counter
    src = Counter(r["source"] for r in bench)
    lab = Counter(r["true_label"] for r in bench)
    print("GO positives:", len(go_pos), "(old 1852)")
    print("negatives:", len(negatives), "(old 2448)")
    print("benchmark rows:", len(bench), "| source:", dict(src), "| label:", dict(lab))
    pos = [r for r in bench if r["true_label"] == "POSITIVE"]
    print("positives:", len(pos))


if __name__ == "__main__":
    main()
