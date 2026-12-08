# Protocol: does spatial pooling drive the layer ordering in Zeiler and Fergus Table 7?

## Status at registration

UNRUN; locally frozen. Registered 2026-12-05. Sealed files: this protocol, src/layerwise.py, src/analysis.py, scripts/run_extension.py, tests/test_layerwise.py, environment/uv.lock, environment/pyproject.toml. Before the seal only the development slice (seed 9999) was used; see results/exposure-ledger.md.

## Question

In the layer-wise linear SVM experiment of Zeiler and Fergus (arXiv 1311.2901v3, Table 7, Caltech-101 at 30 training images per class), how much of the accuracy gap between layer 3 and layer 5 depends on how much spatial layout the pooled features keep?

## Hypothesis

H1: the ordering reflects feature content. Reducing every conv layer from a 6x6 max-pool grid to a 1x1 global max pool changes the conv5 minus conv3 gap by less than 2 points, and the ordering conv1 < conv2 < conv3 < conv4 < conv5 holds under both reductions. H2: lower layers depend more on spatial layout, so the gap widens by 2 points or more under the 1x1 pool.

## Data

Caltech-101, CaltechDATA record mzrjq-6wc02 (CC BY 4.0), zip sha256 331234750fc7f77520e50d9565e8b6907b03565e30320da1401130db08c61f91. 101 object classes, BACKGROUND_Google excluded, 8,677 images. Model: torchvision AlexNet IMAGENET1K_V1, safetensors sha256 7372cbb9161c5253fcb272a1839229e282f2533e540449fb2907ee32d9ef3279.

## Evaluation cohort

Rule fixed now: 5 splits with numpy seeds 0, 1, 2, 3, 4 through `make_split`; per class 30 random training images and up to 50 of the remaining images for test (the paper's protocol, its 5 folds). The development slice (seed 9999, up to 20 test images per class, 6x6 pooling only) was used before the seal for the baseline and the precision check and is not part of the evaluation. Because Caltech-101 is small, evaluation splits reuse images seen in the development slice; nothing was tuned on it (C, pooling and preprocessing were fixed before it ran). Five splits is the smallest count that clears the precision floor (Analysis plan).

## Methods

Preprocess: shorter side 256, center crop 224, ImageNet mean and std. One forward pass per image in eval mode. Features: conv1, conv2 and conv5 after their max pool, conv3 and conv4 after ReLU, each adaptive max pooled to 6x6 and, separately, to 1x1; fc6 and fc7 post-ReLU (4,096 each, no pooling). Each feature set is L2 normalized and fed to scikit-learn LinearSVC (one-vs-rest, C = 1.0, dual, max_iter 10,000, random_state 0). Metric: mean of per-class accuracies on the test images, as in the paper. 12 feature sets per split, 60 fits in total. Runner: scripts/run_extension.py, which checks the seal and refuses a non-empty output directory.

## Control

The 6x6 grid pooling on the same splits, same features before pooling, same classifier and C. It is the strongest equally informed comparison: identical forward pass and identical training images, only the spatial reduction differs.

## Primary endpoint

D = (acc(conv5, 1x1) minus acc(conv3, 1x1)) minus (acc(conv5, 6x6) minus acc(conv3, 6x6)), in accuracy points, mean over the 5 splits, with its 95% t interval (4 degrees of freedom). Numerical targets: H1 if the interval lies inside (-2, +2); H2 if mean D >= +2 and the interval lower bound > 0.

## Analysis plan

- Independent unit: the split (5). Images within a split are not independent units for the endpoint; per-class accuracies are averaged first, as the paper does. All 12 feature sets share each split, so D is paired within split.
- Clustering: by split; no further clustering.
- Precision floor and sample size: the interval half-width must be under 2 points, which with t(4) = 2.776 needs SD(D) across splits under 1.61 points. The paper's fold standard deviations for SVM(3) and SVM(5) are 0.4 and 0.8; if all four accuracies in D varied independently at 0.8, SD(D) would be 1.6, at the floor, and the positive correlation of layers within a split lowers it. With 3 splits (t(2) = 4.303) SD(D) would need to be under 0.81, which the same figures do not guarantee, so 5 is the smallest count that clears the floor. The development-slice check (BASELINE_FIDELITY.md, Verdict) gives SD(D) about 0.99 points and a half-width about 1.23 points at 5 splits from test-sampling noise alone.
- Minimum detectable effect: 2 points of gap change, equal to the equivalence margin.
- Discordant-pair floor: not applicable (the endpoint is a difference of mean accuracies, not paired binary outcomes).
- Equivalence margin for a tie: +/- 2 points on D.
- Method: `analysis.analyse` in src/analysis.py; seeds 0 to 4 for splits, random_state 0 for the SVM.
- Inconclusive: any interval that is neither inside the margin nor meets the H2 rule or its mirror at -2 (the four branches in `analysis.classify`). Also inconclusive if any SVM fails to converge on a primary feature set (conv3 or conv5 at either grid).

## Secondary measures

- Mechanism check: Spearman correlation between layer depth (conv1 to conv5) and the accuracy drop from 6x6 to 1x1. H2 predicts a negative correlation (shallow layers lose most); H1 predicts no consistent sign. Reported, not decisive.
- Whether the ordering conv1 < ... < conv5 holds in the mean under each grid.
- Mean accuracy of every feature set next to the paper's Table 7 values. fc6 and fc7 are secondary only: on the development slice fc7 fell 4.8 points below conv5 (paper: 0.7), outside the baseline tolerance, so they carry no part of the decision.
- Wall-clock time of feature extraction and of all SVM fits.

## Costs

CPU only. Feature extraction over 8,677 images plus 60 linear SVM fits; the development slice took 152 s (48 s to extract 4,722 images, 104 s for 7 SVMs), so the full run is estimated, not measured, at about 15 minutes (about 90 s extraction, about 130 s of SVM fits per split). Peak memory for features is about 8,677 x 50,816 float32 values (about 1.8 GB). Run through `prt heavy`.

## Rerun tolerance

A clean rerun with the same seeds on the same machine must give D_mean within 0.5 points and the same decision branch. Small differences can come from thread-count dependent float summation in the forward pass.

## Failure handling

A crash or non-convergence is kept with its log in its run directory; the fix goes in AMENDMENT-1.md and a new run directory, never over the old one. If the baseline ordering failed on the development slice, the extension is not run and that is reported.

## Validation scope

This tests one stand-in model (torchvision AlexNet), one dataset (Caltech-101), two spatial reductions and one C. It does not test the paper's own model, Caltech-256, other values of C, or other poolings (average, pyramids). A result here speaks to this pipeline, not to the paper's unstated pooling.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py ./results/extension/run-1`
- Caltech-256, the 15 per class setting and the softmax rows of Table 7.
