import os, json, time, urllib.request, re, sys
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

# load the 22-rule SYSTEM prompt
pmd = open(os.path.join(REV, "_work_R1_C1_22rule_classifier_prompt.md"), encoding="utf-8").read()
SYSTEM = pmd.split("SYSTEM (22-rule classifier, RCDome matrix):",1)[1].strip()
# adapt OUTPUT for batch array
SYSTEM = SYSTEM.replace('OUTPUT: return ONLY a JSON object per row: {"gene":"...","form":"...","mechanistic":"...","role":"...","direction":"...","decision_status":"...","deciding_evidence":"exact fragment","reason":"one short sentence"}',
                        'OUTPUT: return ONLY a JSON array, one object per row, in the SAME ORDER. Each object exactly: {"gene":"...","form":"...","mechanistic":"...","role":"...","direction":"...","decision_status":"...","deciding_evidence":"exact fragment","reason":"one short sentence"}')

def call_22(user_text, tries=4):
    body = {"model":"deepseek-chat","temperature":0,"response_format":{"type":"json_object"},
            "max_tokens":8192,
            "messages":[{"role":"system","content":SYSTEM},{"role":"user","content":user_text}]}
    data = json.dumps(body).encode("utf-8")
    for i in range(tries):
        try:
            req = urllib.request.Request(URL, data=data, headers={"Authorization":f"Bearer {API_KEY}","Content-Type":"application/json"})
            resp = json.loads(urllib.request.urlopen(req, timeout=300).read().decode("utf-8"))
            if "error" in resp:
                time.sleep(10*(i+1)); continue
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

bench = pd.read_csv(os.path.join(REV, "_work_R1_C1_benchmark_nccd_566.csv"), dtype=str)
rows = bench.to_dict("records")
print("benchmark pairs:", len(rows))

def process_batch(batch):
    user = "\n\n".join(f"ROW {j+1}: gene={r['gene']} | form={r['entity']} | evidence=\"{str(r['verbatim'])[:2000]}\"" for j,r in enumerate(batch))
    raw = call_22(user)
    arr = parse_array(raw) if raw else []
    out = []
    for j,r in enumerate(batch):
        js = arr[j] if j < len(arr) else {}
        out.append({"gene":r["gene"],"entity":r["entity"],"true_label":r["true_label"],
                    "true_role":r.get("role",""),"true_direction":r.get("direction",""),
                    "mech":(js.get("mechanistic") or "").upper(),
                    "role":(js.get("role") or "").upper(),
                    "direction":(js.get("direction") or "").upper()})
    return out

batches = [rows[i:i+BATCH] for i in range(0,len(rows),BATCH)]
print("batches:", len(batches))

results = []
for i,b in enumerate(batches):
    res = process_batch(b)
    results.extend(res)
    print(f"batch {i+1}/{len(batches)} done", flush=True)
    time.sleep(0.5)

df = pd.DataFrame(results)
df.to_csv(os.path.join(REV, "_work_R1_C1_benchmark_nccd_results.csv"), index=False)

# metrics
pos = df[df["true_label"]=="POSITIVE"]; neg = df[df["true_label"]=="NEGATIVE"]
TP = (pos["mech"]=="YES").sum(); FN = (pos["mech"]!="YES").sum()
TN = (neg["mech"]=="NO").sum(); FP = (neg["mech"]!="NO").sum()
recall = TP/(TP+FN); spec = TN/(TN+FP); prec = TP/(TP+FP) if (TP+FP) else 0
tpr = recall; fpr = FP/(FP+TN); disc = tpr - fpr
f1 = 2*prec*recall/(prec+recall) if (prec+recall) else 0

print(f"\n=== 22-rule benchmark on NCCD golden set ===")
print(f"positives {len(pos)} | negatives {len(neg)}")
print(f"TP={TP} FN={FN} FP={FP} TN={TN}")
print(f"recall (sensitivity) = {recall:.3f}")
print(f"specificity = {spec:.3f}")
print(f"precision = {prec:.3f}")
print(f"FPR = {fpr:.3f}")
print(f"discrimination (TPR-FPR) = {disc:.3f}")
print(f"F1 = {f1:.3f}")

def wilson(k, n, z=1.96):
    if n==0: return (0,0)
    p = k/n
    denom = 1 + z*z/n
    center = (p + z*z/(2*n))/denom
    half = z*((p*(1-p)/n + z*z/(4*n*n))**0.5)/denom
    return max(0,center-half), min(1,center+half)
for name,k,n in [("recall",TP,len(pos)),("specificity",TN,len(neg)),("precision",TP,TP+FP)]:
    lo,hi = wilson(k,n)
    print(f"{name} Wilson 95% CI: {lo:.3f} - {hi:.3f}")

print("\nsaved -> _work_R1_C1_benchmark_nccd_results.csv")
