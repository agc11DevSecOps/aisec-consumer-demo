"""Our router model: is a message about the Lumen Notes product? (models/router, trained by models/train_router.py)"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

MODEL_DIR = Path(__file__).resolve().parents[1] / "models" / "router"
WORD = re.compile(r"[a-z0-9]+")


class Router:
    """A bag-of-words logistic regression loaded from safetensors (no pickle, no code in the file)."""

    def __init__(self, model_dir: Path = MODEL_DIR) -> None:
        from safetensors.numpy import load_file  # loaded here so the rest of the app needs no numpy

        config = json.loads((model_dir / "config.json").read_text(encoding="utf-8"))
        tensors = load_file(str(model_dir / "router.safetensors"))
        self.index = {w: i for i, w in enumerate(config["vocab"])}
        self.weights = [float(v) for v in tensors["weights"]]
        self.bias = float(tensors["bias"][0])
        self.threshold = float(config["threshold"])

    def score(self, text: str) -> float:
        """Probability that the message asks about the product."""
        z = self.bias + sum(self.weights[self.index[w]] for w in set(WORD.findall(text.lower())) if w in self.index)
        return 1.0 / (1.0 + math.exp(-z))

    def about_product(self, text: str) -> bool:
        return self.score(text) >= self.threshold
