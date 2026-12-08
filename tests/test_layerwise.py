import json
import os
import subprocess
import sys

import numpy as np
import pytest
import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import analysis  # noqa: E402
import layerwise as lw  # noqa: E402


def _items():
    return [(f"c{c}/{i}.jpg", c) for c in range(3) for i in range(40 + c * 10)]


def test_split_is_deterministic_and_disjoint():
    items = _items()
    a, b = lw.make_split(items, 3, n_train=30, max_test=50), lw.make_split(items, 3, n_train=30, max_test=50)
    assert a == b
    train, test = a
    assert not set(train) & set(test)
    assert len(train) == 90
    assert len(test) == 10 + 20 + 30


def test_split_changes_with_seed():
    items = _items()
    assert lw.make_split(items, 0)[0] != lw.make_split(items, 1)[0]


def test_pool_shapes():
    fmap = torch.randn(2, 384, 13, 13)
    assert lw.pool(fmap, 6).shape == (2, 384 * 36)
    assert lw.pool(fmap, 1).shape == (2, 384)
    assert torch.equal(lw.pool(fmap, 1), fmap.amax(dim=(2, 3)))


def test_feature_taps_match_torchvision_layout():
    from torchvision.models import alexnet
    feats = alexnet().features
    assert isinstance(feats[lw.FEATURE_TAPS["conv1"]], torch.nn.MaxPool2d)
    assert isinstance(feats[lw.FEATURE_TAPS["conv3"]], torch.nn.ReLU)
    assert isinstance(feats[lw.FEATURE_TAPS["conv3"] - 1], torch.nn.Conv2d)
    assert isinstance(feats[lw.FEATURE_TAPS["conv5"]], torch.nn.MaxPool2d)


def test_mean_per_class_accuracy_weights_classes_equally():
    y_true = [0, 0, 0, 0, 1]
    y_pred = [0, 0, 0, 0, 0]
    assert lw.mean_per_class_accuracy(y_true, y_pred) == pytest.approx(0.5)


def test_gap_change_and_decision():
    acc = {"conv3@6": 0.70, "conv5@6": 0.80, "conv3@1": 0.60, "conv5@1": 0.78}
    assert analysis.gap_change(acc) == pytest.approx(0.08)
    assert analysis.classify(0.0, -0.01, 0.01).startswith("H1")
    assert analysis.classify(0.05, 0.01, 0.09).startswith("H2")
    assert analysis.classify(-0.05, -0.09, -0.01).startswith("gap narrows")
    assert analysis.classify(0.01, -0.03, 0.05) == "inconclusive"


def test_analyse_end_to_end():
    rng = np.random.default_rng(0)
    splits = []
    for s in range(5):
        acc = {}
        for i, c in enumerate(analysis.CONV):
            acc[f"{c}@6"] = 0.4 + 0.1 * i + rng.normal(0, 0.003)
            acc[f"{c}@1"] = 0.3 + 0.12 * i + rng.normal(0, 0.003)
        splits.append({"seed": s, "acc": acc})
    out = analysis.analyse(splits)
    assert out["n_splits"] == 5
    assert out["ordering_6x6"] and out["ordering_1x1"]
    assert out["D_mean"] == pytest.approx(0.04, abs=0.01)
    json.dumps(out)


def test_runner_refuses_without_seal(tmp_path):
    seal = os.path.join(PKG, "results/freeze.json")
    script = os.path.join(PKG, "scripts/run_extension.py")
    proc = subprocess.run([sys.executable, script, str(tmp_path / "out")], capture_output=True, text=True)
    assert proc.returncode != 0
    if not os.path.exists(seal):
        assert "no seal" in proc.stderr
    assert not (tmp_path / "out" / "extension.json").exists()


def test_runner_refuses_to_overwrite(tmp_path):
    sys.path.insert(0, os.path.join(PKG, "scripts"))
    import run_extension
    out = tmp_path / "out"
    out.mkdir()
    (out / "extension.json").write_text("{}")
    run_extension.check_seal_or_exit = lambda: None
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        run_extension.main(str(out))
    assert (out / "extension.json").read_text() == "{}"
