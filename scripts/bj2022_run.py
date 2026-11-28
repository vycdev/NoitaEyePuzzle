"""Check and measure conflict-directed space-schedule search on practice sheets."""
from collections import Counter
from dataclasses import replace
from hashlib import sha256
from itertools import combinations
from math import ceil, log1p
from pathlib import Path
from random import Random
from shutil import copyfile
from statistics import mean, median
from subprocess import Popen, TimeoutExpired, run
from sys import argv
from time import process_time, sleep

from bt2021_inputs import DS, OUT as BT, PLANTS, WB, WORK as OLD, archive, extension_ages, make_sheet, sheets, tree_wire
from bt2021_run import BUILD, parse_curve
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from wb2008_model import encode

OUT = ROOT / "results/backjump_2022_20261128"
WORK = OUT / "generated"
DEPTHS = (10, 25, 50)
TRIALS = 20
FLIP_WINDOW = 24
ROOT_CAP, WRONG_CAP, FULL_CAP, LEAF_PRICE = 600, 30, 1800, 191
PROOFS = ("phase", "bank", "resolved")


def checkpoint(name, **row):
    fields = dict(utc=utc(), awake_s=round(awake() - read(OUT / "START.json")["start_awake"], 3),
                  free_disk_bytes=free_disk(), **row)
    write(OUT / f"{name}.json", fields)
    print(name, fields.get("status"), fields["awake_s"], flush=True)
    return fields


def stage_deadline():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - 180


def check(deadline):
    if awake() >= deadline:
        raise TimeoutError("The measured awake deadline has expired.")
    free_disk()


def invoke(command, deadline, text=None):
    check(deadline)
    return run(command, input=text, capture_output=True, text=True, check=True,
               timeout=deadline-awake()).stdout


def native(binary, request, label, deadline):
    (WORK / f"{label}.in").write_text(request)
    output = invoke([binary], deadline, request)
    (WORK / f"{label}.out").write_text(output)
    return output


def seeded(label):
    return Random(int.from_bytes(sha256(f"bj2022/{label}".encode()).digest()[:8], "big"))


def toys(hazard, deadline):
    random = seeded("exhaustive-toys")
    rows = []
    for i in range(384):
        n = 7
        deck = random.sample(range(n), n)
        banks = []
        while not banks:
            move = random.sample(range(n), n)
            banks = [(a, b, s) for a, b in combinations(range(n), 2) for s in range(n)
                     if len({a, b, s}) == 3 and
                     all((p + 1) % n not in (a, b, s) and move[p] != (s - 1) % n
                         for p in (a, b, s))]
        bank = list(random.choice(banks))
        length = 5 + i % 3
        plaintext = [[random.randrange(3) for _ in range(length)] for _ in range(2)]
        if i % 2 == 0:
            shared = random.randrange(1, length)
            plaintext[1][:shared] = plaintext[0][:shared]
        cipher = encode(plaintext, deck, move, bank)
        packet = dict(ciphertext=cipher, move=move, windows=[(0, length, 1, length, 0)])
        sheet = make_sheet(packet, [[26 if letter == 2 else letter for letter in row]
                                    for row in plaintext], str(i))
        rows.append(tree_wire(sheet, hazard, "audit", 30, deadline))
        rows.append(f"toy{i} {sheet.reference} {bank[-1]}\n")
    raw = native(WORK / "bj2022-toy", "".join(rows), "toy-audit", deadline)
    assert len(raw.splitlines()) == 384
    names = ("flat_assignments", "bank_survivors", "nogoods_checked", "true_prefixes",
             "physical_survivors", "cache_hits", "siblings_skipped")
    counts = Counter()
    cpu = 0
    for row in raw.splitlines():
        kind, *values, duration = row.split()
        assert kind == "toy"
        counts.update(dict(zip(names, map(int, values), strict=True)))
        cpu += float(duration)
    assert counts["cache_hits"] > 0 and counts["siblings_skipped"] > 0
    return dict(keys=384, physical_deck_reader_pairs=384 * 5040 * 7, native_cpu_s=cpu, **counts)


