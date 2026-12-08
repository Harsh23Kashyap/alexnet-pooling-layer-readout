# scripts

- `run_extension.py <out_dir>`: the sealed run, seeds 0 to 4, both grids. Writes extension.json, progress.jsonl and started.txt. Stops if the output folder already holds files, so reruns go to a new folder.
- `run_baseline_dev.py`: the development slice (seed 9999) run before the seal.
- `convert_weights.py <dir>`: one-time conversion of the torchvision pickle to safetensors with `weights_only=True`.
- `receipt_wrap.py <receipt.json.gz> <timeout_s> <cmd ...>`: runs one command and writes a gzip receipt with exit code, time and stderr. Not sealed.
