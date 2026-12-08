# Findings

Paper: Zeiler and Fergus, "Visualizing and Understanding Convolutional Networks", arXiv 1311.2901v3, Table 7 (linear SVM on frozen ImageNet features, Caltech-101, 30 training images per class). Question: does the accuracy gap between conv3 and conv5 depend on how much spatial layout the pooled features keep?

## Primary result

Switching every conv layer from a 6x6 max-pool grid to a 1x1 global max pool left the conv5 minus conv3 gap almost unchanged. The change in the gap, D, was -0.18 points (mean over 5 of 5 splits, SD 1.39, 95% t interval -1.90 to +1.55). The interval lies inside the sealed +/- 2 point margin, so the pre-registered rule gives H1: the gap does not depend on spatial layout in this pipeline. The interval half-width is 1.72 points, under the 2 point precision floor. Label: actual local execution.

Each split has 101 classes, 3,030 training images and 2,945 test images (30 per class for training, up to 50 of the rest per class for test), and the metric is mean per-class accuracy.

## Control beside it

The control is the 6x6 grid on the same splits, features and classifier. Mean accuracy over 5 splits, 6x6 grid / 1x1 pool:

| Layer | 6x6 grid (%) | 1x1 pool (%) | Paper Table 7 (%) |
|---|---|---|---|
| conv1 | 56.8 | 21.5 | 44.8 |
| conv2 | 73.4 | 50.3 | 66.2 |
| conv3 | 79.9 | 67.2 | 72.3 |
| conv4 | 83.5 | 68.7 | 76.6 |
| conv5 | 86.0 | 73.1 | 86.2 |
| fc6 | 84.2 | n/a | not reported |
| fc7 | 81.3 | n/a | 85.5 |

The conv5 minus conv3 gap is 6.1 points under the 6x6 grid and 5.9 points under the 1x1 pool. The ordering conv1 < conv2 < conv3 < conv4 < conv5 holds in the mean under both reductions.

Secondary mechanism check (reported, not decisive): global pooling costs shallow layers the most. The drop from 6x6 to 1x1 is 35.3, 23.1, 12.7, 14.8 and 12.8 points for conv1 to conv5, and the Spearman correlation of depth against the drop is -0.7 over 5 layers. So spatial layout matters a lot for conv1 and conv2, but conv3 and conv5 lose about the same amount, which is why the gap between them barely moves.

## Checks

- A separately written validator (validate/validate_extension.py, which imports nothing from the run code) recomputed D as -0.1774 points with the same interval and branch from the raw outputs, and rejected 8 of 8 planted corruptions. Label: separately implemented local validation.
- A clean rerun in the same locked environment matched the first run exactly: 0 differences across all per-split accuracies, D_mean difference 0.0, same branch. Label: clean rerun.
- All 60 of 60 SVM fits finished with no convergence warning.

## What failed

- fc7 does not reproduce the paper's pattern. Here fc7 is 4.7 points below conv5 (81.3 versus 86.0); in the paper it is 0.7 points below (85.5 versus 86.2). This was first seen on the development slice, so fc6 and fc7 were moved to secondary measures before the protocol was sealed. The cause was not tested.
- Layers 1 to 4 sit above the paper's values under the 6x6 grid (conv1 is 12.0 points higher), so our pooling and model give lower layers more accuracy than the paper's setup did.
- Run time was not a clean measurement: the first run took 2,657.9 s on a machine shared with another heavy job, against an estimate of about 15 minutes.

## Limits

- The model is torchvision AlexNet (IMAGENET1K_V1), not the paper's own network. Its first layer differs (64 filters 11x11 stride 4 versus 96 filters 7x7 stride 2), and its ImageNet training kept the images that overlap Caltech-101, which the paper removed.
- The paper does not state its pooling for layers 1 to 4, its SVM C, its preprocessing or whether it kept the background class. We fixed these in advance (6x6 max pool, C = 1.0, shorter side 256 and center crop 224, background class excluded), so the result speaks to this pipeline, not to the paper's unstated choices.
- Only two spatial reductions (6x6 and 1x1 max pooling) and one C were tested. Average pooling, spatial pyramids and other C values are untested.
- 5 splits is a small sample. The interval clears the precision floor, but an effect smaller than 2 points could not be told apart from zero.
- The evaluation splits reuse images seen in the development slice (seed 9999). Nothing was tuned on that slice.

## Unrun

- Caltech-256, the 15 training images per class setting, and the softmax rows of Table 7.
- Other poolings and other values of C; no command exists for these yet.
