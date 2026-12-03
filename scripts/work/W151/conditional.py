"""A source-prior-free conditional screen given complete footprint coverage."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product, zip_longest
import json
from pathlib import Path
import random
from time import perf_counter

from primary import BULK, CLOCK_ARM, KEYS, NOTE, OUT, context, digest, rows, utc, write, write_row
from experiment import REFERENCES
from native_null import batch, replay_native
from phase import LENGTHS, SPLIT, TRAIN, TEST, at_least, non_double, positions
from expanded import ALIASES, ARMS, forge
from transfer import clock_statistics, literal_statistics


PREFIX = "W151|conditional|"
WIDTHS = (1, 5)
BODY_STARTS = tuple(sum(LENGTHS[:i]) for i in range(len(LENGTHS)))


def phase_weight(row, distributions):
    probability = distributions[0][row[0]]
    for t, (a, b) in enumerate(zip(row, row[1:]), 1):
        chart = distributions[t % len(distributions)]
        probability *= chart[b] / (1 - chart[a])
    return probability


def tiny_law():
    charts = (tuple(Fraction(x, 10) for x in (2, 3, 5)), tuple(Fraction(x, 10) for x in (4, 1, 5)))
    full = defaultdict(Fraction)
    for latent in product(range(3), repeat=10):
        if not non_double(latent):
            continue
        observed = latent[:2] + (0, 1) + latent[4:]
        if non_double(observed):
            full[observed] += phase_weight(latent, charts)
    variants = {"guard_and_terminal": (0, 1, 2, 3, 4, 9), "missing_guard": (0, 2, 3, 9),
                "missing_terminal": (0, 1, 2, 3, 4)}
    receipt = {}
    for variant, fixed in variants.items():
        by_hist = defaultdict(dict)
        variable = [tuple(t for t in range(10) if t not in fixed and t % 2 == residue) for residue in (0, 1)]
        for observed, weight in full.items():
            shape = tuple(observed[t] for t in fixed), tuple(tuple(sorted(observed[t] for t in group))
                                                            for group in variable)
            by_hist[shape][observed] = weight
        support_disagreements = 0
        unequal = 0
        keys = 0
        for (fixed_values, multisets), members in by_hist.items():
            passes = set()
            for ordering in product(*(set(permutations(values)) for values in multisets)):
                view = [0] * 10
                for t, x in zip(fixed, fixed_values):
                    view[t] = x
                for group, values in zip(variable, ordering):
                    for t, x in zip(group, values):
                        view[t] = x
                if non_double(view):
                    passes.add(tuple(view))
            support_disagreements += passes != members.keys()
            unequal += len(set(members.values())) > 1
            keys += len(members) > 1
        receipt[variant] = {"groups": len(by_hist), "multi_arrangement_groups": keys,
                            "support_disagreements": support_disagreements, "unequal_mass_groups": unequal}
    assert receipt["guard_and_terminal"]["support_disagreements"] == 0
    assert receipt["guard_and_terminal"]["unequal_mass_groups"] == 0
    assert receipt["guard_and_terminal"]["multi_arrangement_groups"] > 0
    assert all(receipt[name]["unequal_mass_groups"] > 0 for name in ("missing_guard", "missing_terminal"))
    return {"observed_packets": len(full), "variants": receipt}


def tags(donors, width):
    return [(s.body, int(s.start >= SPLIT), len(d.glyphs), s.start // width * width, width)
            for d in donors for s in d.sites]


def guards(cells, annotations):
    occupied = [set() for _ in LENGTHS]
    for b, late, size, bucket, width in annotations:
        compatible = []
        allowed = set(cells[b])
        for start in range(bucket, bucket + width):
            if (start >= SPLIT if late else start + size <= SPLIT):
                if all(t in allowed for t in range(start, start + size)):
                    compatible.append(start)
                    occupied[b].update(range(max(0, start - 1), min(LENGTHS[b], start + size + 1)))
        assert compatible
    for b, length in enumerate(LENGTHS):
        occupied[b].add(length - 1)
    return occupied


def literal_guard_check(cells, annotations, occupied, donors):
    for b, length in enumerate(LENGTHS):
        expected = set()
        for t in range(length):
            if t == length - 1:
                expected.add(t)
                continue
            for body, late, width, lo, span in annotations:
                if body != b:
                    continue
                for start in cells[b]:
                    if not lo <= start < lo + span:
                        continue
                    tract = set(range(start, start + width))
                    region = {u for u in cells[b] if (u >= SPLIT) == bool(late)}
                    if tract <= region and min(tract) - 1 <= t <= max(tract) + 1:
                        expected.add(t)
                        break
        assert expected == occupied[b]
    assert all(t in occupied[b] for d in donors for (b, t), _ in d.cells())


def flatten(packet):
    return [glyph for body in packet for glyph in body]


class Score:
    def __init__(self, cells):
        self.start = tuple((BODY_STARTS[b] + t, t % 17, t % 34) for b in TRAIN for t in cells[b])
        self.end = tuple((BODY_STARTS[b] + t, t % 17, t % 34) for b in TEST for t in cells[b])
        self.edges = {}
        for p, k in ((17, 1), (34, 2)):
            left = Counter(row[k] for row in self.start)
            right = Counter(row[k] for row in self.end)
            self.edges[p] = sum(left[phase] * right[phase] for phase in left)
        self.total = len(self.start) * len(self.end)
        self.usable = self.edges[17] > self.edges[34] > 0 and self.total

    def counts(self, packet):
        all_counts = defaultdict(int)
        phase17 = defaultdict(int)
        phase34 = defaultdict(int)
        for t, p, q in self.start:
            glyph = packet[t]
            all_counts[glyph] += 1
            phase17[83 * p + glyph] += 1
            phase34[83 * q + glyph] += 1
        total_equals = equal17 = equal34 = 0
        for t, p, q in self.end:
            glyph = packet[t]
            total_equals += all_counts.get(glyph, 0)
            equal17 += phase17.get(83 * p + glyph, 0)
            equal34 += phase34.get(83 * q + glyph, 0)
        return {17: (equal17, self.edges[17], total_equals, self.total),
                34: (equal34, self.edges[34], total_equals, self.total)}


def literal_scores(packet, cells):
    total = equal = n17 = e17 = n34 = e34 = 0
    for i in TRAIN:
        for j in TEST:
            for t in cells[i]:
                for u in cells[j]:
                    a = packet[BODY_STARTS[i] + t]
                    b = packet[BODY_STARTS[j] + u]
                    total += 1
                    equal += a == b
                    if t % 17 == u % 17:
                        n17 += 1
                        e17 += a == b
                    if t % 34 == u % 34:
                        n34 += 1
                        e34 += a == b
    return {17: (e17, n17, equal, total), 34: (e34, n34, equal, total)}


def shuffled_batch(cells, original, law, rng):
    partitions = defaultdict(lambda: defaultdict(list))
    for b, eligible in enumerate(cells):
        for t in eligible:
            absolute = BODY_STARTS[b] + t
            block, group = (b, int(t >= SPLIT)) if law == "uniform" else (int(b in TEST), t % 17)
            partitions[block][group].append(absolute)
    body = [b for b, size in enumerate(LENGTHS) for _ in range(size)]
    return batch(original, body, [list(block.values()) for block in partitions.values()], REFERENCES, rng)


def check_shuffle(law, original, drawn, cells):
    any_changed = set()
    before = defaultdict(Counter)
    after = defaultdict(Counter)
    for b, length in enumerate(LENGTHS):
        offset = BODY_STARTS[b]
        group_cells = set(cells[b])
        for t in range(length):
            absolute = offset + t
            if t not in group_cells:
                assert original[absolute] == drawn[absolute]
            else:
                key = (b, t < SPLIT) if law == "uniform" else (b >= 6, t % 17)
                before[key][original[absolute]] += 1
                after[key][drawn[absolute]] += 1
                if original[absolute] != drawn[absolute]:
                    any_changed.add(absolute)
            if t:
                assert drawn[absolute - 1] != drawn[absolute]
    assert before == after
    return any_changed


def evaluate_packet(packet, all_cells, annotations, key):
    occupied = guards(all_cells, annotations)
    literal_guard_check(all_cells, annotations, occupied, ())
    cells = tuple(tuple(t for t in row if t not in occupied[b]) for b, row in enumerate(all_cells))
    score = Score(cells)
    original = flatten(packet)
    current = score.counts(original)
    assert current == literal_scores(original, cells)
    if not score.usable:
        return {"counts": current, "total_eligible": sum(map(len, cells)), "call": None, "degenerate": True}
    observed = clock_statistics(current)
    assert tuple(Fraction(*x) for x in observed) == literal_statistics(current)
    reference = {}
    for index, law in enumerate(("uniform", "harmonic")):
        rng = random.Random(f"{PREFIX}{key}|null|{law}|native-v1")
        draws, attempts = shuffled_batch(cells, original, law, rng)
        target = observed[index]
        exceed = 1
        statistics = []
        draw_hashes = set()
        for i, drawn in enumerate(draws):
            sampled = score.counts(drawn)
            if law == "harmonic":
                assert sampled[17] == current[17]
            statistic = clock_statistics(sampled)[index]
            flag = at_least(statistic, target)
            if i < 8:
                check_shuffle(law, original, drawn, cells)
                assert sampled == literal_scores(drawn, cells)
                assert flag == (literal_statistics(sampled)[index] >= literal_statistics(current)[index])
            exceed += flag
            statistics.append(Fraction(*statistic))
            draw_hashes.add(sha256(bytes(drawn)).digest())
        assert exceed == 1 + sum(value >= Fraction(*target) for value in statistics)
        reference[law] = {"tail": exceed, "unique_patterns": len(draw_hashes), "attempts": attempts,
                          "unique_values": len(set(statistics)), "literal_replays": 8}
    p_phase, p_harmonic = (reference[law]["tail"] for law in ("uniform", "harmonic"))
    call = (34 if p_harmonic <= 10 else 17) if p_phase <= 10 else None
    return {"counts": current, "total_eligible": sum(map(len, cells)), "call": call,
            "references": reference, "degenerate": False}


def policy():
    s = NOTE.read_text().split("### Follow-up E", 1)[1].split("## Results", 1)[0]
    return sha256(s.encode()).hexdigest()


def generate():
    before, clock = utc(), perf_counter()
    _, sources, _, runs, proposals, _ = context()
    cells = positions(runs)
    tiny = tiny_law()
    count = 0
    with ((BULK / "conditional_packets.jsonl").open("x") as packets,
          (BULK / "conditional_tags.jsonl").open("x") as registers,
          (BULK / "conditional_truth.jsonl").open("x") as truth):
        for alias in ALIASES:
            for index in range(KEYS):
                cases, donors = forge(index, alias, runs, proposals, sources, "conditional", ARMS)
                order = list(ARMS)
                random.Random(f"{PREFIX}{alias}|{index}|order").shuffle(order)
                for arm in order:
                    case = sha256(f"{PREFIX}{alias}|{index}|{arm}".encode()).hexdigest()[:20]
                    annotations = {width: tags(donors[arm], width) for width in WIDTHS}
                    for width, registration in annotations.items():
                        protected = guards(cells, registration)
                        literal_guard_check(cells, registration, protected, donors[arm])
                    write_row(packets, {"case": case, "packet": cases[arm]})
                    write_row(registers, {"case": case, "annotations": annotations})
                    write_row(truth, {"case": case, "alias": alias, "index": index, "arm": arm})
                    count += 1
    write(OUT / "conditional_generation.json", {
        "start_utc": before, "end_utc": utc(), "elapsed_seconds": perf_counter() - clock,
        "teacher_case_count": count, "protocol_sha256": policy(), "tiny_replay": tiny,
        "sha256": {name: digest(BULK / f"conditional_{name}.jsonl") for name in ("packets", "tags", "truth")},
    })
    print(f"Generated and registered {count} conditional cases", flush=True)


def score():
    start, clock = utc(), perf_counter()
    _, _, _, runs, _, _ = context()
    cells = positions(runs)
    gen = json.loads((OUT / "conditional_generation.json").read_text())
    assert gen["protocol_sha256"] == policy()
    assert all(digest(BULK / f"conditional_{name}.jsonl") == gen["sha256"][name] for name in ("packets", "tags"))
    inputs = rows(BULK / "conditional_packets.jsonl")
    annotations = rows(BULK / "conditional_tags.jsonl")
    completed = 0
    small_native = replay_native()
    with (BULK / "conditional_predictions.jsonl").open("x") as out:
        for row, metadata in zip_longest(inputs, annotations):
            if completed % len(ARMS) == 0 and perf_counter() - clock + gen["elapsed_seconds"] + 240 >= 1200:
                break
            key = row["case"]
            assert key == metadata["case"]
            result = {}
            for width in WIDTHS:
                try:
                    result[width] = evaluate_packet(row["packet"], cells, metadata["annotations"][str(width)],
                                                    f"{key}|width{width}")
                except TimeoutError as error:
                    result[width] = {"call": None, "unknown": str(error)}
            write_row(out, {"case": key, "tests": result})
            completed += 1
            if completed % 40 == 0:
                print(f"Conditional scoring and replay {completed}/{gen['teacher_case_count']}", flush=True)
    write(OUT / "conditional_seal.json", {
        "start_utc": start, "end_utc": utc(), "elapsed_seconds": perf_counter() - clock, "scored": completed, "interrupted_budget_seconds": 240, "native_replay": small_native,
        "script_sha256": digest(Path(__file__)), "predictions_sha256": digest(BULK / "conditional_predictions.jsonl"),
    })


def evaluate():
    gen = json.loads((OUT / "conditional_generation.json").read_text())
    seal = json.loads((OUT / "conditional_seal.json").read_text())
    assert digest(BULK / "conditional_truth.jsonl") == gen["sha256"]["truth"]
    assert digest(BULK / "conditional_predictions.jsonl") == seal["predictions_sha256"]
    truth = {row["case"]: row for row in rows(BULK / "conditional_truth.jsonl")}
    joined = [dict(row, **truth[row["case"]]) for row in rows(BULK / "conditional_predictions.jsonl")]
    assert len(joined) == seal["scored"]
    result = {}
    for alias in ALIASES:
        result[alias] = {}
        for width in map(str, WIDTHS):
            summary = {}
            qualifies = True
            for arm in ARMS:
                group = [r["tests"][width] for r in joined if r["alias"] == alias and r["arm"] == arm]
                counts = Counter(r["call"] for r in group)
                unknown = sum("unknown" in r for r in group)
                disconnected = sum(bool(r.get("degenerate")) for r in group)
                qualifies &= len(group) == KEYS and not unknown and (
                    counts[CLOCK_ARM[arm]] >= 30 if arm in CLOCK_ARM else counts[None] >= 37)
                summary[arm] = {"calls_17_34_abstain": [counts[17], counts[34], counts[None]],
                                "unknown": unknown, "zero_support": disconnected}
            result[alias][width] = {"qualified": qualifies, "summary": summary}
            print(alias, width, result[alias][width], flush=True)
    write(OUT / "conditional.json", {"summary": result, "rows": joined})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "score", "evaluate"))
    {"generate": generate, "score": score, "evaluate": evaluate}[parser.parse_args().stage]()


if __name__ == "__main__":
    main()
