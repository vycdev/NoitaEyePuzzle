"""Run the preregistered, status-only Separator range check in two worker slots."""

from argparse import ArgumentParser
from collections import Counter, deque
import csv
from itertools import combinations, pairwise
import json
import os
from pathlib import Path
from random import Random
import signal
from statistics import mean, median
import subprocess
import sys
from time import process_time, sleep
from unittest.mock import patch

from rc2124_protocol import (
    ARCHIVE, CAP, CONTROLS, EYE, LANE1, MEMORY, OUT, PLANTS, REPORT_ONLY, ROOT,
    SEEDS, SIZES, STAGES, WIDTH, WORK, WORKERS, audit_imports, awake, begin,
    check, checkpoint, environment, free_disk, json_at, load_archive, pin,
    read, utc, verified, write,
)

FILES_2089 = LANE1 / "results/cribdrag_2089_20261129"
FILES_2093 = LANE1 / "results/cribshortlist_2093_20261129"
LOCAL_2121 = ROOT / "results/branchcrib_2121_20261130"
ARCHIVE_PROTOCOL = ARCHIVE / "TG2103_V1.json"
SHEETS = OUT / "PILOT_SHEETS.json"
SAMPLER = OUT / "SAMPLER.json"
FREEZE = OUT / "FREEZE.json"
REFUTED, CAPPED, CONSISTENT = "REFUTED", "SURVIVES_CAPPED", "SURVIVES_CONSISTENT"


def call_path(stage, sheet, crib_id):
    return WORK / "calls" / stage / sheet / str(crib_id)


def launch(stage, job, archive):
    sheet, crib_id, ciphertext, pattern = job
    free = free_disk()
    directory = call_path(stage, sheet, crib_id)
    directory.mkdir(parents=True, exist_ok=False)
    path = directory / "input.json"
    write(path, dict(n=83, reader_count=27, width=WIDTH, ciphertext=ciphertext, pattern=pattern))
    launcher, guard = (LANE1 / spec["path"] for spec in archive["builds"])
    command = [str(launcher), str(MEMORY), str(CAP), sys.executable, "-B",
               str(ROOT / "scripts/rc2124_worker.py"), str(path), str(guard.parent),
               str(ARCHIVE_PROTOCOL)]
    start = awake()
    with (directory / "worker.log").open("xb") as log:
        child = subprocess.Popen(command, cwd=directory, stdout=log, stderr=subprocess.STDOUT)
    return dict(child=child, path=path, sheet=sheet, crib_id=crib_id, start=start,
                free=free, peak_rss=0, threads=0)


def reap(slot, deadline):
    from ft1578_runtime import task_info

    child = slot["child"]
    pid, raw, usage = os.wait4(child.pid, os.WNOHANG)
    stop = None
    if not pid:
        rss, used, threads = task_info(child.pid)
        slot["peak_rss"] = max(slot["peak_rss"], rss)
        slot["threads"] = max(slot["threads"], threads)
        if awake() >= deadline:
            stop = "AWAKE_LIMIT"
        elif rss >= MEMORY or threads > 1:
            stop = "RESOURCE_LIMIT"
        elif used is not None and used >= CAP:
            stop = "CPU_LIMIT"
        if stop is None:
            return None
        child.kill()
        _, raw, usage = os.wait4(child.pid, 0)
    child.returncode = os.waitstatus_to_exitcode(raw)
    cpu = usage.ru_utime + usage.ru_stime
    path = slot["path"]
    status_path = path.with_name("status.json")
    terminal = read(status_path) if status_path.is_file() else {}
    shape = terminal.get("shape", {})
    assert not path.with_name("witnesses.json").exists()
    assert not path.with_name("first_key_cpu.json").exists()
    peak = max(slot["peak_rss"], usage.ru_maxrss)
    if peak >= MEMORY:
        stop = "RESOURCE_LIMIT"
    if stop in {"AWAKE_LIMIT", "RESOURCE_LIMIT"}:
        status = stop
    elif child.returncode == 0 and cpu <= CAP and terminal.get("status") == "KEYLESS":
        status = REFUTED
    elif child.returncode == 0 and cpu <= CAP and terminal.get("status") == "KEY":
        status = CONSISTENT
    elif stop == "CPU_LIMIT" or child.returncode in (-signal.SIGPROF, -signal.SIGXCPU) or cpu >= CAP:
        status = CAPPED
    else:
        status = "ERROR"
    row = dict(sheet=slot["sheet"], crib_id=slot["crib_id"], status=status,
               cpu_s=round(cpu, 6), awake_s=round(awake() - slot["start"], 6),
               worker_exit=child.returncode, watchdog=stop, peak_rss=peak, sampled_threads=slot["threads"],
               free_bytes_before=slot["free"], input_sha256=pin(path)["sha256"])
    if status == REFUTED:
        row["proof_horizon"] = shape.get("active_horizon")
        row["crib_closure"] = shape.get("initial_conflict")
    return row


