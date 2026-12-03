#!/usr/bin/env python3
"""Verify which close wrong cribs remain possible as the horizon grows."""

import argparse
import time
from collections import Counter

import force
import model
import near_edit
import oracle
from run import BULK, ROOT, codes, file_pin, load, save, verified_menu


WORK = BULK / "wrong_extension"
CAP = 330
HORIZONS = (32, 40, 64, "full")


def counter_by_family():
    return {family: Counter() for family in near_edit.FAMILIES}


def independent_frontier(cribs, wire, menu, editable, began):
    results = {i: [] for i in editable}
    for index, schedule in enumerate(menu):
        if index % 256 == 0 and time.process_time() - began >= CAP:
            raise TimeoutError("Wrong-extension menu budget exhausted")
        # E1/W1/E2 have identical complete 24-cell openings and no
        # editable cells in this follow-up.
        if oracle.scan([cribs[0]], [wire[0]], schedule, model.SIZE)[0] is not None:
            continue
        bad = [
            i for i in editable
            if oracle.scan([cribs[i]], [wire[i]], schedule, model.SIZE)[0] is not None
        ]
        if len(bad) > 1:
            continue
        for i in bad or editable:
            keep = [j for j in range(len(cribs)) if j != i]
            remaining = [cribs[j] for j in keep], [wire[j] for j in keep]
            if oracle.scan(*remaining, schedule, model.SIZE)[0] is None:
                results[i].append(index)
    return results


def glyph_phase():
    began = time.process_time()
    prefix = BULK / "forcing/prefix.sealed.json.gz"
    next_cipher = BULK / "forcing/next-cipher.json.gz"
    parents, holds = load(prefix), load(next_cipher)
    past = {row["seed"]: row for row in load(ROOT / "results/work/W122/near_edit.json")["counts"]}
    original = {row["seed"]: row["survivors_without_body"] for row in load(BULK / "leave-one-out.json.gz")}
    menus = {inventory: verified_menu(inventory) for inventory in model.SEEDS}
    records = []
    for packet, withheld in zip(parents, holds):
        seed, inventory = packet["seed"], packet["inventory"]
        assert seed == withheld["seed"]
        cribs, wire = packet["cribs"], packet["prefix_cipher"]
        alphabet = model.ALPHABETS[inventory]
        text = ["".join(alphabet[p] for p in row) for row in cribs]
        alphabet_size = len(alphabet)
        menu = menus[inventory]
        editable = [i for i, fork in enumerate(model.FORKS) if fork + 1 < model.CRIB]
        frontiers = independent_frontier(cribs, wire, menu, editable, began)
        saved = past[seed]
        for body, frontier in frontiers.items():
            assert len(frontier) == saved["frontier_sizes"][body]
            if seed in original:
                assert frontier == original[seed][body]
        observed = counter_by_family()
        successes = []
        for body in editable:
            for family, edits in near_edit.menu_edits(text, cribs, alphabet_size, body):
                if time.process_time() - began >= CAP:
                    raise TimeoutError("Wrong-extension glyph phase exhausted the CPU cap")
                changed = cribs.copy()
                changed[body] = changed[body].copy()
                for i, p in edits.items():
                    changed[body][i] = p
                candidates = []
                for index in frontiers[body]:
                    schedule = menu[index]
                    conflict, bindings = oracle.scan(changed, wire, schedule, model.SIZE)
                    if conflict is not None:
                        continue
                    status, _, learned, rounds = force.verified(
                        changed, withheld["cipher"], schedule, bindings, model.SIZE, alphabet_size
                    )
                    candidates.append({
                        "index": index, "status": status, "learned": learned,
                        "rounds": rounds,
                    })
                if candidates:
                    observed[family]["variants_at_24"] += 1
                    observed[family]["settings_at_24"] += len(candidates)
                    possible = [p for p in candidates if p["status"] in ("stalled", "complete")]
                    observed[family]["variants_glyph_only_32"] += bool(possible)
                    observed[family]["settings_glyph_only_32"] += len(possible)
                    successes.append({"body": body, "edit": edits, "family": family, "candidates": candidates})
        for family, totals in observed.items():
            assert totals["variants_at_24"] == saved["counts"][family].get("cribs_with_survivor", 0)
            assert totals["settings_at_24"] == saved["counts"][family].get("surviving_schedule_count", 0)
        records.append({
            "seed": seed, "inventory": inventory, "cohort": saved["cohort"], "counts": observed,
            "surviving_24": successes, "verified_frontier_sizes": {i: len(x) for i, x in frontiers.items()},
        })
        print(seed, {family: row["variants_glyph_only_32"] for family, row in observed.items()}, flush=True)
    WORK.mkdir(exist_ok=True)
    save(WORK / "glyph-verdicts.sealed.json.gz", records)
    save(WORK / "glyph.receipt.json", {
        "verdicts": file_pin(WORK / "glyph-verdicts.sealed.json.gz"),
        "prefix": file_pin(prefix), "next_cipher": file_pin(next_cipher),
        "cpu_seconds": time.process_time() - began,
    })