def replay_curve(hazard, deadline):
    case = "en2"
    archived_input = OLD / "curve-en2.in"
    archived_output = OLD / "curve-en2.out"
    fields, *layout = archived_input.read_text().splitlines()
    count_header = len(layout) - 7
    assert layout[count_header] == "6"
    # This wire has one eight-bit universe for each cut, including root.
    group = layout[count_header + 1 + 3]
    base, n, *continuations = group.split()
    assert len(base) + 8 == 222 and int(n) == len(continuations) == 256
    mode, cpu, _ = fields.split()
    request = "\n".join([f"{mode} {cpu} {deadline}", *layout[:count_header], "1", group, ""])
    curves = [(base, continuations)]
    raw = native(OLD / "bt2021", request, "en2-50-replay", deadline)
    replay_cpu, (trial,), _ = parse_curve(raw, curves)
    old = archived_output.read_text().splitlines()
    first = 3 * 257
    _, (reference,), _ = parse_curve("\n".join([*old[first:first+257], old[-1]]), curves)
    compare = lambda rows: [(r["mask"], r["phase"]) for r in rows]
    assert trial["base_sites"] == reference["base_sites"] and trial["base_phase"] == reference["base_phase"]
    assert compare(trial["queries"]) == compare(reference["queries"])
    planted, *wrong = trial["queries"]
    probes_rejected = sum(not (row["phase"] and row["sites"]) for row in wrong[:200])
    frozen = read(BT / "STAGE1_CURVES.json")["sheets"][case]["rows"]["50"]
    assert probes_rejected == frozen["rejected_wrong"] == 199
    assert planted["phase"] and planted["sites"]
    return dict(sheet=case, cut=222, exact_masks_and_phase_compared=256, rejected_wrong=probes_rejected,
                sampled_wrong=200, parent_sites=trial["base_sites"], reference_sites=planted["sites"],
                native_cpu_s=replay_cpu, prior_ages=len(hazard))


def intake():
    deadline = read(OUT / "STAGE0_START.json")["deadline_awake"]
    check(deadline)
    started_cpu = process_time()
    historical = read(BT / "RETAINED.json")
    selected = {"curve-en2.in", "curve-en2.out", "ds2017_md2014.inc", "ds2017_probe.inc"}
    inputs = [verify(spec) for spec in historical["files"] if Path(spec["path"]).name in selected]
    inputs += [verify(spec) for spec in historical["frozen_stage1_build"]]
    inputs += [verify(spec) for spec in historical["build_and_input_sources"]]
    inputs += [verify(spec) for spec in read(BT / "STAGE0.json")["historical_builds"]]
    spec = next(spec for spec in inputs if Path(spec["path"]).name == "wb2008_v1.cpp")
    sibling_source = verify(spec, WB / spec["path"])
    hazard = read(BT / "PRIOR.json")["hazard"]
    curve = replay_curve(hazard, deadline)
    data, _, packets = sheets()
    prepared_spec = next(spec for spec in read(BT / "STAGE0.json")["allowlist_pins"]
                         if Path(spec["path"]).name == "prepared.json")
    prepared = archive(prepared_spec)
    for case in PLANTS:
        assert prepared[case]["flags"]["all"][0] == data[case].flags(data[case].reference)
    for name in ("ds2017_probe.inc", "ds2017_md2014.inc"):
        copyfile(OLD / name, WORK / name)
    source = (ROOT / "scripts/bt2021_tree.cpp").read_text()
    (WORK / "bt2021_tree.inc").write_text(source.split("\nint main() {", 1)[0] + "\n")
    builds = []
    for suffix, defines in (("", ()), ("-toy", ("-DWB_CARDS=7", "-DWB_READERS=3"))):
        binary = WORK / f"bj2022{suffix}"
        invoke([*BUILD, "-I", "scripts", "-I", WORK, *defines, "scripts/bj2022_tree.cpp",
                "-o", binary], deadline)
        builds.append(pin(binary))
    audited = toys(hazard, deadline)
    checkpoint("STAGE0", status="PASS", historical_inputs=inputs, prepared_schedule=prepared_spec,
               packets=packets, sibling_wb_source=sibling_source, replay=curve, toy=audited,
               builds=builds, controller_cpu_s=process_time()-started_cpu)


