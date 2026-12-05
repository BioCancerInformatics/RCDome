import json, os
import pandas as pd

BASE = r"D:\Pré-artigo 5-optosis model\Cellular_Spatial_RCD_manuscript\RCDome_manuscript"
REV = os.path.join(BASE, "Submission FAI", "Round R1 reviews")

# --- load the three arms ---
# 10-rule: matrix final_* labels (no verbatim check, always treated as valid)
m = pd.read_csv(os.path.join(BASE, "RCDome_distribution", "data", "unified_gene_rcd_matrix_V028.csv"),
                dtype=str, low_memory=False)
u = m.drop_duplicates(["gene_symbol", "rcd_form_canonical"], keep="first")
df = u[["gene_symbol", "rcd_form_canonical", "final_mechanistic", "final_role", "final_direction"]].copy()

# 22-rule: original results (discordant + concordant), with verbatim_ok
orig = pd.DataFrame(
    [json.loads(l) for l in open(os.path.join(REV, "_work_R1_C1_22rule_matrix_v22_columns.jsonl"), encoding="utf-8") if l.strip()]
    + [json.loads(l) for l in open(os.path.join(REV, "_work_R1_C1_22rule_matrix_v22_columns_agreed.jsonl"), encoding="utf-8") if l.strip()]
)
df = df.merge(orig[["gene_symbol", "rcd_form_canonical", "final_mechanistic_v22", "final_role_v22",
                    "final_direction_v22", "verbatim_ok"]],
              on=["gene_symbol", "rcd_form_canonical"], how="left", suffixes=("", "_orig"))

# tuned: tuned v6 results, with verbatim_ok
tuned = pd.DataFrame(
    [json.loads(l) for l in open(os.path.join(REV, "_work_R1_C1_22rule_matrix_v22_columns_tuned_v6.jsonl"), encoding="utf-8") if l.strip()]
)
df = df.merge(tuned[["gene_symbol", "rcd_form_canonical", "final_mechanistic_v22", "final_role_v22",
                    "final_direction_v22", "verbatim_ok"]],
              on=["gene_symbol", "rcd_form_canonical"], how="left", suffixes=("_orig", "_tuned"))

# canonical column names
cols10 = ["final_mechanistic", "final_role", "final_direction"]
cols22 = ["final_mechanistic_v22_orig", "final_role_v22_orig", "final_direction_v22_orig"]
colst = ["final_mechanistic_v22_tuned", "final_role_v22_tuned", "final_direction_v22_tuned"]
v_orig = "verbatim_ok_orig"
v_tuned = "verbatim_ok_tuned"

for c in cols10 + cols22 + colst + [v_orig, v_tuned]:
    df[c] = df[c].fillna("").str.upper()

# --- consistent denominator: verbatim-valid in BOTH verbatim-checked arms ---
# the 10-rule has no verbatim check, so it is always valid
valid = df[(df[v_orig] == "YES") & (df[v_tuned] == "YES")].copy()
rejected = df[(df[v_orig] != "YES") | (df[v_tuned] != "YES")].copy()

print(f"total rows {len(df)} | verbatim-valid intersection {len(valid)} | rejected (either arm) {len(rejected)}")
print(f"  original 22-rule rejected: {(df[v_orig]=='NO').sum()} | tuned rejected: {(df[v_tuned]=='NO').sum()}")

# --- headline numbers on the verbatim-valid intersection ---
print("\n=== HEADLINE NUMBERS (verbatim-valid intersection) ===")
for name, mc, rc in [("10-rule", cols10[0], cols10[1]), ("22-rule", cols22[0], cols22[1]),
                     ("tuned-22", colst[0], colst[1])]:
    yes = (valid[mc] == "YES").sum()
    exe = (valid[rc] == "EXECUTOR").sum()
    reg = (valid[rc] == "REGULATOR").sum()
    mar = (valid[rc] == "MARKER").sum()
    unc = (valid[rc] == "UNCERTAIN").sum()
    print(f"  {name}: YES {yes} | EXECUTOR {exe} | REGULATOR {reg} | MARKER {mar} | UNCERTAIN {unc}")

# --- pairwise agreement on the verbatim-valid intersection ---
print("\n=== PAIRWISE AGREEMENT (verbatim-valid intersection) ===")
pairs = [("10 vs 22", cols10, cols22), ("10 vs tuned", cols10, colst), ("22 vs tuned", cols22, colst)]
for label, A, B in pairs:
    line = f"  {label}:"
    for i, dim in enumerate(["mechanistic", "role", "direction"]):
        agree = (valid[A[i]] == valid[B[i]]).sum()
        line += f" {dim} {agree/len(valid)*100:.1f}%"
    print(line)

# --- unique genes for executors and regulators, on the verbatim-valid intersection ---
print("\n=== UNIQUE GENES (verbatim-valid intersection) ===")
for name, rc in [("tuned-22", colst[1]), ("22-rule", cols22[1])]:
    exe = valid[valid[rc] == "EXECUTOR"]
    reg = valid[valid[rc] == "REGULATOR"]
    print(f"  {name} EXECUTOR: {len(exe)} pairs, {exe['gene_symbol'].nunique()} unique genes")
    print(f"  {name} REGULATOR: {len(reg)} pairs, {reg['gene_symbol'].nunique()} unique genes")

# save
valid.to_csv(os.path.join(REV, "_work_R1_C1_threeway_comparison_valid.csv"), index=False)
rejected.to_csv(os.path.join(REV, "_work_R1_C1_threeway_comparison_rejected.csv"), index=False)
print("\nsaved -> _work_R1_C1_threeway_comparison_valid.csv and _rejected.csv")
