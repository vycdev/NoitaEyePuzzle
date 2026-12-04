"""Calibrate the exploratory held-only projected companion count."""

from collections import Counter
from itertools import combinations
import json
import random
import time

from euler_support import Budget, Capped, enumerate_words, half_words
from head_projection import OFFSETS, pair_details, projected_replay, projected_scan
from inputs import HERE, NOTE, OUT, digest, make_runs, read_inputs, utc, write
from nulls import shuffle
from replay import compare, from_runs, native, tail_first
from scan import HELD, TRAIN, held_score


N_DRAWS = 999


def qualify(runs, slots=None):
    if slots is None:
        slots = from_runs(runs)
    complete = tail_first(slots, 2, HELD)
    out = []
    for offset in OFFSETS:
        primary = projected_scan(runs, offset, HELD)
        secondary = projected_replay(complete, offset)
        compare(primary, secondary)
        picks = {pair for pair in primary.hits if held_score(primary, pair)["score"]}
        eligible_heads = {h for h, sites in secondary.heads.items()
                          if len(sites) >= 4 and len({p for p, _ in sites}) >= 2}
        direct = {pair for pair, sightings in secondary.hits.items() if pair[0] in eligible_heads
                  and any(p != q and g != d for (p, _, g), (q, _, d) in combinations(sightings, 2))}
        assert picks == direct
        out.extend((offset, pair) for pair in sorted(picks))
    return out


def key_rank(training, pair):
    ranked = []
    for key, sites in training.hits.items():
        if len(training.heads[key[0]]) >= 2 and len({gap for _, _, gap in sites}) >= 2:
            ranked.append((-len({p for p, _, _ in sites}), -len({v[:2] for v in sites}), min(sites), key))
    return next((i + 1 for i, record in enumerate(sorted(ranked)) if record[-1] == pair), None)


def exact_null(runs, engine, observed):
    budget = Budget()
    try:
        catalog = [(run, enumerate_words(run.word, info["count"], budget))
                   for run, info in zip(runs, engine["per_run"]) if run.panel in HELD]
        scores = Counter(len(qualify(packet)) for packet in half_words(catalog, HELD, budget))
    except Capped as exc:
        return dict(complete=False, cap=str(exc))
    total = sum(scores.values())
    assert total == engine["held_variants"]
    return dict(complete=True, scores=scores, tail_denominator=total,
                tail_numerator=sum(n for s, n in scores.items() if s >= observed),
                cpu_seconds=time.process_time() - budget.started)


def histogram_null(runs, observed):
    scores = Counter()
    windows = [run for run in runs if run.panel in HELD]
    for case in range(1, N_DRAWS + 1):
        rng = random.Random(f"W310|oracle|{case}")
        packet = []
        for run in windows:
            word, attempts = shuffle(run.word, rng)
            if word is None:
                return dict(complete=False, capped_case=case, attempts=attempts, scores=scores)
            assert len(word) == len(run.word) and (word[0], word[-1]) == (run.word[0], run.word[-1])
            assert Counter(word) == Counter(run.word) and all(a != b for a, b in zip(word, word[1:]))
            packet.append(run._replace(word=word))
        scores[len(qualify(packet))] += 1
    return dict(complete=True, scores=scores, tail_denominator=N_DRAWS + 1,
                tail_numerator=1 + sum(n for s, n in scores.items() if s >= observed))


def main():
    started, cpu = utc(), time.process_time()
    bodies, masks, by_panel, physical, atlas, intervals, pins = read_inputs()
    original = json.loads((OUT / "head_projection.json").read_bytes())
    engine = json.loads((OUT / "euler_support.json").read_bytes())["exact"]
    assert pins == original["inputs"] and engine["complete"]
    slots, geometry = native(physical, by_panel, atlas, intervals, masks)
    runs = make_runs(bodies, masks)
    selected = qualify(runs, slots)
    assert json.loads(json.dumps(selected)) == [[arm["offset"], key] for arm in original["eye"]
                                               for key in arm["tail_oracles"]]
    witness_table = []
    for offset, pair in selected:
        training = projected_scan(runs, offset, TRAIN)
        held = projected_scan(runs, offset, HELD)
        compare(training, projected_replay(tail_first(slots, 2, TRAIN), offset))
        training_witnesses = training.hits.get(pair, [])
        witness_table.append(dict(offset=offset, pair=pair, training_rank=key_rank(training, pair),
                                  training_successes=training_witnesses, training=pair_details(training, pair, offset, geometry),
                                  held=pair_details(held, pair, offset, geometry), held_score=held_score(held, pair)))
    exact = exact_null(runs, engine, len(selected))
    histogram = histogram_null(runs, len(selected))
    protocol = NOTE.read_bytes().split(b"### Follow-up 5 ")[1].split(b"\n## Limits\n")[0].strip()
    result = dict(started_utc=started, ended_utc=utc(), cpu_seconds=time.process_time() - cpu,
                  inputs=pins, protocol_sha256=digest(protocol), code_sha256=digest((HERE / "oracle.py").read_bytes()),
                  observed=len(selected), euler=exact, histogram=histogram, witnesses=witness_table)
    write(OUT / "oracle.json", result)
    print(dict(observed=len(selected), exact=exact, histogram=histogram,
               witnesses=[(row["offset"], row["pair"], row["training_rank"], row["training_successes"], row["held_score"])
                          for row in witness_table]))


if __name__ == "__main__":
    main()
