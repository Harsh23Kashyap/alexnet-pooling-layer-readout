# Gap

## Demonstrated

Zeiler and Fergus (arXiv 1311.2901v3, Section 5.3, Table 7) freeze an ImageNet-trained convnet and train a linear SVM on the features of each layer. On Caltech-101 with 30 training images per class (5 folds, mean per-class accuracy) accuracy rises from 44.8 +/- 0.7 at layer 1 to 86.2 +/- 0.8 at layer 5, with 85.5 +/- 0.4 at layer 7. On Caltech-256 at 60 per class it rises from 24.6 +/- 0.4 to 65.6 +/- 0.3 at layer 5 and 71.7 +/- 0.2 at layer 7. The text reads this as deeper layers learning more discriminative features. Assumptions: one model, one SVM per layer, no stated pooling for layers 1 to 4 and no stated C.

## Reproducible here

The Caltech-101 column on CPU: torchvision AlexNet (ImageNet-trained, a stand-in for the paper's model), Caltech-101 under CC BY 4.0, one forward pass per image and 7 linear SVMs per split. No convnet training is needed, so the trend can be tested at the paper's own data scale. Caltech-256 (30,607 images) is left out to fit the time box.

## Weakness

The layer comparison mixes two things: what each layer encodes and how much spatial layout its features keep. The paper does not say how the large layer 1 to 4 maps were reduced before the SVM. If lower layers lose more by pooling, their low accuracy may come partly from the reduction step and not only from the features. The paper reports no pooling ablation, so the size of this effect is unknown.

## Prior work

The paper itself does not ablate pooling for this table. Within what was read in this package, the closest related measurement is the paper's own Table 4 and Table 7 softmax rows (Softmax(5) 82.9, Softmax(7) 85.4), which vary the classifier, not the spatial reduction. Later work was not searched (quick depth), so whether a pooling ablation of this exact table exists is unknown.

## Outcomes

- Useful: the layer ordering conv1 < ... < conv5 holds under both spatial reductions and the conv5 minus conv3 gap moves by less than 2 points (ordering driven by feature content), or the gap moves by 2 points or more (spatial reduction is a measurable part of the paper's ordering).
- Tie: the gap change falls inside +/- 2 points; reported as equivalent under that margin.
- Failure: the baseline ordering does not reproduce on the development slice (then the extension is not run), or split-to-split spread is too large to resolve a 2 point change in 5 splits (inconclusive).
