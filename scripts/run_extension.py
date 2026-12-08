"""Sealed extension: layer-wise SVM under a 6x6 grid and a 1x1 global max pool, 5 evaluation splits."""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
import layerwise as lw  # noqa: E402
import analysis  # noqa: E402
from prt import integrity  # noqa: E402

EVAL_SEEDS = (0, 1, 2, 3, 4)
MAX_TEST = 50
GRIDS = (6, 1)


def check_seal_or_exit(pkg=PKG):
    seal_path = os.path.join(pkg, "results/freeze.json")
    if not os.path.exists(seal_path):
        sys.exit("refusing to run: no seal at results/freeze.json")
    changed = integrity.check_seal(pkg)
    if changed:
        sys.exit("refusing to run: sealed files changed: " + "; ".join(changed))


def main(out_dir):
    check_seal_or_exit()
    if os.path.exists(out_dir) and os.listdir(out_dir):
        sys.exit(f"refusing to overwrite: {out_dir} is not empty")
    with integrity.open_new(os.path.join(out_dir, "started.txt"), "x") as f:
        f.write(time.strftime("%Y-%m-%dT%H:%M:%S%z") + "\n")
    progress = os.path.join(out_dir, "progress.jsonl")
    classes, items = lw.list_images()
    t0 = time.time()
    feats = lw.extract_all(lw.load_model(), [p for p, _ in items], grids=GRIDS)
    integrity.append_progress(progress, {"step": "extract", "images": len(items), "seconds": round(time.time() - t0, 1)})
    y = np.array([label for _, label in items])
    splits = []
    for seed in EVAL_SEEDS:
        train, test = lw.make_split(items, seed, max_test=MAX_TEST)
        acc = {}
        for key, x in feats.items():
            layer, grid = key
            pred = lw.fit_predict(x[train], y[train], x[test])
            name = f"{layer}@{grid}" if grid else layer
            acc[name] = lw.mean_per_class_accuracy(y[test], pred)
            integrity.append_progress(progress, {"seed": seed, "feature": name, "acc": acc[name]})
        splits.append({"seed": seed, "train_images": len(train), "test_images": len(test), "acc": acc})
    result = {"classes": len(classes), "grids": GRIDS, "svm_C": lw.SVM_C, "splits": splits,
              "analysis": analysis.analyse(splits), "total_seconds": round(time.time() - t0, 1)}
    with integrity.open_new(os.path.join(out_dir, "extension.json"), "x") as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result["analysis"], indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
