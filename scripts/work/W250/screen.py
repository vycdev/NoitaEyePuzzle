"""Screen literal reordered triples against independent Euler trails in free runs."""

import argparse
import hashlib
import json
import random
import subprocess
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from lag4_isomorph_precision import EulerSampler
from work.W056 import screen as w056
from work.W250.oracle import check_sampler
from work.W250.replay import literal_windows, pairwise_matches, physical_audit, physical_starts


OUT = ROOT / "results/work/W250"
NOTE = ROOT / "notes/work/WORK_W250.md"
NOMINATED = ((77, 78, 79), (80, 81, 82))
FIXED_LABELS = (*range(23), 66)
BODY_LABELS = tuple(range(77))


def rng(arm, case=0):
    return random.Random(f"W250|{arm}|{case:02}")


def timestamp():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def dump(name, data):
    (OUT / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def hashes(paths):
    return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in paths}


def maximal_runs():
    masks = w056.atlas_masks()
    runs = []
    for length, blocked in zip(w056.LENGTHS, masks):
        ranges = []
        lower = None
        for cell in range(length + 1):
            eligible = cell < length and cell not in blocked
            if eligible and lower is None:
                lower = cell
            if not eligible and lower is not None:
                ranges.append((lower, cell))
                lower = None
        runs.append(tuple(ranges))
    return masks, tuple(runs)


def run_starts(runs):
    return tuple(tuple(i for lo, hi in spans for i in range(lo, hi - 2)) for spans in runs)


def bigrams(seq):
    return Counter(zip(seq, seq[1:]))


class Reference:
    """Cache source invariants and sample all free runs, including singletons."""

    def __init__(self, bodies, masks, runs):
        self.bodies = bodies
        self.runs = runs
        self.mask_values = tuple(
            tuple((pos, body[pos]) for pos in sorted(mask)) for body, mask in zip(bodies, masks)
        )
        self.run_values = tuple(tuple(body[lo:hi] for lo, hi in spans)
                                for body, spans in zip(bodies, runs))
        self.run_tables = tuple(tuple(bigrams(run) for run in group) for group in self.run_values)
        self.body_tables = tuple(map(bigrams, bodies))
        self.histograms = tuple(map(Counter, bodies))
        self.samplers = tuple(tuple(EulerSampler(run) for run in group) for group in self.run_values)

    def draw(self, stream):
        packet = []
        for body, runs, samplers in zip(self.bodies, self.runs, self.samplers):
            sample = list(body)
            for (lo, hi), sampler in zip(runs, samplers):
                sample[lo:hi] = sampler.draw(stream)
            packet.append(tuple(sample))
        return tuple(packet)

    def verify(self, packet):
        for index, (body, sample) in enumerate(zip(self.bodies, packet)):
            assert len(body) == len(sample)
            assert all(sample[pos] == label for pos, label in self.mask_values[index])
            assert Counter(sample) == self.histograms[index]
            assert w056.no_doubles(sample) and bigrams(sample) == self.body_tables[index]
            for (lo, hi), table in zip(self.runs[index], self.run_tables[index]):
                assert (sample[lo], sample[hi - 1]) == (body[lo], body[hi - 1])
                assert bigrams(sample[lo:hi]) == table


def grouped_and_replayed(packet, starts, direct_starts):
    matches, counts = w056.scan(packet, {3: starts})
    windows = literal_windows(packet, direct_starts)
    assert pairwise_matches(windows) == matches[3]
    assert tuple(counts[3]) == tuple(map(len, windows))
    return matches[3]


def disjoint_pairs(matches):
    pairs = sorted({(left, right) for _, left, right in matches})
    return [(first, second) for first, second in combinations(pairs, 2)
            if len(set(first + second)) == 4]


