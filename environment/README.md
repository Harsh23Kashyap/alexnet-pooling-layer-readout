# Environment setup

Fresh macOS or Linux machine with uv 0.11 or later, no GPU needed.

1. Python environment (pins in `pyproject.toml`, exact resolution in `uv.lock`):

       cd environment
       uv sync

   Resolved: Python 3.13.14, torch 2.15.0, torchvision 0.29.2, scikit-learn 1.9.1, numpy 2.4.6, scipy 1.18.1, safetensors 0.8.0, pillow 13.0.0, pytest 9.2.0.

2. Caltech-101 (CaltechDATA record mzrjq-6wc02, CC BY 4.0), into the shared cache, not the package:

       mkdir -p <cache>/datasets/caltech-101 && cd <cache>/datasets/caltech-101
       curl -L -o caltech-101.zip https://data.caltech.edu/api/records/mzrjq-6wc02/files/caltech-101.zip/content
       md5 caltech-101.zip      # 3138e1922a9193bfa496528edbbc45d0 (record checksum)
       shasum -a 256 caltech-101.zip   # 331234750fc7f77520e50d9565e8b6907b03565e30320da1401130db08c61f91
       unzip caltech-101.zip caltech-101/101_ObjectCategories.tar.gz
       tar -xzf caltech-101/101_ObjectCategories.tar.gz -C caltech-101

   Result: 102 folders, 9,144 jpg files; the code drops BACKGROUND_Google and uses 8,677 images in 101 classes.

3. AlexNet weights (torchvision IMAGENET1K_V1), released only as a torch pickle, converted once to safetensors:

       mkdir -p <cache>/models/torchvision-alexnet-imagenet1k-v1
       curl -L -o <cache>/models/torchvision-alexnet-imagenet1k-v1/alexnet-owt-7be5be79.pth https://download.pytorch.org/models/alexnet-owt-7be5be79.pth
       environment/.venv/bin/python scripts/convert_weights.py <cache>/models/torchvision-alexnet-imagenet1k-v1

   The script loads with `weights_only=True`, checks every tensor equal in dtype, shape and value, writes `conversion.json` and deletes the pickle. Pickle sha256 7be5be791159472b1fbf3c69796f7cb30dca7ad8466c2df70058c37116cdee02, safetensors sha256 7372cbb9161c5253fcb272a1839229e282f2533e540449fb2907ee32d9ef3279, 16 tensors.

4. Paths: `src/layerwise.py` reads `CACHE` as an absolute path. Change that constant on another machine.

5. Tests: `environment/.venv/bin/python -m pytest -q tests`.
