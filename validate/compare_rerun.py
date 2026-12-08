"""Compare a clean rerun of the sealed extension with the first run, by the PROTOCOL.md rerun rule.

Rule: D_mean within 0.5 points and the same decision branch. Every per-split
accuracy, count and seed is also compared and reported; timings are excluded.

Usage: python3 validate/compare_rerun.py <first_run_dir> <rerun_dir> <receipt.json.gz> <out.json> <command>
"""
import gzip
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D_TOL = 0.005


def branch(decision):
    return str(decision).split(":")[0].strip()


def main(first_dir, rerun_dir, receipt_path, out_path, command):
    a = json.load(open(os.path.join(first_dir, "extension.json")))
    b = json.load(open(os.path.join(rerun_dir, "extension.json")))
    with gzip.open(receipt_path, "rt") as f:
        receipt = json.load(f)
    diffs = []
    for key in ("classes", "grids", "svm_C"):
        if a[key] != b[key]:
            diffs.append({"field": key, "first": a[key], "rerun": b[key]})
    max_acc_diff = 0.0
    for sa, sb in zip(a["splits"], b["splits"]):
        for key in ("seed", "train_images", "test_images"):
            if sa[key] != sb[key]:
                diffs.append({"field": f"splits[{sa['seed']}].{key}", "first": sa[key], "rerun": sb[key]})
        for feat, v in sa["acc"].items():
            max_acc_diff = max(max_acc_diff, abs(v - sb["acc"].get(feat, float("inf"))))
    if len(a["splits"]) != len(b["splits"]):
        diffs.append({"field": "splits", "first": len(a["splits"]), "rerun": len(b["splits"])})
    d_diff = abs(a["analysis"]["D_mean"] - b["analysis"]["D_mean"])
    if d_diff > D_TOL:
        diffs.append({"field": "analysis.D_mean", "first": a["analysis"]["D_mean"], "rerun": b["analysis"]["D_mean"]})
    if branch(a["analysis"]["decision"]) != branch(b["analysis"]["decision"]):
        diffs.append({"field": "analysis.decision", "first": a["analysis"]["decision"], "rerun": b["analysis"]["decision"]})
    if receipt.get("returncode") != 0:
        diffs.append({"field": "receipt.returncode", "first": 0, "rerun": receipt.get("returncode")})
    record = {
        "label": "clean rerun",
        "environment": "same locked environment (environment/.venv from uv.lock, no rebuild); PYTHONDONTWRITEBYTECODE=1 and python -B",
        "commands": [command],
        "compared": ["classes", "grids", "svm_C", "splits[].seed", "splits[].train_images", "splits[].test_images",
                     "analysis.D_mean", "analysis.decision"],
        "reported_not_gated": {"max_abs_accuracy_difference": max_acc_diff, "D_mean_abs_difference": d_diff,
                               "exact_match_all_accuracies": max_acc_diff == 0.0},
        "excluded_fields": ["total_seconds", "progress extract seconds", "started.txt"],
        "tolerances": {"analysis.D_mean": D_TOL, "analysis.decision": "same branch", "counts and seeds": "exact"},
        "matched": not diffs,
        "differences": diffs,
        "outputs": [os.path.relpath(p, PKG) for p in (os.path.join(rerun_dir, "extension.json"), receipt_path)],
    }
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"matched": record["matched"], "differences": diffs, **record["reported_not_gated"]}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:6])
