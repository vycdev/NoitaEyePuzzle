"""Synthetic-only source dilution and structured-copy controls for W201."""

import argparse
import json
import random
import time
from collections import Counter
from itertools import product

import lag_matched
import model
import phase
import trial


DOSE_SEED = trial.SEED + 6_000_000
COPY_SEED = trial.SEED + 7_000_000
CAP_SECONDS = 1200
LAYOUTS = (("clean", 0), *product(("dispersed", "contiguous"), (1, 2, 3)))
COPIES = ("rotation_aligned", "aligned", "nearby_unequal")
WIDTHS = (12, 24)
DRAWS = ("permutation", "circular")
STATISTICS = ("primary", "lag_matched")


class Compare:
    def __init__(self):
        length_runs = tuple(((model.PREFIX, size),) for size in model.LENGTHS)
        self.primary = phase.Analysis()
        self.lag = lag_matched.View(phase.CELLS, length_runs)

    def test(self, packet, seeds, audit):
        references = [{}, {}]
        maximum_attempts = 0
        for arm, seed in zip(DRAWS, seeds):
            rng = random.Random(seed)
            choices = tuple(phase.rotated_options(body) for body in packet) if arm == "circular" else None
            maxima = [[], []]
            for i in range(phase.REFERENCES):
                if choices:
                    sampled, attempts = phase.suffix_rotation(packet, choices, rng)
                else:
                    sampled, attempts = phase.suffix_permutation(packet, rng)
                maximum_attempts = max(maximum_attempts, attempts)
                values = self.primary.score(sampled, phase.HOLDOUT)
                replay = audit and i in phase.AUDIT_DRAWS
                lag_values = self.lag.score(sampled, phase.HOLDOUT, replay)
                if replay:
                    phase.audit_control(sampled, packet)
                    assert self.primary.score(sampled, phase.HOLDOUT, True) == phase.independent_pairs(
                        sampled, phase.CELLS, phase.HOLDOUT,
                    )
                maxima[0].append(max(values))
                maxima[1].append(max(x[-1] for x in lag_values))
            for reference, values in zip(references, maxima):
                reference[arm] = values
        main = phase.comparable(self.primary, packet, references[0], audit)
        lag = self.lag.test(packet, references[1], audit)
        return {
            "comparisons": {
                name: [{"flag": x["flag"], "tail_numerators": x["tail_numerators"],
                        "holdout_excess": x["holdout"]["excess"]} for x in comparison]
                for name, comparison in zip(STATISTICS, (main, lag))
            },
            "maximum_permutation_attempts": maximum_attempts,
        }


def position_orders(seed):
    rng = random.Random(seed)
    dispersed, contiguous = [], []
    for n in model.LENGTHS:
        cells = tuple(range(model.PREFIX, n))
        dispersed.append(tuple(rng.sample(cells, len(cells))))
        start = rng.randrange(len(cells))
        contiguous.append(cells[start:] + cells[:start])
    return {"dispersed": dispersed, "contiguous": contiguous}


