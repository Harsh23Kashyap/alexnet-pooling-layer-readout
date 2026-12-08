# Baseline fidelity

Written 2026-12-05 before the baseline ran. The authors release no code, outputs, logs or checkpoints for this paper (checked in the reading stage: arXiv page and homepage Resources page), so this is the smallest baseline that can show the reported ordering, run on a development slice only.

## Reported

Zeiler and Fergus, arXiv 1311.2901v3, Table 7 (Section 5.3), Caltech-101, 30 training images per class, mean per-class accuracy over 5 folds, linear SVM on frozen features of the ImageNet-trained model:

| Layer | Reported (%) |
|---|---|
| SVM(1) | 44.8 +/- 0.7 |
| SVM(2) | 66.2 +/- 0.5 |
| SVM(3) | 72.3 +/- 0.4 |
| SVM(4) | 76.6 +/- 0.4 |
| SVM(5) | 86.2 +/- 0.8 |
| SVM(7) | 85.5 +/- 0.4 |

The claim we test is the ordering: accuracy rises from layer 1 to layer 5, and layer 7 is within about 1 point of layer 5.

## Ours

- Model: torchvision AlexNet IMAGENET1K_V1 (converted to safetensors, sha256 7372cbb9161c5253fcb272a1839229e282f2533e540449fb2907ee32d9ef3279), not the paper's Fig. 3 model. Layer 1 is 64 filters 11x11 stride 4, not 96 filters 7x7 stride 2. Its ImageNet training kept the 44 images that overlap Caltech-101; the paper removed them and retrained.
- Data: Caltech-101 from CaltechDATA mzrjq-6wc02 (zip sha256 331234750fc7f77520e50d9565e8b6907b03565e30320da1401130db08c61f91), 101 object classes, BACKGROUND_Google excluded (8,677 images). The paper does not say whether it kept the background class.
- Preprocessing: shorter side 256, center crop 224, ImageNet mean and std. The paper does not state its feature-extraction preprocessing.
- Features: conv1, conv2 and conv5 after their max pool, conv3 and conv4 after ReLU; every conv map is max pooled to a 6x6 grid (conv5 is natively 6x6), so dims are 2,304 / 6,912 / 13,824 / 9,216 / 9,216; fc6 and fc7 are the 4,096-unit post-ReLU outputs. The paper does not state its pooling for layers 1 to 4. Features are L2 normalized.
- Classifier: scikit-learn LinearSVC, one-vs-rest, C = 1.0 fixed in advance (the paper does not state C), no tuning.
- Development slice: one split, seed 9999, 30 training images per class, up to 20 test images per class (the paper uses up to 50). One split, so no fold standard deviation.

## Tolerance

Stated before running. The baseline reproduces the reported claim if all of these hold on the development slice:

1. Ordering: accuracy at conv1 < conv2 < conv3 < conv4 < conv5 (strict, each step).
2. Top layers: |acc(fc7) minus acc(conv5)| <= 3 points, and both are at least 70%.
3. Level: acc(conv5) within 10 points of 86.2 and acc(conv1) within 15 points of 44.8. The wider band reflects the different model, the unstated pooling and C, and one 20-image test slice per class.

Failing 1 or 2 means the ordering does not reproduce and the extension design must change. Failing only 3 is recorded as a level difference with the ordering intact.

## Verdict

Filled 2026-12-05 after the run (actual local execution, development slice only). Run: `prt heavy -- environment/.venv/bin/python scripts/run_baseline_dev.py results/baseline-dev`, exit 0, 152.0 s total (48.1 s to extract 4,722 images). Outputs: results/baseline-dev/baseline-dev.json, progress.jsonl, stdout.log.

| Layer | Dim | Ours, dev slice (%) | Reported (%) |
|---|---|---|---|
| conv1 | 2,304 | 56.8 | 44.8 |
| conv2 | 6,912 | 74.6 | 66.2 |
| conv3 | 13,824 | 80.8 | 72.3 |
| conv4 | 9,216 | 83.0 | 76.6 |
| conv5 | 9,216 | 86.9 | 86.2 |
| fc6 | 4,096 | 84.9 | not reported |
| fc7 | 4,096 | 82.1 | 85.5 |

1. Ordering conv1 < conv2 < conv3 < conv4 < conv5: holds (5 of 5 layers, 4 of 4 steps). Within tolerance.
2. Top layers: |fc7 minus conv5| = 4.8 points, over the 3 point tolerance. Outside tolerance. Both are above 70%.
3. Level: conv5 is 0.7 points from 86.2 and conv1 is 12.0 points from 44.8. Within the stated bands. Layers 1 to 4 sit 6.4 to 12.0 points above the paper, so our pooling and model give lower layers more accuracy than the paper's setup did.

Decision: the conv-layer ordering reproduces; the fc7 part does not (fc7 falls 4.8 points below conv5 here versus 0.7 in the paper, one split, cause not tested). Per the rule above, the design changed before the seal: the primary endpoint uses only conv3 and conv5, where the ordering reproduced, and fc6 and fc7 are secondary measures reported with this discrepancy next to them.

Precision check (one calculation, results/baseline-dev/precision-check.txt): the dev conv5 minus conv3 gap is 6.14 points; its bootstrap standard error over 101 classes is 1.10 points at up to 20 test images per class, about 0.70 at 50 (scaled by the square root of 20/50; some classes have fewer than 80 images, so this understates the error a little). Treating the two gaps in D as independent gives SD(D) about 0.99 points and a 95% half-width about 1.23 points at 5 splits, under the 2 point floor. This covers test-sampling noise only, not training-set variation across splits, so the half-width is checked again on the real splits and the result is inconclusive if it exceeds 2.
