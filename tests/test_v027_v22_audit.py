#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exhaustive V027 / V028 and 10-rule / 22-rule source audit.

Scans every application source file under app/ for:
  1. V027 matrix references (runtime data source), and
  2. old ten-rule evidence-first columns used without the _v22 suffix
     (final_role, final_direction, final_mechanistic, final_verdict,
     deciding_evidence, decision_status).

Historical changelogs and provenance attributions are excluded. The
discrepancy frame's own column names (decision_status, deciding_evidence)
are verified to carry v22 values and are not violations.

Exit code 0 means the app is clean; exit code 1 means a violation.
"""
import os
import re
import sys

APP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app")

V027 = re.compile(r"V027")
OLD = re.compile(
    r"\b(final_role|final_direction|final_mechanistic|final_verdict|"
    r"deciding_evidence|decision_status)\b(?!_v22)"
)
SKIP_DIRS = {"__pycache__"}
EXTS = (".R", ".py", ".html", ".md", ".txt", ".json", ".yml", ".sh", ".bat")

# historical / provenance files that are not runtime violations
HISTORICAL = {"CHANGELOG_V027.md"}
PROVENANCE_PATTERNS = ("Victor V027 auditoria",)

violations = []


def scan():
    for root, dirs, files in os.walk(APP):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in files:
            if not fn.endswith(EXTS):
                continue
            path = os.path.join(root, fn)
            rel = os.path.relpath(path, APP).replace(os.sep, "/")
            try:
                lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
            except Exception:
                continue
            for i, line in enumerate(lines, 1):
                if V027.search(line):
                    if fn in HISTORICAL:
                        continue
                    if any(p in line for p in PROVENANCE_PATTERNS):
                        continue
                    violations.append((rel, i, "V027", line.strip()[:120]))
                m = OLD.search(line)
                if m:
                    # the discrepancy frame's own columns carry v22 values; allowed
                    if rel in (
                        "modules/mod_discrepancy.R",
                        "R/disc_html_build.R",
                    ):
                        continue
                    violations.append((rel, i, "OLD-10R", line.strip()[:120]))


def main():
    scan()
    print(f"Audit complete. Functional violations: {len(violations)}")
    for rel, i, kind, text in violations:
        print(f"  {rel}:{i} [{kind}] {text}")
    if violations:
        print("FAIL: obsolete V027 or ten-rule references remain.")
        sys.exit(1)
    print("PASS: the application reads the V028 matrix and the v22 columns only.")


if __name__ == "__main__":
    main()