def replace(packet, positions, quarter, seed):
    rng = random.Random(seed)
    out = []
    for given, order in zip(packet, positions):
        locations = set(order[:len(order) * quarter // 4])
        body = list(given)
        for t in sorted(locations):
            forbidden = {given[t], body[t - 1]}
            if t + 1 < len(body) and t + 1 not in locations:
                forbidden.add(body[t + 1])
            body[t] = rng.choice(tuple(value for value in range(model.MODULUS) if value not in forbidden))
        assert model.non_double(body) and body[:model.PREFIX] == list(given[:model.PREFIX])
        assert {t for t, (a, b) in enumerate(zip(given, body)) if a != b} == locations
        out.append(tuple(body))
    return tuple(out)


def plaintext_support(packet, schedule, sign):
    steps = model.STEPS[schedule]
    return len({
        (v - sign * delta) % model.MODULUS
        for body in packet for v, delta in zip(body, model.stepped(steps, len(body)))
    })


def dosage(compare, began):
    rng = random.Random(DOSE_SEED)
    sources = {language: model.source(language) for language in model.EDITIONS}
    legality = {}
    cases = []
    case_order = product(range(len(model.STEPS)), ("EN", "FI"), model.KEYWORDS,
                         model.SIGNS, range(trial.REPLICATES))
    for schedule, language, keyword, sign, replicate in case_order:
        setting = (schedule, keyword, sign)
        cached = (schedule, language, keyword, sign)
        if cached not in legality:
            legality[cached] = model.legal_starts(sources[language], setting)
        plant_seed, position_seed = (rng.getrandbits(64) for _ in range(2))
        original, spans, attempts = trial.plant_packet(legality[cached], sources[language], setting, plant_seed)
        locations = position_orders(position_seed)
        audit = language == "EN" and keyword == model.KEYWORDS[0] and sign == model.SIGNS[0] and replicate == 0
        for layout, quarter in LAYOUTS:
            fill_seed, *reference_seeds = (rng.getrandbits(64) for _ in range(3))
            packet = original if quarter == 0 else replace(original, locations[layout], quarter, fill_seed)
            cases.append({
                "schedule": schedule,
                "language": language,
                "keyword": keyword,
                "sign": sign,
                "replicate": replicate,
                "layout": layout,
                "quarter": quarter,
                "occupied_source_ranks": plaintext_support(packet, schedule, sign),
                "position_seed": position_seed,
                "plant_seed": plant_seed,
                "source_spans": spans,
                "source_draws_max": attempts,
                **compare.test(packet, reference_seeds, audit),
            })
        if len(cases) % (12 * len(LAYOUTS)) == 0:
            print(f"Dilution completed {len(cases)}/{48 * len(LAYOUTS)} packets", flush=True)
        if time.perf_counter() - began > CAP_SECONDS:
            break
    counts = []
    for s, (layout, quarter), name in product(range(len(model.STEPS)), LAYOUTS, STATISTICS):
        selected = [x for x in cases if (x["schedule"], x["layout"], x["quarter"]) == (s, layout, quarter)]
        if not selected:
            continue
        true_flags = sum(x["comparisons"][name][s]["flag"] for x in selected)
        wrong_flags = sum(x["comparisons"][name][1 - s]["flag"] for x in selected)
        palettes = [x["occupied_source_ranks"] for x in selected]
        counts.append({
            "schedule": s, "layout": layout, "quarter": quarter, "statistic": name,
            "cases": len(selected), "true_flags": true_flags, "wrong_flags": wrong_flags,
            "qualified": len(selected) == 24 and true_flags >= 18 and wrong_flags <= 2,
            "occupied_source_ranks_range": (min(palettes), max(palettes)),
        })
    return cases, counts


def carrier(length, rng):
    body = [rng.randrange(model.MODULUS)]
    for _ in range(1, length):
        draw = rng.randrange(model.MODULUS - 1)
        body.append(draw + (draw >= body[-1]))
    return tuple(body)


def copy_shifts(steps, width):
    clock = model.rotations(steps, max(model.LENGTHS))
    first = 32
    recipients = (1, 2, 7, 8)
    room = min(model.LENGTHS[i] for i in recipients) - first - width
    equal_sites = {
        lag: sum(clock[t] == clock[t + lag] for t in range(first, first + width))
        for lag in range(1, room + 1) if lag % len(steps) != 0
    }
    main = min(lag for lag, sites in equal_sites.items() if sites)
    near = min((lag for lag, sites in equal_sites.items() if not sites), key=lambda x: (abs(x - main), x))
    return (main, 0, near), equal_sites[main]


def plant_donors(packet, shift, width, seeds):
    plans = (
        ((0, 32), (1, 32 + shift), (2, 32 + shift)),
        ((6, 32), (7, 32 + shift), (8, 32 + shift)),
    )
    result = list(packet)
    maximum_attempts = 0
    for plan, seed in zip(plans, seeds):
        rng = random.Random(seed)
        for attempt in range(1, 4097):
            piece = carrier(width, rng)
            if all(packet[i][t - 1] != piece[0] and
                   (t + width == len(packet[i]) or packet[i][t + width] != piece[-1]) for i, t in plan):
                break
        else:
            raise RuntimeError("Copy-only donor placement capped")
        for i, t in plan:
            result[i] = packet[i][:t] + piece + packet[i][t + width:]
            assert model.non_double(result[i]) and result[i][:model.PREFIX] == packet[i][:model.PREFIX]
            assert result[i][t:t + width] == piece
        maximum_attempts = max(maximum_attempts, attempt)
    return tuple(result), maximum_attempts


def copies(compare, began):
    rng = random.Random(COPY_SEED)
    cases, geometry = [], {}
    for schedule, width in product(range(len(model.STEPS)), WIDTHS):
        shifts, matched_sites = copy_shifts(model.STEPS[schedule], width)
        geometry[schedule, width] = {"displacements": shifts, "equal_rotation_sites": matched_sites}
        for replicate in range(24):
            carrier_seed, *donor_seeds = (rng.getrandbits(64) for _ in range(3))
            source = random.Random(carrier_seed)
            original = tuple(carrier(length, source) for length in model.LENGTHS)
            for kind, shift in zip(COPIES, shifts):
                seeds = tuple(rng.getrandbits(64) for _ in range(2))
                packet, attempts = plant_donors(original, shift, width, donor_seeds)
                cases.append({
                    "schedule": schedule, "width": width, "replicate": replicate, "geometry": kind,
                    "shift": shift, "carrier_seed": carrier_seed, "donor_seeds": donor_seeds,
                    "max_donor_attempts": attempts, **compare.test(packet, seeds, replicate == 0),
                })
            if time.perf_counter() - began > CAP_SECONDS:
                break
        print(f"Copy stress completed {len(cases)} packets through schedule {schedule}, width {width}", flush=True)
        if time.perf_counter() - began > CAP_SECONDS:
            break
    counts = []
    for (schedule, width), scenario in geometry.items():
        for name in STATISTICS:
            rows = [r for r in cases if (r["schedule"], r["width"]) == (schedule, width)]
            by_geometry = Counter(r["geometry"] for r in rows if r["comparisons"][name][schedule]["flag"])
            counts.append({
                "schedule": schedule, "width": width, "statistic": name, "per_arm": len(rows) // len(COPIES),
                "geometry": scenario, "flags": [by_geometry[arm] for arm in COPIES],
                "mimic": (len(rows) == 24 * len(COPIES) and by_geometry[COPIES[0]] >= 12
                          and max(by_geometry[arm] for arm in COPIES[1:]) <= 2),
            })
    return cases, counts


def main(stage):
    started = trial.utc()
    before = time.perf_counter()
    compare = Compare()
    runner, seed, total = ((dosage, DOSE_SEED, 48 * len(LAYOUTS)) if stage == "dosage"
                           else (copies, COPY_SEED, 96 * len(COPIES)))
    cases, summary = runner(compare, before)
    archive = model.write_json(model.GENERATED / f"stress_{stage}_cases.json", cases)
    receipt = {
        "utc_start": started,
        "utc_end": trial.utc(),
        "elapsed_seconds": time.perf_counter() - before,
        "seed": seed,
        "packets": len(cases),
        "planned": total,
        "capped": len(cases) != total,
        "reference_packets": len(cases) * len(DRAWS) * phase.REFERENCES,
        "maximum_draw_attempts": max(row["maximum_permutation_attempts"] for row in cases),
        "summary": summary,
        "archive": archive,
    }
    print(json.dumps(model.write_json(model.RESULTS / f"stress_{stage}.json", receipt)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("dosage", "copies"))
    main(parser.parse_args().stage)
