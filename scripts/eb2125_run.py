"""Freeze the full crib order, validate it on two plants, and screen the Eye bank."""

from argparse import ArgumentParser
from collections import Counter
import json
import os
import signal
from statistics import mean
from time import process_time

from eb2125_plants import SOURCE_BANKS, form_specs, plant, sources
from eb2125_pool import packet, pool, size_status
from eb2125_protocol import (
    CAP, CHUNK, CAPPED, CONSISTENT, EYE, FREEZE, LANE1, MEMORY, OUT, OUTCOMES, PLANT_SEED,
    PREVIOUS, REFUTED, ROOT, SEED, SIZES, TOTAL, WORKERS, audit_imports, awake, bank, check,
    checkpoint, deadlines, environment, free_disk, frozen_order, pin, read, utc, verified,
    verify_archive, write,
)

ORDER = OUT / "BANK_ORDER.json"
JOURNAL = OUT / "EYE_CALLS.jsonl"
PROGRESS = OUT / "EYE_CHECKPOINT.json"
SURVIVORS = OUT / "EYE_SURVIVORS.json"


def freeze_bank(archive, deadline):
    check(deadline)
    stage0 = read(OUT / "STAGE0.json")
    assert stage0["status"] == "PASS"
    checkpoint("FREEZE_START", status="RUNNING", deadline_awake=deadline, free_bytes=free_disk())
    started = process_time()
    bank()
    audit_imports(archive)
    books = sources()
    forms = form_specs()
    for spec in forms.values():
        verified(spec, LANE1)
    write(ORDER, frozen_order())
    hard, stop = deadlines()
    write(FREEZE, dict(
        step=2125, utc=utc(), parent_freeze=pin(PREVIOUS / "FREEZE.json"),
        stage0=pin(OUT / "STAGE0.json"), archive=pin(PREVIOUS / "IMPORTED.json"),
        sampler=pin(PREVIOUS / "SAMPLER.json"), order=pin(ORDER), order_seed=SEED,
        bank_size=TOTAL, depth_per_body=30,
        eye_input=EYE, eye_order="published order, strip the first glyph of each body",
        model="tg2103-v1 all-size range decision", sizes=SIZES, workers=WORKERS,
        cpu_cap_per_crib_s=CAP, private_memory_cap_per_worker_bytes=MEMORY,
        batch=stage0["use_batch"], per_size_statuses=dict(
            capped="all sizes unresolved because the all-size call capped",
            consistent="one certified size if available; other sizes unresolved"),
        outcomes={REFUTED: "all sizes 8–16 proved impossible within cap",
                  CAPPED: "the all-size call hit its CPU cap",
                  CONSISTENT: "the all-size formula certified a consistent assignment"},
        positive_control=dict(seed=PLANT_SEED, books=books, forms=forms, source_banks=SOURCE_BANKS,
                              draw="one uniform entry from each declared source bank; one uniform size 8–16 per entry",
                              suffix="nine independent continuous windows from the middle half of each public book",
                              wrong_cribs_per_plant=200, wrong_order="first 200 in frozen order excluding truth",
                              pass_rule="both true cribs must survive; >4 wrong survivors warns but permits Eye screen"),
        eye_stop_rule=dict(checkpoint_every=CHUNK, first_sample=500, stop_if_survivors_gt=50,
                           deadline_awake=stop, hard_deadline_awake=hard, closeout_reserve_s=2400),
        harness=[pin(path) for path in sorted((ROOT / "scripts").glob("eb2125_*.py"))],
    ))
    checkpoint("FROZEN", status="FROZEN_BEFORE_PLANTS_AND_EYE", freeze=pin(FREEZE),
               cpu_s=round(process_time()-started, 6))


def verified_freeze():
    freeze = read(FREEZE)
    assert freeze["batch"] == read(OUT / "STAGE0.json")["use_batch"]
    assert freeze["workers"] == WORKERS and freeze["cpu_cap_per_crib_s"] == CAP
    for spec in (freeze["order"], freeze["parent_freeze"], freeze["sampler"],
                 freeze["stage0"], freeze["archive"], *freeze["harness"]):
        verified(spec)
    order = read(ORDER)
    assert order == frozen_order()
    return freeze, order


def summarize(rows):
    counts = Counter(row["status"] for row in rows)
    refuted_cpu = [row["cpu_s"] for row in rows if row["status"] == REFUTED]
    return dict(counts=dict(counts), count=len(rows), cpu_s=sum(row["cpu_s"] for row in rows),
                refuted_cpu_mean_s=mean(refuted_cpu) if refuted_cpu else None)