def run(stage, jobs, archive, deadline):
    pending, active, rows = deque(jobs), [], []
    started = awake()
    journal = OUT / f"{stage.upper()}_CALLS.jsonl"
    try:
        with journal.open("x") as stream:
            while pending or active:
                while pending and len(active) < WORKERS and awake() < deadline:
                    active.append(launch(stage, pending.popleft(), archive))
                for slot in active[:]:
                    row = reap(slot, deadline)
                    if row is None:
                        continue
                    rows.append(row)
                    stream.write(json.dumps(row, sort_keys=True) + "\n")
                    stream.flush()
                    active.remove(slot)
                    if row["status"] in {"ERROR", "RESOURCE_LIMIT"}:
                        raise RuntimeError(f"{row['status']} at {slot['path'].parent}/worker.log")
                if not active and awake() >= deadline:
                    break
                if active:
                    sleep(.15)
    finally:
        for slot in active:
            child = slot["child"]
            if child.returncode is None:
                child.kill()
                _, raw, _ = os.wait4(child.pid, 0)
                child.returncode = os.waitstatus_to_exitcode(raw)
    return rows, awake() - started


def jobs_for(sheets, cribs):
    return [(name, crib["bank_index"], body, crib["pattern"])
            for crib in cribs for name, body in sheets.items()]


def summary(rows, *, true=False):
    picked = [row for row in rows if (row["crib_id"] == "true") == true]
    if not picked:
        return {}
    counts = Counter(row["status"] for row in picked)
    costs = [row["cpu_s"] for row in picked]
    return dict(calls=len(picked), counts=dict(counts), R=counts[REFUTED] / len(picked),
                cpu_s=sum(costs), mean_cpu_s=mean(costs), median_cpu_s=median(costs),
                min_cpu_s=min(costs), max_cpu_s=max(costs),
                prefix_refuted=sum(row["status"] == REFUTED and
                                   (row.get("crib_closure") is not None or
                                    row.get("proof_horizon") == 30) for row in picked))


def sheet_summary(rows, names):
    return {name: summary([row for row in rows if row["sheet"] == name]) for name in names}


def terminal(row):
    return row["status"] in {REFUTED, CAPPED, CONSISTENT}


