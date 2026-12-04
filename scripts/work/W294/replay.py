#!/usr/bin/env python3
"""Recheck sealed common-reset witnesses by inverse rank and physical replay."""

import time
from collections import Counter

from solver import BANK, BULK, RESULT, engine, oracle
from fixtures import ALPHABET, HORIZONS, LENGTHS, READERS, SIZE, WIDTH, menu
from run import file_pin, load, save


def decode(wire, deck, setting):
    a, b, depth = setting
    inverse = pow(a, -1, SIZE)
    state, plaintext = deck.copy(), []
    for glyph in wire:
        rank = state.index(glyph)
        p = ((rank - b) * inverse) % SIZE
        assert p < READERS
        plaintext.append(p)
        state.insert(depth, state.pop(rank))
    return plaintext


def audit_forecast(summary, first, held, bank, counts):
    complete = [a + b for a, b in zip(first, held)]
    all_votes = []
    for record in summary["memberships"]:
        counts["schedule_memberships"] += 1
        if record["state"] == "infeasible":
            stats = record["stats"]
            assert stats.get("inherited_exclusions", 0) or stats.get("double_exhaustions", 0)
            counts["checked_exclusion_receipts"] += 1
            continue
        rows = record.get("rows", [[None] * len(row) for row in held])
        all_votes.append(rows)
        if record["state"] != "feasible":
            continue
        reference = record["physical_witness"]
        keys = [reference["deck"], *record.get("alternative_decks", ())]
        crib, setting = bank[record["member"]], menu()[record["schedule_index"]]
        for i, deck in enumerate(keys):
            assert sorted(deck) == list(range(SIZE))
            decoded = [decode(wire, deck, setting) for wire in complete]
            assert all(row[:WIDTH] == list(head) for row, head in zip(decoded, crib))
            tail = [row[WIDTH:] for row in decoded]
            a, b, d = setting
            mirror = SIZE - a, SIZE - 1 - b, SIZE - 1 - d
            assert [oracle.trace(row, deck[::-1], mirror)[0] for row in decoded] == complete
            if i == 0:
                assert tail == reference["plaintext"]
                counts["full_baseline_deck_checks"] += 1
            else:
                assert tail != reference["plaintext"]
                counts["alternative_deck_checks"] += 1
            assert all(p is None or p == q for a, b in zip(rows, tail) for p, q in zip(a, b))
            counts["continuation_cells_physically_decoded"] += sum(map(len, complete))
    has_witness = any(r["state"] == "feasible" for r in summary["memberships"])
    for panel, row in enumerate(summary["forecast"]):
        for cell, p in enumerate(row):
            values = {votes[panel][cell] for votes in all_votes}
            result = next(iter(values)) if has_witness and len(values) == 1 else None
            assert p == result
            counts["bank_forecast_cells_checked"] += p is not None


def source_replay(answers, prefix, held, counts, windows):
    for arm, plant in answers.items():
        if "bodies" not in plant:
            continue
        code = engine.encode(plant["bodies"], ALPHABET)
        setting = tuple(plant["schedule"])
        variants = [arm, "clone"] if arm == "present" else [arm]
        for name in variants:
            for panel, (row, glyphs) in enumerate(zip(code, plant["clone" if name == "clone" else "wire"])):
                deck = plant["deck"]
                if name == "clone":
                    rename = plant["maps"][panel]
                    deck = [rename[g] for g in deck]
                assert oracle.trace(row, deck, setting)[0] == glyphs
                assert glyphs[:WIDTH] == prefix["wires"][name][panel]
                assert glyphs[WIDTH:HORIZONS[-1]] == held[name][panel]
                counts["planted_cells_physically_replayed"] += len(row)
        coordinate_vector = tuple((origin[0], origin[1], LENGTHS[p] - WIDTH)
                                  for p in range(len(LENGTHS)) for origin in (plant["suffix_origins"][str(p)],))
        windows[arm].append(coordinate_vector)


def main():
    began = time.process_time()
    bank = [engine.encode(row["opening"], ALPHABET) for row in load(BANK)["entries"]]
    counts, windows, pins, training = Counter(), {"present": [], "absent": []}, {}, {}
    training = {}
    for cohort, seeds in (("fresh", range(294010, 294034)), ("split_fresh", range(294210, 294234))):
        receipt = RESULT / f"{cohort}_batch.json"
        pins[cohort] = file_pin(receipt)
        base = BULK / cohort
        indices = load(base / "indices.private.json")["indices"]
        counts_by_arm = {arm: {mode: Counter() for mode in engine.MODES} for arm in ("present", "absent", "clone")}
        for seed, index in zip(seeds, indices):
            path = base / "batch" / f"ticket-{seed}"
            if not (path / "prepare.time.json").exists():
                continue
            first = load(path / "prefix.json.gz")
            full_held = load(path / "hold.json.gz")
            source_replay(load(path / "answers.private.json.gz"), first, full_held, counts, windows)
            counts[f"{cohort}_prepared_tickets_replayed"] += 1
            if (path / "fit.time.json").exists():
                fitted = load(path / "fit.sealed.json.gz")
                assert fitted["prefix"] == file_pin(path / "prefix.json.gz")
                for arm, modes in fitted["fits"].items():
                    for mode, possible in modes.items():
                        members = [member for member, settings in enumerate(possible) if settings]
                        expected = index if arm != "absent" else None
                        category = ("empty" if not members else "multiple" if len(members) > 1
                                    else "sole_true" if members[0] == expected else "sole_wrong")
                        counts_by_arm[arm][mode][category] += 1
            if not (path / "score.time.json").exists():
                continue
            seal = load(path / "forecast.sealed.json.gz")
            assert seal["hold"] == file_pin(path / "hold.json.gz") and seal["fit"] == file_pin(path / "fit.sealed.json.gz")
            for arm, stages in seal["results"].items():
                for horizon, rows in stages.items():
                    held = [row[:int(horizon) - WIDTH] for row in full_held[arm]]
                    audit_forecast(rows["shared"], first["wires"][arm], held, bank, counts)
            counts[f"{cohort}_scored_tickets"] += 1
        training[cohort] = counts_by_arm
    stress = load(RESULT / "late_openers.json")
    pins["stress"] = file_pin(RESULT / "late_openers.json")
    for row in stress["rows"]:
        path = BULK / "stress" / f"ticket-{row['seed']}"
        complete_tail = load(path / "tail.json.gz")
        first = load(path / "prefix.json.gz")["wire"]
        for stage, horizon in (("64", 64), ("full", max(LENGTHS))):
            if not (path / f"{stage}.time.json").exists():
                continue
            seal = path / f"{stage}.sealed.json.gz"
            assert file_pin(seal) == row["horizons"][stage]["seal"]
            audit_forecast(load(seal)["result"], first, [part[:horizon - WIDTH] for part in complete_tail], bank, counts)
            counts["stress_horizon_seals"] += 1
    usage = {}
    for arm, vectors in windows.items():
        exact = Counter(window for vector in vectors for window in vector)
        usage[arm] = {"unique_full_window_vectors": len(set(vectors)), "full_window_vectors": len(vectors),
                      "individual_window_draws": sum(exact.values()), "distinct_individual_windows": len(exact)}
    save(RESULT / "replay.json", {"counts": counts, "source_windows": usage, "input_pins": pins, "training": training,
                                  "cpu_seconds": time.process_time() - began})


if __name__ == "__main__":
    main()
