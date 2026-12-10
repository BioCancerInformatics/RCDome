import json, time, urllib.request, urllib.parse, re
import pandas as pd

REV = r"D:\Pré-artigo 5-optosis model\Cellular_Spatial_RCD_manuscript\RCDome_manuscript\Submission FAI\Round R1 reviews"
BASE = r"D:\Pré-artigo 5-optosis model\Cellular_Spatial_RCD_manuscript\RCDome_manuscript"
NCBI_KEY = ""
with open(BASE + r"\RCDome_distribution\.Renviron"  # NCBI_API_KEY must be present here, encoding="utf-8") as f:
    for line in f:
        if line.startswith("NCBI_API_KEY="):
            NCBI_KEY = line.split("=",1)[1].strip().strip('"').strip("'")

KNOWN = [
    ("BAX","Apoptosis","EXECUTOR"), ("BAK1","Apoptosis","EXECUTOR"), ("CASP3","Apoptosis","EXECUTOR"),
    ("CASP8","Apoptosis","EXECUTOR"), ("CASP9","Apoptosis","EXECUTOR"), ("CYCS","Apoptosis","EXECUTOR"),
    ("APAF1","Apoptosis","EXECUTOR"), ("BID","Apoptosis","EXECUTOR"), ("DIABLO","Apoptosis","EXECUTOR"),
    ("MLKL","Necroptosis","EXECUTOR"), ("RIPK3","Necroptosis","EXECUTOR"),
    ("GSDMD","Pyroptosis","EXECUTOR"), ("GSDME","Pyroptosis","EXECUTOR"), ("CASP1","Pyroptosis","EXECUTOR"),
    ("BCL2","Apoptosis","REGULATOR"), ("BCL2L1","Apoptosis","REGULATOR"), ("MCL1","Apoptosis","REGULATOR"),
    ("XIAP","Apoptosis","REGULATOR"), ("TP53","Apoptosis","REGULATOR"), ("FASLG","Apoptosis","REGULATOR"),
    ("BCL2L11","Apoptosis","REGULATOR"),
    ("GPX4","Ferroptosis","REGULATOR"), ("AIFM2","Ferroptosis","REGULATOR"), ("SLC7A11","Ferroptosis","REGULATOR"),
    ("NFE2L2","Ferroptosis","REGULATOR"), ("ACSL4","Ferroptosis","REGULATOR"), ("TFRC","Ferroptosis","REGULATOR"),
    ("BECN1","Autophagy","REGULATOR"), ("ATG5","Autophagy","REGULATOR"), ("ATG7","Autophagy","REGULATOR"),
]

def wrong_forms(true_form):
    core = ["Apoptosis","Necroptosis","Pyroptosis","Ferroptosis","Autophagy"]
    return [w for w in core if w != true_form]

pos = pd.DataFrame([{"gene_symbol": g, "form": f, "role": r, "true_label": "POSITIVE"} for g, f, r in KNOWN])

# curated candidate negatives: gene x core wrong forms
cand = []
for g, f, r in KNOWN:
    for w in wrong_forms(f):
        cand.append({"gene_symbol": g, "form": w, "true_form": f})
neg_cand = pd.DataFrame(cand)
print("positives:", len(pos), "| candidate negatives:", len(neg_cand))

def pm_esearch_count(gene, form):
    q = f'{gene}[Title/Abstract] AND {form}[Title/Abstract]'
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?" + urllib.parse.urlencode({
        "db":"pubmed", "term": q, "retmode":"json", "api_key": NCBI_KEY})
    for i in range(3):
        try:
            d = json.loads(urllib.request.urlopen(url, timeout=30).read().decode())
            return int(d["esearchresult"]["count"])
        except Exception:
            if i == 2: return -1
            time.sleep(2*(i+1))
    return -1

kept, dropped = [], []
for i, r in neg_cand.iterrows():
    g, w = r["gene_symbol"], r["form"]
    c = pm_esearch_count(g, w)
    if c == 0:
        kept.append(r)
    else:
        dropped.append((g, w, c))
    if (i+1) % 20 == 0:
        print(f"  {i+1}/{len(neg_cand)} done (kept {len(kept)}, dropped {len(dropped)})", flush=True)
    time.sleep(0.2)

neg_final = pd.DataFrame(kept)
print(f"\ndone: kept {len(neg_final)} zero-co-occurrence negatives, dropped {len(dropped)} with co-occurrence")
print("dropped (co-occurrence => not demonstrated negative):")
for g, w, c in dropped:
    print(f"  {g} / {w}: {c} hits")

bench = pd.concat([pos, neg_final[["gene_symbol","form","true_label"]]], ignore_index=True)
bench.insert(0, "pair_id", [f"C-{i:04d}" for i in range(len(bench))])
bench.to_csv(REV + r"\_work_R1_C1_benchmark_handpicked_verified.csv", index=False)
print("saved -> _work_R1_C1_benchmark_handpicked_verified.csv  (rows:", len(bench), ")")