def geometry_and_bank(excluded):
    from cd2089_banks import digest, tree_ok

    archived = read(FILES_2089 / "RETAINED.json")
    census_pin = read(FILES_2093 / "RETAINED.json")["census"]
    census = json_at(census_pin, LANE1)
    assert census["order"] == archived["bank_order"] and len(census["rows"]) == 8240
    order = json_at(census["order"], LANE1)
    geometry = json_at(order["geometry"], LANE1)
    if (LANE1 / archived["bank_arrays"]["path"]).is_file():
        arrays = json_at(archived["bank_arrays"], LANE1)
    else:
        from cd2089_banks import inventory
        rebuild = WORK / "bank_rebuild"
        rebuild.mkdir(exist_ok=True)
        with patch.multiple(sys.modules["cd2089_banks"], OUT=rebuild, WORK=rebuild):
            inventory()
        expected = dict(archived["bank_arrays"], path=str((rebuild / "BANK_PATTERNS.json").relative_to(ROOT)))
        arrays = json_at(expected)
    manifest = [(group["bank"], *row) for group in order["banks"] for row in group["rows"]]
    assert len(arrays) == len(manifest) == len({row["sha256"] for row in arrays}) == 8240
    assert manifest == [(row["bank"], row["id"], row["sha256"]) for row in arrays]
    assert all(digest(row["pattern"]) == row["sha256"] and tree_ok(row["pattern"], geometry)
               and len(row["pattern"]) == 9 and all(len(line) == 30 for line in row["pattern"])
               for row in arrays)
    available = [i for i, row in enumerate(arrays) if row["sha256"] not in excluded]
    draw = Random(SEEDS["sample"]).sample(available, 60)
    # No reordering by measured expense or result.
    sample = [dict(arrays[i], bank_index=i) for i in draw]
    write(SAMPLER, dict(pool=8240, eligible=len(available), excluded_patterns=sorted(excluded),
                        archive_order=census["order"], archive_arrays=archived["bank_arrays"],
                        census=census_pin, seed=SEEDS["sample"], ordered_sample=sample))
    return geometry


def audit_sheet(body, geometry):
    from cd2089_banks import tree_ok

    assert list(map(len, body)) == geometry["lengths"]
    assert sum(map(len, body)) == 1027
    assert all(0 <= glyph < 83 for line in body for glyph in line)
    assert all(a != b for line in body for a, b in pairwise(line))
    assert tree_ok(body, geometry)


def audit_shuffle(original, shuffled, depth, geometry):
    audit_sheet(shuffled, geometry)
    assert shuffled != original
    for left, right in zip(original, shuffled, strict=True):
        assert left[:depth] == right[:depth]
        assert Counter(left) == Counter(right)
    for first, second in combinations(range(len(original)), 2):
        for t in range(depth):
            assert (original[first][:t + 1] == original[second][:t + 1]) == (
                shuffled[first][:t + 1] == shuffled[second][:t + 1])


def prepare(archive, deadline):
    import cd2089_banks as banks
    import cd2089_run as generator
    from dr2012_model import encrypt, legal, replay, support, trace
    from sf2097_cases import draw

    geometry = read(banks.GEOMETRY)
    books = read(FILES_2089 / "PILOT_PLAN.json")["books"]
    selected = dict(books["plants"], known=books["intake"])
    selected = {name: selected[name] for name in (*PLANTS, "known")}
    actual = {}
    for name, width in (("known", 12), *SIZES.items()):
        check(deadline)
        seed = SEEDS["known" if name == "known" else "plants"]
        book = selected[name]
        verified(book["file"], LANE1)
        with patch("sf2097_cases.check", lambda: check(deadline)):
            plant = draw(seed, name, book, width)
        body, key, plaintext = (plant[field] for field in ("glyphs", "key", "plaintext"))
        audit_sheet(body, geometry)
        assert legal(key) and key["advance"] == 1 and support(key) == width
        assert trace(key, body) == plaintext and encrypt(key, plaintext) == body
        assert replay(key, plaintext, body) == geometry["lengths"]
        actual[name] = dict(ciphertext=body, pattern=banks.pattern(plaintext), size=width,
                            book=book["id"], roundtrip_characters=1027, adjacent_doubles=0,
                            source_root_retry=plant["source_root_retry"], move_draws=plant["move_draws"])
        write(WORK / "known_keys" / f"{name}.json", plant)
        print(f"{name} round trip 1027/1027, zero doubles", flush=True)

    w4_pin = archive["pilot"]["packets"]["2100-W4"]
    branch = read(LOCAL_2121 / "STAGE0.json")["rows"]
    branch_pins = {f"2121-{name}-branch": branch[name]["sheets"]["branch"] for name in ("EN1", "FI1")}
    historical = {"2100-W4": json_at(w4_pin, LANE1)}
    historical.update({name: json_at(spec) for name, spec in branch_pins.items()})
    excluded = {banks.digest(row["pattern"]) for row in [*actual.values(), *historical.values()]}
    assert geometry_and_bank(excluded) == geometry
    rows = actual | {name: dict(ciphertext=row["ciphertext"]) for name, row in historical.items()}
    for name in PLANTS:
        body = rows[name]["ciphertext"]
        shuffled = generator.shuffle(body, SEEDS["pilot_shuffles"], name, geometry)
        audit_shuffle(body, shuffled, 30, geometry)
        rows[f"{name}-shuffle"] = dict(ciphertext=shuffled)
    for row in rows.values():
        audit_sheet(row["ciphertext"], geometry)
    write(SHEETS, dict(geometry=pin(banks.GEOMETRY, LANE1), books=selected,
                       older_sheets={"2100-W4": w4_pin, **branch_pins}, sheets=rows))
    return rows


