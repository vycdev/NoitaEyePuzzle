"""Check the pilot's replay classes against independently exhaustive tiny decks."""

from itertools import permutations, product
from random import Random
from time import process_time
from unittest.mock import patch

from cd1917_intake import encode
from ft1578_runtime import awake, environment, free_disk, read
from jm1896_solver import filtered
from mh1945_intake import OUT, checkpoint, deadline_guard, folder
from mh1945_pilot import ReplayCircuit, TextCircuit, release, replay_classes


def signature(key):
    return tuple(key["q"]), tuple(map(tuple, key["plaintext"]))


def brute(packet, menu):
    """Enumerate physical cards and move them with inverse pushes."""
    n = packet["n"]
    names = packet["names"]
    by_site = dict(zip(packet["sites"], range(packet["a"]), strict=True))
    classes = set()
    keys = 0
    for q in permutations(range(n)):
        if any(q[p] != g for p, g in names):
            continue
        for rows in product(*menu):
            inverse = [tuple(row.index(i) for i in range(n)) for row in rows]
            bodies = []
            for cipher, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
                deck, text = q, []
                for glyph, known in zip(cipher, crib, strict=True):
                    x = by_site.get(deck.index(glyph))
                    if x is None or known is not None and x != known:
                        break
                    text.append(x)
                    moved = [None] * n
                    for old, card in enumerate(deck):
                        moved[inverse[x][(old - 1) % n]] = card
                    deck = moved
                else:
                    bodies.append(tuple(text))
                    continue
                break
            else:
                classes.add((q, tuple(bodies)))
                keys += 1
    return classes, keys


def main():
    start = process_time()
    stage_start = read(OUT / "STAGE1_START.json")
    end = stage_start["awake_deadline"]
    deadline_guard(end)
    checkpoint("PILOT_TOYS_START", "RUNNING", free_bytes=free_disk())
    rng = Random(19450024)
    cases = []
    for trial in range(24):
        n = 4 if trial < 16 else 5
        identity = list(range(n))
        legal = [list(p) for p in permutations(identity) if sum(x != y for x, y in enumerate(p)) <= 4]
        moves = [identity, rng.choice(legal), rng.choice(legal)]
        q, sites = rng.sample(identity, n), rng.sample(identity, 3)
        length = 3 if trial < 12 else 7
        text = [rng.choices(range(3), k=length) for _ in range(2)]
        observed = [[x if t % 3 == 0 else None for t, x in enumerate(line)] for line in text]
        packet = dict(n=n, a=3, sites=sites, names=[[0, q[0]]] if trial % 2 else [],
                      moves=[[0, identity]], crib=observed, ciphertext=encode(sites, q, moves, text))
        menu = [[identity], *[[row, *rng.sample([m for m in legal if m != row], 5)]
                             for row in moves[1:]]]
        if trial % 4 == 3:
            menu[1].remove(moves[1])
        released = {1} if trial % 4 == 2 else set()
        expanded = [legal if x in released else rows for x, rows in enumerate(menu)]
        expected, raw_keys = brute(packet, expanded)

        def guard():
            deadline_guard(end)

        expected_text = {text for _, text in expected}
        for circuit_type in (ReplayCircuit, TextCircuit):
            observed_classes = []
            with patch.object(release, "ReleaseCircuit", circuit_type):
                with release.exact_prefix(packet, filtered(packet, menu), released, guard) as (key, circuit, _):
                    if key is not None:
                        for item in replay_classes(circuit, key, guard):
                            value = signature(item)
                            observed_classes.append(value if circuit_type.keep_reset else value[1])
            assert len(observed_classes) == len(set(observed_classes))
            assert set(observed_classes) == (expected if circuit_type.keep_reset else expected_text), trial
        cases.append(dict(toy=trial, n=n, released=sorted(released), raw_keys=raw_keys,
                          classes=len(expected), text_classes=len(expected_text)))
    assert sum(row["raw_keys"] > row["classes"] for row in cases) >= 5
    assert sum(row["classes"] > 1 for row in cases) >= 5
    checkpoint("PILOT_TOYS", "PASS", cases=cases, count=len(cases),
               raw_keys=sum(row["raw_keys"] for row in cases),
               replay_classes=sum(row["classes"] for row in cases),
               text_classes=sum(row["text_classes"] for row in cases), cpu_seconds=process_time() - start)


if __name__ == "__main__":
    environment(folder("tmp"))
    main()
