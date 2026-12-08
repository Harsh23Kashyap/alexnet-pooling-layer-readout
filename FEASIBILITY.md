# Feasibility

Checked 2026-12-05 on an Apple M4 Pro, 14 cores, 48 GB RAM, CPU only.

## Tools

| Tool | Version | Install command used |
|---|---|---|
| uv | 0.11.31 (Homebrew) | already installed |
| Python | 3.13.14 | `uv sync` in environment/ (uv-managed) |
| torch / torchvision | 2.15.0 / 0.29.2 | `uv lock && uv sync` with `UV_CACHE_DIR` set to the shared uv cache |
| scikit-learn / scipy / numpy | 1.9.1 / 1.18.1 / 2.4.6 | same |
| safetensors / pillow / pytest | 0.8.0 / 13.0.0 / 9.2.0 | same |

Lockfile: `environment/uv.lock` (sha256 17888eaf3a102bcee7b16cc5c33b57c73d26f2c306691341036521d3ba2421a7), from `environment/pyproject.toml`. No compile step, no Docker, no paid service.

## Pinned inputs

| Input | Source | sha256 |
|---|---|---|
| caltech-101.zip (137,414,764 bytes) | https://data.caltech.edu/api/records/mzrjq-6wc02/files/caltech-101.zip/content | 331234750fc7f77520e50d9565e8b6907b03565e30320da1401130db08c61f91 (md5 3138e1922a9193bfa496528edbbc45d0 matches the record) |
| alexnet-owt-7be5be79.pth (pickle, deleted after conversion) | https://download.pytorch.org/models/alexnet-owt-7be5be79.pth | 7be5be791159472b1fbf3c69796f7cb30dca7ad8466c2df70058c37116cdee02 |
| alexnet-owt-7be5be79.safetensors | converted locally by scripts/convert_weights.py | 7372cbb9161c5253fcb272a1839229e282f2533e540449fb2907ee32d9ef3279 |

Both live in the shared cache, outside the package. Extracted image folder: 275 MB.

## Preflight

- `uv sync`: resolved 48 packages, installed without error.
- Weight conversion: 16 of 16 tensors equal in dtype, shape and value after the safetensors round trip.
- Dataset: 102 class folders, 9,144 jpg files; 8,677 in the 101 object classes.
- Unit tests: 9 of 9 passed (`pytest -q tests`, 57 s, mostly torch import in a subprocess).
- Runtime, measured: development-slice baseline 152.0 s (4,722 images extracted in 48.1 s, 7 SVM fits in 104 s). The full extension (8,677 images, 2 poolings, 5 splits, 60 SVM fits) is estimated at about 15 minutes from that number, not measured.
