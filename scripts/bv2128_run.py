"""Qualify and screen the recorded Noita Eye opening bank under two variants."""
from argparse import ArgumentParser
from collections import Counter
import csv
from itertools import pairwise
import json
import os
from time import process_time

from bv2128_plants import PLANS, known_sheets, plant, sources
from bv2128_pool import packet, pool
from bv2128_protocol import (
    CAP, CAPPED, CONSISTENT, FRAMETEST, FREEZE, OUT, ORDER, PARENT, RANGES,
    REFUTED, ROOT, SEED, TOTAL, awake, begin, check, check_freeze, checkpoint,
    environment, pin, read, verified, verify_parent, write,
)
from bv2128_toys import audit as audit_toys
from eb2125_protocol import bank
from rc2124_protocol import audit_imports

CHUNK = 250
WRONG_PER_PLANT = 200
MIN_WRONG_REFUTED = 395
FIRST_SAMPLE = 500
MAX_FIRST_SURVIVORS = 50


def stage0(archive, stop):
    assert read(OUT / "STAGE0_BASE.json")["status"] == "PASS"
    _, geometry = bank()
    rows, summary = audit_toys(archive, stop)
    write(OUT / "VARIANT_TOYS.json", rows)
    known = known_sheets(geometry, stop)
    for variant, group in summary.items():
        group["status"] = ("PASS" if group["matches"] == group["tested"] and group["tested"] >= 8
                           and known[variant]["roundtrip_characters"] == 1027 else "DROP")
    checkpoint("STAGE0", status="COMPLETE", base_replay=pin(OUT / "STAGE0_BASE.json"),
               toys=pin(OUT / "VARIANT_TOYS.json"), variants=summary, known_key=known,
               pinned_archive_imports=audit_imports(archive))


def freeze_plan(archive, stop):
    check(stop)
    assert not FREEZE.exists()
    books, forms = sources()
    stage0_receipt = read(OUT / "STAGE0.json")
    benchmark_ids = {
        *(b["id"] for b in read(PARENT.with_name("rangecheck_2124_20261130") /
                               "PILOT_SHEETS.json")["books"].values()),
        *(b["number"] for b in read(PARENT / "FREEZE.json")["positive_control"]["books"].values()),
        *(b["number"] for b in read(PARENT.with_name("opentree_2126_20261130") /
                                   "FREEZE.json")["books"].values()),
    }
    assert not benchmark_ids.intersection(b["number"] for b in books.values())
    variants = {k: dict(ranges=ranges, strip_first_glyph=k != "V2") for k, ranges in RANGES.items()}
    stale = [k for k, v in stage0_receipt["variants"].items() if v["status"] != "PASS"]
    frame_receipt = FRAMETEST / "STAGE0.json"
    eye_source = next(p for p in read(frame_receipt)["puzzle_hash_only"]
                      if p["path"] == "data/derived/trigrams.csv")
    write(FREEZE, dict(
        variants=variants, dropped_after_stage0=stale,
        scripts=[pin(p) for p in sorted((ROOT / "scripts").glob("bv2128_*.py"))],
        baselines=[pin(p) for p in (OUT / "STAGE0.json", PARENT / "FREEZE.json",
                                   frame_receipt, ROOT / "notes/FRAMETEST_20261130.md",
                                   OUT / "VARIANTS.diff")],
        eye_source=eye_source, order=pin(ORDER), bank_size=TOTAL, crib_cells_per_body=30,
        prior_glyph_knowledge="Step 2105 published nine distinct raw initials and a shared next "
                             "glyph. Steps 2116 and 2125 published reading order and shared forks.",
        unexamined="Union of the 4-7 and 17-24 range verdicts on all 8,240 entries. The V2 "
                   "fixed-reset clock-zero partition is tested only if its exact-bank plants pass.",
        plan=PLANS, seed=SEED, books=books, forms=forms, prior_book_numbers=sorted(benchmark_ids),
        candidate_draw="Uniform within the same 980 English/Finnish source banks as 2125",
        wrong_cribs="First 200 frozen ordinals per sheet, excluding the drawn bank ID",
        frame_inside_diagnostic="If exact bank planting at raw clock zero is impossible, "
                                "place the bank at 1-30 for diagnostic practice only. Run "
                                "its actual 0-29 synthetic crib and the unchanged bank at 0-29.",
        cpu_cap_s=CAP, workers=1, min_wrong_refuted=MIN_WRONG_REFUTED,
        required_exact_bank_plants=2, checkpoint_every=CHUNK, first_sample=FIRST_SAMPLE,
        max_first_sample_survivors=MAX_FIRST_SURVIVORS, deadline_awake=stop,
    ))
    checkpoint("FROZEN", status="FROZEN_BEFORE_BANK_DRAWS", freeze=pin(FREEZE),
               pinned_archive_imports=audit_imports(archive))