def revealed_phase():
    began = time.process_time()
    receipt = load(WORK / "glyph.receipt.json")
    verdicts = WORK / "glyph-verdicts.sealed.json.gz"
    assert receipt["verdicts"] == file_pin(verdicts)
    truths = load(BULK / "answers.json.gz")
    truths.extend(answer for _, _, answer in load(near_edit.FRESH))
    menus = {inventory: verified_menu(inventory) for inventory in model.SEEDS}
    results, examples = [], {}
    for record, truth in zip(load(verdicts), truths):
        seed, inventory = record["seed"], record["inventory"]
        assert seed == truth["seed"]
        alphabet = model.ALPHABETS[inventory]
        bodies = codes(truth["bodies"], inventory)
        baseline = {}
        scores = {family: Counter(existing) for family, existing in record["counts"].items()}
        schedule_checks = 0
        for attempt in record["surviving_24"]:
            if time.process_time() - began + receipt["cpu_seconds"] >= CAP:
                raise TimeoutError("Wrong-extension revealed phase exhausted the CPU cap")
            family, body = attempt["family"], attempt["body"]
            edits = {int(i): p for i, p in attempt["edit"].items()}
            altered = bodies.copy()
            altered[body] = altered[body].copy()
            for i, p in edits.items():
                altered[body][i] = p
            alive = Counter()
            for candidate in attempt["candidates"]:
                index = candidate["index"]
                schedule = menus[inventory][index]
                if index not in baseline:
                    baseline[index] = [near_edit.full_track(row, schedule) for row in bodies]
                original = baseline[index]
                traces = [t for t, _ in original]
                traces[body] = near_edit.transport(*original[body], edits, schedule)
                for horizon in HORIZONS:
                    cutoff = max(model.LENGTHS) if horizon == "full" else horizon
                    wire = [x[:cutoff] for x in truth["cipher"]]
                    words = [x[:cutoff] for x in altered]
                    exact = oracle.scan(words, wire, schedule, model.SIZE)
                    assert exact == near_edit.trace_certificate([x[:cutoff] for x in traces], wire)
                    schedule_checks += 1
                    conflict, bindings = exact
                    if conflict is not None:
                        continue
                    assert candidate["status"] in ("stalled", "complete")
                    alive[horizon] += 1
                    key = f'{record["cohort"]}/{family}/{horizon}'
                    if key not in examples:
                        examples[key] = {
                            "seed": seed, "schedule": schedule, "body": model.NAMES[body],
                            "changes": {i + 1: [alphabet[bodies[body][i]], alphabet[p]] for i, p in edits.items()},
                            "initial_slot_bindings": bindings,
                        }
            for horizon in HORIZONS:
                scores[family][f"variants_exact_{horizon}"] += bool(alive[horizon])
                scores[family][f"settings_exact_{horizon}"] += alive[horizon]
        results.append({
            "seed": seed, "cohort": record["cohort"], "inventory": inventory,
            "counts": scores, "longer_schedule_checks": schedule_checks,
            "verified_frontier_sizes": record["verified_frontier_sizes"],
        })
    save(ROOT / "results/work/W122/wrong_extension.json", {
        "packets": results, "examples": examples, "oracle_horizons": HORIZONS,
        "glyph_seal": receipt, "revealed_cpu_seconds": time.process_time() - began,
        "code": file_pin(ROOT / "scripts/work/W122/wrong_extension.py"),
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("glyph", "revealed"))
    stage = parser.parse_args().stage
    {"glyph": glyph_phase, "revealed": revealed_phase}[stage]()
