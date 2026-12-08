"""Independent validator for the sealed extension run.

Recomputes the primary endpoint and every reported count from the raw outputs
(extension.json, progress.jsonl, the run receipt), PROTOCOL.md and the paper's
metric (mean of per-class accuracies, averaged over splits). Imports nothing
from src/ or scripts/.

Usage: python3 validate/validate_extension.py <run_dir> <receipt.json.gz> <out.json>
"""
import copy
import gzip
import hashlib
import json
import math
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = "../../cache"
IMAGE_ROOT = os.path.join(CACHE, "datasets/caltech-101/caltech-101/101_ObjectCategories")
ZIP_PATH = os.path.join(CACHE, "datasets/caltech-101/caltech-101.zip")
WEIGHTS = os.path.join(CACHE, "models/torchvision-alexnet-imagenet1k-v1/alexnet-owt-7be5be79.safetensors")

SEEDS = [0, 1, 2, 3, 4]
N_TRAIN, MAX_TEST = 30, 50
LAYERS = ["conv1", "conv2", "conv3", "conv4", "conv5"]
FEATURES = [f"{layer}@{g}" for layer in LAYERS for g in (6, 1)] + ["fc6", "fc7"]
T_975_DF4 = 2.7764451051977987
MARGIN = 0.02
EXACT = 1e-12


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def dataset_counts():
    classes = sorted(c for c in os.listdir(IMAGE_ROOT)
                     if os.path.isdir(os.path.join(IMAGE_ROOT, c)) and c != "BACKGROUND_Google")
    per_class = {c: sum(1 for n in os.listdir(os.path.join(IMAGE_ROOT, c)) if n.lower().endswith(".jpg"))
                 for c in classes}
    return per_class


def mean(xs):
    return sum(xs) / len(xs)


def sd(xs):
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    ma, mb = mean(ra), mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num / den


def branch(d_mean, lo, hi):
    if -MARGIN < lo and hi < MARGIN:
        return "H1"
    if d_mean >= MARGIN and lo > 0:
        return "H2"
    if d_mean <= -MARGIN and hi < 0:
        return "mirror"
    return "inconclusive"


def recompute(ext):
    d = [(s["acc"]["conv5@1"] - s["acc"]["conv3@1"]) - (s["acc"]["conv5@6"] - s["acc"]["conv3@6"])
         for s in ext["splits"]]
    m, s_ = mean(d), sd(d)
    half = T_975_DF4 * s_ / math.sqrt(len(d))
    mean_acc = {f: mean([s["acc"][f] for s in ext["splits"]]) for f in FEATURES}
    drops = {layer: mean_acc[f"{layer}@6"] - mean_acc[f"{layer}@1"] for layer in LAYERS}
    return {
        "D_per_split": d, "D_mean": m, "D_sd": s_, "D_ci95": [m - half, m + half],
        "branch": branch(m, m - half, m + half), "mean_acc": mean_acc, "pool_drop_by_layer": drops,
        "ordering_6x6": all(mean_acc[f"{a}@6"] < mean_acc[f"{b}@6"] for a, b in zip(LAYERS, LAYERS[1:])),
        "ordering_1x1": all(mean_acc[f"{a}@1"] < mean_acc[f"{b}@1"] for a, b in zip(LAYERS, LAYERS[1:])),
        "spearman": spearman([1, 2, 3, 4, 5], [drops[layer] for layer in LAYERS]),
    }


def close(a, b, tol=EXACT):
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(close(x, y, tol) for x, y in zip(a, b))
    return abs(a - b) <= tol


