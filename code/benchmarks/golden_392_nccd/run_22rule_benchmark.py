import os, json, time, urllib.request, re, sys, csv, xml.etree.ElementTree as ET
import pandas as pd

BASE = r"D:\Pré-artigo 5-optosis model\Cellular_Spatial_RCD_manuscript\RCDome_manuscript"
REV = os.path.join(BASE, "Submission FAI", "Round R1 reviews")
env = {}
with open(os.path.join(BASE, "RCDome_distribution", ".Renviron"), encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
API_KEY = env["DEEPSEEK_API_KEY"]
NCBI_KEY = ""
with open(os.path.join(BASE, "HISTORICAL_ARCHIVE", "15_manuscript_V027", "RCDome Scout", ".Renviron"), encoding="utf-8") as f:
    for line in f:
        if line.startswith("NCBI_API_KEY="):
            NCBI_KEY = line.split("=",1)[1].strip().strip('"').strip("'")
URL = "https://api.deepseek.com/chat/completions"

SYSTEM = """You are the evidence-first adjudicator. For each row, read the evidence and apply the rules to produce the final verdict. The verbatim sentence is the SOLE arbiter: evidence > vote; verbatim > abstract. A vote is not a vote; a unanimous vote is still overridden by the evidence.

RULES (apply in phases; precedence: source before gate, gate before role, audit post-hoc):
PHASE 0 - SOURCE SELECTION.
11 Identity-vs-role paper: use the paper that established the gene's role in THIS form, not the identity/cloning paper.
15 Association demotion: GWAS/eQTL/polymorphism-only papers cannot establish mechanism; cap role at UNCERTAIN or MARKER. Mixed papers: apply role rules only to functional experiments.
16 Era-term: pre-2015 papers predate later terminology; judge the mechanism described, not absent modern terms.
17 Review relay: a review relays a primary finding; re-route to the primary, do not cap the role.

PHASE 1 - IDENTITY.
1 Gene alias map: resolve synonyms (RELA=NF-kB, TNF=TNF-alpha, CASP8=MACH, RIPK3=RIP3, CYCS=cytochrome c, SLC7A11=xCT, NFE2L2=NRF2, AIFM2=FSP1, BECN1=beclin 1, DIABLO=SMAC, PYCARD=ASC).
2 Token-boundary: the gene must appear as a whole word.

PHASE 2 - CAUSAL GATE (early reject).
3 Subject-object causal: gene must be grammatical SUBJECT or OBJECT of a causal verb (promotes, inhibits, mediates, regulates, induces, suppresses, requires, activates, blocks, prevents, triggers, drives, rescues), not merely co-occurring.
4 Death-form co-occurrence: the RCD form must appear in the same sentence as the gene.
5 Compound-subject/list rejection: gene in a list or bullet fragment -> reject, no causal claim.
6 Ontology form-mismatch: Necrosis != Necroptosis, Apoptosis != Anoikis, Autophagy != Autosis -> OUT_OF_CONTEXT.
7 Dependency: gene must be nsubj of the causal verb.
13 Co-occurrence is NOT a finding: gene and form merely appearing together without a causal verb -> NO finding.
20 Finding atomicity: one finding = one gene x one form x one verbatim sentence.

PHASE 3 - ROLE AND DIRECTION.
8 Role check: EXECUTOR = the gene's activity directly acts on the lethal event (pore-forming, cleavage, permeabilization). REGULATOR = acts on other genes or upstream substrate, not the lethal event. MARKER = correlation/expression only, no functional role. Gene absent -> UNCERTAIN.
14 Assign by function, not name: role follows functional evidence, not the historical name.
18 Direct direction only: direction must be directly stated in the verbatim; no inverse inference.
19 Direction polarity: inhibits/suppresses/blocks/prevents/protects/rescues -> PROTECTS; promotes/induces/activates/drives/triggers/mediates/required-for -> PROMOTES.

PHASE 4 - DEFAULTS AND GATING.
9 Negative defaults: mechanistic -> NO when no causal claim; direction -> UNCLEAR when no directional claim.
10 Asymmetric ceiling: abstract-only support is at most PARCIAL; it never carries a full verdict like a verbatim sentence.
21 Species/HGNC gating: only human gene symbols count.

PHASE 5 - AUDIT.
12 Verbatim anchoring: deciding_evidence must be an EXACT substring of the provided evidence (after whitespace collapse); no paraphrase.

VERDICT VOCABULARY (exactly): mechanistic YES / NO / OUT_OF_CONTEXT; role EXECUTOR / REGULATOR / MARKER / UNCERTAIN; direction PROMOTES / PROTECTS / UNCLEAR.
OUTPUT: return ONLY a JSON object: {"gene":"...","form":"...","mechanistic":"...","role":"...","direction":"...","decision_status":"...","deciding_evidence":"exact fragment","reason":"one short sentence"}"""

def fetch_abstract(pmid):
    if not pmid: return ""
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={pmid}&rettype=abstract&retmode=xml"
    if NCBI_KEY: url += f"&api_key={NCBI_KEY}"
    for i in range(3):
        try:
            xml = urllib.request.urlopen(url, timeout=60).read().decode("utf-8", "ignore")
            root = ET.fromstring(xml)
            texts = []
            for ab in root.iter("AbstractText"):
                lab = ab.get("Label", ""); t = "".join(ab.itertext()).strip()
                texts.append(f"{lab}: {t}" if lab else t)
            return " ".join(texts)[:4000]
        except Exception:
            if i == 2: return ""
            time.sleep(2*(i+1))
    return ""

def call_22(gene, form, evidence, tries=3):
    user = (f"Gene {gene}, regulated cell death form {form}. Evidence: \"{evidence}\". "
            f"Apply the 22 rules and return the final verdict JSON.")
    body = {"model": "deepseek-chat", "messages": [{"role":"system","content":SYSTEM},{"role":"user","content":user}],
            "max_tokens": 1500, "response_format": {"type": "json_object"}}
    data = json.dumps(body).encode("utf-8")
    for i in range(tries):
        try:
            req = urllib.request.Request(URL, data=data, headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"})
            resp = json.loads(urllib.request.urlopen(req, timeout=120).read().decode("utf-8"))
            if "error" in resp:
                time.sleep(10*(i+1)); continue
            return resp["choices"][0]["message"]["content"].strip()
        except Exception:
            if i == tries-1: return None
            time.sleep(8*(i+1))
    return None

def safe_json(s):
    if not s: return {}
    s = re.sub(r"^```(json)?\s*", "", s.strip()); s = re.sub(r"\s*```$", "", s)
    if "{" in s and "}" in s: s = s[s.find("{"):s.rfind("}")+1]
    try: return json.loads(s)
    except Exception: return {}

# gold set
bench = pd.read_csv(os.path.join(REV, "_work_R1_C1_benchmark_expanded_rcddb.csv"), dtype=str)
pos_all = bench[bench["true_label"]=="POSITIVE"]
gene_pmid = pos_all.drop_duplicates("gene_symbol").set_index("gene_symbol")["pmid"].to_dict()
res = pd.read_csv(os.path.join(REV, "_work_R1_C1_expanded_benchmark_rag_1200_results.csv"), dtype=str)
pos = res[res["true_label"]=="POSITIVE"].head(30)
neg = res[(res["true_label"]=="NEGATIVE") & (res["mechanistic"]=="NO")].head(30)
sample = pd.concat([pos, neg], ignore_index=True)

# matrix deciding_evidence
m = pd.read_csv(os.path.join(REV, "Dataset S1.csv"), dtype=str, low_memory=False)
u = m.drop_duplicates(["gene_symbol","rcd_form_canonical"], keep="first").set_index(["gene_symbol","rcd_form_canonical"])

out = []
for i, r in sample.iterrows():
    g, f, lab = r["gene"], r["form"], r["true_label"]
    pmid = r["pmid"] if lab=="POSITIVE" else gene_pmid.get(g, "")
    indep_ev = fetch_abstract(pmid) if pmid else ""
    mat_ev = ""
    try:
        mat_ev = str(u.loc[(g,f), "deciding_evidence"]) if (g,f) in u.index else ""
    except Exception:
        mat_ev = ""
    if not isinstance(mat_ev, str): mat_ev = str(mat_ev)
    gold_raw = call_22(g, f, indep_ev)
    gold = safe_json(gold_raw) if gold_raw else {}
    mat_raw = call_22(g, f, mat_ev[:4000]) if mat_ev else None
    mat = safe_json(mat_raw) if mat_raw else {}
    out.append({"gene":g,"form":f,"true_label":lab,
                "gold_mech":(gold.get("mechanistic") or "").upper(),
                "mat_mech":(mat.get("mechanistic") or "").upper(),
                "gold_role":(gold.get("role") or "").upper(),
                "mat_role":(mat.get("role") or "").upper(),
                "gold_dir":(gold.get("direction") or "").upper(),
                "mat_dir":(mat.get("direction") or "").upper()})
    print(f"  {i+1}/{len(sample)} {g}/{f}: gold={out[-1]['gold_mech']} mat={out[-1]['mat_mech']}", flush=True)
    time.sleep(0.4)

df = pd.DataFrame(out)
df.to_csv(os.path.join(REV, "_work_R1_C1_22rule_validation_subset.csv"), index=False)
# agreement gold vs matrix
agree_mech = (df["gold_mech"]==df["mat_mech"]).sum()
print(f"\n=== 22-rule validation subset n={len(df)} ===")
print(f"mechanistic agreement gold vs matrix: {agree_mech}/{len(df)} = {agree_mech/len(df)*100:.1f}%")
print("saved -> _work_R1_C1_22rule_validation_subset.csv")
