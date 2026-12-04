import os, json, time, urllib.request, re, random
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
BATCH = 25

pmd = open(os.path.join(REV, "_work_R1_C1_22rule_classifier_prompt.md"), encoding="utf-8").read()
SYSTEM = pmd.split("SYSTEM (22-rule classifier, RCDome matrix):",1)[1].strip()
SYSTEM = SYSTEM.replace('OUTPUT: return ONLY a JSON object per row: {"gene":"...","form":"...","mechanistic":"...","role":"...","direction":"...","decision_status":"...","deciding_evidence":"exact fragment","reason":"one short sentence"}',
                        'OUTPUT: return ONLY a JSON array, one object per row, in the SAME ORDER. Each object exactly: {"gene":"...","form":"...","mechanistic":"...","role":"...","direction":"...","decision_status":"...","deciding_evidence":"exact fragment","reason":"one short sentence"}')

# TUNED rules 3 and 5
SYSTEM = SYSTEM.replace(
 "R3 Subject-object causal: the gene must be the grammatical SUBJECT or OBJECT of a causal verb (promotes, inhibits, mediates, regulates, induces, suppresses, requires, rescues, drives, activates, blocks, prevents, triggers), not merely co-occurring.",
 "R3 Subject-object causal: the gene must be the grammatical SUBJECT or OBJECT of a causal verb (promotes, inhibits, mediates, regulates, induces, suppresses, requires, rescues, drives, activates, blocks, prevents, triggers, is required for, is necessary for, is essential for, contributes to, participates in), not merely co-occurring.")
SYSTEM = SYSTEM.replace(
 "R5 Compound-subject or list rejection: a gene in a list or bullet fragment carries no single-gene causal claim; reject.",
 "R5 Compound-subject or list rejection: a gene in a list or bullet fragment carries no single-gene causal claim; reject. Exception: when the list is the compound subject of one shared causal verb, each listed gene inherits that causal claim.")

bench = pd.read_csv(os.path.join(REV, "_work_R1_C1_benchmark_nccd_entity.csv"), dtype=str)
rows = bench.to_dict("records")

def call_22(user_text, tries=4):
    body = {"model":"deepseek-chat","temperature":0,"response_format":{"type":"json_object"},
            "max_tokens":8192, "messages":[{"role":"system","content":SYSTEM},{"role":"user","content":user_text}]}
    data = json.dumps(body).encode("utf-8")
    for i in range(tries):
        try:
            req = urllib.request.Request(URL, data=data, headers={"Authorization":f"Bearer {API_KEY}","Content-Type":"application/json"})
            resp = json.loads(urllib.request.urlopen(req, timeout=300).read().decode("utf-8"))
            if "error" in resp: time.sleep(10*(i+1)); continue
            return resp["choices"][0]["message"]["content"].strip()
        except Exception:
            if i==tries-1: return None
            time.sleep(8*(i+1))
    return None

def parse_array(s):
    if not s: return []
    s = re.sub(r"^```(json)?\s*","",s.strip()); s = re.sub(r"\s*```$","",s)
    m = re.search(r"\[.*\]", s, re.S)
    if not m: return []
    try: return json.loads(m.group(0))
    except Exception: return []

batches = [rows[i:i+BATCH] for i in range(0,len(rows),BATCH)]
results = []
for i,b in enumerate(batches):
    user = "\n\n".join(f"ROW {j+1}: gene={r['gene']} | form={r['entity']} | evidence=\"{str(r['verbatim'])[:2000]}\"" for j,r in enumerate(b))
    raw = call_22(user)
    arr = parse_array(raw) if raw else []
    for j,r in enumerate(b):
        js = arr[j] if j < len(arr) else {}
        results.append({"gene":r["gene"],"entity":r["entity"],"true_label":r["true_label"],
                        "mech":(js.get("mechanistic") or "").upper(),
                        "role":(js.get("role") or "").upper(),
                        "direction":(js.get("direction") or "").upper()})
    print(f"batch {i+1}/{len(batches)}", flush=True)
    time.sleep(0.5)

df = pd.DataFrame(results)
df.to_csv(os.path.join(REV, "_work_R1_C1_benchmark_nccd_entity_tuned_results.csv"), index=False)
p = df[df["true_label"]=="POSITIVE"]; n = df[df["true_label"]=="NEGATIVE"]
TP=(p["mech"]=="YES").sum(); FN=(p["mech"]!="YES").sum()
TN=(n["mech"]!="YES").sum(); FP=(n["mech"]=="YES").sum()
rec=TP/(TP+FN); spec=TN/(TN+FP); prec=TP/(TP+FP) if (TP+FP) else 0
fpr=FP/(FP+TN); disc=rec-fpr; f1=2*prec*rec/(prec+rec) if (prec+rec) else 0
print(f"\n=== TUNED rules (relaxed R3, R5) on entity-specific benchmark ===")
print(f"positives {len(p)} | negatives {len(n)}")
print(f"TP={TP} FN={FN} FP={FP} TN={TN}")
print(f"recall={rec:.3f} specificity={spec:.3f} precision={prec:.3f} FPR={fpr:.3f} discrimination={disc:.3f} F1={f1:.3f}")
def wilson(k,nn,z=1.96):
    if nn==0: return (0,0)
    pp=k/nn; d=1+z*z/nn; c=(pp+z*z/(2*nn))/d; h=z*((pp*(1-pp)/nn+z*z/(4*nn*nn))**0.5)/d
    return max(0,c-h), min(1,c+h)
for nm,k,nn in [("recall",TP,len(p)),("specificity",TN,len(n)),("precision",TP,TP+FP)]:
    lo,hi=wilson(k,nn); print(f"  {nm} Wilson 95% CI: {lo:.3f}-{hi:.3f}")
