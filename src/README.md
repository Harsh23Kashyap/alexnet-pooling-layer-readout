# src

- `layerwise.py`: loads Caltech-101 and the AlexNet safetensors weights from the shared cache (the `CACHE` constant), extracts features per layer, max-pools each conv map to a 6x6 grid or 1x1, and trains a linear SVM (C = 1.0). Sealed in PROTOCOL.md.
- `analysis.py`: D per split, mean, SD, t(4) interval, decision rule, pooling drops and Spearman. Sealed.