def control(archive, deadline):
    check(deadline)
    checkpoint("STAGE1_START", status="RUNNING", deadline_awake=deadline, free_bytes=free_disk())
    started = awake()
    freeze, order = verified_freeze()
    cards, geometry = bank()
    jobs, true_jobs, controls = [], [], {}
    for lang in SOURCE_BANKS:
        glyphs, receipt = plant(lang, cards, geometry, freeze, deadline)
        controls[lang] = receipt
        truth = receipt["bank_index"]
        wrong = [index for index in order if index != truth][:200]
        for index in [truth, *wrong]:
            info = dict(sheet=lang, bank_index=index, planted=index == truth)
            job = info, packet(glyphs, cards[index]["pattern"])
            (true_jobs if index == truth else jobs).append(job)
    assert len(true_jobs) == 2 and len(jobs) == 400
    write(OUT / "PLANTS.json", controls)
    assert audit_imports(archive)
    rows = []
    path = OUT / "STAGE1_CALLS.jsonl"
    with pool(archive, "control", freeze["batch"]) as workers, path.open("x") as stream:
        for job_group in (true_jobs, jobs):
            for row in workers.run(job_group, deadline):
                if row["status"] != REFUTED:
                    row["by_size"] = size_status(row)
                rows.append(row)
                stream.write(json.dumps(row, separators=(",", ":")) + "\n")
                stream.flush()
            if job_group is true_jobs and (len(rows) != 2 or any(row["status"] == REFUTED for row in rows)):
                break
    truth = [row for row in rows if row["planted"]]
    wrong_rows = [row for row in rows if not row["planted"]]
    total = summarize(rows)
    wrong_survivors = sum(row["status"] != REFUTED for row in wrong_rows)
    result = "TIME_LIMIT"
    if any(row["status"] == REFUTED for row in truth):
        result = "PLANTED_REFUTED"
    elif len(rows) == 402:
        result = "PASS" if wrong_survivors <= 4 else "PASS_WITH_BASE_RATE_WARNING"
    checkpoint("STAGE1", status=result, freeze=pin(FREEZE), planted=truth,
               wrong_trials=len(wrong_rows), wrong_survivors=wrong_survivors,
               wrong_survival_rate=wrong_survivors/len(wrong_rows) if wrong_rows else None,
               by_sheet={lang: summarize([row for row in rows if row["sheet"] == lang])
                         for lang in controls}, total=total, elapsed_awake_s=awake()-started,
               controls=pin(OUT / "PLANTS.json"), calls=pin(path), resources=workers.stats())


def eye_rows():
    rows = {}
    if JOURNAL.exists():
        with JOURNAL.open() as stream:
            for line in stream:
                row = json.loads(line)
                index, outcome, cpu, detail = row
                assert 0 <= index < TOTAL and index not in rows and outcome in OUTCOMES and cpu >= 0
                rows[index] = (index, outcome, cpu, detail)
    return rows


def eye_result(rows, eye_source, order, cards, elapsed, status, resources):
    counts = Counter(row[1] for row in rows.values())
    cpu = sum(row[2] for row in rows.values())
    refuted = [row for row in rows.values() if row[1] == REFUTED]
    surviving = [row for _, row in sorted(rows.items()) if row[1] != REFUTED]
    survivors = [dict(id=cards[order[pos]]["id"], bank=cards[order[pos]]["bank"], by_size=detail)
                 for pos, _, _, detail in surviving]
    write(SURVIVORS, survivors)
    first_gap = next((i for i in range(TOTAL) if i not in rows), TOTAL)
    first500 = [rows[i][1] for i in range(500) if i in rows]
    remaining = TOTAL - len(rows)
    projected_cpu = remaining * cpu / len(rows) if rows else None
    efficiency = cpu / elapsed if elapsed else 0
    return checkpoint("EYE_CHECKPOINT", status=status, freeze=pin(FREEZE), eye_source=eye_source,
                      screened=len(rows), total=TOTAL, remaining=remaining, counts=dict(counts),
                      refuted=len(refuted), survivors=len(survivors),
                      refutation_reasons=dict(Counter(row[3] for row in refuted)),
                      first500_observed=len(first500),
                      first500_survivors=sum(o != REFUTED for o in first500),
                      next_ordinal=first_gap, evaluated_after_gap=sorted(i for i in rows if i > first_gap),
                      worker_cpu_s=cpu, batch_elapsed_awake_s=elapsed,
                      mean_refuted_cpu_s=mean(row[2] for row in refuted) if refuted else None,
                      projected_remaining_cpu_s=projected_cpu,
                      projected_remaining_awake_s=projected_cpu/efficiency if efficiency and projected_cpu is not None else None,
                      order=pin(ORDER), journal=pin(JOURNAL), survivor_list=pin(SURVIVORS), resources=resources)


