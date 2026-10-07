"""Synthetic arithmetic gate for global carry in pair-coordinate streams."""
from itertools import chain


def gate(body_trigram_lengths):
    total = sum(body_trigram_lengths)
    return {"total_trigrams": total, "direction_digits": 3 * total,
            "pairable": (3 * total) % 2 == 0}


def run():
    # Eight synthetic body lengths; four odd bodies, total matches checkpoint total.
    positive = [101, 101, 101, 101, 102, 102, 103, 103]
    negative = [101, 101, 101, 101, 102, 102, 103, 102]
    p, n = gate(positive), gate(negative)
    if sum(positive) != 814:  # explicitly computed below; fixture sanity
        raise RuntimeError("positive fixture total changed")
    if p["pairable"] is not True or n["pairable"] is not False:
        raise RuntimeError("aggregate parity gate failed controls")
    # Independent per-body gate rejects all odd bodies; carry gate only sees total.
    if sum(v % 2 for v in positive) != 4:
        raise RuntimeError("body parity fixture changed")
    print({"positive": p, "negative": n, "odd_bodies_positive": 4,
           "conclusion": "global pairing is possible iff aggregate trigram count is even"})


if __name__ == "__main__":
    run()
