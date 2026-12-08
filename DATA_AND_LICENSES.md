# Data and licenses

| Item | Source | License | In this folder? |
|---|---|---|---|
| Caltech-101 | CaltechDATA record mzrjq-6wc02, caltech-101.zip, 137,414,764 bytes, sha256 331234750fc7f77520e50d9565e8b6907b03565e30320da1401130db08c61f91 | CC BY 4.0 | No, shared cache; download steps in environment/README.md |
| AlexNet IMAGENET1K_V1 weights | https://download.pytorch.org/models/alexnet-owt-7be5be79.pth, converted to safetensors (sha256 7372cbb9161c5253fcb272a1839229e282f2533e540449fb2907ee32d9ef3279) | Distributed by PyTorch with torchvision; not redistributed here | No, shared cache |
| Paper | arXiv 1311.2901v3 | arXiv distribution | No; only the Table 7 values are quoted |
| Python dependencies | PyPI, pinned in environment/uv.lock | torch BSD 3-Clause, torchvision BSD 3-Clause, scikit-learn BSD 3-Clause, numpy BSD 3-Clause, scipy BSD 3-Clause | No |
| Site build tools | npm, pinned in website/package-lock.json | Vite MIT, TypeScript Apache 2.0 | No |
| Our code and text | this project | MIT (LICENSE) | Yes |

Results in results/ are derived from Caltech-101 and keep its CC BY 4.0 attribution, as given on CaltechDATA record mzrjq-6wc02.
