"""Probe a single variable head glyph while retaining the two-glyph tail."""

from collections import Counter, defaultdict
import json
import random
import time

from controls import fixture
from inputs import HERE, NOTE, OUT, digest, make_runs, read_inputs, utc, write
from nulls import shuffle
from replay import compare, from_runs, native, score, tail_first
from scan import Census, GAPS, HELD, NAMES, TRAIN, Run, held_score, select
from screen import euler_draw


OFFSETS = (0, 1)
N_NULL = 399


def projected_scan(runs, offset, panels):
    heads, hits, counts = defaultdict(list), defaultdict(list), Counter()
    for panel, _, start, word in runs:
        if panel in panels:
            for i in range(len(word) - 4):
                head = (word[i + offset],)
                heads[head].append((panel, start + i))
                for gap in GAPS:
                    j = i + 2 + gap
                    if j + 2 > len(word):
                        break
                    hits[head, word[j:j + 2]].append((panel, start + i, gap))
                    counts[gap] += 1
    return Census(dict(heads), dict(hits), counts)


def projected_replay(full, offset):
    heads, hits = defaultdict(list), defaultdict(list)
    for key, sites in full.heads.items():
        heads[(key[offset],)].extend(sites)
    for (head, tail), sites in full.hits.items():
        hits[(head[offset],), tail].extend(sites)
    return Census({head: sorted(sites) for head, sites in heads.items()},
                  {pair: sorted(sites) for pair, sites in hits.items()}, full.windows)


def pair_details(census, pair, offset, geometry):
    if pair is None:
        return []
    result = []
    for panel, start in census.heads.get(pair[0], []):
        head_cells = geometry[panel][start:start + 2]
        head_word = [cell[1] for cell in head_cells]
        assert head_word[offset] == pair[0][0]
        matches = []
        for p, at, gap in census.hits.get(pair, []):
            if (panel, start) == (p, at):
                tail_at = at + 2 + gap
                tail = geometry[panel][tail_at:tail_at + 2]
                assert tuple(cell[1] for cell in tail) == pair[1]
                matches.append(dict(gap=gap, tail_body=tail_at, tail_raw=tail_at + 1,
                                    tail_eye_coords=[cell[4] for cell in tail]))
        result.append(dict(panel=NAMES[panel], head_body=start, head_raw=start + 1,
                           word=head_word, row_pair=head_cells[0][0],
                           head_eye_coords=[cell[4] for cell in head_cells], matches=matches))
    return result


def evaluate(runs, geometry=None, slots=None):
    if slots is None:
        slots = from_runs(runs)
    native_training = tail_first(slots, 2, TRAIN)
    native_held = tail_first(slots, 2, HELD)
    results = []
    for offset in OFFSETS:
        training = projected_scan(runs, offset, TRAIN)
        held = projected_scan(runs, offset, HELD)
        independent_training = projected_replay(native_training, offset)
        independent_held = projected_replay(native_held, offset)
        compare(training, independent_training)
        compare(held, independent_held)
        pair, candidates = select(training)
        result = held_score(held, pair)
        assert (pair, candidates, result) == score(independent_training, independent_held)
        rec = dict(offset=offset, pair=pair, candidates=candidates, **result)
        if geometry is not None:
            rec["tail_oracles"] = [key for key in sorted(held.hits) if held_score(held, key)["score"]]
            rec["training_replay"] = pair_details(training, pair, offset, geometry)
            rec["held_replay"] = pair_details(held, pair, offset, geometry)
            spans = [(p, h, h + 4 + gap) for p, h, gap in held.hits.get(pair, [])]
            rec["overlapping_held_windows"] = [[a, b] for i, a in enumerate(spans) for b in spans[i+1:]
                                               if a[0] == b[0] and max(a[1], b[1]) < min(a[2], b[2])]
        results.append(rec)
    return results, max(row["score"] for row in results)


def occurrences(runs, word):
    return [(i, at) for i, run in enumerate(runs) for at in range(len(run.word) - len(word) + 1)
            if run.word[at:at + len(word)] == word]