def check_run(ext, progress, counts):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    n_classes = len(counts)
    n_images = sum(counts.values())
    expected_test = sum(min(MAX_TEST, n - N_TRAIN) for n in counts.values())
    add("dataset has 101 classes and 8,677 images", n_classes == 101 and n_images == 8677,
        f"{n_classes} classes, {n_images} images")
    add("every class has more than 30 images", all(n > N_TRAIN for n in counts.values()),
        f"min {min(counts.values())}")
    add("classes field equals dataset class count", ext.get("classes") == n_classes, str(ext.get("classes")))
    add("grids are 6 and 1", list(ext.get("grids", [])) == [6, 1], str(ext.get("grids")))
    add("svm_C is 1.0", ext.get("svm_C") == 1.0, str(ext.get("svm_C")))
    splits = ext.get("splits", [])
    add("splits are seeds 0 to 4 in order", [s.get("seed") for s in splits] == SEEDS,
        str([s.get("seed") for s in splits]))
    add("each split has the 12 protocol feature sets",
        all(sorted(s.get("acc", {})) == sorted(FEATURES) for s in splits))
    add("each split has 30 x 101 = 3,030 training images",
        all(s.get("train_images") == N_TRAIN * n_classes for s in splits),
        str([s.get("train_images") for s in splits]))
    add(f"each split has {expected_test} test images (sum over classes of min(50, n - 30))",
        all(s.get("test_images") == expected_test for s in splits),
        str([s.get("test_images") for s in splits]))
    add("train and test do not overlap in count (train + test <= images)",
        all(s.get("train_images", 0) + s.get("test_images", 0) <= n_images for s in splits))
    add("all accuracies lie in [0, 1]",
        all(0.0 <= v <= 1.0 for s in splits for v in s.get("acc", {}).values()))

    if not checks[-1]["ok"] or not all(c["ok"] for c in checks[5:7]):
        return checks, None
    rec = recompute(ext)
    rep = ext.get("analysis", {})
    add("n_splits is 5", rep.get("n_splits") == 5 == len(splits))
    add("D per split recomputed", close(rec["D_per_split"], rep.get("D_per_split", [])))
    add("D mean recomputed", close(rec["D_mean"], rep.get("D_mean", 1e9)),
        f"recomputed {rec['D_mean'] * 100:.4f} points")
    add("D sd recomputed", close(rec["D_sd"], rep.get("D_sd", 1e9)), f"{rec['D_sd'] * 100:.4f} points")
    add("D 95% t(4) interval recomputed", close(rec["D_ci95"], rep.get("D_ci95", [])),
        f"[{rec['D_ci95'][0] * 100:.4f}, {rec['D_ci95'][1] * 100:.4f}] points")
    add("decision branch matches the sealed rule",
        str(rep.get("decision", "")).startswith(rec["branch"] if rec["branch"] != "mirror" else "H2 mirror")
        or (rec["branch"] == "inconclusive" and "nconclusive" in str(rep.get("decision", ""))),
        f"recomputed {rec['branch']}, reported {rep.get('decision')}")
    add("mean accuracy of all 12 feature sets recomputed",
        set(rep.get("mean_acc", {})) == set(FEATURES)
        and all(close(rec["mean_acc"][f], rep["mean_acc"][f]) for f in FEATURES))
    add("pool drop by layer recomputed",
        set(rep.get("pool_drop_by_layer", {})) == set(LAYERS)
        and all(close(rec["pool_drop_by_layer"][k], rep["pool_drop_by_layer"][k]) for k in LAYERS))
    add("ordering flags recomputed", rec["ordering_6x6"] == rep.get("ordering_6x6")
        and rec["ordering_1x1"] == rep.get("ordering_1x1"),
        f"6x6 {rec['ordering_6x6']}, 1x1 {rec['ordering_1x1']}")
    add("Spearman depth vs drop recomputed", close(rec["spearman"], rep.get("mechanism_spearman_depth_vs_drop", 9), 1e-9),
        f"{rec['spearman']:.4f}")

    add("progress.jsonl has 1 extract record and 60 accuracy records", len(progress) == 61, str(len(progress)))
    if progress:
        first = progress[0]
        add("extract record covers every image", first.get("step") == "extract" and first.get("images") == n_images,
            str(first))
        expected_keys = [(seed, f) for seed in SEEDS for f in FEATURES]
        got_keys = [(p.get("seed"), p.get("feature")) for p in progress[1:]]
        add("progress records in sealed order (seed, then feature)",
            got_keys == expected_keys)
        by_split = {s["seed"]: s["acc"] for s in splits}
        add("every progress accuracy equals extension.json bit for bit",
            all(p.get("seed") in by_split and by_split[p["seed"]].get(p.get("feature")) == p.get("acc")
                for p in progress[1:]))
    return checks, rec