def control_move(data, packets):
    en2 = data["en2"]
    wrong = archive(packets["wrong"]["packet"])
    assert all(wrong[k] == en2.packet[k] for k in ("ciphertext", "windows"))
    sites = lambda packet: {i for i, source in enumerate(packet["move"]) if i != source}
    overlap = len(sites(en2.packet) & sites(wrong))
    assert overlap == 12 and len(sites(wrong)) == 16
    return replace(en2, packet=wrong), overlap


def flips(sheet, hazard, percent, case):
    """Sample binary siblings of the true path immediately before each named cut."""
    cut = ceil(len(sheet.nodes) * percent / 100)
    random = seeded(f"{case}/{percent}")
    proposals = []
    for index in range(max(0, cut - FLIP_WINDOW), cut):
        base = sheet.reference[:index]
        wrong = "0" if sheet.reference[index] == "1" else "1"
        ages = extension_ages(sheet.nodes, base, len(sheet.ends))
        age = ages[sheet.nodes[index][1][0]]
        p = hazard[min(age + 1, len(hazard) - 1)]
        weight = p if wrong == "1" else 1 - p
        proposals.append((-log1p(-random.random()) / weight, index + 1, base + wrong))
    return [(position, prefix) for _, position, prefix in sorted(proposals)[:TRIALS]]


def plan(data, hazard, deadline, overlap):
    queues = [[], []]
    jobs = {}

    def add(queue, job, case, root, cap, depth=None):
        jobs[job] = dict(case=case, root=root, cap_cpu_s=cap, percent_cut=depth)
        queues[queue].append(job)

    for i, case in enumerate((*PLANTS, "wrong-move")):
        add(i % 2, f"root-{case}", case, "", ROOT_CAP)
    picked = {(case, percent): flips(sheet, hazard, percent, case)
              for case, sheet in data.items() for percent in DEPTHS}
    for i in range(TRIALS):
        for percent in reversed(DEPTHS):
            for q, case in enumerate(data):
                position, root = picked[case, percent][i]
                assert len(root) == position and root[:-1] == data[case].reference[:position-1]
                add((q+i) % 2, f"flip-{case}-{percent}-{i+1:02}", case, root, WRONG_CAP, percent)
    for lane, queue in enumerate(queues, 1):
        requests = []
        for job in queue:
            info = jobs[job]
            requests.append(tree_wire(data[info["case"]], hazard, "jump", info["cap_cpu_s"], deadline))
            requests.append(f"{job} {info['root'] or '-'}\n")
        (WORK / f"pilot-worker{lane}.in").write_text("".join(requests))
    write(WORK / "pilot-jobs.json", jobs)
    checkpoint(
        "STAGE1_PLAN", status="DECLARED", depths_percent=DEPTHS, roots_per_case_and_cut=TRIALS,
        root_selection=("For each ceil(percent * shared decisions) cut, sample distinct single-bit flips "
                        "from the preceding 24 decisions including the cut. Each prefix ends at its flip. "
                        "Use exponential-race sampling weighted by the opposite bit's conditional hazard."),
        root_cases=list(data), wrong_move_overlap=overlap, scopes="Only synthetic dev sheets and controls.",
        caps_cpu_s=dict(wrong_root=WRONG_CAP, root=ROOT_CAP, downstream=FULL_CAP, per_leaf=LEAF_PRICE),
        horizon=("For an exhausted leafless subtree, the deepest original check following the flip "
                 "certifies an upper horizon. A viable prefix one decision shallower gives a lower "
                 "horizon. A censored root only contributes a lower horizon."),
        estimate=("Decompose the full tree into one planted schedule and its unique wrong sibling at "
                  "each depth. Assign sibling counts to the nearest sampled median flip positions, "
                  "and multiply by mean measured per-root CPU work and completions. Charge 191 CPU s "
                  "for every estimated leaf including truth. Capped cost is optimistic, with no claim "
                  "about an upper bound for unseen work."),
        gate=("At least three plants must refute at least 18 of 20 at each cut with median proved "
              "horizon at most 64, and estimate at most 1800 CPU seconds."),
        pins=[pin(WORK / f"pilot-worker{slot}.in") for slot in (1, 2)],
        job_queue_sizes=list(map(len, queues)),
        input_manifest=pin(WORK / "pilot-jobs.json"))
    return jobs


