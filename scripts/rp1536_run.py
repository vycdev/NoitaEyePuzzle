"""Run the frozen row census and conditional Noita practice cube search."""
from collections import Counter
import gzip
from hashlib import sha256
from itertools import islice, product
import json
from math import log2, prod
from pathlib import Path

import kn25_1493_grade as grade
from mc1533_common import MINIMUM, TEXTS
from mc1533_run import grade_pool
from rp1536_common import (
    GRADED, HIT, LABELS, MANIFEST, MISSES, NULL, OUT, ROOT, SCRIPTS, WORK,
    awake, batch, checkpoint, compact_timing, job, output, pin, read, remaining, setup, watch, write,
)
from rp1536_strengthen import candidates
from sc1409_sat import SEED

ALPHABET = "abcdefghijklmnopqrstuvwxyz "
CUBE_SECONDS = 300
CUBE_CAP = 36


def census_name(label):
    return f"census-{label}"


def archive_records(name, rows):
    if not rows:
        return None
    path = WORK / "retained" / f"{name}.json.gz"
    path.write_bytes(gzip.compress(json.dumps(rows, separators=(",", ":")).encode(), mtime=0))
    return pin(path.relative_to(ROOT))


def evaluate(spec, records, arms, name):
    grade.c1.ASSETS = WORK / "assets"
    path = Path(spec["packet"]["path"])
    case = grade.parse(path)
    scorer = grade.Model(case) if records else None
    entries, kept = {}, []
    for record in records:
        key = record["witness"]
        flat = grade.replay(case.packet(), key)
        assert grade.c1.verify_key(case, key) == flat
        assert record["text_sha256"] == grade.text_hash(key["plaintext"])
        if flat in entries:
            continue
        entries[flat] = dict(rank=len(entries) + 1, flat=flat, witness=key, engines=["eager"],
                             text_sha256=record["text_sha256"], old4=scorer.score(key["plaintext"], 4),
                             S=scorer.score(key["plaintext"], 5))
        kept.append(record)
    pool = grade.c1.Pool(path, case, list(entries.values()), {})
    result = grade_pool(spec, pool, arms)
    result["certificate_archive"] = archive_records(name, kept)
    return result


def summarize(spec, data):
    ordered = [data["rows"][str(x)] for x in data["letters"]]
    planted = read(spec["answer"]["path"])["T"]
    for x, row in zip(data["letters"], ordered, strict=True):
        assert planted[x] in row["rows"], (x, "Planted row lost after census")
    counts = [dict({k: v for k, v in row.items() if k != "rows"},
                   letter=letter, symbol=ALPHABET[letter] if letter != 26 else "space",
                   prefix_frequency=spec["frequent"][i][1],
                   law_pruned_fraction=1 - row["legal_rows"] / row["law_rows"],
                   incremental_pruned_fraction=1 - row["legal_rows"] / row["native_rows"])
              for i, (letter, row) in enumerate(zip(data["letters"], ordered, strict=True))]
    return dict(product=data["product"], log2_product=log2(data["product"]), rows=counts,
                sweeps=data["sweeps"], prefix_cnf=data["prefix_cnf"], planted_rows_retained=True)


