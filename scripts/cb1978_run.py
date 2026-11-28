"""Clock, two-worker schedule and independent witness checks for step 1978."""
from importlib.metadata import version
from itertools import combinations
from random import SystemRandom
import subprocess
import sys

from cm1959_run import CONTROLS, PILOT, PARENT_INPUTS, committed
from cz1759_model import prefix_lengths
from ft1578_runtime import (ROOT, awake, environment, free_disk, interruptible, pin,
                            read, utc, verify, write)
from jl1966_cases import make_pattern, score
from jl1966_run import compiler_version, frozen_packet, receipt
import mf1956_run as guard

OUT = ROOT / "results/crossbody_1978_20261128"
WORK = OUT / "generated"
LAUNCHER = WORK / "jc1978-v1"
OLD = ROOT / "results/joinlow_1966_20261128"
LADDER = (24, 18, 12)
VALIDATION_RUNGS = (36, *LADDER)
FULL = "abc"
CAP = 900
LONG_CAP = 3600
FREEZE = OUT / "FREEZE.json"
SEEDS = OUT / "FRESH_SEEDS.json"


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    record = dict(utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
                  free_bytes=free_disk(), **fields)
    write(OUT / f"{label}.json", record)
    print(label, record.get("status"), record["awake_seconds"], flush=True)
    return record


def stage(label, seconds=None):
    start = read(OUT / "START.json")
    now = awake()
    deadline = start["start_awake"] + start["hard_awake_seconds"] - 150
    if label == "STAGE0":
        deadline = min(deadline, start["start_awake"] + 1200)
    elif seconds is not None:
        deadline = min(deadline, now + seconds)
    if now >= deadline:
        raise TimeoutError(f"Awake deadline reached before {label}")
    checkpoint(f"{label}_START", status="RUNNING", deadline_awake=deadline)
    return deadline


def launch(args, log, deadline, cap):
    free_disk()
    started = awake()
    if started >= deadline:
        raise TimeoutError("Awake deadline reached before worker launch")
    cmd = [str(LAUNCHER), str(5 << 30), str(cap), sys.executable, "-B",
           str(ROOT / "scripts/cb1978_worker.py"), *map(str, args)]
    with log.open("xb") as stream:
        child = subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT, cwd=ROOT)
    return dict(process=child, utc=utc(), start=started, peak=0, threads=0,
                stdout=log, cpu_outer=cap)


def batch(jobs, deadline, cap):
    specs = [(tag, ("solve", path, mode, families, cap), path.with_name("worker.log"), cap)
             for tag, (path, mode, families) in jobs.items()]
    processes = guard.run_batch(specs, deadline)
    rows = {}
    for tag, (path, _, _) in jobs.items():
        if processes[tag].get("watchdog") == "AWAKE_LIMIT_BEFORE_START":
            rows[tag] = dict(status="AWAKE_LIMIT_BEFORE_START", process=processes[tag],
                             input=pin(path), budget_cpu_seconds=cap, witness_count=0)
            continue
        row = receipt(path, processes[tag], cap)
        row["timeline"] = read(path.with_name("timeline.json")) or []
        rows[tag] = row
    return rows


def intake():
    end = stage("STAGE0")
    subprocess.run(["clang", "-O2", "scripts/jl1966_limit.c", "-o", LAUNCHER],
                   check=True, timeout=60)
    path = frozen_packet(WORK / "intake/FI1", 36, "FI1")
    archived = read(OLD / "K36_v2.json")["cases"]["FI1"]
    verify(archived["input"], path)
    archive_path = ROOT / archived["witnesses"]["path"]
    row = batch({"FI1": (path, "first", "legacy")}, end, 900)["FI1"]
    score(row, "FI1")
    assert row["read"] and row["reencrypted_messages"] == 9
    witness = path.with_name("witnesses.json")
    archive_matches = all(pin(witness)[key] == archived["witnesses"][key]
                          for key in ("bytes", "sha256"))
    if archive_path.exists():
        assert verify(archived["witnesses"], archive_path)
    plan = read(OLD / "FREEZE.json")
    opening = [tuple(row) for row in read(ROOT / plan["frame"]["path"])["framing"]["opening_pairs"]]
    old_pack = read(OLD / "PRACTICE_PACKETS.json")["bodies"]
    shaped = {}
    for tag in PILOT:
        truth = read(PARENT_INPUTS / f"{tag}-answer.json")
        assert truth is not None
        plain = prefix_lengths(truth["plaintext"])
        crypt = prefix_lengths(old_pack[f"{tag}/plant"]["ciphertext"])
        shaped[tag] = dict(plaintext_matches=plain == opening, ciphertext_matches=crypt == opening,
                           plaintext_depth_counts=depth_counts(plain), ciphertext_depth_counts=depth_counts(crypt))
    checkpoint("STAGE0", status="PASS", baseline=row, archived_witness_matches=archive_matches,
               archived_witness=archived["witnesses"], opening_tree=shaped)


