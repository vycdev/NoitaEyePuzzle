"""Prove scope-limited range bounds without searching for an Eye key."""

from collections import Counter
import itertools
import json
from pathlib import Path
import random
import time

import phases
import replay
import trial


def set_positions(mask):
    return tuple(i for i in range(mask.bit_length()) if (mask >> i) & 1)


def all_words(ref):
    for bits in itertools.product((0, 1), repeat=len(ref)):
        yield sum(bit << place for bit, place in zip(bits, ref))


def acceptable(rank, triple, sign):
    ref = tuple(sorted(set(triple)))
    acceptable_words = []
    for word in all_words(ref):
        selector = sum(((word >> position) & 1) << (2 - k) for k, position in enumerate(triple))
        if phases.TABLES[sign][rank][selector] < 83:
            acceptable_words.append(word)
    return sum(1 << position for position in ref), tuple(acceptable_words)


def unavoidable_counts(panels, offsets, period, sign):
    profiles = []
    for panel, sites in zip(panels, offsets):
        profile = [0] * period
        for rank, (most, _, _) in zip(panel.ranks[2:], sites):
            if (rank // 25 - sign) % 5 == 4:
                profile[most] += 1
        profiles.append(profile)
    return profiles


def propagate(panels, offsets, sign, cache):
    factors = []
    for panel_index, (panel, sites) in enumerate(zip(panels, offsets)):
        for i, (rank, tri) in enumerate(zip(panel.ranks[2:], sites), start=1):
            key = (rank, tri, sign)
            if key not in cache:
                cache[key] = acceptable(*key)
            factors.append((panel_index, i, *cache[key]))

    forced, advances = 0, []
    while True:
        previous = forced
        for panel_index, i, mask, words in factors:
            compatible = [word for word in words if not word & forced]
            assert compatible, (panel_index, i, "admitted wire lacks a local assignment")
            maybe_one = 0
            for word in compatible:
                maybe_one |= word
            new = mask & ~(maybe_one | forced)
            if new:
                advances.append((panel_index, i, set_positions(new)))
                forced |= new
        if previous == forced:
            return set_positions(forced), advances


def audit_rows(panels, period, sign, reset, counted_hold, profiles, forced, events):
    native = []
    for panel, profile in zip(panels, profiles):
        rows = panel.rows
        geometry = replay.shape_triangles(panel.widths)[2:]
        independent = [0] * period
        for first, _, _ in geometry:
            row, col = first
            unmasked = rows[row][col]
            # One allowed masked digit build can cause a high digit for each sign.
            dangerous = (4 + sign) % 5
            if unmasked == dangerous:
                site = replay.clock_index(panel.widths, row, col, reset, counted_hold)
                independent[site % period] += 1
        assert independent == profile
        native.append(geometry)
    certified = set()
    for panel_index, i, new in events:
        panel = panels[panel_index]
        coords = native[panel_index][i - 1]
        indexed = tuple((replay.clock_index(panel.widths, r, c, reset, counted_hold) % period,
                         panel.rows[r][c]) for r, c in coords)
        names = {residue for residue, _ in indexed}
        update = set(new)
        assert not certified & update and update <= names
        variables = sorted(names - certified)
        legal_might_be_one = set()
        legal_count = 0
        for choices in itertools.product((False, True), repeat=len(variables)):
            active = {index for index, one in zip(variables, choices) if one}
            digits = [(digit - sign * (residue in active)) % 5 for residue, digit in indexed]
            if int("".join(map(str, digits)), 5) <= 82:
                legal_might_be_one.update(active)
                legal_count += 1
        assert legal_count and update == set(variables) - legal_might_be_one
        certified.update(update)
    assert certified == set(forced)


def lower_bound(profile, weight):
    return sum(sorted(profile)[:weight])


def bound(panels, period, weight, sign, reset, counted_hold, offsets, cache):
    counts = unavoidable_counts(panels, offsets, period, sign)
    combined = tuple(map(sum, zip(*counts)))
    forced, events = propagate(panels, offsets, sign, cache)
    audit_rows(panels, period, sign, reset, counted_hold, counts, forced, events)
    return {
        "sign": sign, "reset": reset, "counted_hold": counted_hold,
        "shared_dose": lower_bound(combined, weight), "shared_first_pupil_counts": combined,
        "independent_panel_doses": [lower_bound(profile, weight) for profile in counts],
        "first_pupil_zero_error_weight_cap": combined.count(0),
        "all_digits_zero_error_weight_cap": period - len(forced),
        "ordered_forced_zero_witnesses": events,
    }


def residues(panels, period, reset, counted_hold):
    return tuple(tuple(tuple(index % period for index in sites) for sites in
                       phases.pupil_offsets(panel, reset, counted_hold)) for panel in panels)


def qualify(plants):
    rng = random.Random(trial.SEED + 2)
    exhaustive_mask_count = 0
    tight_weight_bounds = 0
    counts_feasible = Counter()
    for _ in range(128):
        period = rng.randrange(2, 10)
        weight = (23 * period + 49) // 50
        reset, counted_hold, sign = rng.choice(("pair", "panel")), bool(rng.randrange(2)), rng.choice((-1, 1))
        case = trial.fixture("tiny", (36, 66) + tuple(rng.randrange(83) for _ in range(rng.randint(9, 40))))
        offsets = residues((case,), period, reset, counted_hold)
        result = bound((case,), period, weight, sign, reset, counted_hold, offsets, {})
        forced = {phase for _, _, update in result["ordered_forced_zero_witnesses"] for phase in update}
        best = len(case.ranks)
        valid_count = 0
        for bits in itertools.product((0, 1), repeat=period):
            rows = replay.transform(case.rows, bits, -sign, reset, padded=counted_hold)
            invalid = sum(rank >= 83 for rank in replay.read(rows)[2:])
            exhaustive_mask_count += 1
            if invalid == 0:
                valid_count += 1
                assert all(not bits[site] for site in forced)
            if sum(bits) == weight:
                best = min(best, invalid)
        assert best >= result["shared_dose"]
        tight_weight_bounds += best == result["shared_dose"]
        counts_feasible[valid_count] += 1

    supplied = 0
    for setting, counted_hold, source_text in itertools.product(trial.MENU[:-1], (False, True), plants):
        bits = setting.bits
        assert len(bits) == 50 and sum(bits) == 23
        original = trial.fixture("given-mask", (50, 66) + tuple(trial.ALPHABET.index(ch) for ch in source_text))
        rows = replay.transform(original.rows, bits, setting.sign, setting.restart, padded=counted_hold)
        case = trial.Panel(original.name, rows, original.triangles, replay.read(rows))
        offsets = residues((case,), 50, setting.restart, counted_hold)
        result = bound((case,), 50, 23, setting.sign, setting.restart, counted_hold, offsets, {})
        assert result["shared_dose"] == 0 and result["all_digits_zero_error_weight_cap"] >= 23
        assert all(not bits[phase] for _, _, update in result["ordered_forced_zero_witnesses"] for phase in update)
        supplied += 1
    return {"reduced_packets": 128, "reduced_masks_exhausted": exhaustive_mask_count,
            "tight_reduced_weight_bounds": tight_weight_bounds,
            "tiny_exact_feasible_count_distribution": counts_feasible, "known_weight_23_plants": supplied}


def summarize(profile):
    return {
        "minimum_shared_dose": min(r["shared_dose"] for r in profile),
        "minimum_independent_panel_dose": sum(map(min, zip(*(r["independent_panel_doses"] for r in profile)))),
        "maximum_zero_error_weight": max(r["all_digits_zero_error_weight_cap"] for r in profile),
    }


def evaluate(panels, configs, cache, cpu_deadline):
    records = []
    for sign, reset, counted_hold, offsets in configs:
        if time.process_time() >= cpu_deadline:
            raise RuntimeError("Capped: 180 seconds CPU")
        records.append(bound(panels, 50, 23, sign, reset, counted_hold, offsets, cache))
    return records


def main():
    start, wall, cpu = trial.utc(), time.perf_counter(), time.process_time()
    cpu_deadline = cpu + 180
    plants, _ = trial.edition_material()
    qualification = qualify(plants)
    panels = trial.load_eye()
    configs = [(sign, reset, counted_hold, residues(panels, 50, reset, counted_hold))
               for sign, reset, counted_hold in itertools.product((1, -1), ("panel", "pair"), (False, True))]
    literal = json.loads((trial.RESULTS / "literal.json").read_bytes())
    cache = {}
    eye = evaluate(panels, configs, cache, cpu_deadline)
    print(f"Eye envelope: {summarize(eye)}", flush=True)
    master, nulls = random.Random(trial.SEED), {}
    for family in ("histogram", "euler"):
        nulls[family] = []
        for i, (packet, record) in enumerate(trial.control_packets(panels, master, family)):
            stored = literal["nulls"][family][i]
            assert all(stored[key] == value for key, value in record.items())
            nulls[family].append(summarize(evaluate(packet, configs, cache, cpu_deadline)))
        print(f"{family}: {len(nulls[family])} independently audited bounds", flush=True)

    protocol = trial.NOTE.read_text(encoding="utf-8").split("### Follow-up 2 — Any permutation of the 50 bits\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n## ", 1)[0].strip()
    trial.dump(trial.RESULTS / "envelope.json", {
        "start": start, "end": trial.utc(), "wall_seconds": time.perf_counter() - wall,
        "cpu_seconds": time.process_time() - cpu, "cpu_cap": 180, "period": 50, "ones": 23,
        "regenerate": "python3 -B scripts/work/W436/envelope.py",
        "protocol_sha256": trial.digest(protocol.encode("utf-8")), "code": trial.pin(Path(__file__).resolve()),
        "qualification": qualification, "eye": eye, "eye_summary": summarize(eye), "nulls": nulls,
    })


if __name__ == "__main__":
    main()
