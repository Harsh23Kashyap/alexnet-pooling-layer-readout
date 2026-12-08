"""Layer-wise linear SVM on frozen AlexNet features, Caltech-101 protocol of Zeiler and Fergus (Table 7)."""
import os

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
from safetensors.torch import load_file
from sklearn.svm import LinearSVC
from torchvision import transforms
from torchvision.models import alexnet

CACHE = "../../cache"
DATA_ROOT = os.path.join(CACHE, "datasets/caltech-101/caltech-101/101_ObjectCategories")
WEIGHTS = os.path.join(CACHE, "models/torchvision-alexnet-imagenet1k-v1/alexnet-owt-7be5be79.safetensors")
EXCLUDED_CLASSES = {"BACKGROUND_Google"}
LAYERS = ("conv1", "conv2", "conv3", "conv4", "conv5", "fc6", "fc7")
CONV_LAYERS = LAYERS[:5]
# Index into torchvision alexnet.features of the module whose output is taken for each conv layer.
# conv1, conv2 and conv5 are read after their max pool; conv3 and conv4 after ReLU (they have no pool).
FEATURE_TAPS = {"conv1": 2, "conv2": 5, "conv3": 7, "conv4": 9, "conv5": 12}
SVM_C = 1.0

PREPROCESS = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])


def list_images(root=DATA_ROOT):
    classes = sorted(c for c in os.listdir(root) if os.path.isdir(os.path.join(root, c)) and c not in EXCLUDED_CLASSES)
    items = []
    for label, c in enumerate(classes):
        for name in sorted(os.listdir(os.path.join(root, c))):
            if name.lower().endswith(".jpg"):
                items.append((os.path.join(c, name), label))
    return classes, items


def make_split(items, seed, n_train=30, max_test=50):
    """Per class: n_train random training images, then up to max_test of the rest for test."""
    rng = np.random.default_rng(seed)
    by_class = {}
    for idx, (_, label) in enumerate(items):
        by_class.setdefault(label, []).append(idx)
    train, test = [], []
    for label in sorted(by_class):
        idxs = np.array(by_class[label])
        perm = rng.permutation(len(idxs))
        train += idxs[perm[:n_train]].tolist()
        test += idxs[perm[n_train:n_train + max_test]].tolist()
    return sorted(train), sorted(test)


def load_model():
    model = alexnet()
    model.load_state_dict(load_file(WEIGHTS))
    return model.eval()


def pool(fmap, grid):
    """Max pool a (N, C, H, W) map to a grid x grid layout and flatten."""
    return F.adaptive_max_pool2d(fmap, grid).flatten(1)


@torch.no_grad()
def extract(model, batch, grids):
    """Return {(layer, grid): features} for conv layers at each grid, and {(fc, 0): features}."""
    out = {}
    x = batch
    for i, module in enumerate(model.features):
        x = module(x)
        for layer, tap in FEATURE_TAPS.items():
            if tap == i:
                for g in grids:
                    out[(layer, g)] = pool(x, g)
    x = torch.flatten(model.avgpool(x), 1)
    cls = model.classifier
    fc6 = cls[2](cls[1](cls[0](x)))
    fc7 = cls[5](cls[4](cls[3](fc6)))
    out[("fc6", 0)] = fc6
    out[("fc7", 0)] = fc7
    return out


def extract_all(model, rel_paths, grids, root=DATA_ROOT, batch_size=64, threads=None):
    if threads:
        torch.set_num_threads(threads)
    chunks = {}
    for start in range(0, len(rel_paths), batch_size):
        imgs = [PREPROCESS(Image.open(os.path.join(root, p)).convert("RGB")) for p in rel_paths[start:start + batch_size]]
        feats = extract(model, torch.stack(imgs), grids)
        for key, v in feats.items():
            chunks.setdefault(key, []).append(v.numpy().astype(np.float32))
    return {k: np.concatenate(v) for k, v in chunks.items()}


def l2_normalize(x):
    norms = np.linalg.norm(x, axis=1, keepdims=True)
    return x / np.maximum(norms, 1e-12)


def mean_per_class_accuracy(y_true, y_pred):
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    return float(np.mean([np.mean(y_pred[y_true == c] == c) for c in np.unique(y_true)]))


def per_class_accuracy(y_true, y_pred):
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    return {int(c): float(np.mean(y_pred[y_true == c] == c)) for c in np.unique(y_true)}


def fit_predict(x_train, y_train, x_test, seed=0):
    clf = LinearSVC(C=SVM_C, dual=True, max_iter=10000, random_state=seed)
    clf.fit(l2_normalize(x_train), y_train)
    return clf.predict(l2_normalize(x_test))
