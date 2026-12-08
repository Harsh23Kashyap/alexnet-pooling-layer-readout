"""One-time conversion of the torchvision AlexNet pickle to safetensors (tensors only, checked equal)."""
import hashlib
import json
import os
import sys

import torch
from safetensors.torch import load_file, save_file

SRC_URL = "https://download.pytorch.org/models/alexnet-owt-7be5be79.pth"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main(model_dir):
    pkl = os.path.join(model_dir, "alexnet-owt-7be5be79.pth")
    out = os.path.join(model_dir, "alexnet-owt-7be5be79.safetensors")
    pkl_sha = sha256(pkl)
    state = torch.load(pkl, weights_only=True, map_location="cpu")
    state = {k: v.contiguous() for k, v in state.items()}
    save_file(state, out)
    back = load_file(out)
    assert set(back) == set(state)
    for k, v in state.items():
        assert back[k].dtype == v.dtype and back[k].shape == v.shape and torch.equal(back[k], v), k
    record = {"source_url": SRC_URL, "revision": "IMAGENET1K_V1", "pickle_sha256": pkl_sha,
              "safetensors_sha256": sha256(out), "tensors": len(state)}
    with open(os.path.join(model_dir, "conversion.json"), "x") as f:
        json.dump(record, f, indent=1)
    os.remove(pkl)
    print(json.dumps(record))


if __name__ == "__main__":
    main(sys.argv[1])