def assess(matches, scores):
    score = len(matches)
    disjoint = disjoint_pairs(matches)
    ge = sum(other >= score for other in scores)
    powered = any(other != score for other in scores)
    tail = (1 + ge) / (1 + len(scores))
    return {
        "score": score,
        "pairs": sorted({(left, right) for _, left, right in matches}),
        "disjoint_pairs": disjoint,
        "ge": ge,
        "tail": tail,
        "histogram": sorted(Counter(scores).items()),
        "scores": scores,
        "nondegenerate": powered,
        "detected": powered and bool(disjoint) and tail <= .05,
    }


def plant(case, masks, runs):
    stream = rng("plant", case)
    longest = tuple(max(spans, key=lambda span: span[1] - span[0]) for spans in runs)
    panels = stream.sample([i for i, (lo, hi) in enumerate(longest) if hi - lo >= 19], 4)
    panel_roles = {
        panel: (target, leg)
        for target in range(2) for leg, panel in enumerate(panels[2 * target:2 * target + 2])
    }
    opening = (66, *stream.sample(range(23), 23))
    bodies = []
    nominations = []
    for panel, length in enumerate(w056.LENGTHS):
        body = [*opening, *([None] * (length - len(opening)))]
        detours = ()
        if panel in panel_roles:
            target, leg = panel_roles[panel]
            order = NOMINATED[target][::-1] if leg else NOMINATED[target]
            a, b, c = order
            detours = stream.sample([v for v in range(24, 77) if v != 66], 6)
            motif = (a, b, c, b, *(v for d in detours for v in (d, b)))
            lo, hi = longest[panel]
            start = stream.randrange(lo + 1, hi - len(motif))
            body[start:start + len(motif)] = motif
            nominations.append({"target": target, "leg": leg, "panel": panel,
                                "start": start, "order": order, "run": (lo, hi),
                                "detours": detours})
        fixed_positions = masks[panel] | {pos for lo, hi in runs[panel] for pos in (lo, hi - 1)}
        free_labels = tuple(v for v in BODY_LABELS if v not in detours)
        for pos in range(len(opening), length):
            if body[pos] is None:
                allowed = FIXED_LABELS if pos in fixed_positions else free_labels
                following = body[pos + 1] if pos + 1 < length else None
                body[pos] = stream.choice([v for v in allowed if v not in (body[pos - 1], following)])
        assert w056.no_doubles(body)
        assert all(body[pos] in FIXED_LABELS for pos in fixed_positions)
        bodies.append(tuple(body))
    return tuple(bodies), tuple(sorted(nominations, key=lambda row: (row["target"], row["leg"])))


def within_panel_sets(body, starts):
    return {tuple(sorted(body[start:start + 3])) for start in starts}


def relabel_controls(bodies, starts, nominations, case):
    maps = [tuple(range(83)) for _ in bodies]
    original = list(range(83))
    unfixed = [v for v in original if v not in FIXED_LABELS]
    attempts = []
    for target, row in enumerate(nominations[1::2], 1):
        panel = row["panel"]
        stream = rng(f"label-{target}", case)
        available = within_panel_sets(bodies[panel], starts[panel])
        for attempt in range(1, 10_001):
            chart = dict(zip(unfixed, stream.sample(unfixed, len(unfixed))))
            permutation = tuple(chart.get(v, v) for v in original)
            mapped_sets = {tuple(sorted(permutation[v] for v in labels)) for labels in available}
            if mapped_sets.isdisjoint(NOMINATED):
                maps[panel] = permutation
                attempts.append(attempt)
                break
        else:
            raise RuntimeError(f"Case {case:02} leg {target}: relabelling proposal cap")
    return tuple(maps), attempts


def relabel(packet, maps):
    return tuple(tuple(permutation[v] for v in body) for permutation, body in zip(maps, packet))


def verify_control(bodies, control, maps, starts, masks, runs):
    for body, changed, permutation, positions, mask, spans in zip(
        bodies, control, maps, starts, masks, runs
    ):
        assert sorted(permutation) == list(range(83))
        assert all(body[pos] == changed[pos] for pos in mask)
        assert all((body[lo], body[hi - 1]) == (changed[lo], changed[hi - 1]) for lo, hi in spans)
        expected = Counter(tuple(permutation[v] for v in body[i:i + 3]) for i in positions)
        actual = Counter(changed[i:i + 3] for i in positions)
        assert expected == actual
        assert [i for i in positions if len(set(body[i:i + 3])) == 3] == [
            i for i in positions if len(set(changed[i:i + 3])) == 3
        ]
    sets = [within_panel_sets(body, positions) for body, positions in zip(control, starts)]
    assert all(sum(labels in row for row in sets) <= 1 for labels in NOMINATED)


