"""Accept an exported layer comparison only if it matches a fresh projection of claims.json and the validated results.

Usage: python3 website/tools/check_export.py <export.json>   (run from the package folder)
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "build"))
from project_data import build  # noqa: E402


def check(path):
    exp = json.load(open(path))
    data = build()
    problems = []
    for key in ("schema", "package_version", "data_sha256"):
        if exp.get(key) != data[key]:
            problems.append(f"{key} {exp.get(key)!r} does not match the current data ({data[key]!r})")
    if exp.get("kind") != "layer comparison":
        problems.append("kind is not 'layer comparison'")
    rows = {r["layer"]: r for r in data["layers"]}
    claim_ids = {c["id"] for c in data["claims"]}
    needed = set()
    for role in ("inspected", "compared"):
        row = exp.get(role) or {}
        ref = rows.get(row.get("layer"))
        if ref is None:
            problems.append(f"{role}: unknown layer {row.get('layer')!r}")
        elif row != ref:
            problems.append(f"{role}: values for {ref['layer']} differ from the projection")
        else:
            needed.update(ref["claim_ids"])
    ids = exp.get("claim_ids", [])
    if not set(ids) <= claim_ids:
        problems.append(f"unknown claim ids {sorted(set(ids) - claim_ids)}")
    if not needed <= set(ids):
        problems.append(f"missing claim ids {sorted(needed - set(ids))}")
    return problems


if __name__ == "__main__":
    problems = check(sys.argv[1])
    for p in problems:
        print("REJECT", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)