def budget(probe, elapsed):
    groups = sheet_summary(probe, ("EN1", "EN1-shuffle"))
    # Keep the cost of unprobed W4, report-only and true-crib calls at the cap.
    # Use 125% of the slower per-arm probe median, bounded by the nominal cap.
    plant, shuffle = (min(CAP, 1.25 * groups[name]["median_cpu_s"])
                      for name in ("EN1", "EN1-shuffle"))
    throughput = min(WORKERS, sum(row["cpu_s"] for row in probe) / elapsed)
    timing = {}
    for n in range(20, 61):
        pilot = (n * (4 * plant + 4 * shuffle + 3 * CAP) + 4 * CAP) / throughput
        eye = (13 * n * max(plant, shuffle)) / throughput
        # Also require the eye call count to fit at nominal two-worker full-cap cost.
        nominal_eye_ceiling = 13 * n * CAP / WORKERS
        if pilot <= .9 * STAGES[1] and eye <= .9 * STAGES[2] and nominal_eye_ceiling <= STAGES[2]:
            timing[n] = dict(pilot_projected_s=pilot, eye_projected_s=eye,
                             eye_nominal_cap_s=nominal_eye_ceiling)
    return dict(n=max(timing, default=None), design=timing, observed_worker_cpu_per_awake_s=throughput,
                probe_groups=groups, projected_cpu_per_call=dict(plant=plant, shuffle=shuffle),
                minimum_n_projected_s=dict(pilot=(20 * (4*plant + 4*shuffle + 3*CAP) + 4*CAP)/throughput,
                                          eye=13*20*max(plant, shuffle)/throughput))