def depth_counts(pairs):
    return {depth: sum(row[2] == depth for row in pairs) for depth in sorted({r[2] for r in pairs})}


def validate_and_freeze():
    end = stage("STAGE1", 3600)
    intake_row = read(OUT / "STAGE0.json")
    assert intake_row["archived_witness_matches"]
    assert all(row["plaintext_matches"] and row["ciphertext_matches"]
               for row in intake_row["opening_tree"].values())
    validation_dir = WORK / "validation"
    validation_dir.mkdir()
    toys = OUT / "TOYS.json"
    cases = [("toys", ("toys", toys), validation_dir / "toys.log", CAP)]
    destinations = {}
    for k in VALIDATION_RUNGS:
        for tag in PILOT:
            label = f"{tag}/K{k}"
            path = frozen_packet(validation_dir / tag / f"K{k}", k, tag)
            truth = PARENT_INPUTS / f"{tag}-answer.json"
            output = path.with_name("planted.json")
            destinations[label] = output
            cases.append((label, ("planted", path, truth, output), path.with_name("worker.log"), CAP))
    raw = guard.run_batch(cases, end)
    planted = {label: read(path) for label, path in destinations.items()}
    assert all(row["status"] == "PASS" for row in planted.values()), raw
    assert read(toys)["status"] == "PASS" and all(row["returncode"] == 0 for row in raw.values())
    replay_path = frozen_packet(validation_dir / "all-off", 36, "FI1")
    off = batch({"off": (replay_path, "first", "off")}, end, CAP)["off"]
    score(off, "FI1")
    assert off["read"] and off["witnesses"]["sha256"] == intake_row["archived_witness"]["sha256"]
    checkpoint("STAGE1_VALIDATION", status="PASS", exact_all_off_witness=off, toy_receipt=pin(toys),
               planted=planted, process_receipts=raw)
    old_plan = read(OLD / "FREEZE.json")
    inherited = [*old_plan["source"], old_plan["frame"], old_plan["source_plan"],
                 *old_plan["fresh_books"].values()]
    for item in inherited:
        verify(item)
    source = [*inherited, pin(ROOT / "scripts/cm1959_model.py"),
              pin(ROOT / "scripts/jc1962_model.py"),
              *[pin(path) for path in sorted((ROOT / "scripts").glob("cb1978_*.py"))]]
    assert awake() < end
    write(FREEZE, dict(
        solver="jc1978-v1", baseline="jc1966-v2", family_version="abc-v1",
        family_definitions=dict(a="Exact same prior space history implies equal decks. Channel glyph "
                                  "agreement or disagreement to aligned read-site agreement.",
                                b="A space's emitted card leaves the advance at space_site−1. "
                                  "One shared move determines its destination across all histories. "
                                  "Add same-glyph returns within n clocks and different-glyph "
                                  "exclusions over the first four clocks, conditional on no later space.",
                                c="Project family a directly onto the aligned current space flags."),
        inputs=pin(OLD / "PRACTICE_PACKETS.json"), pilot_tags=list(PILOT),
        pilot_key_withheld=True, space_site=0, crib="First k body cells per message, spaces and "
                                               "ordinary equality only, same tokens across bodies.",
        ladders=list(LADDER), controls=list(CONTROLS), workers=2, worker_cpu_seconds=CAP,
        diagnostic_cpu_seconds=LONG_CAP, diagnostic_interval_cpu_seconds=300,
        diagnostic_select="Prefer most pilot prefix keys ranked from deepest to shallowest horizon, "
                          "then most root-bound reader sites summed over both pilots, then most "
                          "conflicts per CPU second summed over both. Choose v2 on a tie.",
        diagnostic_wall="If neither solves and each deck's bound reader count stays flat from "
                        "the first full-horizon 300-second sample to the end, no 48-hour job. "
                        "A read by 3600 CPU seconds warrants an 18-cell long job.",
        early_stop="Stop after information pilot if neither pilot has any beyond-crib tied cells "
                   "at either cut. Descend from 24 only while full v1 reads at least one deck. "
                   "Run each family alone on both decks only at the lowest successful depth.",
        branch_on_read="At the selected depth run both controls of each kind, class-blocking "
                       "on pilot witnesses and a four-case fresh panel.",
        read_score="All 1,027 positions match after one bijection on uncribbed names, "
                   "with all nine messages re-encrypted. Pilot and fresh use the same rule.",
        fresh=dict(labels=old_plan["fresh_labels"], editions=old_plan["fresh_books"],
                   input_protocol="Generate the same opening tree using the step 1966 continuation.",
                   seed_draw="Four independent 128-bit seeds after the freeze is pushed. Push seeds "
                             "before generation, seal all candidate outputs before grading.",
                   threshold="3/4 plus both keyless controls of each kind"),
        source=source, launcher=pin(LAUNCHER), python=sys.version,
        python_sat=version("python-sat"), scipy=version("scipy"), compiler=compiler_version(),
        disk_floor_gib=6, private_memory_gib_per_worker=5, awake_limit_seconds=12600))
    checkpoint("STAGE1", status="READY_TO_PUSH", freeze=pin(FREEZE))


