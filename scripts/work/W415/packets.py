"""Generate and validate the frozen full-geometry W415 calibration packets."""

from collections import Counter, defaultdict
from itertools import chain, pairwise
from random import Random

from support import GEN, LABELS, OUT, complete_witness, cpu, load, reference, rows, save, sha
from controls import build_reads, positive

PROTECTED = 26
ATTEMPTS = 4096
PHASES = (0, 1, 2)


def flatten(panel):
    return tuple(chain.from_iterable(panel))


def no_doubles(word):
    return all(a != b for a, b in pairwise(word))


def hist_row(word, frozen, rng):
    tail = list(word[frozen:])
    for _ in range(ATTEMPTS):
        rng.shuffle(tail)
        drawn = (*word[:frozen], *tail)
        if no_doubles(drawn):
            return drawn
    raise TimeoutError("histogram row rejection cap")


def departure_lists(word):
    edges = defaultdict(list)
    for left, right in pairwise(word):
        edges[left].append(right)
    return edges


def walk(ordering, start):
    drawn = [start]
    while ordering.get(drawn[-1]):
        drawn.append(ordering[drawn[-1]].pop())
    return tuple(drawn)


def euler_row(word, frozen, rng):
    start = max(0, frozen - 1)
    original = word[start:]
    edges = departure_lists(original)
    for _ in range(ATTEMPTS):
        ordering = {label: successors.copy() for label, successors in edges.items()}
        for successors in ordering.values():
            rng.shuffle(successors)
        drawn = walk(ordering, original[0])
        if len(drawn) == len(original) and drawn[-1] == original[-1]:
            return (*word[:start], *drawn)
    raise TimeoutError("Euler row rejection cap")


def null_panel(panel, sampler, rng):
    for _ in range(ATTEMPTS):
        cursor = 0
        output = []
        for word in panel:
            output.append(sampler(word, min(len(word), max(0, PROTECTED - cursor)), rng))
            cursor += len(word)
        if no_doubles(flatten(output)):
            return tuple(output)
    raise TimeoutError("panel rejection cap")


def dimensions(packet):
    return tuple(tuple(map(len, panel)) for panel in packet)


def validate(eye, packet, arm):
    assert dimensions(eye) == dimensions(packet)
    assert set(chain.from_iterable(map(flatten, packet))) == set(LABELS)
    changed_cells = changed_rows = 0
    for original, drawn in zip(eye, packet, strict=True):
        before, after = flatten(original), flatten(drawn)
        assert before[:PROTECTED] == after[:PROTECTED] and after[1] == 66
        assert no_doubles(after)
        changed_cells += sum(a != b for a, b in zip(before, after, strict=True))
        for a, b in zip(original, drawn, strict=True):
            changed_rows += a != b
            if arm in {"hist", "euler"}:
                assert sorted(a) == sorted(b)
            if arm == "euler":
                assert (a[0], a[-1]) == (b[0], b[-1])
                assert Counter(pairwise(a)) == Counter(pairwise(b))
    movement = {}
    for cutoff in (61, 62):
        movement[cutoff] = {}
        for phase in PHASES:
            before, after = rows(eye, phase, cutoff), rows(packet, phase, cutoff)
            assert before.keys() == after.keys()
            triples = cells = profile_words = 0
            for key, frame in before.items():
                for (raw, a), (other_raw, b) in zip(frame, after[key], strict=True):
                    assert raw == other_raw
                    triples += a != b
                    profile_words += sorted(a) != sorted(b)
                    cells += sum(x != y for x, y in zip(a, b, strict=True))
            movement[cutoff][phase] = {"ordered_triplets": triples, "cells": cells,
                                        "triplet_multisets": profile_words}
    return {"changed_cells": changed_cells, "changed_rows": changed_rows, "scored_changes": movement}


def plant(eye, seed, phase):
    rng = Random(seed)
    layout = dimensions(eye)
    for attempt in range(1, 65):
        drawn = positive(layout, rng, phase, "restart")
        if drawn is None:
            continue
        generated, truth = drawn
        flat = tuple((*flatten(original)[:PROTECTED], *flatten(panel)[PROTECTED:])
                     for original, panel in zip(eye, generated, strict=True))
        if not all(map(no_doubles, flat)) or set(chain.from_iterable(flat)) != set(LABELS):
            continue
        packet = build_reads(flat, layout)
        frame = rows(packet, phase, 58)
        source = rows(generated, phase, 25)
        assert frame == rows(generated, phase, 58)
        paths = {key: truth["row_states"][key][len(source[key]) - len(tape):]
                 for key, tape in frame.items()}
        witness = {"chart": truth["chart"], "states": paths}
        supplied = complete_witness(frame, witness)
        return packet, {"phase": phase, "cutoff": 58, "attempt": attempt, "replay": supplied,
                        "witness": witness}
    raise TimeoutError("positive source cap")


def main():
    start = cpu()
    eye, physical, hashes = reference()
    assert eye == physical
    public = {}
    private = {}
    receipts = {}
    for arm, base, size, sampler in (
        ("hist", 415000, 16, hist_row), ("euler", 415100, 16, euler_row),
        ("positive", 415200, 8, None),
    ):
        for index in range(size):
            seed = base + index
            name = f"{arm}_{index:02}"
            try:
                if arm == "positive":
                    packet, truth = plant(eye, seed, index % 3)
                    private[name] = truth
                else:
                    rng = Random(seed)
                    packet = tuple(null_panel(panel, sampler, rng) for panel in eye)
            except TimeoutError as error:
                receipts[name] = {"role": arm, "seed": seed, "status": "UNKNOWN", "reason": str(error)}
                continue
            public[name] = packet
            receipts[name] = {"role": arm, "seed": seed, **validate(eye, packet, arm)}
    sealed = GEN / "masked_packets.json"
    truthfile = GEN / "supplied_histories.json"
    save(sealed, public)
    save(truthfile, private)
    for key, entry in private.items():
        receipts[key]["supplied"] = {k: v for k, v in entry.items() if k != "witness"}
    result = {"carriers": hashes, "packet_sha256": sha(sealed), "histories_sha256": sha(truthfile),
              "packets": receipts, "cpu_seconds": cpu() - start}
    save(OUT / "packets.json", result)
    print("prepared", len(public), "masked packets, with", len(private), "supplied histories", flush=True)


if __name__ == "__main__":
    main()