def mobility(bodies, samples, runs, matches):
    def distinct_triples(trail):
        return Counter(triple for triple in zip(trail, trail[1:], trail[2:])
                       if len(set(triple)) == 3)

    by_run = []
    identity_packets = sum(sample == bodies for sample in samples)
    for panel, spans in enumerate(runs):
        for lo, hi in spans:
            real = bodies[panel][lo:hi]
            trails = [sample[panel][lo:hi] for sample in samples]
            real_triples = distinct_triples(real)
            by_run.append({
                "panel": w056.ORDER[panel],
                "run": (lo, hi),
                "sampled_unique": len(set(trails)),
                "identity_draws": trails.count(real),
                "distinct_ordered_triple_multiset_moves": sum(
                    distinct_triples(trail) != real_triples for trail in trails
                ),
            })
    witness_rows = []
    for (labels, left, right), occurrences in sorted(matches.items()):
        row = {"labels": labels, "panels": (w056.ORDER[left], w056.ORDER[right]), "occurrences": []}
        for first, second in occurrences:
            legs = []
            for panel, start in ((left, first), (right, second)):
                lo, hi = next((lo, hi) for lo, hi in runs[panel] if lo <= start and start + 3 <= hi)
                order = bodies[panel][start:start + 3]
                same_cell = sum(draw[panel][start:start + 3] == order for draw in samples)
                anywhere = sum(
                    any(draw[panel][i:i + 3] == order for i in range(lo, hi - 2)) for draw in samples
                )
                legs.append({"same_cell_same_order": same_cell, "same_run_same_order": anywhere})
            row["occurrences"].append({"starts": (first, second), "legs": legs})
        witness_rows.append(row)
    return {"unique_packets": len(set(samples)), "identity_packets": identity_packets,
            "runs": by_run, "observed_witness_coordinates": witness_rows}


def controls():
    started = timestamp()
    clock = perf_counter()
    masks, runs = maximal_runs()
    starts = run_starts(runs)
    direct_starts = physical_starts(w056.LENGTHS)
    assert starts == direct_starts
    tiny = check_sampler(EulerSampler)
    assert w056.check_controls()
    rows = []
    for case in range(24):
        bodies, nominations = plant(case, masks, runs)
        maps, attempts = relabel_controls(bodies, starts, nominations, case)
        control = relabel(bodies, maps)
        verify_control(bodies, control, maps, starts, masks, runs)
        positive = Reference(bodies, masks, runs)
        negative = Reference(control, masks, runs)
        pos_matches = grouped_and_replayed(bodies, starts, direct_starts)
        neg_matches = grouped_and_replayed(control, starts, direct_starts)
        for a, b in zip(nominations[::2], nominations[1::2]):
            left, right = sorted((a["panel"], b["panel"]))
            key = (NOMINATED[a["target"]], left, right)
            occurrence = (a["start"], b["start"]) if a["panel"] == left else (b["start"], a["start"])
            assert occurrence in pos_matches[key]
        assert disjoint_pairs(pos_matches)
        stream = rng("plant-reference", case)
        pos_scores, neg_scores = [], []
        pos_identity, nominated_draws = [0] * len(nominations), [0] * len(NOMINATED)
        for _ in range(99):
            sample = positive.draw(stream)
            matched = relabel(sample, maps)
            positive.verify(sample)
            negative.verify(matched)
            assert tuple(tuple(a != b for a, b in zip(x, y)) for x, y in zip(bodies, sample)) == (
                tuple(tuple(a != b for a, b in zip(x, y)) for x, y in zip(control, matched))
            )
            sample_matches = grouped_and_replayed(sample, starts, direct_starts)
            pos_scores.append(len(sample_matches))
            neg_scores.append(len(grouped_and_replayed(matched, starts, direct_starts)))
            for index, row in enumerate(nominations):
                panel, start = row["panel"], row["start"]
                pos_identity[index] += sample[panel][start:start + 3] == row["order"]
            for target, labels in enumerate(NOMINATED):
                nominated_draws[target] += any(key[0] == labels for key in sample_matches)
        rows.append({"case": case, "nominations": nominations, "relabel_attempts": attempts,
                     "relabels": maps, "nominated_coordinate_retained": pos_identity,
                     "nominated_key_retained": nominated_draws,
                     "plant": assess(pos_matches, pos_scores), "control": assess(neg_matches, neg_scores)})
    result = {
        "started_utc": started,
        "finished_utc": timestamp(),
        "elapsed_seconds": perf_counter() - clock,
        "tiny": tiny, "cases": rows,
        "plant_detections": sum(row["plant"]["detected"] for row in rows),
        "control_detections": sum(row["control"]["detected"] for row in rows),
    }
    dump("controls.json", result)
    print({k: result[k] for k in ("plant_detections", "control_detections", "elapsed_seconds")})


