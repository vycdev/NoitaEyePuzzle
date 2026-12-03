"""Synthetic stress tests for the W129 holdout and harmonic decision."""

import argparse
from collections import Counter, defaultdict
from itertools import product
from hashlib import sha256
from math import fsum, log
from pathlib import Path
import random
from time import perf_counter

from phase import (LABELS, LENGTHS, Analysis, atlas_rows, fold, mask_runs, non_double)
from replay import audit, physical_mask_audit
from run import NOTE, OUT, classify, counted_reference, plant, save, utc


BASES = (3, 5, 7)
DEADLINE = 900
COPY_BODIES = ((0, 2, 3, 4, 5), (2, 4, 5), (6, 7, 8), (6, 7, 8))
STARTS = {
    "aligned": ((24, 24, 24, 24, 24), (104, 104, 104), (24, 24, 24), (110, 110, 101)),
    "translated": ((29, 25, 35, 41, 47), (99, 111, 108), (30, 25, 24), (109, 111, 104)),
}


def split_clock(base, mass, half_share, rng, origins=(0,) * 9):
    pool = rng.sample(range(LABELS), LABELS)
    shared = [pool[i:i+3] for i in range(0, 3 * base, 3)]
    independent = [pool[i:i+3] for i in range(3 * base, 9 * base, 3)]
    result = []
    for length, origin in zip(LENGTHS, origins):
        body = []
        for t in range(length):
            phase = t + origin
            while True:
                preferred = rng.random() < mass
                bank = (independent[phase % (2 * base)] if rng.random() < half_share
                        else shared[phase % base])
                background = rng.randrange(LABELS)
                selected = rng.choice(bank)
                glyph = selected if preferred else background
                if not body or glyph != body[-1]:
                    body.append(glyph)
                    break
        result.append(tuple(body))
    return tuple(result)


def measure(analysis, packet, key, verify=False):
    assert all(map(non_double, packet))
    observed = analysis.evaluate(packet, detailed=True)
    checked = audit(packet, analysis, observed) if verify else None
    references = counted_reference(packet, analysis, observed, key)
    verdict = classify(observed, references)
    positive = sum(observed["components"][region][0] * observed["components"][region][3]
                   > observed["components"][region][2] * observed["components"][region][1]
                   for region in ("early", "late"))
    tails = [ref["at_least_observed"] + 1 for ref in references.values()]
    picked, doubled = observed["fold"]["losses"]
    blind = observed["phase_blind_loss"]
    p = observed["nomination"]
    winner = observed["fold"]["winner"]
    assert (verdict == "SIGNAL") == (max(tails) <= 20 and positive == 2 and winner == p)
    return {"period": p, "winner": winner, "tail_numerators": tails, "positive_sets": positive,
            "verdict": verdict, "losses": [picked, doubled, blind],
            "worse_than_blind": min(picked, doubled) > blind,
            "pair_counts": observed["components"], "audit": checked,
            "exact_shuffle_draws": references["shuffle"]["exact_draws"]}


def harmonic_trials(analysis, transfer=False):
    namespace = "transfer" if transfer else "harmonic"
    counter = 0
    for index in range(16 if transfer else 12):
        for base in BASES:
            key = f"W129|{namespace}|{base}|{index}"
            settings = ([(.85, .40, reset, (0,) * 6 + offsets) for reset, offsets in (
                ("aligned", (0, 0, 0)), ("common_shift", (1, 1, 1)), ("staggered", (0, 1, 2))
            )] if transfer else [(mass, share, "aligned", (0,) * 9)
                                for mass, share in product((.55, .85), (0, .15, .40, 1))])
            rows = []
            train = None
            for mass, share, reset, starts in settings:
                packet = split_clock(base, mass, share, random.Random(key + "|data"), starts)
                if transfer:
                    if train is None:
                        train = packet[:6]
                    assert train == packet[:6]
                result = measure(analysis, packet, f"{key}|{mass}|{share}|{reset}", counter == 0)
                truth = base if share == 0 else 2 * base
                period = result["period"]
                representable = [q for q in (period, 2 * period) if q % truth == 0]
                rows.append(dict(result, base=base, mass=mass, share=share, reset=reset, index=index,
                                 true_period=truth, nominal_correct=period % truth == 0,
                                 local_correct=bool(representable) and min(representable) == result["winner"],
                                 exact_correct=truth == result["winner"],
                                 direct_winner=fold(packet, analysis.cells, base)["winner"]))
                counter += 1
            yield rows


def copied_packet(carrier, eligible, width, mode, key):
    packet = [list(body) for body in carrier]
    starts = STARTS["translated"] if mode == "translated" else STARTS["aligned"]
    for block, (panels, positions) in enumerate(zip(COPY_BODIES, starts)):
        rng = random.Random(f"{key}|donor|{block}")
        for _ in range(4096):
            donor = rng.sample(range(LABELS), width)
            remapped = []
            for _ in panels:
                spare = rng.sample([g for g in range(LABELS) if g not in donor], width)
                fixed = [rng.random() < .5 for _ in donor]
                if mode == "partial":
                    remapped.append([a if same else b for a, b, same in zip(donor, spare, fixed)])
                else:
                    remapped.append(donor)
            if all(non_double(packet[i][t-1:t] + symbols + packet[i][t+width:t+width+1])
                   for i, t, symbols in zip(panels, positions, remapped)):
                break
        else:
            raise TimeoutError("Cannot place donor within the cap")
        for i, t, symbols in zip(panels, positions, remapped):
            assert set(range(t, t + width)).issubset(eligible[i])
            assert len(set(symbols)) == width
            assert symbols == donor if mode != "partial" else all(
                a == b or a not in donor for a, b in zip(symbols, donor))
            packet[i][t:t+width] = symbols
    return tuple(map(tuple, packet))


