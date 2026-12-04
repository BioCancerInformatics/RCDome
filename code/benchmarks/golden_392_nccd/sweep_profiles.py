import os, json, time, urllib.request, re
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

def load_system(fname):
    pmd = open(os.path.join(REV, fname), encoding="utf-8").read()
    s = pmd.split("SYSTEM (22-rule classifier, RCDome matrix):", 1)[1].strip()
    return s.replace(
        'OUTPUT: return ONLY a JSON object per row: {"gene":"...","form":"...","mechanistic":"...","role":"...","direction":"...","decision_status":"...","deciding_evidence":"exact fragment","reason":"one short sentence"}',
        'OUTPUT: return ONLY a JSON array, one object per row, in the SAME ORDER. Each object exactly: {"gene":"...","form":"...","mechanistic":"...","role":"...","direction":"...","decision_status":"...","deciding_evidence":"exact fragment","reason":"one short sentence"}')

BASE_SYS = load_system("_work_R1_C1_22rule_classifier_prompt.md")
V6_SYS = load_system("_work_R1_C1_22rule_classifier_prompt_tuned_v6.md")

PROFILES = {
    "base": BASE_SYS,
    "v6": V6_SYS,
    "v7-A": V6_SYS.replace(
        "is required for, is necessary for, is essential for, contributes to, participates in), not merely co-occurring.",
        "is required for, is necessary for, is essential for, contributes to, participates in, is associated with, is linked to, is involved in), not merely co-occurring."),
    "v7-B": V6_SYS.replace(
        "(regulates, limits, promotes, inhibits, executes, or is mechanistically associated with that form)",
        "(regulates, limits, promotes, inhibits, executes, is mechanistically associated with, is associated with, is linked to, or is involved in that form)"),
}

bench = pd.read_csv(os.path.join(REV, "_work_R1_C1_benchmark_nccd_entity.csv"), dtype=str)
bench = bench.drop_duplicates(subset=["gene", "entity"], keep="first")
rows = bench.to_dict("records")
batches = [rows[i:i + BATCH] for i in range(0, len(rows), BATCH)]

def call_22(user_text, system, tries=4):
    body = {"model": "deepseek-chat", "temperature": 0, "response_format": {"type": "json_object"},
            "max_tokens": 8192, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user_text}]}
    data = json.dumps(body).encode("utf-8")
    for i in range(tries):
        try:
            req = urllib.request.Request(URL, data=data, headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"})
            resp = json.loads(urllib.request.urlopen(req, timeout=300).read().decode("utf-8"))
            if "error" in resp:
                time.sleep(10 * (i + 1)); continue
            return resp["choices"][0]["message"]["content"].strip()
        except Exception:
            if i == tries - 1:
                return None
            time.sleep(8 * (i + 1))
    return None

def parse_array(s):
    if not s:
        return []
    s = re.sub(r"^```(json)?\s*", "", s.strip())
    s = re.sub(r"\s*```$", "", s)
    m = re.search(r"\[.*\]", s, re.S)
    if not m:
        return []
    try:
        return json.loads(m.group(0))
    except Exception:
        return []

def run_profile(name, system):
    results = []
    for i, b in enumerate(batches):
        user = "\n\n".join(f"ROW {j+1}: gene={r['gene']} | form={r['entity']} | evidence=\"{str(r['verbatim'])[:2000]}\"" for j, r in enumerate(b))
        raw = call_22(user, system)
        arr = parse_array(raw) if raw else []
        for j, r in enumerate(b):
            js = arr[j] if j < len(arr) else {}
            results.append({"gene": r["gene"], "form": r["entity"], "true_label": r["true_label"],
                            "mech": (js.get("mechanistic") or "").upper()})
        print(f"  {name} batch {i+1}/{len(batches)}", flush=True)
        time.sleep(0.5)
    df = pd.DataFrame(results)
    df.to_csv(os.path.join(REV, f"_work_R1_C1_sweep_392_{name}_results.csv"), index=False)
    return df

def metrics(df):
    p = df[df["true_label"] == "POSITIVE"]
    n = df[df["true_label"] == "NEGATIVE"]
    TP = (p["mech"] == "YES").sum()
    FN = (p["mech"] != "YES").sum()
    TN = (n["mech"] != "YES").sum()
    FP = (n["mech"] == "YES").sum()
    rec = TP / (TP + FN)
    spec = TN / (TN + FP)
    prec = TP / (TP + FP) if (TP + FP) else 0
    fpr = FP / (FP + TN)
    disc = rec - fpr
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0
    return dict(TP=TP, FN=FN, FP=FP, TN=TN, rec=rec, spec=spec, prec=prec, fpr=fpr, disc=disc, f1=f1)

summary = {}
for name in ["base", "v7-A", "v7-B"]:
    print(f"=== profile {name} ===", flush=True)
    df = run_profile(name, PROFILES[name])
    summary[name] = metrics(df)

# load v6 from earlier run
v6_df = pd.read_csv(os.path.join(REV, "_work_R1_C1_golden_392_tuned_v6_results.csv"), dtype=str)
summary["v6"] = metrics(v6_df)

print("\n=== 392 sweep comparison ===")
print(f"{'profile':8s} {'rec':>7s} {'spec':>7s} {'prec':>7s} {'FPR':>7s} {'disc':>7s} {'F1':>7s}")
for name in ["base", "v6", "v7-A", "v7-B"]:
    m = summary[name]
    print(f"{name:8s} {m['rec']:.3f} {m['spec']:.3f} {m['prec']:.3f} {m['fpr']:.3f} {m['disc']:.3f} {m['f1']:.3f}")
json.dump(summary, open(os.path.join(REV, "_work_R1_C1_sweep_392_summary.json"), "w"), indent=2)