def stage1(archive, stop):
    freeze = check_freeze()
    cards, geometry = bank()
    order = read(ORDER)
    common_initial = sum(len({line[0] for line in row["pattern"]}) == 1 for row in cards)
    assert common_initial == TOTAL
    receipts, outcomes = {}, {}
    journal = OUT / "STAGE1_CALLS.jsonl"
    with journal.open("x") as stream:
        for variant, recipes in PLANS.items():
            check(stop)
            if variant in freeze["dropped_after_stage0"]:
                outcomes[variant] = dict(status="DROPPED_AFTER_STAGE0")
                continue
            jobs = []
            for recipe in recipes:
                label = recipe[0]
                glyphs, actual_crib, receipt = plant(variant, recipe, cards, geometry, freeze, stop)
                receipts[label] = receipt
                index = receipt["bank_index"]
                tests = [("true", index, actual_crib)]
                if variant == "V2":
                    tests.append(("drawn_but_misaligned", index, cards[index]["pattern"]))
                wrong = [i for i in order if i != index][:WRONG_PER_PLANT]
                assert len(wrong) == WRONG_PER_PLANT
                tests.extend(("wrong", i, cards[i]["pattern"]) for i in wrong)
                for kind, i, pattern in tests:
                    info = dict(variant=variant, sheet=label, kind=kind, bank_index=i)
                    jobs.append((info, packet(glyphs, pattern, variant)))
            rows = []
            with pool(archive, f"control-{variant}") as workers:
                for row in workers.run(jobs, stop):
                    rows.append(row)
                    stream.write(json.dumps(row, separators=(",", ":")) + "\n")
                    stream.flush()
            check(stop)
            assert len(rows) == len(jobs)
            true = [row for row in rows if row["kind"] == "true"]
            wrong = [row for row in rows if row["kind"] == "wrong"]
            wrong_refuted = sum(row["status"] == REFUTED for row in wrong)
            valid = sum(row["status"] in (CAPPED, CONSISTENT) for row in true)
            exact_count = sum(receipts[recipe[0]]["exact_original_bank_at_clock_zero"]
                              for recipe in recipes)
            misaligned = [row for row in rows if row["kind"] == "drawn_but_misaligned"]
            status = "PASS" if exact_count == valid == 2 and wrong_refuted >= MIN_WRONG_REFUTED else "FAIL"
            if variant == "V2":
                assert len(misaligned) == 2 and all(row["reason"] == "Clock-zero equality partition"
                                                    for row in misaligned)
                status = "NO_EXACT_BANK_PLANT_AT_CLOCK_ZERO"
            outcomes[variant] = dict(
                status=status, true=true, true_survived=valid, exact_bank_positives=exact_count,
                wrong_trials=len(wrong), wrong_refuted=wrong_refuted,
                wrong_reasons=dict(Counter(row.get("reason") for row in wrong if row["status"] == REFUTED)),
                misaligned_draws=misaligned, worker_cpu_s=sum(row["cpu_s"] for row in rows),
                resources=workers.stats(),
            )
            checkpoint(f"STAGE1_{variant}", **outcomes[variant])
    write(OUT / "PLANTS.json", receipts)
    checkpoint("STAGE1", status="COMPLETE", variants=outcomes, freeze=pin(FREEZE),
               calls=pin(journal), plants=pin(OUT / "PLANTS.json"),
               bank_start_partition=dict(entries=TOTAL, all_nine_tokens_equal=common_initial))


def load_eyes(source_pin, geometry):
    from hi1827_model import FIRST, NAMES
    from rc2124_run import audit_sheet
    from cd2089_banks import tree_ok

    source = ROOT / source_pin["path"]
    bins = {name: [] for name in NAMES}
    assert verified(source_pin) == source
    with source.open(newline="") as stream:
        for row in csv.DictReader(stream):
            body = bins[row["message"]]
            glyph = int(row["value"])
            assert len(body) == int(row["index"]) and glyph == int(row["digits_base5"], 5)
            body.append(glyph)
    rows = list(bins.values())
    assert tuple(row[0] for row in rows) == FIRST and len(set(FIRST)) == 9
    assert all(a != b for row in rows for a, b in pairwise(row))
    bodies = [row[1:] for row in rows]
    audit_sheet(bodies, geometry)
    assert tree_ok(bodies, geometry)
    return rows, bodies


def size_status(row, variant):
    allowed = [str(k) for a, b in RANGES[variant] for k in range(a, b + 1)]
    if row["status"] == CAPPED:
        return dict.fromkeys(allowed, "UNRESOLVED_CPU_CAP")
    labels = dict.fromkeys(allowed, "UNRESOLVED")
    for interval, verdict in row["ranges"].items():
        lower, upper = map(int, interval.split("-"))
        if verdict["status"] == REFUTED:
            labels.update(dict.fromkeys(map(str, range(lower, upper + 1)), "REFUTED"))
    labels[str(row["consistent_size"])] = "CONSISTENT"
    return labels


