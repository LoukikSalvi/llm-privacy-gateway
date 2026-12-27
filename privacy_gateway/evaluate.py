"""Compare plain patterns with patterns plus checksums on generated text.

All identifiers are random and made at run time. None is stored in this repository.
"""
import argparse
import random
from pathlib import Path

from .detect import detect, luhn_ok, verhoeff_ok

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def digits(rng, n, first="0123456789"):
    return rng.choice(first) + "".join(rng.choices("0123456789", k=n - 1))


def with_check(rng, n, first, valid, want=True):
    while True:
        value = digits(rng, n, first)
        if valid(value) == want:
            return value


def group(value, size, sep):
    return sep.join(value[i:i + size] for i in range(0, len(value), size))


def make_examples(n=2000, seed=3):
    """Return (text, hidden value or None, type)."""
    rng = random.Random(seed)
    makers = {
        "EMAIL": lambda: f"user{rng.randint(1, 9999)}@mail.example",
        "PHONE": lambda: rng.choice(["", "+91 ", "+91-", "0"]) + digits(rng, 10, "6789"),
        "PAN": lambda: "".join(rng.choices(LETTERS, k=3)) + "P" + rng.choice(LETTERS)
                       + digits(rng, 4) + rng.choice(LETTERS),
        "AADHAAR": lambda: group(with_check(rng, 12, "23456789", verhoeff_ok), 4, rng.choice(["", " ", "-"])),
        "CARD": lambda: group(with_check(rng, 16, "45", luhn_ok), 4, rng.choice(["", " ", "-"])),
    }
    hard = {  # real personal data written in a way the patterns do not cover
        "EMAIL": lambda: f"user{rng.randint(1, 9999)} at mail dot example",
        "PHONE": lambda: group(digits(rng, 10, "6789"), 2, " "),
    }
    lookalikes = [
        ("order", lambda: with_check(rng, 12, "23456789", verhoeff_ok, want=False)),
        ("shipment", lambda: with_check(rng, 16, "45", luhn_ok, want=False)),
        ("order", lambda: digits(rng, 12, "23456789")),
        ("ticket", lambda: f"REQ-{digits(rng, 6)}"),
    ]
    examples = []
    for _ in range(n):
        if rng.random() < 0.6:
            kind = rng.choice(list(makers))
            source = hard if kind in hard and rng.random() < 0.1 else makers
            value = source[kind]()
            examples.append((f"Please update the customer record {value} today.", value, kind))
        else:
            word, maker = rng.choice(lookalikes)
            examples.append((f"Where is {word} {maker()} now?", None, None))
    return examples


def evaluate(examples, checksums):
    tp = fp = fn = 0
    for text, value, kind in examples:
        found = [(text[s:e], k) for s, e, k in detect(text, checksums)]
        hit = (value, kind) in found
        tp += hit
        fn += value is not None and not hit
        fp += len(found) - hit
    return {"precision": tp / (tp + fp), "recall": tp / (tp + fn), "false alarms": fp, "missed": fn}


def draw(rows, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 3))
    for i, ((name, r), color) in enumerate(zip(rows, ("#f47230", "#257de0"))):
        for y, key in enumerate(("false alarms", "missed")):
            ax.barh(y + (i - 0.5) * 0.38, r[key], height=0.34, color=color, label=name if y == 0 else None)
            ax.text(r[key], y + (i - 0.5) * 0.38, f"  {r[key]}", va="center", color="#191919")
    ax.set_yticks([0, 1], ["Harmless numbers hidden", "Personal data missed"])
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.margins(x=0.1)
    ax.set_xlim(left=0)
    ax.tick_params(length=0)
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    ax.set_title("Checksums cut false alarms without missing more data", loc="left", fontsize=13, pad=30)
    ax.legend(frameon=False, ncol=2, loc="lower left", bbox_to_anchor=(-0.01, 1.0))
    fig.tight_layout()
    fig.savefig(path, dpi=150)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chart", action="store_true", help="redraw docs/comparison.png")
    args = parser.parse_args()
    examples = make_examples()
    rows = [("Patterns only", evaluate(examples, False)), ("Patterns + checksums", evaluate(examples, True))]
    print("| Method | Precision | Recall | False alarms | Missed |\n| --- | --- | --- | --- | --- |")
    for name, r in rows:
        print(f"| {name} | {r['precision']:.1%} | {r['recall']:.1%} | {r['false alarms']} | {r['missed']} |")
    print(f"\n{len(examples)} sentences, {sum(v is not None for _, v, _ in examples)} with personal data")
    if args.chart:
        draw(rows, Path(__file__).resolve().parent.parent / "docs" / "comparison.png")
