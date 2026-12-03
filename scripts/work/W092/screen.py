"""Calibrate and run the fixed W092 Eye motif census."""

import argparse
import hashlib
import json
import random
import sys
from collections import Counter
from itertools import product
from time import perf_counter

from hold_model import (
    GAPS, ROOT, SHARED_OUTPUT, SHARED_SOURCE, TARGET, first_occurrence_after_omission,
    first_occurrence_match, hidden_class, omissions, pairwise_after_omission, pairwise_match,
    partitions, physical_outputs, replay, starts, traced_outputs,
)

sys.path.insert(0, str(ROOT / "scripts"))
from fa2101_glyphs import CSV_PATH, JSON_PATH, ORDER, published_sheet

RESULTS = ROOT / "results/work/W092"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113, 8, 9, 10)
FIXTURE_SEED = 92057
NULL_SEED = 92083
NULL_PACKETS = 199
DRAW_LIMIT = 4096


def no_doubles(values):
    return all(left != right for left, right in zip(values, values[1:]))


def record(name, data):
    (RESULTS / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def audit_predicates():
    cases = {}
    for width in (7, 8):
        hits = Counter()
        for word in partitions(width):
            hits["partitions"] += 1
            if width == 7:
                left = first_occurrence_match(word)
                assert left == pairwise_match(word), word
                hits["exact"] += left
            else:
                for gap in GAPS:
                    left = first_occurrence_after_omission(word, gap)
                    assert left == pairwise_after_omission(word, gap), (word, gap)
                    hits[f"gap_{gap}"] += left
        cases[width] = dict(hits)
    return cases


def tiny_controls():
    grid = []
    for ring_size, alphabet_size in product(range(2, 5), range(1, 4)):
        holders = tuple(range(ring_size, ring_size + alphabet_size))
        cases = 0
        exact_hits = 0
        gap_counts = [[0] * 4 for _ in GAPS]
        for readers in product(range(ring_size), repeat=alphabet_size):
            for source in product(range(alphabet_size), repeat=8):
                trace = physical_outputs(ring_size, readers, holders, source)
                assert trace == traced_outputs(ring_size, readers, holders, source)
                cases += 1
                assert no_doubles(trace)
                exact_hits += len(starts(trace, pairwise_match))
                for gap, counts in zip(GAPS, gap_counts):
                    if pairwise_after_omission(trace, gap):
                        counts[hidden_class(trace, gap)] += 1
        assert exact_hits == 0
        grid.append(dict(ring_size=ring_size, alphabet_size=alphabet_size,
                         traces=cases, exact_hits=exact_hits, gap_hits=gap_counts))
    return grid


def fixture_control():
    rng = random.Random(FIXTURE_SEED)
    base_witness, _ = replay(2, (0, 1), (2, 2), SHARED_SOURCE, (0, 1, 2))
    assert base_witness == SHARED_OUTPUT
    fixtures = []
    for index, length in enumerate(LENGTHS):
        relabel = rng.sample(range(83), k=83)
        witness = tuple(relabel[card] for card in base_witness[1:])
        if index % 3 == 0:
            start = 0
        elif index % 3 == 1:
            start = length - len(TARGET)
        else:
            start = rng.randrange(1, length - len(TARGET))
        positive = []
        for position in range(length):
            if start <= position < start + len(witness):
                positive.append(witness[position - start])
                continue
            forbidden = set(positive[-1:])
            if position == start - 1:
                forbidden.add(witness[0])
            positive.append(rng.choice([label for label in range(83) if label not in forbidden]))
        assert no_doubles(positive)
        positive_hits = starts(positive, first_occurrence_match)
        assert positive_hits == starts(positive, pairwise_match)
        assert start in positive_hits
        positive_gaps = omissions(positive, first_occurrence_after_omission)
        assert positive_gaps == omissions(positive, pairwise_after_omission)

        alphabet_size = (27, 30)[index % 2]
        size = 83 - alphabet_size
        holders = tuple(range(size, 83))
        if index % 2 == 0:
            readers = tuple(rng.sample(range(size), k=alphabet_size))
        else:
            readers = tuple(rng.randrange(size) for _ in holders)
        source = tuple(rng.randrange(alphabet_size) for _ in range(length))
        deck = rng.sample(range(83), k=83)
        private, _ = replay(size, readers, holders, source, deck)
        assert no_doubles(private)
        assert not starts(private, first_occurrence_match) and not starts(private, pairwise_match)
        private_gaps = omissions(private, first_occurrence_after_omission)
        assert private_gaps == omissions(private, pairwise_after_omission)
        fixtures.append(dict(
            id=index + 1, length=length, start=start, shared_labels=witness,
            shared_starts=positive_hits, shared_omissions=positive_gaps,
            shared_series=positive, private_series=private, private_omissions=private_gaps,
            private_size=size, private_readers=readers, private_alphabet=alphabet_size,
            private_initial=deck, private_source=source,
        ))
    return fixtures


def preflight():
    begin = perf_counter()
    partitions_checked = audit_predicates()
    fixtures = fixture_control()
    grid = tiny_controls()
    summary = dict(
        settings=dict(fixture_seed=FIXTURE_SEED, lengths=LENGTHS),
        source_shared_witness=SHARED_OUTPUT,
        partitions=partitions_checked, fixtures=fixtures, tiny_grid=grid,
        seconds=perf_counter() - begin,
    )
    record("preflight.json", summary)
    print(json.dumps(dict(
        partitions=partitions_checked, fixtures=len(fixtures),
        tiny_traces=sum(row["traces"] for row in grid),
        tiny_exact=sum(row["exact_hits"] for row in grid), seconds=summary["seconds"],
    )))


def from_orientations(rows):
    trigrams = []
    physical_cells = set()
    for top in range(0, len(rows), 2):
        bottom = top + 1
        span = max(len(rows[top]), len(rows[bottom]))
        for col in range(0, span, 3):
            cells = (
                ((top, col), (top, col + 1), (bottom, col)),
                ((bottom, col + 2), (bottom, col + 1), (top, col + 2)),
            )
            for word, shape in zip(cells, ("up", "down")):
                on_panel = [column < len(rows[row]) for row, column in word]
                if not any(on_panel):
                    continue
                assert all(on_panel) and physical_cells.isdisjoint(word)
                physical_cells.update(word)
                digits = [rows[row][column] for row, column in word]
                value = int("".join(map(str, digits)), 5)
                trigrams.append(dict(index=len(trigrams), type=shape, row_pair=top // 2,
                                     coordinates=[list(cell) for cell in word], digits=digits,
                                     value=value))
    assert len(physical_cells) == sum(map(len, rows))
    return trigrams


def null_controls(bodies):
    rng = random.Random(NULL_SEED)
    stats = []
    capped = []
    draw_counts = Counter()
    for packet in range(NULL_PACKETS):
        hits = []
        for name, body in bodies.items():
            trial = list(body)
            for draw in range(1, DRAW_LIMIT + 1):
                rng.shuffle(trial)
                if no_doubles(trial):
                    assert Counter(trial) == Counter(body)
                    draw_counts[name] += draw
                    break
            else:
                capped.append(dict(packet=packet, message=name))
                break
            found = starts(trial, first_occurrence_match)
            assert found == starts(trial, pairwise_match)
            hits.extend((name, start) for start in found)
        else:
            stats.append(dict(packet=packet, hits=hits))
    accepted = len(stats)
    return dict(
        seed=NULL_SEED, proposal_limit=DRAW_LIMIT, proposals_accepted=draw_counts,
        packets_requested=NULL_PACKETS, packets_accepted=accepted, caps=capped,
        windows_per_packet=sum(len(body) - len(TARGET) + 1 for body in bodies.values()),
        hit_packets=sum(bool(row["hits"]) for row in stats),
        hit_windows=sum(len(row["hits"]) for row in stats), packets=stats,
    )


def eye_census():
    # Do not open the inputs until the synthetic preflight has finished.
    preflight_receipt = json.loads((RESULTS / "preflight.json").read_text(encoding="utf-8"))
    assert len(preflight_receipt["fixtures"]) == len(LENGTHS)
    assert all(not row["exact_hits"] for row in preflight_receipt["tiny_grid"])
    begin = perf_counter()
    sheet = published_sheet()
    companion = json.loads(JSON_PATH.read_text(encoding="utf-8"))["messages"]
    assert set(sheet) == set(companion) == set(ORDER)
    panels = {}
    bodies = {}
    for name in ORDER:
        physical = from_orientations(companion[name]["rows"])
        physical_values = [cell["value"] for cell in physical]
        assert physical == companion[name]["trigrams"], name
        assert sheet[name] == companion[name]["values"] == physical_values, name
        body = sheet[name][1:]
        assert body[0] == 66 and no_doubles(body)
        bodies[name] = body
        found = starts(body, first_occurrence_match)
        assert found == starts(physical_values[1:], pairwise_match), name
        hits = [
            dict(body_start=start, raw_start=start + 1,
                 glyphs=body[start:start + len(TARGET)],
                 physical=physical[start + 1:start + 1 + len(TARGET)])
            for start in found
        ]
        panels[name] = dict(
            body_length=len(body), marker=sheet[name][0],
            starts=len(body) - len(TARGET) + 1, hits=hits,
        )
    assert tuple(map(len, bodies.values())) == LENGTHS[:9]
    after_census = perf_counter()
    null = null_controls(bodies)
    receipt = dict(
        input_sha256={
            str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (CSV_PATH, JSON_PATH)
        },
        panels=panels, raw_cells=sum(len(sheet[name]) for name in ORDER),
        starts=sum(row["starts"] for row in panels.values()),
        hits=sum(len(row["hits"]) for row in panels.values()),
        null=null, seconds=dict(eyes=after_census - begin, null=perf_counter() - after_census),
    )
    record("census.json", receipt)
    print(json.dumps(dict(
        raw_cells=receipt["raw_cells"], starts=receipt["starts"], hits=receipt["hits"],
        null_packets=null["packets_accepted"], null_hits=null["hit_windows"],
        seconds=receipt["seconds"],
    )))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("preflight", "eyes"))
    args = parser.parse_args()
    if args.stage == "preflight":
        preflight()
    else:
        eye_census()