def eye():
    control_summary = json.loads((OUT / "controls.json").read_text(encoding="utf-8"))
    started = timestamp()
    clock = perf_counter()
    masks, runs = maximal_runs()
    starts = run_starts(runs)
    direct_starts = physical_starts(w056.LENGTHS)
    bodies = w056.read_eye_bodies()
    matches = grouped_and_replayed(bodies, starts, direct_starts)
    distinct, physical = physical_audit(bodies, starts, matches)

    reference = Reference(bodies, masks, runs)
    stream = rng("eye-reference")
    samples, scores = [], []
    retention = Counter()
    for _ in range(399):
        sample = reference.draw(stream)
        reference.verify(sample)
        sample_matches = grouped_and_replayed(sample, starts, direct_starts)
        for key in matches.keys() & sample_matches.keys():
            retention[key] += 1
        scores.append(len(sample_matches))
        samples.append(sample)

    histogram = w056.null_draws(bodies, masks, w056.free_cells(bodies, masks), {3: starts, 2: ()})
    comparison = assess(matches, [row["counts"][1] for row in histogram])
    comparison["total_proposals"] = sum(sum(row["attempts"]) for row in histogram)
    calibrated = control_summary["plant_detections"] >= 18 and control_summary["control_detections"] <= 2
    primary = assess(matches, scores)
    findings = mobility(bodies, samples, runs, matches)
    for row, key in zip(findings["observed_witness_coordinates"], sorted(matches)):
        row["retained_as_witness"] = retention[key]
    verdict = "UNCLEAR"
    if calibrated and primary["nondegenerate"]:
        verdict = "SIGNAL" if primary["detected"] else "NOTHING"
    result = {
        "started_utc": started,
        "finished_utc": timestamp(),
        "elapsed_seconds": perf_counter() - clock,
        "input_sha256": hashes(("data/derived/trigrams.csv", "data/derived/messages.json",
                                 str(w056.ATLAS.relative_to(ROOT)))),
        "panel_order": w056.ORDER, "runs": runs,
        "eligible_starts": starts, "distinct_glyph_starts_by_panel": distinct,
        "witnesses": w056.witness_rows(bodies, w056.ORDER, {3: matches})["3"],
        "physical_witnesses": physical,
        "primary": primary, "histogram_comparison": comparison, "mobility": findings,
        "controls_qualified": calibrated,
        "verdict": verdict,
    }
    dump("eye.json", result)
    print({k: result[k] for k in ("controls_qualified", "verdict", "elapsed_seconds")},
          {k: primary[k] for k in ("score", "tail", "ge", "histogram", "detected")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    args = parser.parse_args()
    {"controls": controls, "eye": eye}[args.stage]()


if __name__ == "__main__":
    main()
