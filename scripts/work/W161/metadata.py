"""Fit full observations when each glyph's rank residue and phase are known."""

import argparse
import time
from collections import Counter

from design import BOUNDARY, RESULTS, SOURCE_WIDTH, WORK, load, record, save, utc
from residue import letter_assignment
from unknown_source import DELTAS, RANK, constraints, kind_of, scripts


def fill_metadata(members, assignment, labels, alphabet):
    remaining = {(r, p): {char for char in alphabet if RANK[char] % 3 == r}
                 for r in range(3) for p in range(3)}
    by_label = {}
    for group, row in enumerate(members):
        for glyph in row:
            residue, phase = labels[glyph]
            char = assignment[group]
            remaining[residue, phase].remove(char)
            by_label[glyph] = (char, phase)
    for glyph, key in enumerate(labels):
        if glyph not in by_label:
            char = min(remaining[tuple(key)])
            remaining[tuple(key)].remove(char)
            by_label[glyph] = (char, key[1])
    assert not any(remaining.values()) and len(set(by_label.values())) == len(labels)
    return by_label


def assess_metadata(a, b, c, alphabet, labels, length=SOURCE_WIDTH, center=BOUNDARY, sites=range(4)):
    deadline = time.process_time() + 8.0
    available = tuple(tuple(char for char in alphabet if RANK[char] % 3 == r) for r in range(3))
    rows = []
    for script in scripts(sites):
        row = {"script": script, "class": kind_of(script)}
        if length + sum(DELTAS[k] for _, k in script) != len(b):
            rows.append(row | {"status": "length_conflict"})
            continue
        if time.process_time() >= deadline:
            rows.append(row | {"status": "case_budget"})
            continue
        problem, early = constraints(a, b, c, length, center, script, sites)
        if early is not None:
            rows.append(row | early)
            continue
        _, events, _, members, clauses = problem
        ranks, masks = [], []
        for cluster in members:
            residues = {labels[glyph][0] for glyph in cluster}
            phases = {labels[glyph][1] for glyph in cluster}
            if len(residues) != 1 or len(phases) != len(cluster):
                break
            ranks.append(next(iter(residues)))
            masks.append(sum(1 << phase for phase in phases))
        if len(ranks) != len(members):
            rows.append(row | {"status": "metadata_conflict"})
            continue
        assignment, capped = letter_assignment(ranks, masks, available, clauses, deadline)
        if assignment is None:
            rows.append(row | {"status": "letter_budget" if capped else "letter_exhausted"})
            continue
        inverse = fill_metadata(members, assignment, labels, alphabet)
        edits = [(site, kind, None if kind == "deletion" else inverse[b[j]][0])
                 for site, kind, j in events]
        rows.append(row | {"status": "viable", "edits": edits,
                           "intact": "".join(inverse[glyph][0] for glyph in c),
                           "edited": "".join(inverse[glyph][0] for glyph in b),
                           "shared_chart": [[*kind, g] for g, kind in sorted(inverse.items())]})
    return rows


def export():
    manifest = load(RESULTS / "inputs.json")
    assert manifest["packets"] == record(WORK / "packets.json")
    assert manifest["edit_manifest"] == record(WORK / "edits.json")
    packets, truth = (load(WORK / f"{name}.json") for name in ("packets", "edits"))
    exported = {}
    for ident, packet in packets.items():
        answer = truth[ident]
        labels = {g: (RANK[letter] % 3, phase) for letter, phase, g in answer["charts"][1]}
        observed = [body[len(front):-len(tail)]
                    for body, (front, tail) in zip(answer["bodies"], answer["carriers"])]
        exported[ident] = {"observed": observed, "alphabet": packet["alphabet"],
                           "metadata": [labels[g] for g in range(len(labels))]}
    print(save(WORK / "metadata_packets.json", exported, compact=True))


def score():
    utc_begin, clock = utc(), time.perf_counter()
    packet_path = WORK / "metadata_packets.json"
    packets = load(packet_path)
    calls = {}
    tallies = Counter()
    for ident, row in packets.items():
        calls[ident] = assess_metadata(*row["observed"], row["alphabet"], row["metadata"])
        tallies.update(outcome["status"] for outcome in calls[ident])
    receipt = {"packets": record(packet_path),
               "answers": save(WORK / "metadata_calls.json", calls, compact=True),
               "script_checks": sum(tallies.values()), "statuses": tallies,
               "start_utc": utc_begin, "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "metadata_seal.json", receipt)
    print(receipt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("export", "score"))
    {"export": export, "score": score}[parser.parse_args().stage]()
