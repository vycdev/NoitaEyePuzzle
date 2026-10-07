"""Second fixed synthetic arithmetic gate for global carry."""

def gate(lengths):
    total = sum(lengths)
    return {"total_trigrams": total, "direction_digits": 3 * total,
            "pairable": (3 * total) % 2 == 0}


def run():
    positive = [101, 101, 101, 101, 102, 102, 102, 102]
    negative = [101, 101, 101, 101, 102, 102, 102, 103]
    p, n = gate(positive), gate(negative)
    if sum(positive) != 812 or sum(negative) != 813:
        raise RuntimeError("fixture totals changed")
    if p["pairable"] is not True or n["pairable"] is not False:
        raise RuntimeError("aggregate parity gate failed controls")
    if sum(v % 2 for v in positive) != 4:
        raise RuntimeError("body parity fixture changed")
    print({"positive": p, "negative": n, "odd_bodies_positive": 4,
           "conclusion": "global pairing is possible iff aggregate trigram count is even"})


if __name__ == "__main__":
    run()