def information():
    stage("STAGE2", 900)
    plan = read(FREEZE)
    assert committed(FREEZE)
    for item in [*plan["source"], plan["inputs"], plan["launcher"]]:
        verify(item)
    recorded = read(OLD / "PRACTICE_PACKETS.json")["bodies"]
    from mf1956_model import opening_tree

    table = {}
    for tag in PILOT:
        case = recorded[f"{tag}/plant"]
        truth = read(PARENT_INPUTS / f"{tag}-answer.json")
        ciphertext, plain = case["ciphertext"], truth["plaintext"]
        _, paths, _ = opening_tree(ciphertext)
        space = case["reader_count"] - 1
        table[tag] = {}
        for k in (24, 12):
            cells, ties, differences, body_cells, body_ties = set(), set(), set(), set(), set()
            equality_edges, inequality_edges, merged_edges = set(), set(), set()
            for a, b in combinations(range(len(plain)), 2):
                same_history = True
                for t in range(min(len(plain[a]), len(plain[b]))):
                    if not same_history:
                        break
                    assert (plain[a][t] == plain[b][t]) == (ciphertext[a][t] == ciphertext[b][t])
                    if t >= k:
                        i, j = paths[a][t], paths[b][t]
                        edge = tuple(sorted((i, j)))
                        if i == j:
                            merged_edges.add(edge)
                        else:
                            cells.update(edge)
                            body_cells.update(((a, t), (b, t)))
                            if ciphertext[a][t] == ciphertext[b][t]:
                                ties.update(edge)
                                body_ties.update(((a, t), (b, t)))
                                equality_edges.add(edge)
                            else:
                                differences.update(edge)
                                inequality_edges.add(edge)
                    same_history = (plain[a][t] == space) == (plain[b][t] == space)
            table[tag][k] = dict(distinct_trie_cells_compared=len(cells),
                                 distinct_trie_cells_tied_equal=len(ties),
                                 distinct_trie_cells_tied_unequal=len(differences),
                                 distinct_body_cells_compared=len(body_cells),
                                 distinct_body_cells_tied_equal=len(body_ties),
                                 equality_edges=len(equality_edges), inequality_edges=len(inequality_edges),
                                 trie_cells_already_merged=len(merged_edges))
    proceed = any(entry["distinct_trie_cells_compared"] for rows in table.values() for entry in rows.values())
    checkpoint("STAGE2", status="CONTINUE" if proceed else "STOP_NO_LINKS", rows=table,
               interpretation="Count either equality or inequality as a comparison. "
                              "Report equality ties separately. Exclude already merged trie cells.")


def find_plant(tag, k, label):
    return frozen_packet(WORK / label / tag, k, tag)