def strengthen(spec, found, deadline):
    before = output(census_name(GRADED))
    data = read(before)

    if deadline - awake() < 80:
        return {"status": "NO_TIME", "final": found}
    test_job = job("hard-clock-check", 20, lambda _: [
        SCRIPTS / "rp1536_strengthen.py", "qualify", output("hard-clock-check")], deadline=deadline)
    timing = batch([test_job], lanes=1)
    assert test_job.name in timing and timing[test_job.name]["returncode"] == 0
    cap = min(deadline - awake() - 8, remaining() - 246)
    task = job("strengthen-hard-clock", cap, lambda began: [
        SCRIPTS / "rp1536_strengthen.py", "run", output("strengthen-hard-clock"), spec["packet"]["path"],
        spec["root"]["path"], before, min(deadline - 9, began + cap - 3), began], deadline=deadline)
    tasks = [task]
    arms, certificates, totals, removed = {}, [], {}, {}
    for x in data["letters"]:
        totals[str(x)] = Counter()
        removed[str(x)] = set()

    def done(task, timing):
        if timing is not None:
            print(task.name, timing["watchdog"], flush=True)

    timings = batch(tasks, done, lanes=1)
    for task in tasks:
        path = output(task.name)
        timing = timings.get(task.name)
        if not timing or not path.is_file():
            arms[task.name] = dict(status="NO_SNAPSHOT", evaluable=False)
            continue
        raw = read(path)
        arms[task.name] = {key: raw[key] for key in ("status", "calls", "counts", "longest_completed_call_seconds",
                                                   "child_stops", "children_reaped", "peak_child_rss_bytes")}
        arms[task.name].update(timing=compact_timing(timing),
                               evaluable=timing["watchdog"] in (None, "time"))
        if not arms[task.name]["evaluable"]:
            continue
        for x, indices in raw["unsat_indices"].items():
            assert not removed[x].intersection(indices)
            removed[x].update(indices)
            totals[x].update(raw["counts"][x])
        certificates.extend(record for record in raw["certificates"]
                            if record["seconds"] <= timing["budget_seconds"] and
                            record["peak_rss_bytes"] < 4 * watch.GIB)
    final_product = 1
    for x, row in data["rows"].items():
        assert len(removed[x]) == totals[x]["UNSAT"]
        row["rows"] = [value for index, value in enumerate(row["rows"]) if index not in removed[x]]
        assert row["rows"]
        row["legal_rows"] = len(row["rows"])
        row["log2"] = log2(row["legal_rows"])
        final_product *= row["legal_rows"]
    data["product"] = final_product
    write(output("strengthened"), data)
    final = summarize(spec, data)
    # Arc-probe diagnostics stay intact. Added SAT no-goods are row-level.
    for row in final["rows"]:
        x = str(row["letter"])
        row["strengthening"] = dict(totals[x], UNTESTED=row["legal_rows"] + len(removed[x]) - sum(totals[x].values()))
        indices = json.dumps(sorted(removed[x]), separators=(",", ":")).encode()
        row["strengthening"]["unsat_indices_sha256"] = sha256(indices).hexdigest()
    certificates.sort(key=lambda row: row["ordinal"])
    return dict(status="COMPLETE" if all(arm["status"] == "COMPLETE" for arm in arms.values()) else "PARTIAL",
                final=final, arms=arms, total_candidates=sum(1 for _ in candidates(read(before))),
                timer_control=read(output("hard-clock-check")),
                grade=evaluate(spec, certificates, arms, "strengthening-certificates"))


def census_stage(specs):
    prior = OUT / "STAGE1_START.json"
    if prior.is_file():
        deadline = read(prior)["deadline_awake_clock"]
    else:
        deadline = awake() + 3600
        checkpoint("STAGE1_START", status="RUNNING", deadline_awake_clock=deadline)
    tasks = []
    for label in LABELS:
        spec = specs[label]
        name = census_name(label)
        tasks.append(job(name, 900, lambda _, name=name, spec=spec: [
            SCRIPTS / "rp1536_probe.py", "census", output(name), spec["packet"]["path"],
            spec["root"]["path"], *(pair[0] for pair in spec["frequent"][:3])], deadline=deadline))
    receipt = OUT / "STAGE1_PROGRESS.json"
    results = read(receipt)["cases"] if receipt.is_file() else {}
    labels_by_name = {census_name(label): label for label in LABELS}

    def done(task, timing):
        label = labels_by_name[task.name]
        if timing is None or not output(task.name).is_file():
            results[label] = dict(status="NO_RESULT", timing=compact_timing(timing) if timing else None)
        else:
            data = read(output(task.name))
            results[label] = dict(status="COMPLETE", timing=compact_timing(timing),
                                  **summarize(specs[label], data))
        checkpoint("STAGE1_PROGRESS", status="RUNNING", cases=results)

    batch((task for task in tasks if labels_by_name[task.name] not in results), done)
    prefix_control = None
    if all(results[x]["status"] == "COMPLETE" for x in (MISSES[0], NULL)):
        prefix_control = read(output(census_name(MISSES[0]))) == read(output(census_name(NULL)))
        assert prefix_control
    primary = results[GRADED]
    if primary["status"] != "COMPLETE":
        checkpoint("STAGE1", status="INCOMPLETE", cases=results, matching_prefix_control=prefix_control)
        return results, None, False, "EN1 census had no result within its limit"
    powered = any(10 * row["legal_rows"] <= 9 * row["law_rows"] for row in primary["rows"])
    added = None
    if powered and primary["product"] > 2**12:
        if not (OUT / "STRENGTHEN_START.json").exists():
            checkpoint("STRENGTHEN_START", status="RUNNING", en1_row_product=primary["product"])
        else:
            checkpoint("STRENGTHEN_RESTART", status="RUNNING", en1_row_product=primary["product"],
                       original_stage_deadline=deadline)
        added = strengthen(specs[GRADED], primary, deadline)
    final = added["final"] if added else primary
    reason = ("pilot pruned fewer than 10% of law rows for every EN1 letter" if not powered else
              "EN1 row product exceeds 2^10" if final["product"] > 2**10 else None)
    checkpoint("STAGE1", status="COMPLETE" if all(row["status"] == "COMPLETE" for row in results.values())
               and (not added or added["status"] == "COMPLETE") else "PARTIAL",
               cases=results, strengthens=added, powered=powered,
               matching_prefix_control=prefix_control, split_blocker=reason)
    return results, added, powered and reason is None, reason


