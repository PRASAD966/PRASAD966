#!/usr/bin/env python3
"""Validate data/github.json structure. Exit 1 on failure."""
import json
import sys
from pathlib import Path

p = Path(__file__).resolve().parent.parent / "data" / "github.json"
d = json.loads(p.read_text(encoding="utf-8"))
problems = []
for k in ("generatedAt", "scope", "user", "stars", "repos", "languages", "contributions", "pullRequests", "errors"):
    if k not in d:
        problems.append(f"missing key {k}")
if not isinstance(d.get("repos"), list):
    problems.append("repos must be a list")
for r in d.get("repos") or []:
    for k in ("name", "url", "pushedAt"):
        if not r.get(k):
            problems.append(f"repo missing {k}: {r}")
c = d.get("contributions")
if c and not all({"date", "count"} <= set(x) and x["count"] >= 0 for x in c["days"]):
    problems.append("bad contribution day")
blob = json.dumps(d).lower()
for needle in ("ghp_", "gho_", "github_pat_", "@gmail.com", "+91"):
    if needle in blob:
        problems.append(f"sensitive pattern in data: {needle}")
if problems:
    print("INVALID:", *problems, sep="\n  ")
    sys.exit(1)
print("data/github.json valid")
