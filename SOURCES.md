# Sources

| Source | URL | Version or commit | License | Used for |
|---|---|---|---|---|
| Zeiler and Fergus, Visualizing and Understanding Convolutional Networks | https://arxiv.org/abs/1311.2901 | arXiv v3, PDF sha256 f85b442009c4378aebce5f7e70a39ef5bbd5d595b36643e261c83c44534e00c0 | arXiv default license (not stated otherwise on the PDF) | Chosen paper: method, Table 4 and Table 7 numbers |
| Kostrikov, Yarats and Fergus, Image Augmentation Is All You Need (DrQ) | https://arxiv.org/abs/2004.13649 | arXiv v4 (metadata only) | not checked | Candidate 1 authorship |
| DrQ code | https://github.com/denisyarats/drq | default branch, LICENSE and README read 2026-12-05 | MIT | Candidate 1 license and compute requirement |
| torchvision | https://github.com/pytorch/vision | main at 4174d08e42fb04453a373a1208bb086913347adf; torchvision/models/alexnet.py read (119 lines) | BSD 3-Clause | Stand-in ImageNet-pretrained AlexNet |
| torchvision AlexNet weights | https://download.pytorch.org/models/alexnet-owt-7be5be79.pth | IMAGENET1K_V1, not downloaded yet | weights trained on ImageNet; terms not checked | Planned frozen feature extractor |
| Caltech-101 | https://data.caltech.edu/records/mzrjq-6wc02 | caltech-101.zip, 137,414,764 bytes, not downloaded yet | CC BY 4.0 | Planned evaluation data |
| arXiv export API | https://export.arxiv.org/api/query | queried 2026-12-05 | n/a | Author lists for both candidates |