def supervise(deadline):
    processes = []
    try:
        for slot in (1, 2):
            check(deadline)
            with (WORK / f"pilot-worker{slot}.in").open() as source, \
                    (WORK / f"pilot-worker{slot}.out").open("w") as output, \
                    (WORK / f"pilot-worker{slot}.err").open("w") as error:
                processes.append(Popen([WORK / "bj2022"], stdin=source, stdout=output, stderr=error))
        while any(child.poll() is None for child in processes):
            if awake() >= deadline:
                break
            sleep(2)
    finally:
        for child in processes:
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=3)
                except TimeoutExpired:
                    child.kill()
                    child.wait()
    return [child.returncode for child in processes]


def outputs(path, allow_partial=False):
    current = None
    with path.open() as stream:
        for line in stream:
            kind, *fields = line.split()
            if kind == "job":
                assert current is None
                current = dict(job=fields[0], leaves=[], frontier=[], profile={}, hist={})
            elif kind == "leaf":
                current["leaves"].append(fields[0])
            elif kind == "result":
                names = ("capped", "awake_deadline", "root_viable", "horizon_lower", "horizon_checked",
                         "nodes", "bank_probes", "site_probes", "anchor_failures", "full_reasons",
                         "leaf_count", "cache_hits", "jump_frames", "siblings_skipped", "deepest_count")
                current.update(dict(zip(names, map(int, fields[1:-2]), strict=True)))
                current.update(cpu_s=float(fields[0]), deepest=fields[-2].strip("-"),
                               live_path=fields[-1].strip("-"))
            elif kind == "frontier":
                current["frontier"].append(fields[0])
            elif kind == "proof":
                proof, count = map(int, fields)
                current["hist"][PROOFS[proof]] = dict(count=count, sizes=Counter(), spans=Counter())
            elif kind == "hist":
                proof, value, sizes, spans = map(int, fields)
                stats = current["hist"][PROOFS[proof]]
                if sizes:
                    stats["sizes"][value] = sizes
                if spans:
                    stats["spans"][value] = spans
            elif kind == "depth":
                depth, *counts = map(int, fields)
                current["profile"][depth] = counts
            elif kind == "done":
                assert current["leaf_count"] == len(current["leaves"])
                yield current
                current = None
            else:
                raise ValueError(f"Unrecognized worker row {kind}")
    if current and not allow_partial:
        raise ValueError(f"Incomplete worker row {current['job']}")


