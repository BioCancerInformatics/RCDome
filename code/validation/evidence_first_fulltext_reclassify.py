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
URL = "https://api.deepseek.com/chat/completions"

def epmc_pmcid(pmid):
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:{pmid}%20AND%20SRC:MED&format=json&pageSize=1"
    try:
        d = json.loads(urllib.request.urlopen(url, timeout=60).read().decode())
        res = d.get("resultList", {}).get("result", [])
        if res and res[0].get("pmcid"):
            return res[0]["pmcid"]
    except Exception:
        pass
    return None

def epmc_fulltext(pmcid):
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
    try:
        return urllib.request.urlopen(url, timeout=90).read().decode("utf-8", "ignore")
    except Exception:
        return None

def extract_relevant(xml, gene, form, maxlen=4500):
    try:
        root = ET.fromstring(xml)
    except Exception:
        return ""
    # gather text from body sections and abstract
    texts = []
    for tag in ["abstract", "body", "sec"]:
        for el in root.iter(tag):
            t = "".join(el.itertext())
            texts.append(t)
    full = " ".join(texts)
    full = re.sub(r"\s+", " ", full)
    # split sentences
    sents = re.split(r"(?<=[.!?])\s+", full)
    gene_l = gene.lower()
    form_l = form.lower()
    hits = [s for s in sents if gene_l in s.lower() and form_l in s.lower()]
    ev = " ".join(hits)[:maxlen]
    if not ev:
        # fallback: gene-only sentences
        gs = [s for s in sents if gene_l in s.lower()][:20]
        ev = " ".join(gs)[:maxlen]
    return ev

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

res = pd.read_csv(os.path.join(REV, "_work_R1_C1_expanded_benchmark_rag_1200_results.csv"), dtype=str)
bench = pd.read_csv(os.path.join(REV, "_work_R1_C1_benchmark_expanded_rcddb.csv"), dtype=str)
pos_pmid = bench[bench["true_label"]=="POSITIVE"].drop_duplicates(["gene_symbol","form"]).set_index(["gene_symbol","form"])["pmid"].to_dict()

unconf = res[(res["true_label"]=="POSITIVE") & (res["mechanistic"]=="NO")].copy()
print("unconfirmed positives:", len(unconf))

# check full-text availability
avail = []
for i, r in unconf.iterrows():
    pmid = pos_pmid.get((r["gene"], r["form"]), r.get("pmid",""))
    pmcid = epmc_pmcid(pmid) if pmid else None
    if pmcid:
        avail.append((r["gene"], r["form"], pmid, pmcid))
print("with Europe PMC full text:", len(avail))

surfaced = 0
rows = []
for g, f, pmid, pmcid in avail:
    xml = epmc_fulltext(pmcid)
    ev = extract_relevant(xml, g, f) if xml else ""
    if not ev:
        rows.append((g, f, pmid, pmcid, "NO_FULLTEXT", ""))
        continue
    raw = call_rag(g, f, ev)
    js = safe_json(raw) if raw else {}
    mech = (js.get("mechanistic") or "").upper()
    rows.append((g, f, pmid, pmcid, mech, len(ev)))
    if mech == "YES":
        surfaced += 1
    print(f"  {g}/{f} fulltext -> {mech} (ev len {len(ev)})", flush=True)
    time.sleep(0.5)

out = pd.DataFrame(rows, columns=["gene","form","pmid","pmcid","fulltext_mechanistic","evidence_len"])
out.to_csv(os.path.join(REV, "_work_R1_C1_fulltext_reclassification.csv"), index=False)
print(f"\nfull-text reclassification done: {len(out)} with full text, {surfaced} surfaced as YES")
print("recall after full text: (294 + %d) / 600 = %.1f%%" % (surfaced, (294 + surfaced)/600*100))
