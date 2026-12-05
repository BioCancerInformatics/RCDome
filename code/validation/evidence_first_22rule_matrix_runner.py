import os, json, time, urllib.request, re, sys, smtplib, ssl, datetime as dt
from email.mime.text import MIMEText
from concurrent.futures import ThreadPoolExecutor, as_completed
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
SMTP_USER = env.get("SMTP_USER", "")
SMTP_PASS = env.get("SMTP_PASS", "")
URL = "https://api.deepseek.com/chat/completions"
BATCH = 25

SYSTEM = ""  # loaded from the prompt file in main()


def norm(s):
    return re.sub(r"\s+", " ", s or "").strip()


def is_verbatim(sentence, source):
    s, a = norm(sentence).lower(), norm(source).lower()
    return bool(s) and bool(a) and s in a


def call_22(user_text, tries=4):
    body = {"model": "deepseek-chat", "temperature": 0,
            "response_format": {"type": "json_object"},
            "max_tokens": 8192,
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": user_text}]}
    data = json.dumps(body).encode("utf-8")
    for i in range(tries):
        try:
            req = urllib.request.Request(URL, data=data,
                                         headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"})
            resp = json.loads(urllib.request.urlopen(req, timeout=300).read().decode("utf-8"))
            if "error" in resp:
                time.sleep(10 * (i + 1)); continue
            usage = resp.get("usage", {})
            pt = usage.get("prompt_tokens", 0)
            ct = usage.get("completion_tokens", 0)
            return resp["choices"][0]["message"]["content"].strip(), pt, ct
        except Exception:
            if i == tries - 1:
                return None, 0, 0
            time.sleep(8 * (i + 1))
    return None, 0, 0


def parse_array(s):
    if not s:
        return []
    s = re.sub(r"^```(json)?\s*", "", s.strip())
    s = re.sub(r"\s*```$", "", s)
    # greedy match from first '[' to last ']' is safe: the prompt returns only the JSON array
    m = re.search(r"\[.*\]", s, re.S)
    if not m:
        return []
    try:
        return json.loads(m.group(0))
    except Exception:
        return []


def build_user(row):
    ev = str(row.get("deciding_evidence") or "").strip()[:2000]
    parts = [
        f"gene={row.get('gene_symbol','')}",
        f"form={row.get('rcd_form_canonical','')}",
        f"evidence_source={row.get('evidence_source','')}",
        f"deepseek_mech={row.get('cot_mechanistic','')}",
        f"deepseek_role={row.get('cot_role','')}",
        f"deepseek_dir={row.get('cot_direction','')}",
        f"consensus_mech={row.get('consensus_mechanistic','')}",
        f"consensus_role={row.get('consensus_role','')}",
        f"consensus_dir={row.get('consensus_direction','')}",
        f"gpt4o={row.get('gpt4o_verdict','')}",
        f"curator1={row.get('curator_1_verdict','')}",
        f"curator2={row.get('curator_2_verdict','')}",
        f'evidence="{ev}"',
    ]
    return "\n".join(parts)


def process_batch(batch):
    user_text = "\n\n".join(f"ROW {j+1}:\n{build_user(r)}" for j, r in enumerate(batch))
    raw, pt, ct = call_22(user_text)
    arr = parse_array(raw) if raw else []
    recs = []
    for j, row in enumerate(batch):
        js = arr[j] if j < len(arr) else {}
        deciding = (js.get("deciding_evidence") or "")
        source_ev = str(row.get("deciding_evidence") or "")
        verbatim = is_verbatim(deciding, source_ev)
        if verbatim:
            rec = {
                "key": f"{row['gene_symbol']}|{row['rcd_form_canonical']}",
                "gene_symbol": row["gene_symbol"],
                "rcd_form_canonical": row["rcd_form_canonical"],
                "final_mechanistic_v22": (js.get("mechanistic") or "").upper(),
                "final_role_v22": (js.get("role") or "").upper(),
                "final_direction_v22": (js.get("direction") or "").upper(),
                "decision_status_v22": (js.get("decision_status") or "").upper(),
                "deciding_evidence_v22": deciding[:2000],
                "reason_v22": (js.get("reason") or "")[:500],
                "verbatim_ok": "YES",
            }
        else:
            rec = {
                "key": f"{row['gene_symbol']}|{row['rcd_form_canonical']}",
                "gene_symbol": row["gene_symbol"],
                "rcd_form_canonical": row["rcd_form_canonical"],
                "final_mechanistic_v22": "",
                "final_role_v22": "",
                "final_direction_v22": "",
                "decision_status_v22": "REJECTED_NON_VERBATIM",
                "deciding_evidence_v22": deciding[:2000],
                "reason_v22": "rejected: deciding_evidence not an exact substring of source",
                "verbatim_ok": "NO",
            }
        recs.append(rec)
    return recs, pt, ct


def send_email(subject, body, to):
    if not SMTP_USER or not SMTP_PASS:
        print("EMAIL SKIPPED (no SMTP credentials).")
        return
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = SMTP_USER
    msg["To"] = to
    try:
        ctx = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ctx, timeout=30) as s:
            s.login(SMTP_USER, SMTP_PASS)
            s.sendmail(SMTP_USER, [to], msg.as_string())
        print(f"email sent to {to}")
    except Exception as e:
        print(f"email failed: {e}")


def load_done_keys(jsonl_path):
    done = set()
    if os.path.exists(jsonl_path):
        with open(jsonl_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                    if obj.get("key"):
                        done.add(obj["key"])
                except Exception:
                    pass
    return done



def main():
    global SYSTEM
    prompt_path = sys.argv[6] if len(sys.argv) > 6 else os.path.join(REV, "_work_R1_C1_22rule_classifier_prompt.md")
    with open(prompt_path, encoding="utf-8") as f:
        SYSTEM = f.read().split("SYSTEM (22-rule classifier, RCDome matrix):",1)[1].strip()
    SYSTEM = SYSTEM.replace('OUTPUT: return ONLY a JSON object per row: {"gene":"...","form":"...","mechanistic":"...","role":"...","direction":"...","decision_status":"...","deciding_evidence":"exact fragment","reason":"one short sentence"}',
                            'OUTPUT: return ONLY a JSON array, one object per row, in the SAME ORDER. No prose, no markdown fences. Each object exactly: {"gene":"...","form":"...","mechanistic":"...","role":"...","direction":"...","decision_status":"...","deciding_evidence":"exact fragment","reason":"one short sentence"}')
    limit = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else None
    workers = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 4
    notify = sys.argv[3] if len(sys.argv) > 3 else "quique@uenf.br"
    status_csv = sys.argv[4] if len(sys.argv) > 4 else "UNIFORM_PIPELINE,DELTA_ADJUDICATED"
    out_suffix = sys.argv[5] if len(sys.argv) > 5 else ""

    matrix_path = os.path.join(BASE, "RCDome_distribution", "data", "unified_gene_rcd_matrix_V028.csv")
    out_path = os.path.join(REV, f"_work_R1_C1_22rule_matrix_v22_columns{out_suffix}.jsonl")

    m = pd.read_csv(matrix_path, dtype=str, low_memory=False)
    u = m.drop_duplicates(["gene_symbol", "rcd_form_canonical"], keep="first")
    statuses = [s.strip() for s in status_csv.split(",") if s.strip()]
    u = u[u["decision_status"].isin(statuses)].copy()
    if limit is not None:
        u = u.head(limit)
    total = len(u)

    done = load_done_keys(out_path)
    rows = [r for r in u.to_dict("records") if f"{r['gene_symbol']}|{r['rcd_form_canonical']}" not in done]
    pending = len(rows)

    start = dt.datetime.now()
    print(f"START {start:%Y-%m-%d %H:%M:%S}")
    print(f"pairs total {total} | already done {len(done)} | pending {pending} | workers {workers} | notify {notify}")

    if pending == 0:
        print("nothing to do.")
        return

    batches = [rows[i:i + BATCH] for i in range(0, len(rows), BATCH)]
    print(f"batches: {len(batches)} of {BATCH} rows")

    f_out = open(out_path, "a", encoding="utf-8")
    t0 = time.time()
    total_pt = 0
    total_ct = 0
    completed = 0
    n_rejected = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futures = {ex.submit(process_batch, b): b for b in batches}
        for fut in as_completed(futures):
            try:
                recs, pt, ct = fut.result()
                total_pt += pt
                total_ct += ct
                for rec in recs:
                    f_out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    if rec["verbatim_ok"] == "NO":
                        n_rejected += 1
                f_out.flush()
            except Exception as e:
                print("batch error:", repr(e)[:120], flush=True)
                recs = []
            completed += len(recs)
            if completed % 500 == 0 or completed == pending:
                elapsed = time.time() - t0
                rate = completed / elapsed if elapsed else 0
                eta = (pending - completed) / rate if rate else 0
                print(f"  {completed}/{pending} rows | {rate:.2f}/s | ETA {eta/3600:.1f}h | "
                      f"tokens in {total_pt} out {total_ct} | rejected {n_rejected}", flush=True)
    f_out.close()

    elapsed = time.time() - t0
    end = dt.datetime.now()
    body = (f"RCDome 22-rule matrix classification finished.\n"
            f"Start: {start:%Y-%m-%d %H:%M:%S}\n"
            f"End: {end:%Y-%m-%d %H:%M:%S}\n"
            f"Elapsed: {elapsed/3600:.2f} hours.\n"
            f"Classified this run: {completed}.\n"
            f"Total in output: {len(load_done_keys(out_path))}.\n"
            f"Rejected non-verbatim rows: {n_rejected}.\n"
            f"Tokens: prompt {total_pt}, completion {total_ct}.\n"
            f"Output: {out_path}\n")
    print(body)
    send_email("RCDome 22-rule classification DONE", body, notify)
    print("done.")


if __name__ == "__main__":
    main()
