# Paper selection

Checked 2026-12-05. Speed-first rule: at most 2 candidates, take the first that passes the feasibility gate (CPU-only Apple laptop, free pip or npm tools, public data, primary experiment plus its clean rerun under about 30 minutes, so about 15 minutes each). Compute numbers below are estimates, not measurements.

Chosen paper: Visualizing and Understanding Convolutional Networks (Zeiler and Fergus), candidate 2. Candidate 1 failed the compute gate.

## Candidate 1: Image Augmentation Is All You Need: Regularizing Deep Reinforcement Learning from Pixels (DrQ)

- Venue and year: ICLR 2021 (per the repo citation block); arXiv 2004.13649v4.
- Authors: Ilya Kostrikov, Denis Yarats, Rob Fergus (arXiv author list). Fergus is last author. The repo README marks Yarats and Kostrikov as equal contribution and lists Fergus with his NYU homepage. The arXiv metadata does not list affiliations; not checked further.
- Open access: https://arxiv.org/abs/2004.13649
- Code: https://github.com/denisyarats/drq, MIT License, "Copyright (c) 2020 Denis Yarats, Ilya Kostrikov, Rob Fergus" (LICENSE file read).
- Data: none; DeepMind Control Suite environments (MuJoCo, simulated). License not checked because the gate failed first.
- Feasibility gate: authorship pass; access pass; artifact pass (MIT); data pass (simulated); compute FAIL. The README states "We assume you have access to a gpu that can run CUDA 9.2" and says its best Cartpole Swingup result arrives "in under 3 hours", a GPU figure. Pixel-based SAC on CPU would take far longer than 15 minutes (estimate, not measured), and cutting training steps enough to fit would likely remove the effect the paper measures. Scale: fail.
- Substance scores (my judgment): scientific value 26/30, centrality 23/25, headroom 12/20, scale invariance 4/15, application and fit 7/10; total 72/100.

## Candidate 2: Visualizing and Understanding Convolutional Networks

- Venue and year: arXiv 1311.2901v3 (28 Nov 2013); published at ECCV 2014 (venue from common knowledge, not verified on a publisher page in this stage).
- Authors and affiliation: Matthew D. Zeiler and Rob Fergus, both "Dept. of Computer Science, Courant Institute, New York University" (PDF page 1). Fergus is second and last author; Zeiler was his PhD student (Students page lists "Matt Zeiler (founder of Clarifai.com)").
- Open access: https://arxiv.org/abs/1311.2901 (PDF sha256 f85b442009c4378aebce5f7e70a39ef5bbd5d595b36643e261c83c44534e00c0).
- Code: no author code is linked from the arXiv page or the homepage Resources page (Resources lists NYU Depth v2, Tiny Images and a 2006 deblurring code only). The reproduction uses torchvision (https://github.com/pytorch/vision, BSD 3-Clause License, LICENSE read) for an ImageNet-pretrained AlexNet as a stand-in for the paper's model, and scikit-learn for the linear SVM. The weights are a torch pickle (alexnet-owt-7be5be79.pth) and must go through the safetensors conversion rule.
- Data: Caltech-101, CaltechDATA record mzrjq-6wc02, license CC BY 4.0 (record metadata read), one file caltech-101.zip of 137,414,764 bytes (goes in the shared cache). ImageNet itself is not needed.
- Primary experiment: Table 7 (Section 5.3), linear SVM on frozen features from each layer of the ImageNet-pretrained net, Caltech-101 at 30 training images per class, reported 44.8 (layer 1) rising to 86.2 (layer 5) and 85.5 (layer 7) percent mean per-class accuracy.
- Feasibility gate: authorship pass; access pass; artifact pass (pip: torch, torchvision, scikit-learn; no compile step); data pass (CC BY 4.0, public); compute pass by estimate: one forward pass over 9,144 images with AlexNet at 224 px plus linear SVMs on 7 feature sets, estimated 5 to 12 minutes on CPU, not yet measured; scale pass, since the layer-wise trend is the claim and needs no retraining of the convnet. No wall-clock timing claim is involved.
- Known setting differences: torchvision AlexNet (64/192/384/256/256 conv maps, 11x11 stride 4 first layer) is not the paper's Fig. 3 model (7x7 stride 2 first layer); the paper retrained its ImageNet model after removing 44 Caltech-101 images that overlap ImageNet, and the torchvision weights were not; the paper does not state how layer 1 to 4 maps were pooled before the SVM.
- Substance scores (my judgment): scientific value 22/30, centrality 22/25, headroom 13/20, scale invariance 13/15, application and fit 8/10; total 78/100.

## Why the winner won

Candidate 2 is the first of the 2 that passes the gate. Its Table 7 result is a quantitative claim from a paper Fergus wrote at NYU with his PhD student, runs on public CC BY 4.0 data with pip tools, and does not depend on training scale. Candidate 1 is closer to his recent RL work but needs GPU-scale training to show its effect.