def cube_run(label, spec, data, stage_budget):
    deadline = awake() + min(stage_budget, remaining() - 245)
    letters = data["letters"]
    rows = [data["rows"][str(x)]["rows"] for x in letters]
    total = prod(map(len, rows))
    pins_by_name, tasks = {}, []
    names = (f"cube-{label}-{i:03d}" for i in range(1, min(CUBE_CAP, total) + 1))
    for name, rows_tuple in zip(names, islice(product(*rows), CUBE_CAP), strict=True):
        pins = list(zip(letters, rows_tuple, strict=True))
        pins_by_name[name] = pins
        path = WORK / "inputs" / f"{name}.pins.json"
        write(path, pins)
        tasks.append(job(name, CUBE_SECONDS, lambda began, path=path, name=name: [
            SCRIPTS / "mc1533_assume.py", spec["packet"]["path"], spec["root"]["path"],
            output(name), began + CUBE_SECONDS - .8, TEXTS, began, SEED, path], deadline=deadline))

    arms, records = {}, []

    def done(task, timing):
        path = output(task.name)
        if timing is None or not path.is_file():
            arms[task.name] = dict(status="NOT_LAUNCHED" if timing is None else "NO_SNAPSHOT",
                                   evaluable=False, timing=compact_timing(timing) if timing else None)
        else:
            data = read(path)
            assert not data["replay_rejections"]
            assert data["initial_cnf"] == spec["expected_cnf"]
            accepted = []
            if timing["watchdog"] in (None, "time"):
                for record in data["certificates"]:
                    if (record["seconds"] + data["solver_startup_seconds"] <= CUBE_SECONDS and
                            record["peak_rss_bytes"] < 4 * watch.GIB):
                        assert all(record["witness"]["T"][x] == row for x, row in pins_by_name[task.name])
                        accepted.append(record)
            records.extend(dict(row, cube=task.name) for row in accepted)
            arms[task.name] = dict(status=data["status"], evaluable=timing["watchdog"] in (None, "time"),
                                   timing=compact_timing(timing), certificates=len(accepted),
                                   first_certificate_seconds=(accepted[0]["seconds"] +
                                                              data["solver_startup_seconds"] if accepted else None))
        write(output(f"cube-progress-{label}"), arms)

    batch(tasks, done)
    records.sort(key=lambda row: (row["cube"], row["seconds"]))
    result = evaluate(spec, records, arms, f"{label}-cube-certificates")
    planted = read(spec["answer"]["path"])["T"]
    index = next((i for i, combo in enumerate(product(*rows), 1)
                  if all(row == planted[x] for x, row in zip(letters, combo, strict=True))), None)
    assert index is not None
    return dict(grade=result, product=total, planted_index=index,
                launched=sum(arm["timing"] is not None for arm in arms.values()),
                capped=sum(arm["status"] == "CAPPED" for arm in arms.values()),
                total_certificates=len(records))


def split_stage(specs, census, added, enabled, reason):
    checkpoint("STAGE2_START", status="RUNNING" if enabled else "GATED", reason=reason)
    if not enabled:
        checkpoint("STAGE2", status="GATED", reason=reason, launched=0, certificates=0, c1_picks=0)
        return
    data = read(output("strengthened") if added and output("strengthened").exists()
                else output(census_name(GRADED)))
    results = {GRADED: cube_run(GRADED, specs[GRADED], data, 5400)}
    if census[NULL]["status"] == "COMPLETE":
        results[NULL] = cube_run(NULL, specs[NULL], read(output(census_name(NULL))), 1800)
    if census[MISSES[0]]["status"] == "COMPLETE" and census[MISSES[0]]["product"] <= 2**10:
        results[MISSES[0]] = cube_run(MISSES[0], specs[MISSES[0]],
                                     read(output(census_name(MISSES[0]))), 5400)
    null = results.get(NULL)
    silent = bool(null and null["launched"] and not null["grade"]["readable"] and not null["grade"]["c1_hash"]
                  and all(row["evaluable"] for row in null["grade"]["arms"].values() if row["timing"]))
    wrong = sum(row["grade"]["wrong_pick"] for row in results.values())
    success = results[GRADED]["grade"]["passed"] and not wrong and silent
    checkpoint("STAGE2", status="PASS" if success else "NO_RESCUE", cases=results, wrong_c1_picks=wrong,
               shuffle_silent=silent, strong=success and results.get(MISSES[0], {}).get("grade", {}).get("passed", False),
               minimum_correct=MINIMUM)


if __name__ == "__main__":
    setup()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert remaining() > 240
    specs = read(MANIFEST)
    split_stage(specs, *census_stage(specs))
