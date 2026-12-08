"""Pre-seal baseline on the development slice: layer ordering with the 6x6 grid pooling only."""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
import layerwise as lw  # noqa: E402
from prt import integrity  # noqa: E402

DEV_SEED = 9999
DEV_MAX_TEST = 20
GRID = 6


def main(out_dir):
    progress = os.path.join(out_dir, "progress.jsonl")
    with integrity.open_new(os.path.join(out_dir, "started.txt"), "x") as f:
        f.write(time.strftime("%Y-%m-%dT%H:%M:%S%z") + "\n")
    classes, items = lw.list_images()
    train, test = lw.make_split(items, DEV_SEED, max_test=DEV_MAX_TEST)
    used = train + test
    t0 = time.time()
    feats = lw.extract_all(lw.load_model(), [items[i][0] for i in used], grids=(GRID,))
    extract_s = time.time() - t0
    integrity.append_progress(progress, {"step": "extract", "images": len(used), "seconds": round(extract_s, 1)})
    pos = {idx: k for k, idx in enumerate(used)}
    tr, te = [pos[i] for i in train], [pos[i] for i in test]
    y = np.array([items[i][1] for i in used])
    rows = []
    for layer in lw.LAYERS:
        key = (layer, GRID) if layer in lw.CONV_LAYERS else (layer, 0)
        x = feats[key]
        t1 = time.time()
        pred = lw.fit_predict(x[tr], y[tr], x[te])
        row = {"layer": layer, "dim": int(x.shape[1]), "mean_per_class_acc": lw.mean_per_class_accuracy(y[te], pred),
               "per_class": lw.per_class_accuracy(y[te], pred), "svm_seconds": round(time.time() - t1, 1)}
        rows.append(row)
        integrity.append_progress(progress, {k: row[k] for k in ("layer", "dim", "mean_per_class_acc", "svm_seconds")})
    summary = {"slice": "development", "seed": DEV_SEED, "classes": len(classes), "train_images": len(train),
               "test_images": len(test), "grid": GRID, "svm_C": lw.SVM_C, "extract_seconds": round(extract_s, 1),
               "total_seconds": round(time.time() - t0, 1), "layers": rows}
    with integrity.open_new(os.path.join(out_dir, "baseline-dev.json"), "x") as f:
        json.dump(summary, f, indent=1)
    for r in rows:
        print(r["layer"], r["dim"], round(100 * r["mean_per_class_acc"], 1), r["svm_seconds"])


if __name__ == "__main__":
    main(sys.argv[1])
