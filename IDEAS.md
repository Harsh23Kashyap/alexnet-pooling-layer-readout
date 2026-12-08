# Ideas

## Candidates

1. Spatial reduction ablation (chosen). Repeat the layer-wise SVM with every conv layer reduced to a 1x1 global max pool instead of a 6x6 grid, and measure how the conv5 minus conv3 gap changes. Mechanism: lower layers carry information in spatial layout that a coarse reduction discards. Cost: one extra pooled copy per conv layer from the same forward pass, 5 more SVMs per split.
2. Training-size sensitivity of the top layers. Compare conv5 and fc7 at 15 and 30 training images per class to test whether fc7's closeness to conv5 on Caltech-101 depends on the number of examples. Mechanism: fc7 is more specific to ImageNet classes and may need fewer examples, or more. Cost: double the SVM fits.
3. Overlap effect. Our weights kept the 44 Caltech-101 images that overlap ImageNet; the paper removed them. Testing the effect needs the overlap list, which the paper does not publish, so this is not feasible here.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself, Zeiler and Fergus, arXiv 1311.2901v3, whose Table 7 varies layer and classifier but not the spatial reduction. No claim of novelty is made.

## Chosen hypothesis

Candidate 1. Hypothesis H1: the paper's layer ordering reflects feature content, not spatial reduction. Prediction under H1: with a 1x1 global max pool on every conv layer, the ordering conv1 < conv2 < conv3 < conv4 < conv5 still holds in the mean over 5 splits, and the conv5 minus conv3 gap changes by less than 2 points. Alternative H2 (spatial layout matters more for lower layers): the gap widens by 2 points or more under the 1x1 pool, because conv3 loses more than conv5. A narrowing of 2 points or more would contradict both and is reported as such. These outcomes are told apart by the paired gap difference and its 95% interval over the 5 splits.
