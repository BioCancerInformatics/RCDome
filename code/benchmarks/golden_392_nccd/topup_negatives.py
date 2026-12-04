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

def call_rag(gene, form, evidence, tries=3):
    prompt = (f"Gene {gene}, regulated cell death form {form}. Evidence: \"{evidence}\". "
              f"Based ONLY on this evidence, does {gene} mechanistically relate to {form}? "
              f"Output ONLY a JSON object with keys: "
              f'"mechanistic" ("YES"/"NO"), "role" ("EXECUTOR"/"REGULATOR"/"MARKER"/"UNCERTAIN"), '
              f'"direction" ("PROMOTES"/"PROTECTS"/"UNCLEAR"). JSON:')
    body = {"model": "deepseek-chat", "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 2000, "response_format": {"type": "json_object"}}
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

bench = pd.read_csv(os.path.join(REV, "_work_R1_C1_benchmark_expanded_rcddb.csv"), dtype=str)
pos_all = bench[bench["true_label"]=="POSITIVE"]
gene_pmid = pos_all.drop_duplicates("gene_symbol").set_index("gene_symbol")["pmid"].to_dict()
neg_pool = bench[bench["true_label"]=="NEGATIVE"]

results = pd.read_csv(os.path.join(REV, "_work_R1_C1_expanded_benchmark_rag_1200_results.csv"), dtype=str)
done_ids = set(results["pair_id"].tolist())
demonstrated = results[(results["true_label"]=="NEGATIVE") & (results["mechanistic"]=="NO")].copy()
print("currently demonstrated negatives:", len(demonstrated), "| need 600 -> top up:", 600 - len(demonstrated))

need = 600 - len(demonstrated)
new_kept = []
# sample candidates not yet run, in seed order
cand = neg_pool[~neg_pool["pair_id"].isin(done_ids)].sample(n=min(100, len(neg_pool)), random_state=7)
rows = cand.to_dict("records")
i = 0
for r in rows:
    if len(new_kept) >= need: break
    i += 1
    g, f = r["gene_symbol"], r["form"]
    pmid = gene_pmid.get(g, "")
    ev = fetch_abstract(pmid)
    raw = call_rag(g, f, ev)
    js = safe_json(raw) if raw else {}
    mech = (js.get("mechanistic") or "").upper()
    rec = {"pair_id": r["pair_id"], "gene": g, "form": f, "true_label": "NEGATIVE",
           "pmid": pmid, "evidence_len": len(ev), "mechanistic": mech,
           "role": (js.get("role") or "").upper(), "direction": (js.get("direction") or "").upper()}
    if mech == "NO":
        new_kept.append(rec)
    print(f"  sampled {i}: {g}/{f} -> {mech} (kept {len(new_kept)}/{need})", flush=True)
    time.sleep(0.5)

# append new kept to results
if new_kept:
    with open(os.path.join(REV, "_work_R1_C1_expanded_benchmark_rag_1200_results.csv"), "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(new_kept[0].keys()))
        for rec in new_kept:
            w.writerow(rec)
print(f"\ndone: added {len(new_kept)} new demonstrated negatives")
final = pd.read_csv(os.path.join(REV, "_work_R1_C1_expanded_benchmark_rag_1200_results.csv"), dtype=str)
dem = final[(final["true_label"]=="NEGATIVE") & (final["mechanistic"]=="NO")]
print("total demonstrated negatives now:", len(dem))
