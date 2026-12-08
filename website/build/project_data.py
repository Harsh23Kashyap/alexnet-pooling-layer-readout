"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
PAPER_LAYERS = ["conv1", "conv2", "conv3", "conv4", "conv5", "fc7"]  # order of C7 display_values; fc6 is not in Table 7


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def pct(x):
    return f"{100 * x:.1f}"


def layers(ext, claims):
    mean, drop = ext["analysis"]["mean_acc"], ext["analysis"]["pool_drop_by_layer"]
    paper = dict(zip(PAPER_LAYERS, claims["C7"]["display_values"][:6]))
    rows = []
    for name in ["conv1", "conv2", "conv3", "conv4", "conv5", "fc6", "fc7"]:
        conv = name.startswith("conv")
        rows.append({
            "layer": name,
            "grid6": pct(mean[f"{name}@6"] if conv else mean[name]),
            "grid1": pct(mean[f"{name}@1"]) if conv else None,
            "drop": pct(drop[name]) if conv else None,
            "paper": paper.get(name),
            "claim_ids": ["C4", "C7"] + (["C6"] if conv else []) + (["C11"] if name == "fc7" else []) + (["C12"] if name == "conv1" else []),
        })
    shown = {v for c in claims.values() for v in c["display_values"]}
    for r in rows:
        for k in ("grid6", "grid1", "drop", "paper"):
            assert r[k] is None or r[k] in shown, f"{r['layer']} {k} {r[k]} is not a claims.json display value"
    return rows


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    assert json.load(open(os.path.join(PKG, "results", "rerun.json")))["matched"] is True
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    ext = json.load(open(os.path.join(PKG, "results", "extension", "run-1", "extension.json")))
    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "display_values", "label", "evidence")} for c in claims.values()],
            "layers": layers(ext, claims),
            "decision": ext["analysis"]["decision"]}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
