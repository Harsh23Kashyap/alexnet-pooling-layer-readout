# Exposure ledger

Every look at data before the seal, newest last.

| Date | What was looked at | Slice | Used for | Decisions it could have changed |
|---|---|---|---|---|
| 2026-12-05 | Folder and file counts of Caltech-101 (102 folders, 9,144 jpg) | whole dataset, names only | setup | class list (BACKGROUND_Google excluded by the usual 101-class convention, decided before any accuracy was seen) |
| 2026-12-05 | Baseline accuracies, 6x6 grid pooling, 7 layers | development slice, seed 9999, 30 train and up to 20 test per class | baseline fidelity and precision check | none planned: C, pooling, preprocessing and the endpoint were fixed before it ran; 1x1 pooling was not computed on this slice |