def check_environment():
    checks = []
    proto = open(os.path.join(PKG, "PROTOCOL.md")).read()
    zip_expected = re.search(r"zip sha256 ([0-9a-f]{64})", proto).group(1)
    w_expected = re.search(r"safetensors sha256 ([0-9a-f]{64})", proto).group(1)
    zip_got, w_got = sha256(ZIP_PATH), sha256(WEIGHTS)
    checks.append({"name": "Caltech-101 zip sha256 equals PROTOCOL.md", "ok": zip_got == zip_expected, "detail": zip_got})
    checks.append({"name": "AlexNet safetensors sha256 equals PROTOCOL.md", "ok": w_got == w_expected, "detail": w_got})
    seal = json.load(open(os.path.join(PKG, "results/freeze.json")))
    bad = [rel for rel, dig in seal["files"].items()
           if not os.path.exists(os.path.join(PKG, rel)) or sha256(os.path.join(PKG, rel)) != dig]
    checks.append({"name": f"all {len(seal['files'])} sealed files match freeze.json", "ok": not bad,
                   "detail": ", ".join(bad) or "none changed"})
    return checks


def check_receipt(receipt_path):
    with gzip.open(receipt_path, "rt") as f:
        r = json.load(f)
    err = r.get("stderr", "") or ""
    return [
        {"name": "receipt exit code 0, not timed out", "ok": r.get("returncode") == 0 and not r.get("timed_out"),
         "detail": f"returncode {r.get('returncode')}"},
        {"name": "no ConvergenceWarning in receipt stderr (60 of 60 fits converged)",
         "ok": "ConvergenceWarning" not in err, "detail": f"stderr {len(err)} chars"},
    ], r


def corruptions(ext):
    out = []

    def reorder(e):
        e["splits"][0], e["splits"][1] = e["splits"][1], e["splits"][0]
    out.append(("reorder two splits", reorder))

    def score(e):
        e["splits"][2]["acc"]["conv5@1"] += 0.01
    out.append(("change one score by 1 point (seed 2 conv5@1)", score))

    def membership(e):
        e["splits"][0]["test_images"] -= 1
    out.append(("drop one test image from seed 0", membership))

    def drop_split(e):
        e["splits"].pop()
    out.append(("remove split seed 4", drop_split))

    def flip(e):
        a = e["splits"][3]["acc"]
        a["conv3@1"], a["conv5@1"] = a["conv5@1"], a["conv3@1"]
    out.append(("flip labels conv3@1 and conv5@1 in seed 3", flip))

    def endpoint(e):
        e["analysis"]["D_mean"] += 0.001
    out.append(("change reported D mean by 0.1 point", endpoint))

    def decision(e):
        e["analysis"]["decision"] = "H2 supported"
    out.append(("change reported decision", decision))
    return out


def main(run_dir, receipt_path, out_path):
    ext_path = os.path.join(run_dir, "extension.json")
    prog_path = os.path.join(run_dir, "progress.jsonl")
    ext = json.load(open(ext_path))
    progress = [json.loads(line) for line in open(prog_path) if line.strip()]
    counts = dataset_counts()

    checks, rec = check_run(ext, progress, counts)
    checks += check_environment()
    rchecks, _ = check_receipt(receipt_path)
    checks += rchecks

    tests = []
    for name, fn in corruptions(ext):
        bad = copy.deepcopy(ext)
        fn(bad)
        cchecks, _ = check_run(bad, progress, counts)
        tests.append({"name": name, "rejected": not all(c["ok"] for c in cchecks),
                      "failed_checks": [c["name"] for c in cchecks if not c["ok"]]})
    shuffled = progress[:1] + progress[1:][::-1]
    cchecks, _ = check_run(ext, shuffled, counts)
    tests.append({"name": "reorder progress.jsonl records", "rejected": not all(c["ok"] for c in cchecks),
                  "failed_checks": [c["name"] for c in cchecks if not c["ok"]]})

    def rel(p):
        return os.path.relpath(p, PKG)
    record = {
        "validator": rel(os.path.abspath(__file__)),
        "label": "separately implemented local validation",
        "inputs": {rel(p): sha256(p) for p in (ext_path, prog_path, receipt_path, os.path.join(PKG, "PROTOCOL.md"))},
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": None if rec is None else {
            "primary_endpoint": rec["D_mean"],
            "primary_endpoint_points": round(rec["D_mean"] * 100, 4),
            "D_ci95_points": [round(x * 100, 4) for x in rec["D_ci95"]],
            "D_sd_points": round(rec["D_sd"] * 100, 4),
            "decision_branch": rec["branch"],
            "spearman_depth_vs_drop": rec["spearman"],
            "test_images_per_split": sum(min(MAX_TEST, n - N_TRAIN) for n in counts.values()),
        },
    }
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": f"{sum(t['rejected'] for t in tests)} of {len(tests)}",
                      "recomputed": record["recomputed"]}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
