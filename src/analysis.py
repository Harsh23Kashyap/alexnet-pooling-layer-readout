"""Pre-registered analysis of the pooling ablation (PROTOCOL.md, Analysis plan)."""
import numpy as np
from scipy import stats

MARGIN = 0.02
CONV = ("conv1", "conv2", "conv3", "conv4", "conv5")


def gap_change(acc):
    """D = (conv5 - conv3 at 1x1) - (conv5 - conv3 at 6x6), in accuracy units."""
    return (acc["conv5@1"] - acc["conv3@1"]) - (acc["conv5@6"] - acc["conv3@6"])


def ordering_holds(mean_acc, grid):
    vals = [mean_acc[f"{c}@{grid}"] for c in CONV]
    return all(a < b for a, b in zip(vals, vals[1:]))


def classify(mean_d, lo, hi, margin=MARGIN):
    if -margin < lo and hi < margin:
        return "H1 supported: gap change within +/- 2 points (equivalent)"
    if mean_d >= margin and lo > 0:
        return "H2 supported: gap widens by 2 points or more under 1x1"
    if mean_d <= -margin and hi < 0:
        return "gap narrows by 2 points or more under 1x1 (contradicts H1 and H2)"
    return "inconclusive"


def analyse(splits):
    d = np.array([gap_change(s["acc"]) for s in splits])
    n = len(d)
    mean_d = float(d.mean())
    sd = float(d.std(ddof=1)) if n > 1 else float("nan")
    half = float(stats.t.ppf(0.975, n - 1) * sd / np.sqrt(n)) if n > 1 else float("nan")
    keys = splits[0]["acc"].keys()
    mean_acc = {k: float(np.mean([s["acc"][k] for s in splits])) for k in keys}
    drops = [mean_acc[f"{c}@6"] - mean_acc[f"{c}@1"] for c in CONV]
    rho = float(stats.spearmanr(range(len(CONV)), drops).statistic)
    return {
        "n_splits": n, "D_per_split": d.tolist(), "D_mean": mean_d, "D_sd": sd,
        "D_ci95": [mean_d - half, mean_d + half], "decision": classify(mean_d, mean_d - half, mean_d + half),
        "ordering_6x6": ordering_holds(mean_acc, 6), "ordering_1x1": ordering_holds(mean_acc, 1),
        "mean_acc": mean_acc, "pool_drop_by_layer": dict(zip(CONV, drops)), "mechanism_spearman_depth_vs_drop": rho,
    }