def stage0(archive, deadline):
    from sf2097_oracle import audit

    cpu_start = process_time()
    # The archived JSON uses string size keys and lists for tuple layouts.
    toys = json.loads(json.dumps(audit(lambda: check(deadline))))
    prior = json_at(archive["archived_oracle"], LANE1)
    assert all(toys[k] == prior[k] for k in ("rows", "fixed_comparisons", "legal_keys"))
    checkpoint("STAGE0_TOYS", **toys)
    sheets = prepare(archive, deadline)
    shared_imports = audit_imports(archive)
    write(OUT / "IMPORTED.json", dict(
        archive_receipts=[pin(ARCHIVE / name, LANE1) for name in
                          ("FREEZE.json", "TG2103_V1_SHA256.json", "TG2103_V1.json")],
        source=archive["source"], binaries=archive["builds"], backend=archive["backend"],
        loaded_on_controller=shared_imports, oracle=archive["archived_oracle"]))
    known = sheets["known"]
    known_rows, _ = run("known", [("known", "true", known["ciphertext"], known["pattern"])],
                        archive, deadline)
    if len(known_rows) != 1 or not terminal(known_rows[0]) or known_rows[0]["status"] == REFUTED:
        checkpoint("STAGE0", status="SOUNDNESS_STOP", known=known_rows,
                   cpu_s=process_time()-cpu_start + sum(r["cpu_s"] for r in known_rows))
        return False
    cribs = read(SAMPLER)["ordered_sample"][:5]
    probe_sheets = {name: sheets[name]["ciphertext"] for name in ("EN1", "EN1-shuffle")}
    probe, elapsed = run("probe", jobs_for(probe_sheets, cribs), archive, deadline)
    cpu = process_time() - cpu_start + sum(r["cpu_s"] for r in [*known_rows, *probe])
    if len(probe) != 10 or not all(terminal(row) for row in probe):
        checkpoint("STAGE0", status="TIME_LIMIT", known=known_rows[0], probe_calls=len(probe), cpu_s=cpu)
        return False
    cost = budget(probe, elapsed)
    n = cost["n"]
    if n is not None:
        write(FREEZE, dict(step=2124, model="tg2103-v1 first tier status only", width=WIDTH,
                           call_cap_cpu_s=CAP, memory_bytes=MEMORY, workers=WORKERS, seeds=SEEDS,
                           awake_stage_targets_s=STAGES, sources=pin(OUT / "IMPORTED.json"),
                           sheets=pin(SHEETS), sampler=pin(SAMPLER), sample_first_n=n,
                           selected_bank_indices=[r["bank_index"] for r in read(SAMPLER)["ordered_sample"][:n]],
                           pilot_plants=SIZES, pilot_controls=CONTROLS, report_only=REPORT_ONLY,
                           pilot_shuffles="2089 recipe, fixed through clock 29; per-body histograms and no doubles",
                           eye_controls="12 independently seeded 2089 suffix shuffles with cutoff 52; fixed "
                                        "glyphs at clocks 0–51, per-body lengths and histograms, zero doubles",
                           eye_input=EYE, eye_order="published, strip first glyph of each body",
                           cutoff="Midpoint of minimum plant R and maximum R among controls at or below 0.40",
                           outcomes={REFUTED: "all nine sizes proved impossible within cap", CAPPED: "CPU cap",
                                     CONSISTENT: "frozen range decision accepted internally, no witness emitted"},
                           statistic="R = refuted bank cribs / n, omitting the true-crib check",
                           pilot_pass="4/4 true cribs survive; each plant R >= 0.80; >=4/5 control R <= "
                                      "0.40; plant median R minus control median R >= 0.40",
                           eye_reading="SEPARATOR-LIKE if R_eye >= T and strictly above >=11 of 12 shuffles; "
                                       "NOT SEPARATOR-LIKE if R_eye < T and in inclusive shuffle range; "
                                       "UNRESOLVED otherwise",
                           harness=[pin(path) for path in sorted((ROOT / "scripts").glob("rc2124_*.py"))]))
    checkpoint("STAGE0", status="PASS" if n is not None else "COST_STOP", toy_receipt=pin(OUT / "STAGE0_TOYS.json"),
               known=known_rows[0], known_roundtrip_characters=1027, known_adjacent_doubles=0,
               probe_awake_s=elapsed, probe_calls=len(probe), cost=cost, cpu_s=cpu)
    return n is not None


def frozen():
    value = read(FREEZE)
    for spec in [value["sources"], value["sheets"], value["sampler"], *value["harness"]]:
        verified(spec)
    n = value["sample_first_n"]
    assert 20 <= n <= 60
    cribs = read(SAMPLER)["ordered_sample"][:n]
    assert value["selected_bank_indices"] == [row["bank_index"] for row in cribs]
    return value, cribs


