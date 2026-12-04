"""Calibrate reordered block detection on natural-topology synthetic carriers."""

import sys
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from work.W250.screen import Reference, bigrams
from work.W308.framing import WIDTHS, csv_panels, dump, evaluate, geometry, matching, timestamp
from work.W308.screen import DRAWS, TrailReplay, no_doubles, rng


ARMS = ("two-keys", "one-key")


def background(case, bounds, slots):
    stream = rng("ordinary-background", case)
    width = WIDTHS[case % 2]
    for attempt in range(1, 101):
        opening = tuple(stream.sample(range(83), 24))
        opening_set = set(opening)
        bodies = []
        possible = {}
        for panel, spans in enumerate(bounds):
            body = list(opening)
            for _ in range(24, spans[-1][1]):
                previous = body[-1]
                value = stream.randrange(82)
                body.append(value + int(value >= previous))
            bodies.append(tuple(body))
            legal = []
            for start in slots[width][panel]:
                values = set(body[start:start + width])
                if len(values) == width and opening_set.isdisjoint(values):
                    legal.append(start)
            if legal:
                possible[panel] = legal
        if len(possible) >= 4:
            panels = stream.sample(sorted(possible), 4)
            locations = [(p, stream.choice(possible[p])) for p in panels]
            return width, opening, tuple(bodies), locations, attempt
    raise RuntimeError(f"ordinary carrier {case:02} opportunity cap")


def force_renaming(body, opening, source, target, stream):
    chart = {v: v for v in opening}
    chart.update(zip(source, target))
    available_sources = sorted(set(range(83)) - chart.keys())
    available_targets = sorted(set(range(83)) - set(chart.values()))
    assert len(available_targets) == len(available_sources)
    chart.update(zip(available_sources, stream.sample(available_targets, len(available_targets))))
    assert len(chart) == len(set(chart.values())) == 83
    new = tuple(chart[v] for v in body)
    assert new[:24] == body[:24] and no_doubles(new)
    assert bigrams(new) == Counter({(chart[a], chart[b]): n for (a, b), n in bigrams(body).items()})
    return new, chart


def make_positive(case, arm, base, masks, runs):
    width, opening, bodies, locations, attempts = base
    stream = rng(f"ordinary-{arm}-assign", case)
    target_labels = stream.sample([v for v in range(83) if v not in set(opening)],
                                  width * (2 if arm == "two-keys" else 1))
    packet = list(bodies)
    nominations = []
    for role, (panel, pos) in enumerate(locations):
        group = role // 2 if arm == "two-keys" else 0
        target = tuple(target_labels[group * width:(group + 1) * width])
        if role % 2:
            target = target[::-1]
        source = bodies[panel][pos:pos + width]
        new, chart = force_renaming(bodies[panel], opening, source, target, stream)
        packet[panel] = new
        assert new[pos:pos + width] == target
        low, high = next((lo, hi) for lo, hi in runs[panel] if lo <= pos and pos + width <= hi)
        assert bigrams(new[low:high]) == Counter({
            (chart[a], chart[b]): n for (a, b), n in bigrams(bodies[panel][low:high]).items()})
        nominations.append((panel, pos, target))
    positive = tuple(packet)
    reference = Reference(positive, masks, runs)
    matched = reference.draw(rng(f"ordinary-{arm}-matched", case))
    TrailReplay(positive, masks, runs).verify(matched)
    return {"case": case, "arm": arm, "width": width, "attempts": attempts, "nominations": nominations,
            "positive": positive, "matched": matched}


def grade(spec, role, masks, runs, starts):
    packet = spec[role]
    width = spec["width"]
    maximum, grades, witnesses, _ = evaluate(packet, starts)
    by_key = defaultdict(set)
    for key, a, b in witnesses[width]:
        by_key[key].add((a, b))
    largest_single_key_matching = max((matching(tuple(sorted(edges))) for edges in by_key.values()), default=0)
    if role == "positive":
        assert grades[width][0] >= 2
        if spec["arm"] == "one-key":
            assert largest_single_key_matching >= 2
    reference = Reference(packet, masks, runs)
    replay = TrailReplay(packet, masks, runs)
    stream = rng(f"ordinary-{spec['arm']}-{role}-euler", spec["case"])
    distribution, retention_at_pos, retention_any = Counter(), Counter(), Counter()
    for _ in range(DRAWS):
        sample = reference.draw(stream)
        replay.verify(sample)
        other, _, _, _ = evaluate(sample, starts)
        distribution[other] += 1
        for i, (panel, pos, order) in enumerate(spec["nominations"]):
            retention_at_pos[i] += sample[panel][pos:pos + width] == order
            retention_any[i] += any(sample[panel][j:j + width] == order for j in starts[width][panel])
    inclusive = sum(count for score, count in distribution.items() if score >= maximum)
    tail = (inclusive + 1) / (DRAWS + 1)
    qualifiers = grades[width][0] >= 2
    if spec["arm"] == "one-key":
        qualifiers = qualifiers and largest_single_key_matching >= 2
    return {"max": maximum, "scores": grades, "largest_single_key_matching": largest_single_key_matching,
            "tail": tail, "detected": qualifiers and tail <= .05,
            "max_score_distribution": sorted(distribution.items()),
            "retained_at_original": [retention_at_pos[i] for i in range(4)],
            "retained_somewhere_on_grid": [retention_any[i] for i in range(4)]}


def run():
    rows = csv_panels()
    masks, runs, bounds, starts = geometry(rows)
    cases = []
    for case in range(24):
        base = background(case, bounds, starts)
        for arm in ARMS:
            cases.append(make_positive(case, arm, base, masks, runs))
    audits_finished = timestamp()
    summary = {arm: {category: 0 for category in ("positive", "matched")} for arm in ARMS}
    records = []
    for spec in cases:
        record = {key: value for key, value in spec.items() if key not in ("positive", "matched")}
        for category in ("positive", "matched"):
            result = grade(spec, category, masks, runs, starts)
            record[category] = result
            summary[spec["arm"]][category] += result["detected"]
        records.append(record)
        print(spec["case"], spec["arm"], record["positive"]["tail"], record["matched"]["tail"], flush=True)
    return {"graph_audit_finished_utc": audits_finished, "cases": records, "detections": summary}


if __name__ == "__main__":
    started, clock = timestamp(), perf_counter()
    receipt = run()
    receipt.update(start_utc=started, end_utc=timestamp(), elapsed_seconds=perf_counter() - clock)
    dump("ordinary", receipt)
    print(receipt["detections"], receipt["elapsed_seconds"])
