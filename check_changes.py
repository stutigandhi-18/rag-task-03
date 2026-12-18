"""Compare baseline and improved passages.

Usage:
  python check_changes.py --baseline generated/task03-baseline.jsonl \
                          --improved generated/task03-improved.jsonl \
                          [--show PASSAGE_ID ...]
"""
import argparse
import json
import re


def load(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f]


def norm(t):                      # only whitespace and hyphens may differ
    return re.sub(r"[\s-]", "", t)


ap = argparse.ArgumentParser()
ap.add_argument("--baseline", required=True)
ap.add_argument("--improved", required=True)
ap.add_argument("--show", nargs="*", default=[])
a = ap.parse_args()

base, imp = load(a.baseline), load(a.improved)
assert len(base) == len(imp), "passage count changed"
bad = 0
for b, i in zip(base, imp):
    for k in ("passage_id", "document_id", "physical_page_number", "source_page_ids"):
        assert b[k] == i[k], f"{k} changed in {b['passage_id']}"
    nb, ni = norm(b["text"]), norm(i["text"])
    if ni not in nb or len(ni) < 0.9 * len(nb):
        bad += 1
        print("REVIEW:", b["passage_id"], len(nb), len(ni))
print(f"{len(base)} passages, IDs and page IDs unchanged, {bad} to review")

by_id = {b["passage_id"]: (b, i) for b, i in zip(base, imp)}
for pid in a.show:
    b, i = by_id[pid]
    print("\n==", pid, i["source_page_ids"])
    print("BEFORE:", repr(b["text"][:350]), "...", repr(b["text"][-120:]))
    print("AFTER :", repr(i["text"][:350]), "...", repr(i["text"][-120:]))