def score_plants(rows):
    for key, row in rows.items():
        score(row, key.rsplit("/", 1)[-1])


def rung(k, end):
    jobs = {}
    for tag in PILOT:
        jobs[f"v1/{tag}"] = (find_plant(tag, k, f"ladder/K{k}/v1"), "first", FULL)
        if k == 24:
            jobs[f"v2/{tag}"] = (find_plant(tag, k, f"ladder/K{k}/v2"), "first", "legacy")
    cases = batch(jobs, end, CAP)
    score_plants(cases)
    reads = [key for key, row in cases.items() if key.startswith("v1/") and row["read"]]
    checkpoint(f"K{k}", status="READ" if reads else "NO_READ", k=k, reads=reads, cases=cases)
    return reads


def diagnostic_rank(rows):
    shape = [row.get("progress", {}).get("shape", {}) for row in rows]
    prefix_keys = [sum(any(item["horizon"] == h and item["status"] == "PREFIX_KEY"
                           for item in s.get("warm_horizons", ())) for s in shape)
                   for h in (56, 36, 24)]
    bound = sum(row.get("progress", {}).get("progress_metrics", {}).get("bound_reader_count", 0)
                for row in rows)
    rate = sum(row.get("progress", {}).get("solver", {}).get("conflicts", 0) /
               max(1, row["process"].get("process_cpu_seconds", 0)) for row in rows)
    return [*prefix_keys, bound, round(rate, 6)]


def diagnostic(rung_24):
    end = stage("STAGE5")
    rank = {arm: diagnostic_rank([rung_24[f"{arm}/{tag}"] for tag in PILOT])
            for arm in ("v1", "v2")}
    winner = "v1" if rank["v1"] > rank["v2"] else "v2"
    mask = FULL if winner == "v1" else "legacy"
    checkpoint("STAGE5_SELECTION", status="SELECTED", arm=winner, metrics=rank)
    jobs = {tag: (find_plant(tag, 24, f"long/{winner}"), "first", mask) for tag in PILOT}
    rows = batch(jobs, end, LONG_CAP)
    score_plants(rows)
    trends = {}
    for tag, row in rows.items():
        last = row.get("progress", {}).get("progress_metrics", {})
        horizon = row.get("progress", {}).get("shape", {}).get("active_horizon")
        full_samples = [s for s in row.get("timeline", []) if s["horizon"] == horizon
                        and s["target_cpu_seconds"] >= 300]
        bound_values = [s["bound_reader_count"] for s in full_samples]
        if bound_values and "bound_reader_count" in last:
            bound_values.append(last["bound_reader_count"])
        trends[tag] = dict(full_horizon=horizon, samples=len(full_samples),
                           first_bound=min(bound_values[:1], default=None),
                           last_bound=bound_values[-1] if bound_values else None,
                           flat=len(bound_values) >= 2 and len(set(bound_values)) == 1)
    reads = sum(row["read"] for row in rows.values())
    if reads:
        recommendation = "YES_FOR_18"
    elif all(row["status"] == "CAPPED" for row in rows.values()) and all(
            item["flat"] for item in trends.values()):
        recommendation = "NO_FLAT_BOUND_COUNTS"
    else:
        recommendation = "NO_DEMONSTRATED_READ_OR_FLAT_WALL"
    return checkpoint("STAGE5", status="READ" if reads else "NO_READ", selected_arm=winner,
                      selection=rank, trends=trends, long_job=recommendation, cases=rows)


def ablations(k):
    end = stage("ABLATIONS")
    jobs = {f"{mask}/{tag}": (find_plant(tag, k, f"ablations/K{k}/{mask}"), "first", mask)
            for mask in FULL for tag in PILOT}
    rows = batch(jobs, end, CAP)
    score_plants(rows)
    return checkpoint("ABLATIONS", status="COMPLETE", k=k, cases=rows)


def controls(k):
    end = stage("CONTROLS")
    jobs = {(key := f"{kind}/{tag}"):
            (frozen_packet(WORK / "controls" / key, k, tag, kind), "first", FULL)
            for kind in CONTROLS for tag in PILOT}
    rows = batch(jobs, end, CAP)
    return checkpoint("CONTROLS", status="COMPLETE", k=k, cases=rows,
                      keyless=sum(row["status"] == "KEYLESS" for row in rows.values()))


