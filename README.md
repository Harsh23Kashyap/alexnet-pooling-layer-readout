# Layer-wise Caltech-101 readout under two pooling grids

This project re-examines Table 7 of Zeiler and Fergus, "Visualizing and Understanding Convolutional Networks" (arXiv 1311.2901v3): a linear SVM trained on frozen ImageNet features from each layer, Caltech-101, 30 training images per class.

## Question

Does the accuracy gap between conv3 and conv5 depend on how much spatial layout the pooled features keep?

## Finding

Switching every conv layer from a 6x6 max-pool grid to a 1x1 global max pool changed the conv5 minus conv3 gap by D = -0.18 points (mean over 5 of 5 splits, SD 1.39, 95% t interval -1.90 to +1.55). The interval lies inside the sealed +/- 2 point margin, so the pre-registered rule gives H1: in this pipeline the gap does not depend on spatial layout. Each split has 101 classes, 3,030 training images and 2,945 test images; the metric is mean per-class accuracy.

The control is the 6x6 grid on the same splits, features and classifier. Under it the gap is 6.1 points (conv3 79.9, conv5 86.0); under the 1x1 pool it is 5.9 points (conv3 67.2, conv5 73.1). Global pooling costs shallow layers most: conv1 drops 35.3 points, conv5 12.8.

## What was reproduced, extended and built

- Reproduced (actual local execution): layer-wise accuracies with the 6x6 grid. The conv1 to conv5 ordering matches the paper; fc7 does not (4.7 points below conv5 here, 0.7 in the paper), so fc6 and fc7 were made secondary before the protocol was sealed.
- Extended and measured (actual local execution): the 1x1 global pool against the 6x6 grid, under a protocol sealed before the run (PROTOCOL.md).
- Checked: a separately written validator recomputed D and rejected 8 of 8 planted corruptions (separately implemented local validation); a clean rerun matched with 0 differences (clean rerun).
- Application: a static site with a layer inspector. Pick any two layers to see both accuracies, the pooling drop, the paper's value and the claims behind each number, and export the comparison as JSON. `website/tools/check_export.py` accepts an export only if it matches the validated results (locally QA checked).

## Run it

Setup (Python environment, Caltech-101 and the AlexNet weights) is in `environment/README.md`. The data and weights live outside this folder; `src/layerwise.py` and `validate/validate_extension.py` hold the cache path as a constant.

    cd environment && uv sync && cd ..
    environment/.venv/bin/python -m pytest -q tests
    environment/.venv/bin/python scripts/run_extension.py results/extension/run-1
    python3 validate/validate_extension.py results/extension/run-1 results/extension/receipts/run-1.json.gz results/extension-validation.json
    python3 validate/compare_rerun.py results/extension/run-1 results/rerun/run-1 results/rerun/receipts/run-1.json.gz results/rerun.json "<rerun command>"

The extension took 2,657.9 s on a shared laptop CPU; that time is not a clean measurement. Write a rerun to a new folder so the first outputs are kept.

Site:

    cd website && npm ci && npm run build && npm run check
    npm run preview

## Evidence labels

`actual local execution` (run here), `separately implemented local validation`, `clean rerun`, `locally frozen` (sealed before the run), `released-output replay` (numbers quoted from the paper), `locally QA checked`, `unrun`.

## Limits

- The model is torchvision AlexNet (IMAGENET1K_V1), not the paper's network: its first layer has 64 filters 11x11 stride 4 where the paper's has 96 filters 7x7 stride 2, and its ImageNet training kept images that overlap Caltech-101, which the paper removed.
- The paper does not state its pooling for layers 1 to 4, its SVM C or its preprocessing. We fixed them in advance (6x6 max pool, C = 1.0, shorter side 256, center crop 224, background class excluded), so the result describes this pipeline.
- Two spatial reductions and one C were tested. 5 splits cannot separate an effect under 2 points from zero.
- Unrun: Caltech-256, the 15 per class setting, the softmax rows of Table 7, other poolings, other values of C.

## Licenses and credits

Our code is MIT (LICENSE). Caltech-101 is CC BY 4.0; torchvision is BSD 3-Clause. The AlexNet weights are downloaded from download.pytorch.org and are not redistributed here. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

This project was written with AI assistance and checked by running the code. It is an independent study and is not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