def jittered_controls():
    cases = []
    for case in range(1, 25):
        anchor = (case - 1) % 2
        positive, negative, (head, tail), _, _, _ = fixture(100 + case, 2)
        head_sites = occurrences(positive, head)
        assert head_sites == occurrences(negative, head) and len(head_sites) == 9
        rng = random.Random(f"W310|head-wildcard-control|{case}")
        changes = {}
        altered_labels = set()
        for i, at in head_sites:
            variable = at + 1 - anchor
            other_neighbours = set()
            for packet in (positive, negative):
                row = packet[i].word
                other_neighbours.update(row[j] for j in (variable - 1, variable + 1) if 0 <= j < len(row))
            new = rng.choice(sorted(set(range(75)) - altered_labels - other_neighbours))
            altered_labels.add(new)
            changes[i] = (variable, new)
        assert len(changes) == len(head_sites)

        def apply(packet):
            modified = []
            for i, run in enumerate(packet):
                word = list(run.word)
                if i in changes:
                    at, replacement = changes[i]
                    word[at] = replacement
                assert all(a != b for a, b in zip(word, word[1:]))
                modified.append(Run(run.panel, run.row, run.start, tuple(word)))
            assert occurrences(modified, (head[anchor],)) == [(i, at + anchor) for i, at in head_sites]
            assert occurrences(modified, tail) == occurrences(packet, tail)
            variants = {modified[i].word[at:at + 2] for i, at in head_sites}
            assert len(variants) == len(head_sites) and head not in variants
            return modified

        expected = ((head[anchor],), tail)
        pos, _ = evaluate(apply(positive))
        neg, neg_max = evaluate(apply(negative))
        cases.append(dict(case=case, retained_offset=anchor, planted=expected, positive=pos, negative=neg,
                          positive_call=pos[anchor]["pair"] == expected and bool(pos[anchor]["score"]),
                          false_call=neg_max > 0))
    return dict(cases=cases, correct_calls=sum(case["positive_call"] for case in cases),
                false_calls=sum(case["false_call"] for case in cases))


def randomized(runs, law, observed):
    counts = Counter()
    selection = [Counter() for _ in OFFSETS]
    for case in range(1, N_NULL + 1):
        rng = random.Random(f"W310|{law}|{case}")
        variant = []
        for run in runs:
            if law == "euler":
                word = tuple(euler_draw(run.word, rng))
                assert Counter(zip(word, word[1:])) == Counter(zip(run.word, run.word[1:]))
            else:
                word, _ = shuffle(run.word, rng)
                if word is None:
                    return dict(complete=False, case=case, row=run.row, panel=NAMES[run.panel], start=run.start)
            assert len(word) == len(run.word) and (word[0], word[-1]) == (run.word[0], run.word[-1])
            assert Counter(word) == Counter(run.word)
            assert all(a != b for a, b in zip(word, word[1:]))
            variant.append(Run(run.panel, run.row, run.start, word))
        outcomes, maximum = evaluate(variant)
        counts[maximum] += 1
        for stats, outcome in zip(selection, outcomes):
            stats["with_pair"] += outcome["pair"] is not None
            stats["with_exposure"] += outcome["exposed"]
            stats["with_score"] += outcome["score"] > 0
    return dict(complete=True, scores=counts, selection=selection,
                tail_numerator=1 + sum(n for s, n in counts.items() if s >= observed), tail_denominator=N_NULL + 1)


def main():
    start, cpu = utc(), time.process_time()
    checks = jittered_controls()
    bodies, masks, by_panel, physical, atlas, intervals, pins = read_inputs()
    baseline = json.loads((OUT / "screen.json").read_bytes())
    assert pins == baseline["input_sha256"]
    slots, geometry = native(physical, by_panel, atlas, intervals, masks)
    runs = make_runs(bodies, masks)
    observed, observed_score = evaluate(runs, geometry, slots)
    euler = randomized(runs, "euler", observed_score)
    hist = randomized(runs, "histogram", observed_score)
    protocol = NOTE.read_bytes().split(b"### Follow-up 3 ")[1].split(b"### Follow-up 4 ")[0].strip()
    files = ("head_projection.py", "scan.py", "inputs.py", "replay.py", "controls.py", "nulls.py", "screen.py")
    report = dict(started_utc=start, completed_utc=utc(), cpu_seconds=time.process_time() - cpu,
                  inputs=pins, protocol_sha256=digest(protocol),
                  code={name: digest((HERE / name).read_bytes()) for name in files}, controls=checks,
                  eye=observed, eye_score=observed_score, euler=euler, histogram=hist)
    write(OUT / "head_projection.json", report)
    print(dict(controls={k: checks[k] for k in ("correct_calls", "false_calls")},
               eye=[{k: row[k] for k in ("offset", "pair", "opportunities", "successful_heads", "score", "tail_oracles")}
                    for row in observed], eye_score=observed_score, euler=euler, histogram=hist))


if __name__ == "__main__":
    main()