def screen_variant(variant, glyphs, cards, order, archive, freeze, stop):
    start = awake()
    journal = OUT / f"EYE_{variant}_CALLS.jsonl"
    survivor_path = OUT / f"EYE_{variant}_SURVIVORS.json"
    counts, reasons, range_reasons = Counter(), Counter(), Counter()
    survivors, screened, cpu, status = [], 0, 0.0, "RUNNING"
    first_sample_survivors = 0

    def progress():
        write(survivor_path, survivors)
        return checkpoint(f"EYE_{variant}_CHECKPOINT", status=status, screened=screened,
                          total=TOTAL, counts=dict(counts), refuted=counts[REFUTED],
                          survivors=len(survivors), first500_observed=min(screened, FIRST_SAMPLE),
                          first500_survivors=first_sample_survivors, refutation_reasons=dict(reasons),
                          refutation_reasons_by_range=dict(range_reasons),
                          worker_cpu_s=cpu, elapsed_awake_s=awake() - start, freeze=pin(FREEZE),
                          eye_source=freeze["eye_source"], order=freeze["order"],
                          journal=pin(journal), survivor_list=pin(survivor_path),
                          resources=workers.stats())

    with pool(archive, f"eye-{variant}") as workers, journal.open("x") as stream:
        for first in range(0, TOTAL, CHUNK):
            last = min(first + CHUNK, TOTAL)
            jobs = [(dict(ordinal=i), packet(glyphs, cards[order[i]]["pattern"], variant))
                    for i in range(first, last)]
            for row in workers.run(jobs, stop):
                i, outcome = row["ordinal"], row["status"]
                assert i == screened
                screened += 1
                cpu += row["cpu_s"]
                counts[outcome] += 1
                if outcome == REFUTED:
                    detail = row["reason"]
                    reasons[detail] += 1
                    for interval, verdict in row.get("ranges", {}).items():
                        range_reasons[f"{interval}: {verdict['reason']}"] += 1
                else:
                    detail = size_status(row, variant)
                    card = cards[order[i]]
                    survivors.append(dict(bank=card["bank"], id=card["id"],
                                          frame="inside" if variant == "V2" else "stripped",
                                          by_size=detail))
                    first_sample_survivors += i < FIRST_SAMPLE
                stream.write(json.dumps([i, outcome, round(row["cpu_s"], 7), detail],
                                        separators=(",", ":")) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
            if screened < last:
                status = "TIME_LIMIT"
            elif last == FIRST_SAMPLE and first_sample_survivors > MAX_FIRST_SURVIVORS:
                status = "STOP_RATE"
            elif last == TOTAL:
                status = "FULL_BANK"
            result = progress()
            if screened == FIRST_SAMPLE:
                write(OUT / f"EYE_{variant}_FIRST500.json", result)
            if status != "RUNNING":
                break
    return result


def stage2(archive, stop):
    freeze = check_freeze()
    controls = read(OUT / "STAGE1.json")
    assert controls["freeze"] == pin(FREEZE)
    verified(controls["calls"])
    verified(controls["plants"])
    cards, geometry = bank()
    order = read(ORDER)
    results = {}
    eyes = None
    for variant in ("V1", "V2"):
        check(stop)
        control = controls["variants"][variant]
        if control["status"] != "PASS":
            results[variant] = dict(status="EYE_GATE_CLOSED", stage1_status=control["status"],
                                    screened=0, survivors=None, worker_cpu_s=0)
            continue
        assert control["true_survived"] == control["exact_bank_positives"] == 2
        assert control["wrong_trials"] == 400 and control["wrong_refuted"] >= MIN_WRONG_REFUTED
        if eyes is None:
            eyes = load_eyes(freeze["eye_source"], geometry)
        frame = freeze["variants"][variant]["strip_first_glyph"]
        result = screen_variant(variant, eyes[int(frame)], cards, order, archive, freeze, stop)
        results[variant] = {k: result[k] for k in ("status", "screened", "refuted", "survivors",
                                                  "worker_cpu_s", "first500_survivors")}
        results[variant]["checkpoint"] = pin(OUT / f"EYE_{variant}_CHECKPOINT.json")
    checkpoint("STAGE2", status="COMPLETE", variants=results, controls=pin(OUT / "STAGE1.json"),
               eye_read=eyes is not None, keys_fit=0, reader_calls=0, language_scores=0,
               controller_cpu_s=process_time())


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("0", "1", "2"))
    stage = parser.parse_args().stage
    environment()
    stop = begin(f"STAGE{stage}")
    try:
        archive = verify_parent()
        if stage == "0":
            stage0(archive, stop)
        elif stage == "1":
            freeze_plan(archive, stop)
            stage1(archive, stop)
        else:
            stage2(archive, stop)
    except (Exception, KeyboardInterrupt) as error:
        checkpoint(f"STAGE{stage}_ERROR", status="STOPPED", error=f"{type(error).__name__}: {error}")
        raise


if __name__ == "__main__":
    main()
