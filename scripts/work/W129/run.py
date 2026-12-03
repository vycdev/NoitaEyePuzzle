"""Reproduce the W129 calibration and single qualified Eye comparison."""

import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import random
import subprocess
from time import perf_counter

from no_double import exhaustive_control, native_control, native_draw
from phase import (ATLAS, LABELS, LENGTHS, NAMES, ROOT, Analysis, at_least, atlas_rows,
                   fold, mask_runs, non_double)
from replay import audit, eye_packet, null_replay, physical_mask_audit


NOTE = ROOT / "notes/work/WORK_W129.md"
OUT = ROOT / "results/work/W129"
GENERATED = ROOT / "generated/work_W129"
ARMS = ("shuffle", "rotation")
SEED = "W129|base|"
REFERENCE = 399
SAMPLED = (0, 198, 398)
PERIOD_GRID = (3, 5, 7, 6, 10, 14)


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def save(path, data):
    with path.open("x") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")


def protocol_commitments():
    text = NOTE.read_text()
    protocol = text.split("## Test as fixed before running")[1].split("## What was run")[0]
    return {"protocol": sha256(protocol.encode()).hexdigest(),
            "atlas": sha256(ATLAS.read_bytes()).hexdigest(),
            "scripts": {name: sha256((Path(__file__).parent / name).read_bytes()).hexdigest()
                        for name in ("phase.py", "replay.py", "no_double.py", "run.py", "shuffle.c")},
            "sampler_binary": sha256((GENERATED / "shuffle.dylib").read_bytes()).hexdigest()}


def fits_segment(segment, left, right):
    return segment[0] != left and segment[-1] != right and non_double(segment)


class PacketNulls:
    def __init__(self, packet, runs, arms=ARMS):
        self.packet = packet
        self.segments = []
        self.exact_draws = 0
        self.first_exact = None
        for i, body in enumerate(packet):
            plan = []
            for lo, hi in runs[i]:
                values = body[lo:hi]
                left = body[lo - 1] if lo else -1
                right = body[hi] if hi < len(body) else -1
                rotations = ()
                if "rotation" in arms:
                    rotations = tuple(values[s:] + values[:s] for s in range(len(values))
                                      if fits_segment(values[s:] + values[:s], left, right))
                    assert rotations and rotations[0] == values
                plan.append((lo, hi, values, left, right, rotations))
            self.segments.append(plan)

    def draw(self, arm, rng):
        sample = []
        retries = 0
        for i, (body, plan) in enumerate(zip(self.packet, self.segments)):
            candidate = list(body)
            for lo, hi, values, left, right, rotations in plan:
                if arm == "rotation":
                    candidate[lo:hi] = rng.choice(rotations)
                    continue
                proposal = list(values)
                for attempt in range(32):
                    rng.shuffle(proposal)
                    if fits_segment(proposal, left, right):
                        break
                else:
                    proposal, native_attempts = native_draw(values, left, right, rng)
                    attempt = 31 + native_attempts
                    if self.first_exact is None:
                        assert sorted(proposal) == sorted(values)
                        assert all(a != b for a, b in zip(
                            (left, *proposal), (*proposal, right)
                        ))
                        self.first_exact = {"body": NAMES[i], "run": [lo, hi],
                                            "native_proposals": native_attempts}
                    self.exact_draws += 1
                retries += attempt
                candidate[lo:hi] = proposal
            sample.append(tuple(candidate))
        return tuple(sample), retries

    def mobility(self):
        return [[{"size": hi - lo, "allowed": len(rotations), "distinct": len(set(rotations))}
                 for lo, hi, _, _, _, rotations in plan] for plan in self.segments]


def plant(period, width, preferred, rng, origins=None):
    labels = rng.sample(range(LABELS), LABELS)
    banks = tuple(labels[i * width:(i + 1) * width] for i in range(period))
    assert period * width <= LABELS
    packet = []
    for i, length in enumerate(LENGTHS):
        body = []
        origin = origins[i] if origins is not None else 0
        for t in range(length):
            bank = banks[(t + origin) % period]
            while True:
                glyph = rng.choice(bank) if rng.random() < preferred else rng.randrange(LABELS)
                if not body or glyph != body[-1]:
                    body.append(glyph)
                    break
        packet.append(tuple(body))
    return tuple(packet)


