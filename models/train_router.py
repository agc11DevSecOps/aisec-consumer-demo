"""Train the router: does a message ask about the Lumen Notes product? (synthetic data only)

    python3 models/train_router.py          # writes models/router/{router.safetensors,config.json}

A bag-of-words logistic regression, trained deterministically on the examples below. The app uses
it to decide when to search the product documentation. After retraining, sign the model again and
rebuild the AIBOM (README, "The model").
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
from safetensors.numpy import save_file

OUT = Path(__file__).resolve().parent / "router"
WORD = re.compile(r"[a-z0-9]+")
PRODUCT = [
    "how do I create a notebook", "how do I share a note", "can I share a note with a link",
    "how much does pro cost", "how do I cancel my plan", "do you give refunds",
    "how do I search my notes", "does the editor support markdown", "what is the shortcut for a new note",
    "how long is version history kept", "how big can attachments be", "can editors invite other people",
    "how do I remove access to a shared note", "when do shared links expire", "is lumen notes free",
    "how are notes saved", "what does the pro plan include", "how do I change my plan in settings",
    "can I use tags in lumen notes", "where is the sidebar search",
]
GENERAL = [
    "what is the capital of france", "what is 12 plus 30", "write a python function to reverse a list",
    "translate good morning to spanish", "summarise this paragraph", "who wrote don quixote",
    "explain recursion simply", "what is the boiling point of water", "give me a haiku about rain",
    "how many days are in a leap year", "what is a prime number", "convert 10 miles to kilometres",
    "what does http stand for", "write a sql query that counts rows", "explain photosynthesis",
    "what time zone is tokyo in", "how do I sort a dictionary in python", "what is the square root of 81",
    "name three primary colours", "what is machine learning",
]


def words(text: str) -> list[str]:
    return WORD.findall(text.lower())


def main() -> None:
    vocab = sorted({w for text in PRODUCT + GENERAL for w in words(text)})
    index = {w: i for i, w in enumerate(vocab)}
    x = np.zeros((len(PRODUCT) + len(GENERAL), len(vocab)), dtype=np.float32)
    for row, text in enumerate(PRODUCT + GENERAL):
        for w in words(text):
            x[row, index[w]] = 1.0
    y = np.array([1.0] * len(PRODUCT) + [0.0] * len(GENERAL), dtype=np.float32)
    weights, bias = np.zeros(len(vocab), dtype=np.float32), np.float32(0.0)
    for _ in range(2000):  # plain gradient descent: same data, same model, every time
        p = 1.0 / (1.0 + np.exp(-(x @ weights + bias)))
        weights -= 0.5 * (x.T @ (p - y)) / len(y)
        bias -= np.float32(0.5 * float(np.mean(p - y)))
    OUT.mkdir(exist_ok=True)
    save_file({"weights": weights.astype(np.float32), "bias": np.array([bias], dtype=np.float32)},
              str(OUT / "router.safetensors"))
    (OUT / "config.json").write_text(json.dumps({"model_type": "bow-logistic-router", "threshold": 0.5,
                                                 "vocab": vocab}, indent=1) + "\n")
    accuracy = float(np.mean(((1.0 / (1.0 + np.exp(-(x @ weights + bias)))) > 0.5) == (y > 0.5)))
    print(f"router: {len(vocab)} words, training accuracy {accuracy:.2f} -> {OUT}")


if __name__ == "__main__":
    main()
