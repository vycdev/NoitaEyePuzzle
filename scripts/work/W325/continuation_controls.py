"""Head-preserving reset controls and source-shuffle power checks for W325."""

import hashlib
import json
import random
from collections import Counter
from time import perf_counter

from scripts.work.W325 import replay, screen


RESET_SEED = 3251001


def reset_tail(body, start, end, rng):
    domain = [sorted(set(body[start + i:end:2])) for i in (0, 1)]
    for attempt in range(1, 1001):
        charts = [dict(zip(glyphs, rng.sample(glyphs, len(glyphs)))) for glyphs in domain]
        tail = [charts[i % 2][g] for i, g in enumerate(body[start:end])]
        changed = body[:start] + tail + body[end:]
        if all(a != b for a, b in zip(changed, changed[1:])):
            return changed, attempt
    raise RuntimeError("reset-control sampling cap")


def audit_reset(before, after, start, end):
    assert before[:start] == after[:start] and before[end:] == after[end:]
    assert all(a != b for a, b in zip(after, after[1:]))
    x, y = before[start:end], after[start:end]
    assert not replay.discrepancies(x, y, 2)
    for phase in (0, 1):
        a, b = Counter(x[phase::2]), Counter(y[phase::2])
        assert set(a) == set(b) and sorted(a.values()) == sorted(b.values())
    return sum(a != b for a, b in zip(x, y))


def source_draws(head, tails):
    rng = random.Random(screen.NULL_SEED)
    for _ in range(screen.NULL_DRAWS):
        draw = screen.shuffle_tails(head, tails, rng)
        for variant, changed in zip(tails, draw):
            for line, shuffled in zip(variant, changed):
                assert len(line) == len(shuffled)
                assert all(Counter(line[i::2]) == Counter(shuffled[i::2]) for i in (0, 1))
        yield draw


def main():
    started = perf_counter()
    primary = json.loads((screen.OUT / "SCREEN.json").read_text(encoding="utf-8"))
    raw = replay.PLANTS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == primary["plants_sha256"]
    packets = json.loads(raw)
    head, tails, _ = replay.book_text(primary["source"])
    positions = tuple(tuple(record[0]) for record in primary["registrations"])
    layout = screen.geometry(positions, primary["lengths"], head, tails)
    partitions, _ = replay.roster(positions, primary["lengths"], head, tails)
    draws = list(source_draws(head, tails))
    rng = random.Random(RESET_SEED)
    rows = []
    for packet, main_plant in zip(packets, primary["plants"]):
        positive = packet["positive"]
        legs = tuple(map(tuple, packet["legs"]))
        reset = positive.copy()
        changes, attempts = [], []
        for (panel, start), v in zip(legs, packet["order"]):
            begin = start + len(head)
            end = begin + sum(map(len, tails[v]))
            reset[panel], n = reset_tail(positive[panel], begin, end, rng)
            changes.append(audit_reset(positive[panel], reset[panel], begin, end))
            attempts.append(n)
        candidate = screen.grade(layout, screen.prepare(layout, reset, head), head, tails)
        checked, _, votes = replay.grade(reset, partitions, head, tails)
        assert screen.simple_counts(candidate) == checked
        prepared = screen.prepare(layout, positive, head)
        scores = [screen.grade(layout, prepared, head, decoy)["score"] for decoy in draws]
        planted_score = main_plant["positive_counts"]["score"]
        tail = (1 + sum(score >= planted_score for score in scores)) / (1 + len(scores))
        rows.append(dict(case=packet["case"], n_changed=changes, attempts=attempts,
                         reset_counts=checked, reset_votes=votes[legs],
                         planted_score=planted_score, source_shuffle_tail=tail,
                         source_shuffle_histogram=sorted(Counter(scores).items())))
    result = dict(reset_seed=RESET_SEED, source_shuffle_seed=screen.NULL_SEED,
                  false_reset_calls=sum(row["reset_counts"]["score"] > 0 for row in rows),
                  powered_positives=sum(row["source_shuffle_tail"] <= .05 for row in rows),
                  rows=rows, wall_seconds=perf_counter() - started)
    screen.dump(screen.OUT / "CONTINUATION_CONTROLS.json", result)
    print({k: v for k, v in result.items() if k != "rows"})


if __name__ == "__main__":
    main()