def counted_reference(packet, analysis, target, key, sample=(), keep=False,
                      draws=REFERENCE, scorer=None):
    generator = PacketNulls(packet, analysis.runs)
    scorer = scorer or analysis.evaluate
    references = {}
    for arm in ARMS:
        rng = random.Random(f"{key}|reference|{arm}")
        maxima = []
        menu, folds = Counter(), Counter()
        retries = max_retries = extent = positive = 0
        rows, audited = [], []
        for i in range(draws):
            transformed, retried = generator.draw(arm, rng)
            retries += retried
            max_retries = max(retried, max_retries)
            grade = scorer(transformed, detailed=i in sample)
            if grade is None:
                raise ValueError(f"unscorable null {key} {arm} {i}")
            score = grade["scores"]["test"]
            extent += at_least(score, target["scores"]["test"])
            positive += all(grade["scores"][region][0] > 0 for region in ("early", "late"))
            menu[grade["nomination"]] += 1
            folds[grade["fold"]["winner"] == grade["nomination"]] += 1
            maxima.append(score[0] / score[1])
            if i in sample:
                null_replay(packet, transformed, analysis.runs, arm)
                audited.append({"index": i, **audit(transformed, analysis, grade)})
            if keep:
                grade.pop("menu", None)
                rows.append(grade)
        ordered = sorted(maxima)
        references[arm] = {
            "simulations": draws, "at_least_observed": extent, "tail": (1 + extent) / (1 + draws),
            "nomination_histogram": dict(menu), "fold_prefers_nomination": folds[True],
            "positive_disjoint_sets": positive, "shuffle_retries": retries,
            "max_retries_per_packet": max_retries,
            "score_quantiles_min_q25_median_q75_max": [ordered[k * (draws - 1) // 4] for k in range(5)],
            "audited": audited,
        }
        if keep:
            references[arm]["draws"] = rows
        if arm == "rotation":
            references[arm]["segment_mobility"] = generator.mobility()
        else:
            references[arm].update(exact_draws=generator.exact_draws,
                                   first_exact=generator.first_exact)
    return references


def classify(target, refs):
    if any(20 * (1 + r["at_least_observed"]) > 1 + r["simulations"] for r in refs.values()):
        return "NOTHING"
    if any(target["scores"][region][0] <= 0 for region in ("early", "late")):
        return "UNCLEAR"
    return "SIGNAL" if target["fold"]["winner"] == target["nomination"] else "UNCLEAR"


def toy_physical_control(packet, runs):
    """Write the same synthetic glyphs as paired honeycomb rows and a flat CSV."""
    messages = {}
    csv_rows = []
    aliases = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
    for i, (name, body) in enumerate(zip(aliases, packet)):
        values = ((body[0] + 1) % LABELS, *body)
        rows, trigrams = [], []
        for base in range(0, len(values), 16):
            upper, lower = [], []
            row = len(rows)
            for j, glyph in enumerate(values[base:base + 16]):
                digits = [glyph // 25, glyph // 5 % 5, glyph % 5]
                if j % 2:
                    upper.append(digits[2])
                    lower.extend((digits[1], digits[0]))
                    coords = [[row + 1, len(lower) - 1], [row + 1, len(lower) - 2],
                              [row, len(upper) - 1]]
                    kind = "down"
                else:
                    upper.extend(digits[:2])
                    lower.append(digits[2])
                    coords = [[row, len(upper) - 2], [row, len(upper) - 1], [row + 1, len(lower) - 1]]
                    kind = "up"
                trigrams.append({"index": base + j, "row_pair": row // 2, "type": kind, "value": glyph,
                                 "digits": digits, "coordinates": coords})
                csv_rows.append((name, base + j, row // 2, kind, "".join(map(str, digits)), glyph))
            rows.extend((upper, lower))
        messages[name] = {"engine_id": i, "rows": rows, "trigrams": trigrams, "values": values}
    # The canonical loader checks all 83 labels. Make that condition explicit in this fixture.
    assert set(glyph for body in packet for glyph in body) == set(range(83))
    json_path, csv_path = (GENERATED / f"synthetic_physical.{ext}" for ext in ("json", "csv"))
    json_path.write_text(json.dumps({"messages": messages}))
    with csv_path.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("message", "index", "row_pair", "type", "digits_base5", "value"))
        writer.writerows(csv_rows)
    replayed, certificate = eye_packet(runs, json_path, csv_path, expected_body_open=None)
    assert replayed == packet
    return certificate


def calibrate(analysis):
    start, clock = utc(), perf_counter()
    # A full-inventory synthetic carrier exercises the real-input parser.
    carrier = plant(3, 3, 0, random.Random(SEED + "physical-carrier"))
    physical = toy_physical_control(carrier, analysis.runs)
    geometry = physical_mask_audit(analysis.runs)
    shuffle_control = exhaustive_control()
    native = native_control(random.Random(SEED + "native-oracle"))
    entries = []
    for period in PERIOD_GRID:
        direct = period if period % 2 else period // 2
        for index, (width, mass) in enumerate(((3, .80), (5, .80), (3, .90), (5, .90))):
            key = f"{SEED}{period}|{index}"
            packet = plant(period, width, mass, random.Random(key + "|plant"))
            assert all(map(non_double, packet))
            control, _ = PacketNulls(packet, analysis.runs, ("shuffle",)).draw(
                "shuffle", random.Random(key + "|no-clock"))
            null_replay(packet, control, analysis.runs, "shuffle")
            pair = {"period": period, "bank_width": width, "preferred_mass": mass, "index": index}
            for name, sample in (("plant", packet), ("no_clock", control)):
                observed = analysis.evaluate(sample, detailed=True)
                audited = audit(sample, analysis, observed) if index == 0 else None
                ref_sample = SAMPLED if name == "plant" and period == 3 and index == 0 else ()
                refs = counted_reference(sample, analysis, observed, key + "|" + name, ref_sample)
                pair[name] = {"observed": observed, "references": refs, "audit": audited,
                              "verdict": classify(observed, refs)}
            observed = pair["plant"]["observed"]
            nominated, winner = observed["nomination"], observed["fold"]["winner"]
            admissible = [q for q in (nominated, 2 * nominated) if q % period == 0]
            pair.update(nomination_correct=nominated % period == 0,
                        fold_correct=bool(admissible) and winner == min(admissible),
                        exact_fundamental=winner == period,
                        direct_fold=fold(packet, analysis.cells, direct))
            entries.append(pair)
        print(f"Finished calibration at true period {period}", flush=True)
    summary = {k: sum(row[k] for row in entries)
               for k in ("nomination_correct", "fold_correct", "exact_fundamental")}
    summary.update(direct_fold_correct=sum(r["direct_fold"]["winner"] == r["period"] for r in entries),
                   plant_flags=sum(r["plant"]["verdict"] == "SIGNAL" for r in entries),
                   control_flags=sum(r["no_clock"]["verdict"] == "SIGNAL" for r in entries))
    qualified = (summary["nomination_correct"] >= 18 and summary["fold_correct"] >= 16
                 and summary["control_flags"] <= 2)
    result = {"start_utc": start, "end_utc": utc(), "elapsed_seconds": perf_counter() - clock,
              "settings": protocol_commitments(), "geometry": geometry, "synthetic_physical": physical,
              "shuffle_exact_oracle": shuffle_control,
              "shuffle_native_oracle": native,
              "qualified": qualified, "summary": summary, "entries": entries}
    save(OUT / "calibration.json", result)
    print(json.dumps({"qualified": qualified, "summary": summary}, indent=2), flush=True)


def run_eye(analysis):
    start, clock = utc(), perf_counter()
    calibration = json.loads((OUT / "calibration.json").read_text())
    if not calibration["qualified"] or calibration["settings"] != protocol_commitments():
        raise SystemExit("Eye comparison requires the matching qualifying calibration")
    save(OUT / "eye_access.json", {"start_utc": start, "settings": calibration["settings"]})
    packet, physical = eye_packet(analysis.runs)
    observed = analysis.evaluate(packet, detailed=True)
    audited = audit(packet, analysis, observed)
    refs = counted_reference(packet, analysis, observed, SEED + "eyes", SAMPLED, keep=True)
    verdict = classify(observed, refs)
    result = {"start_utc": start, "end_utc": utc(), "elapsed_seconds": perf_counter() - clock,
              "verdict": verdict, "physical": physical, "observed": observed, "references": refs,
              "audit": audited}
    # Compact encoding for the 798 rows; no raw glyph payloads.
    with (OUT / "eye.json").open("x") as stream:
        json.dump(result, stream, separators=(",", ":"))
        stream.write("\n")
    print(json.dumps({"observed": observed, "tails": {k: v["tail"] for k, v in refs.items()},
                      "verdict": verdict}, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", choices=("calibrate", "eye"))
    args = parser.parse_args()
    runs = mask_runs(atlas_rows())
    physical_mask_audit(runs)
    GENERATED.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (calibrate if args.run == "calibrate" else run_eye)(Analysis(runs))


if __name__ == "__main__":
    main()
