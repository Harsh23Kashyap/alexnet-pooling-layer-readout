# Substance

## What an expert learns

With torchvision AlexNet on Caltech-101, collapsing every conv map to a single global max pool cuts conv1 accuracy by 35.3 points but leaves the conv5 minus conv3 gap unchanged (D -0.18 points, 95% interval -1.90 to +1.55 over 5 splits), so the conv3 to conv5 rise in Table 7 tracks what the features encode rather than how much layout the pooling keeps.

## Strongest objection

The test uses a stand-in model and pooling choices the paper never states (6x6 max pool, C = 1.0), and its fc7 falls 4.7 points below conv5 where the paper's falls 0.7, so the pipeline already differs from the paper's; equivalence within 2 points on 5 splits also cannot rule out a smaller real effect.

## Auditor verdict

Accept. 15 of 15 claims trace to saved outputs or the paper; the primary D (-0.18 points, 95% interval -1.90 to +1.55, 5 splits) was recomputed by an independent validator and matched exactly by a clean rerun. The objection above stands as a stated limit, not a defect: the result holds for this stand-in pipeline, not for the paper's own network.