def eye(archive, deadline):
    from rc2124_run import load_eyes

    check(deadline)
    pilot = read(OUT / "STAGE1.json")
    assert pilot["status"] in ("PASS", "PASS_WITH_BASE_RATE_WARNING") and pilot["freeze"] == pin(FREEZE)
    verified(pilot["calls"])
    assert pilot["wrong_trials"] == 400 and len(pilot["planted"]) == 2
    assert all(row["status"] in (CAPPED, CONSISTENT) for row in pilot["planted"])
    freeze, order = verified_freeze()
    cards, geometry = bank()
    rows = eye_rows()
    prior = read(PROGRESS) if PROGRESS.exists() else None
    if prior is not None:
        assert prior["freeze"] == pin(FREEZE)
        assert prior["status"] not in ("FULL_BANK", "STOP_RATE")
    checkpoint("STAGE2_START", status="AUTHORIZED_BY_PRACTICE", deadline_awake=deadline,
               free_bytes=free_disk(), control=pin(OUT / "STAGE1.json"), already_screened=len(rows))
    check(deadline)
    # The published glyph file is first opened here, after the positive control.
    glyphs, eye_source = load_eyes(geometry)
    if prior is not None:
        assert prior["eye_source"] == eye_source
    started = awake()
    previous_elapsed = prior["batch_elapsed_awake_s"] if prior else 0
    assert audit_imports(archive)
    status = "TIME_LIMIT"
    with pool(archive, "eye", freeze["batch"]) as workers, JOURNAL.open("a") as stream:
        for first in range(0, TOTAL, CHUNK):
            last = min(first + CHUNK, TOTAL)
            pending = [pos for pos in range(first, last) if pos not in rows]
            jobs = [(dict(ordinal=pos), packet(glyphs, cards[order[pos]]["pattern"])) for pos in pending]
            for row in workers.run(jobs, deadline):
                pos, outcome = row["ordinal"], row["status"]
                detail = ((row.get("crib_closure") or "SAT proof") if outcome == REFUTED
                          else size_status(row))
                entry = (pos, outcome, round(row["cpu_s"], 6), detail)
                assert pos not in rows
                rows[pos] = entry
                stream.write(json.dumps(entry, separators=(",", ":")) + "\n")
                stream.flush()
            if any(pos not in rows for pos in pending):
                break
            stream.flush()
            os.fsync(stream.fileno())
            if last == 500 and sum(rows[pos][1] != REFUTED for pos in range(500)) > 50:
                status = "STOP_RATE"
                break
            if last == TOTAL:
                status = "FULL_BANK"
                break
            if pending:
                eye_result(rows, eye_source, order, cards, previous_elapsed+awake()-started,
                           "RUNNING", workers.stats())
    final = eye_result(rows, eye_source, order, cards, previous_elapsed+awake()-started,
                       status, workers.stats())
    checkpoint("STAGE2", status=status, checkpoint=pin(PROGRESS), **{
        key: final[key] for key in ("screened", "refuted", "survivors", "worker_cpu_s",
                                    "projected_remaining_cpu_s", "projected_remaining_awake_s")})


def interrupt(signum, _frame):
    raise InterruptedError(f"Received signal {signum}")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "control", "eye", "all"))
    stage = parser.parse_args().stage
    environment()
    signal.signal(signal.SIGTERM, interrupt)
    _, deadline = deadlines()
    try:
        check(deadline)
        archive = verify_archive()
        if stage in ("freeze", "all"):
            assert not FREEZE.exists()
            freeze_bank(archive, deadline)
        if stage in ("control", "all"):
            assert not (OUT / "STAGE1.json").exists()
            control(archive, deadline)
        if stage == "all" and read(OUT / "STAGE1.json")["status"] not in ("PASS", "PASS_WITH_BASE_RATE_WARNING"):
            checkpoint("STAGE2", status="EYE_CLOSED", reason=read(OUT / "STAGE1.json")["status"])
        elif stage in ("eye", "all"):
            eye(archive, deadline)
    except (Exception, KeyboardInterrupt) as exc:
        checkpoint("RUN_ERROR", status="STOPPED", stage=stage, error=f"{type(exc).__name__}: {exc}")
        raise


if __name__ == "__main__":
    main()