def classes(k, practice):
    end = stage("CLASSES")
    jobs = {}
    for tag in PILOT:
        row = practice[f"v1/{tag}"]
        if not row["read"]:
            continue
        path = find_plant(tag, k, f"classes/K{k}")
        first = read(ROOT / row["witnesses"]["path"])[0]
        write(path.with_name("blocked_replay.json"), first["plaintext"])
        jobs[tag] = path, "classes", FULL
    rows = batch(jobs, end, CAP)
    for tag, row in rows.items():
        stats = row["progress"]
        if stats.get("class_search_exhausted") and row["status"] in ("NO_SECOND", "SECOND_CLASS"):
            row["exact_classes"] = 1 + row["witness_count"]
        row["class_count_lower_bound"] = 1 + row["witness_count"]
    return checkpoint("CLASSES", status="COMPLETE", k=k, cases=rows)


def git(*arguments, check=True):
    return subprocess.run(["git", *arguments], cwd=ROOT, check=check, timeout=120)


def commit_push(message, *paths):
    git("add", "--", *paths)
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"],
                   cwd=ROOT, check=True, timeout=120)
    git("commit", "-m", message)
    for attempt in range(4):
        if git("push", "origin", "main", check=False).returncode == 0:
            return
        if attempt < 3:
            git("pull", "--rebase", "origin", "main")
    raise RuntimeError("origin main rejected four push attempts")


def fresh(k):
    from jl1966_fresh import generate

    end = stage("FRESH")
    freeze_revision = committed(FREEZE)
    plan = read(OLD / "FREEZE.json")
    rng = SystemRandom()
    seeds = {tag: f"{rng.getrandbits(128):032x}" for tag in plan["fresh_labels"]}
    assert not SEEDS.exists()
    write(SEEDS, dict(freeze_commit=freeze_revision, utc=utc(), seeds=seeds, k=k))
    commit_push("Pin step 1978 fresh shared-opening practice seeds", SEEDS)
    assert committed(SEEDS)
    sources, evaluator, records = generate(plan, seeds, WORK / "fresh", k)
    paths = {}
    for tag, source in sources.items():
        paths[tag] = make_pattern(WORK / "fresh-solver" / tag / "input.json", read(source))
    write(OUT / "FRESH_DRAWS.json", records)
    rows = batch({tag: (path, "first", FULL) for tag, path in paths.items()}, end, CAP)
    checkpoint("FRESH_SEALED", status="SEALED", k=k, output=rows)
    for tag, row in rows.items():
        score(row, tag, evaluator)
    return checkpoint("FRESH", status="COMPLETE", k=k, cases=rows,
                      reads=sum(row["read"] for row in rows.values()))


def experiment():
    result = read(OUT / "STAGE2.json")
    assert result and committed(FREEZE)
    if result["status"] == "STOP_NO_LINKS":
        checkpoint("DECISION", status="NO_LINKS", selected_k=None)
        return
    stage("STAGE3")
    selected = None
    rung_24 = None
    for k in LADDER:
        end = stage(f"K{k}")
        reads = rung(k, end)
        if k == 24:
            rung_24 = read(OUT / "K24.json")["cases"]
        if not reads:
            break
        selected = k
    checkpoint("STAGE3", status="COMPLETE", selected_k=selected)
    if selected:
        stage("STAGE4")
        ablations(selected)
        nulls = controls(selected)
        classes(selected, read(OUT / f"K{selected}.json")["cases"])
        panel = fresh(selected)
        checkpoint("STAGE4", status="COMPLETE", selected_k=selected,
                   controls_keyless=nulls["keyless"], fresh_reads=panel["reads"])
        checkpoint("DECISION", status="READ_BRANCH", selected_k=selected)
    elif all(rung_24[f"v1/{tag}"]["status"] == "CAPPED" for tag in PILOT):
        result = diagnostic(rung_24)
        checkpoint("DECISION", status="LONG_BRANCH", selected_k=None, long_job=result["long_job"])
    else:
        checkpoint("DECISION", status="NO_AUTHORIZED_BRANCH", selected_k=None,
                   reason="v1 did not read and did not cap on both pilot decks.")


if __name__ == "__main__":
    environment(WORK)
    interruptible()
    guard.launch = launch
    globals()[sys.argv[1]]()
