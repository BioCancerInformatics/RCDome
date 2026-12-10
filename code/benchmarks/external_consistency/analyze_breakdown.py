"""analyze_breakdown.py — C10 missed-positive breakdown from the classifier output.

PROVENANCE REPAIR (2026-12-09). The response's "context-level versus sibling-form"
breakdown was produced by a method that was never saved. It is in fact a direct
count of the 22-rule classifier's ``mechanistic`` field among the positives, which
the classifier prompt defines as follows:

- ``YES``            -> recovered (a single sentence states the causal claim)
- ``NO``             -> context-level (the evidence carries the context but there is
                        no single-sentence causal claim; Rule R9)
- ``OUT_OF_CONTEXT`` -> sibling-form (the verbatim supports a different RCD entity
                        than the queried one; Rule R6)
- empty / other      -> other

This script reproduces the historical counts from any benchmark results CSV and
prints the breakdown with percentages of the positive set.

Input: a benchmark results CSV with columns gene, form, true_label, mech.
"""
import csv
import sys
from collections import Counter


def breakdown(path):
    pos = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["true_label"] == "POSITIVE":
                pos.append(r["mech"])
    c = Counter(pos)
    n = len(pos)
    yes = c.get("YES", 0)
    no = c.get("NO", 0)
    ooc = c.get("OUT_OF_CONTEXT", 0)
    other = n - yes - no - ooc
    print(f"positives {n}")
    print(f"recovered YES {yes} ({yes/n*100:.1f}%)")
    print(f"context-level NO {no} ({no/n*100:.1f}%)")
    print(f"sibling-form OUT_OF_CONTEXT {ooc} ({ooc/n*100:.1f}%)")
    print(f"other {other} ({other/n*100:.1f}%)")


if __name__ == "__main__":
    breakdown(sys.argv[1])