def copy_trials(analysis):
    for index in range(24):
        for width in (4, 8):
            key = f"W129|copy|{width}|{index}"
            carrier = plant(3, 3, 0, random.Random(key + "|carrier"))
            rows = []
            for mode in ("aligned", "translated", "partial"):
                packet = copied_packet(carrier, analysis.cells, width, mode, key)
                result = measure(analysis, packet, key + "|" + mode,
                                 width == 4 and index == 0 and mode == "aligned")
                zero_equal = sum(packet[i][t] == packet[j][t] for i, j in ((6, 7), (6, 8), (7, 8))
                                 for t in set(analysis.cells[i]) & set(analysis.cells[j]))
                assert zero_equal <= result["pair_counts"]["test"][0]
                rows.append(dict(result, index=index, copy_mode=mode, width=width,
                                 physical_distance_zero=zero_equal))
            yield rows


def build_increments(period, key):
    rng = random.Random(key + "|data")
    schedule = rng.sample(range(1, LABELS), period)
    packet, control = [], []
    for size in LENGTHS:
        start = rng.randrange(LABELS)
        choices = [schedule[t % period] if rng.random() < .85 else rng.randrange(1, LABELS)
                   for t in range(1, size)]
        matched = random.Random(f"{key}|control|{len(packet)}").sample(choices, len(choices))
        for target, strides in ((packet, choices), (control, matched)):
            body = [start]
            for step in strides:
                body.append((body[-1] + step) % LABELS)
            replay = [(b - a) % LABELS for a, b in zip(body, body[1:])]
            assert replay == strides and Counter(replay) == Counter(choices)
            target.append(tuple(body))
    return tuple(packet), tuple(control), schedule


def transition_grade(packet, cells, schedule):
    period = len(schedule)
    observed = []
    for body, eligible in zip(packet, cells):
        allowed = set(eligible)
        observed.append([(t, (body[t] - body[t-1]) % LABELS) for t in eligible if t - 1 in allowed])
    correct = sum(schedule[t % period] == value for body in observed[6:] for t, value in body)
    loss = []
    for q in (period // 2, period):
        model = [Counter() for _ in range(q)]
        for body in observed[:6]:
            for t, glyph in body:
                model[t % q][glyph] += 1
        denom = sum(map(len, observed[6:]))
        value = fsum(log((sum(model[t % q].values()) + LABELS - 1) / (model[t % q][glyph] + 1))
                     for body in observed[6:] for t, glyph in body) / denom
        loss.append(value)
    return {"agree": correct, "clean_transitions": denom, "transition_losses": loss,
            "finer_correct": loss[1] < loss[0]}


def increment_trials(analysis):
    for index in range(16):
        for base in BASES:
            period = 2 * base
            key = f"W129|increments|{period}|{index}"
            packet, control, schedule = build_increments(period, key)
            rows = []
            for law, values in (("clock", packet), ("shuffled_steps", control)):
                result = measure(analysis, values, key + "|" + law, base == 3 and index == 0 and law == "clock")
                rows.append(dict(result, **transition_grade(values, analysis.cells, schedule),
                                 true_period=period, law=law, index=index))
            yield rows


def summarize(rows, keys):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[k] for k in keys)].append(row)
    return [{"settings": list(key), "packets": len(group),
             "flags": sum(r["verdict"] == "SIGNAL" for r in group),
             "flags_both_losses_worse_than_blind": sum(
                 r["verdict"] == "SIGNAL" and r["worse_than_blind"] for r in group),
             "positive_twice": sum(r["positive_sets"] == 2 for r in group),
             **{k: sum(row[k] for row in group) for k in (
                 "nominal_correct", "local_correct", "exact_correct", "finer_correct"
             ) if k in group[0]},
             **({"direct_correct": sum(row["direct_winner"] == row["true_period"] for row in group)}
                if "direct_winner" in group[0] else {})}
            for key, group in sorted(groups.items())]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=("harmonic", "transfer", "copy", "increments"))
    suite = parser.parse_args().suite
    start, clock = utc(), perf_counter()
    runs = mask_runs(atlas_rows())
    physical_mask_audit(runs)
    analysis = Analysis(runs)
    trial_generator, keys, expected = {
        "harmonic": (lambda: harmonic_trials(analysis), ("mass", "share"), 288),
        "transfer": (lambda: harmonic_trials(analysis, True), ("reset",), 144),
        "copy": (lambda: copy_trials(analysis), ("width", "copy_mode"), 144),
        "increments": (lambda: increment_trials(analysis), ("law",), 96),
    }[suite]
    rows = []
    for batch in trial_generator():
        rows.extend(batch)
        if len(rows) == expected or perf_counter() - clock >= DEADLINE:
            break
        if len(rows) % 24 == 0:
            print(f"{suite}: {len(rows)}/{expected} packets", flush=True)
    summary = summarize(rows, keys)
    protocols = NOTE.read_text().split("### Follow-up A")[1].split("## Results")[0]
    save(OUT / f"{suite}.json", {"start_utc": start, "end_utc": utc(),
                                "elapsed_seconds": perf_counter() - clock,
                                "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
                                "protocol_sha256": sha256(protocols.encode()).hexdigest(),
                                "expected": expected, "completed": len(rows),
                                "grouping": keys, "summary": summary, "rows": rows})
    print({"suite": suite, "completed": len(rows), "summary": summary}, flush=True)


if __name__ == "__main__":
    main()