def stage1(archive, deadline):
    cpu_start = process_time()
    plan, cribs = frozen()
    n = len(cribs)
    sheets = read(SHEETS)["sheets"]
    names = (*PLANTS, *CONTROLS, *REPORT_ONLY)
    bodies = {name: sheets[name]["ciphertext"] for name in names}
    true_jobs = [(name, "true", bodies[name], sheets[name]["pattern"]) for name in PLANTS]
    rows, elapsed = run("pilot", [*true_jobs, *jobs_for(bodies, cribs)], archive, deadline)
    table = sheet_summary(rows, names)
    truths = {row["sheet"]: row for row in rows if row["crib_id"] == "true"}
    within_budget = len(rows) == len(true_jobs) + len(names) * n and all(map(terminal, rows))
    prefix_only = all(row["status"] != REFUTED or row.get("crib_closure") is not None or
                      row.get("proof_horizon") == 30 for row in rows)
    by_call = {(row["sheet"], row["crib_id"]): row["status"] for row in rows}
    pair_agreement = {}
    for plant in PLANTS:
        comparable = [(by_call[plant, c["bank_index"]], by_call[f"{plant}-shuffle", c["bank_index"]])
                      for c in cribs if (plant, c["bank_index"]) in by_call
                      and (f"{plant}-shuffle", c["bank_index"]) in by_call]
        pair_agreement[plant] = dict(compared=len(comparable),
                                     identical=sum(a == b for a, b in comparable),
                                     same_refutation=sum((a == REFUTED) == (b == REFUTED)
                                                         for a, b in comparable))
    passed = False
    cutoff = None
    criteria = {}
    gap = None
    if within_budget:
        plant_counts = [table[name]["counts"].get(REFUTED, 0) for name in PLANTS]
        control_counts = [table[name]["counts"].get(REFUTED, 0) for name in CONTROLS]
        gap_count = median(plant_counts) - median(control_counts)
        gap = gap_count / n
        low_controls = [count for count in control_counts if 5 * count <= 2 * n]
        criteria = dict(true_survival=len(truths) == 4 and all(
                            row["status"] in {CAPPED, CONSISTENT} for row in truths.values()),
                        all_plant_rates_at_least_point8=5 * min(plant_counts) >= 4 * n,
                        four_controls_at_most_point4=len(low_controls) >= 4,
                        median_gap_at_least_point4=5 * gap_count >= 2 * n)
        passed = all(criteria.values())
        if passed:
            cutoff = dict(refuted_count_sum=min(plant_counts) + max(low_controls), denominator=2*n)
            cutoff["T"] = cutoff["refuted_count_sum"] / cutoff["denominator"]
    result = "PASS" if passed else "FAIL" if within_budget else "TIME_LIMIT"
    checkpoint("STAGE1", status=result, freeze=pin(FREEZE), n=n, sheets=table, true_cribs=truths,
               criteria=criteria, plant_control_median_gap=gap, cutoff=cutoff,
               paired_shuffles=pair_agreement, all_refutations_at_opening_only=prefix_only,
               calls=pin(OUT / "PILOT_CALLS.jsonl"), batch_awake_s=elapsed,
               cpu_s=process_time()-cpu_start + sum(row["cpu_s"] for row in rows))
    return passed


def load_eyes(geometry):
    from hi1827_model import FIRST, NAMES

    source = ROOT / EYE
    rows = {name: [] for name in NAMES}
    with source.open(newline="") as stream:
        for item in csv.DictReader(stream):
            row = rows[item["message"]]
            glyph = int(item["value"])
            assert len(row) == int(item["index"]) and glyph == int(item["digits_base5"], 5)
            row.append(glyph)
    assert tuple(row[0] for row in rows.values()) == FIRST
    ciphertext = [row[1:] for row in rows.values()]
    audit_sheet(ciphertext, geometry)
    return ciphertext, pin(source)