def weighted_median(counts):
    n = sum(counts.values())
    if not n:
        return None
    ranks = [(n - 1) // 2, n // 2]
    values = []
    seen = 0
    for value, count in sorted(counts.items()):
        seen += count
        while ranks and ranks[0] < seen:
            values.append(value)
            ranks.pop(0)
    return mean(values)


def proof_totals(rows):
    result = {}
    for proof in PROOFS:
        sizes, spans = Counter(), Counter()
        for row in rows:
            sizes.update(row["hist"][proof]["sizes"])
            spans.update(row["hist"][proof]["spans"])
        result[proof] = dict(count=sum(sizes.values()), median_size=weighted_median(sizes),
                             median_span=weighted_median(spans), sizes=dict(sizes), spans=dict(spans))
    return result


def summarize(rows, jobs, data):
    cells = {}
    per_root = {}
    full = {}
    for case, sheet in data.items():
        length = len(sheet.nodes)
        case_rows = [r for r in rows if jobs[r["job"]]["case"] == case]
        full_row = next((r for r in case_rows if r["job"].startswith("root-")), None)
        if full_row is not None:
            deep = full_row["deepest"]
            agree = next((i for i, (a, b) in enumerate(zip(deep, sheet.reference)) if a != b), len(deep))
            full[case] = dict(
                cpu_s=full_row["cpu_s"], capped=bool(full_row["capped"]),
                awake_deadline=bool(full_row["awake_deadline"]), depth=len(deep), schedule_length=length,
                truth_prefix_length=agree, matches_truth=agree == len(deep), deepest=deep,
                live_path=full_row["live_path"], frontier_count=len(full_row["frontier"]),
                frontier=full_row["frontier"], complete=full_row["leaf_count"],
                true_schedule_rank=(full_row["leaves"].index(sheet.reference) + 1
                                    if sheet.reference in full_row["leaves"] else None),
                nodes=full_row["nodes"], cache_hits=full_row["cache_hits"],
                siblings_skipped=full_row["siblings_skipped"], proof_stats=proof_totals([full_row]))
        cells[case] = {}
        for percent in DEPTHS:
            group = [row for row in case_rows if jobs[row["job"]]["percent_cut"] == percent]
            refuted = [row for row in group if not row["capped"] and not row["leaf_count"]]
            capped = [row for row in group if row["capped"]]
            group_cpu = sum(row["cpu_s"] for row in group)
            truth_positions = [len(jobs[row["job"]]["root"]) for row in group]
            horizons = [row["horizon_checked"] for row in refuted]
            assert all(row["horizon_lower"] <= row["horizon_checked"] for row in refuted)
            cells[case][str(percent)] = dict(
                expected_roots=TRIALS, run=len(group), refuted=len(refuted), capped=len(capped),
                cpu_capped=sum(not row["awake_deadline"] for row in capped),
                roots_with_leaves=len(group)-len(capped)-len(refuted),
                flip_position_range=[min(truth_positions), max(truth_positions)] if group else None,
                flip_position_median=median(truth_positions) if group else None,
                median_horizon=median(horizons) if horizons else None,
                max_horizon=max(horizons) if horizons else None,
                median_capped_horizon_lower=(median(row["horizon_lower"] for row in capped)
                                             if capped else None),
                cpu_s=group_cpu, nodes=sum(row["nodes"] for row in group),
                cache_hits=sum(row["cache_hits"] for row in group),
                siblings_skipped=sum(row["siblings_skipped"] for row in group),
                complete_schedules=sum(row["leaf_count"] for row in group), proof_stats=proof_totals(group))
            for row in group:
                job = row["job"]
                is_refuted = row in refuted
                per_root[job] = {
                    key: row[key] for key in ("cpu_s", "nodes", "capped", "awake_deadline",
                                               "root_viable", "horizon_lower", "leaf_count", "cache_hits",
                                               "jump_frames", "siblings_skipped")
                } | dict(refuted=is_refuted, horizon=row["horizon_checked"] if is_refuted else None,
                         flip=len(jobs[job]["root"]), deepest_depth=len(row["deepest"]),
                         nogoods={name: {k: stats[k] for k in ("count", "median_size", "median_span")}
                                  for name, stats in proof_totals([row]).items()})
    return cells, per_root, full


def estimate(cells, length):
    if any(cell["run"] != TRIALS for cell in cells.values()):
        return None
    bands = Counter(min(cells, key=lambda band: abs(i - cells[band]["flip_position_median"]))
                    for i in range(1, length + 1))
    expected_work = sum(bands[b] * cell["cpu_s"] / cell["run"] for b, cell in cells.items())
    expected_leaves = 1 + sum(bands[b] * cell["complete_schedules"] / cell["run"]
                              for b, cell in cells.items())
    return dict(siblings_per_band=dict(bands), search_cpu_s=expected_work, estimated_leaves=expected_leaves,
                total_cpu_s=expected_work + LEAF_PRICE * expected_leaves,
                censored_samples=sum(c["capped"] for c in cells.values()))


def wrong_reference(data, hazard, deadline):
    sheet = data["wrong-move"]
    prefixes = [sheet.reference[:n] for n in range(1, len(sheet.nodes) + 1)]
    windows = [("", prefixes)]
    raw = native(OLD / "bt2021", tree_wire(sheet, hazard, "curve", 0, deadline, windows),
                 "wrong-move-reference", deadline)
    cpu, (scan,), _ = parse_curve(raw, windows)
    first = next((i for i, row in enumerate(scan["queries"], 1) if not row["sites"]), None)
    return dict(first_bank_rejected_reference_depth=first, schedule_length=len(sheet.nodes),
                cpu_s=cpu, root_explanation="A reference-prefix conflict does not refute the move for all schedules.")


def pilot():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    deadline = min(stage_deadline(), awake() + 4200)
    check(deadline)
    checkpoint("STAGE1_START", status="RUNNING", deadline_awake=deadline)
    started_cpu = process_time()
    data, _, packets = sheets()
    wrong, overlap = control_move(data, packets)
    data["wrong-move"] = wrong
    hazard = read(BT / "PRIOR.json")["hazard"]
    jobs = plan(data, hazard, deadline-12, overlap)
    move_reference = wrong_reference(data, hazard, deadline)
    exit_codes = supervise(deadline-4)
    rows = [r for slot in (1, 2) for r in outputs(WORK / f"pilot-worker{slot}.out", allow_partial=True)]
    assert len(rows) == len({r["job"] for r in rows})
    missing = sorted(set(jobs) - {r["job"] for r in rows})
    assert not any(exit_codes) or awake() >= deadline - 5, exit_codes
    cells, per_root, full = summarize(rows, jobs, data)
    estimates = {case: estimate(cells[case], len(data[case].nodes)) for case in PLANTS}
    criteria = {}
    for case in PLANTS:
        by_cut = {depth: dict(rate=c["refuted"] >= .9 * TRIALS,
                             horizon=c["median_horizon"] is not None and c["median_horizon"] <= 64)
                  for depth, c in cells[case].items()}
        within_budget = estimates[case] is not None and estimates[case]["total_cpu_s"] <= FULL_CAP
        qualifies = within_budget and all(all(t.values()) for t in by_cut.values())
        criteria[case] = dict(cuts=by_cut, estimate_within_budget=within_budget, qualifies=qualifies)
    passing = sum(row["qualifies"] for row in criteria.values())
    checkpoint("HORIZONS", status="PARTIAL" if missing else "COMPLETE", cells=cells, rows=per_root)
    checkpoint("ROOT_SEARCH", status="COMPLETE" if len(full) == 5 else "PARTIAL", cases=full)
    move_reference["global_root_refuted"] = ("wrong-move" in full and not full["wrong-move"]["capped"]
                                             and full["wrong-move"]["complete"] == 0)
    checkpoint("STAGE1", status="PASS" if passing >= 3 else "FAIL", qualifying_plants=passing,
               cpu_s=sum(row["cpu_s"] for row in rows) + move_reference["cpu_s"],
               controller_cpu_s=process_time()-started_cpu, missing_jobs=missing, exit_codes=exit_codes,
               criteria=criteria, estimates=estimates, wrong_move=move_reference,
               stage2="AUTHORIZED" if passing >= 3 else "GATED", stage3="PENDING_G2" if passing >= 3 else "GATED")


if __name__ == "__main__":
    environment(WORK / "tmp")
    interruptible()
    {"intake": intake, "pilot": pilot}[argv[1]]()