def stage2(archive, deadline):
    from cd2089_banks import digest
    import cd2089_run as generator

    cpu_start = process_time()
    pilot = read(OUT / "STAGE1.json")
    assert pilot["status"] == "PASS" and pilot["freeze"] == pin(FREEZE)
    plan, cribs = frozen()
    n = len(cribs)
    checkpoint("EYE_THRESHOLD", status="FROZEN_BEFORE_EYE_ACCESS", cutoff=pilot["cutoff"],
               pilot=pin(OUT / "STAGE1.json"), freeze=pin(FREEZE))
    check(deadline)
    geometry = json_at(read(SHEETS)["geometry"], LANE1)
    eyes, eye_pin = load_eyes(geometry)
    bodies = {"Eye": eyes}
    seen = {digest(eyes)}
    with patch.object(generator, "DEPTH", 52):
        for i in range(1, 13):
            label = f"Eye-shuffle-{i:02d}"
            shuffled = generator.shuffle(eyes, plan["seeds"]["eye_shuffles"], label, geometry)
            audit_shuffle(eyes, shuffled, 52, geometry)
            assert digest(shuffled) not in seen
            seen.add(digest(shuffled))
            bodies[label] = shuffled
    write(WORK / "eye_sheets.json", bodies)
    rows, elapsed = run("eye", jobs_for(bodies, cribs), archive, deadline)
    table = sheet_summary(rows, bodies)
    by_index = {row["bank_index"]: row for row in cribs}
    survivors = [{"bank": by_index[row["crib_id"]]["bank"], "id": by_index[row["crib_id"]]["id"],
                  "status": row["status"]} for row in rows if row["sheet"] == "Eye"
                 and row["status"] in {CAPPED, CONSISTENT}]
    write(OUT / "EYE_SURVIVORS.json", survivors)
    result = "TIME_LIMIT"
    stats = {}
    if len(rows) == len(bodies) * n and all(map(terminal, rows)):
        counts = {name: data["counts"].get(REFUTED, 0) for name, data in table.items()}
        eye_count = counts.pop("Eye")
        low, high = min(counts.values()), max(counts.values())
        ranks = sum(count < eye_count for count in counts.values())
        above_cut = 2 * eye_count >= pilot["cutoff"]["refuted_count_sum"]
        if above_cut and ranks >= 11:
            result = "SEPARATOR-LIKE"
        elif not above_cut and low <= eye_count <= high:
            result = "NOT SEPARATOR-LIKE"
        else:
            result = "UNRESOLVED"
        assert len(survivors) == n - eye_count
        price = table["Eye"]["mean_cpu_s"] * read(SAMPLER)["pool"]
        stats = dict(R_eye=eye_count / n, shuffle_R_range=[low / n, high / n], strictly_above=ranks,
                     survivors=len(survivors), full_bank_projected_cpu_s=price,
                     full_bank_ideal_two_worker_hours=price / 7200)
    checkpoint("STAGE2", status=result, n=n, sheets=table, eye_source=eye_pin,
               eye_sheets=pin(WORK / "eye_sheets.json"), cutoff=pilot["cutoff"],
               calls=pin(OUT / "EYE_CALLS.jsonl"), survivor_ids=pin(OUT / "EYE_SURVIVORS.json"),
               batch_awake_s=elapsed, cpu_s=process_time()-cpu_start + sum(row["cpu_s"] for row in rows),
               **stats)
    return result


def interrupt(signum, _frame):
    raise InterruptedError(f"Received signal {signum}")


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("stage0", "stage1", "stage2"))
    stage = parser.parse_args().stage
    serial = int(stage[-1])
    environment()
    signal.signal(signal.SIGTERM, interrupt)
    marker = OUT / f"STAGE{serial}.json"
    if marker.exists():
        raise FileExistsError(marker)
    if serial and read(OUT / f"STAGE{serial-1}.json")["status"] != "PASS":
        raise PermissionError(f"Prerequisite for {stage} did not pass")
    deadline = begin(serial)
    try:
        archive = load_archive()
        from ctypes import CDLL

        CDLL(None).pthread_set_qos_class_self_np(9, 0)
        globals()[stage](archive, deadline)
    except (Exception, KeyboardInterrupt) as error:
        checkpoint(f"STAGE{serial}_ERROR", status="ERROR", error=f"{type(error).__name__}: {error}")
        raise


if __name__ == "__main__":
    main()
