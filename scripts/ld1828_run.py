"""Run the opened W6 move-row ladder with synthetic packets only."""

import argparse
from collections import Counter
import ctypes
import os
from pathlib import Path
import random
import resource
import signal
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, task_info, utc, verify, write
from wd1806_data import answer_path, packet_path, replay
from wd1806_oracle import ladder, tiny

WORK = ROOT / "generated/ladder6_1828"
OUT = ROOT / "results/ladder6_1828_20261126"
TAGS = ("w6-en", "w6-fi", "dev-en", "dev-fi")
CONTROLS = ("w6-en-shuffle", "w6-fi-shuffle")
EXPECTED = ((21, 22), (18, 21), (23, 24), (18, 19))
LIMIT = 5 * 2**30
GUARD = WORK / "memory.dylib"
SEED = 18280001
ENUM_LIMIT = 16
RESERVE = 180
WIDTH = 6


def remaining():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    write(OUT / f"{name}.json", dict(utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
                                    remaining_awake_seconds=round(remaining(), 3), **fields))
    print(name, fields.get("status"), flush=True)


def check_clock(stage):
    assert remaining() > RESERVE, "Awake closeout reserve reached"
    return dict(stage=stage, free_bytes=free_disk())


def prior_artifacts():
    old = ROOT / "results/wide6_1806_20261126"
    dev = read(old / "DEV_INPUTS.json")["inputs"]
    archive = ROOT / "results/width83_1758_20261125"
    for tag in TAGS:
        if tag in dev:
            refs = dev[tag]
            answer = refs["evaluator"]
        else:
            refs = read(archive / f"INPUT_{tag}.json")
            answer = refs["evaluator_commitment"]
        assert ROOT / refs["packet"]["path"] == packet_path(tag)
        assert ROOT / answer["path"] == answer_path(tag)
        yield tag, verify(refs["packet"]), verify(answer)


def load(tag):
    source = tag.removesuffix("-shuffle")
    packet = read(WORK / f"{tag}.json") if tag in CONTROLS else read(packet_path(source))
    return packet, read(answer_path(source))


def used_order(packet):
    counts = Counter(x for body in packet["crib"] for x in body[:-1] if x)
    return sorted(counts, key=lambda x: (-counts[x], x))


def draws(packet, rng):
    order = used_order(packet)
    counts = Counter(x for body in packet["crib"] for x in body[:-1] if x)
    pairs = [(x, y) for x in sorted(order) for y in sorted(order) if x < y]
    nearby = Counter()
    for body in packet["crib"]:
        body = body[:-1]
        for i, x in enumerate(body):
            for gap, y in enumerate(body[i + 1:i + 5], 1):
                if x and y and x != y:
                    nearby[tuple(sorted((x, y)))] += 5 - gap
    frequent = sorted(pairs, key=lambda p: (-min(counts[x] for x in p), -sum(counts[x] for x in p), p))[:4]
    interleave = sorted(set(pairs) - set(frequent), key=lambda p: (-nearby[p], p))[:4]
    sample = rng.sample(sorted(set(pairs) - set(frequent) - set(interleave)), 4)
    return {"frequent": frequent, "interleaved": interleave, "random": sample}


def stage0():
    checkpoint("STAGE0_START", status="RUNNING", **check_clock(0))
    scripts = [pin(ROOT / "scripts" / name) for name in
               ("ft1578_runtime.py", "wd1806_data.py", "wd1806_oracle.py", "nj1606_common.py",
                "lw1780_layout.py", "fm1577_common.py")]
    overlap = dict(exact_prior=False, checked=["notes/IDEAS.md", "data/research-map.json"],
                   related={
                       "1259": "W6 all-row soft rounding and other width laws, with names/text given; no withheld-row ladder.",
                       "1663": "Exact two-row finite menus with 770 supplied letters and a hidden suffix; no full-text W6 ladder.",
                       "1758": "W6 proposals and width ladder, not controlled subsets of planted W6 move rows.",
                       "1806": "Exact one-row projections and reset-only all-row prefix SAT on these four decks.",
                       "1809": "Joint unknown supports, no exact conditional multi-row recovery.",
                       "1818": "Reset-anchored joint W6 search at all rows withheld, no intermediate rungs."})
    rng = random.Random(SEED)
    cases = {}
    frozen = {}
    for (tag, packet_ref, key_ref), expected in zip(prior_artifacts(), EXPECTED, strict=True):
        packet, key = load(tag)
        checked = replay(packet, key, WIDTH)
        projected = ladder(packet, key, WIDTH)
        got = (projected["unique_used_rows"], projected["used_rows"])
        assert got == expected, (tag, expected, got)
        cases[tag] = dict(packet=packet_ref, evaluator=key_ref, replay=checked,
                          unique=got[0], used=got[1], oracle_cpu_seconds=projected["oracle_cpu_seconds"])
        order = used_order(packet)
        frozen[tag] = dict(pairs=draws(packet, rng),
                           withheld={str(k): order[:k] for k in (4, 8, 16)} |
                                    {"all": rng.sample(order, len(order))})
    controls = {}
    for index, tag in enumerate(CONTROLS):
        packet, _ = load(tag.removesuffix("-shuffle"))
        seed = 18090003 if index == 0 else 18280003
        rng = random.Random(seed)
        changed = 0
        for body in packet["crib"]:
            tail = body[1:]
            rng.shuffle(tail)
            assert Counter(tail) == Counter(body[1:])
            changed += sum(a != b for a, b in zip(tail, body[1:], strict=True))
            body[1:] = tail
        destination = WORK / f"{tag}.json"
        write(destination, packet)
        controls[tag] = dict(source=tag.removesuffix("-shuffle"), seed=seed, changed=changed,
                             packet=pin(destination))
    for tag in TAGS:
        entry = frozen[tag]["withheld"]
        rest = [x for x in entry["all"] if x not in set(entry["16"])]
        entry["all"] = entry["16"] + rest
    write(OUT / "DRAWS.json", dict(seed=SEED, pairs_per_kind=4, pair_ties="ascending row IDs",
                                  interleave="sum of 5 minus gap over pairs separated by 1–4 updates",
                                  withheld_order="descending update count, then ascending ID for k ≤ 16; seeded remaining rows at all",
                                  cases=frozen))
    checkpoint("STAGE0", status="PASS", historical_overlap=overlap, reused_scripts=scripts,
               planted_messages=sum(c["replay"]["messages"] for c in cases.values()),
               historical_oracle_toys=tiny(), cases=cases, shuffled_controls=controls)


def hard_limits(cpu):
    resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu + 1))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def worker_env(limit=LIMIT):
    return dict(os.environ, LD1828_MEMORY_BYTES=str(limit), PYTHONMALLOC="malloc",
                DYLD_INSERT_LIBRARIES=str(GUARD))


def memory_smoke():
    free_disk()
    source = ROOT / "scripts/ld1828_memory.cpp"
    command = ["clang++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-dynamiclib", str(source), "-o", str(GUARD)]
    subprocess.run(command, check=True, timeout=60)
    cap = 64 * 2**20
    code = ("import ctypes; fn = ctypes.CDLL(None).ld1828_memory_limit; "
            f"fn.restype = ctypes.c_uint64; assert fn() == {cap}; "
            "print('installed', flush=True); bytearray(70_000_000)")
    free_disk()
    test = subprocess.run([sys.executable, "-B", "-c", code], env=worker_env(cap),
                          capture_output=True, timeout=30, preexec_fn=lambda: hard_limits(10))
    assert (test.stdout, test.returncode) == (b"installed\n", 75), test
    return dict(source=pin(source), binary=pin(GUARD), configured_bytes=LIMIT, smoke_bytes=cap,
                oversize_allocation_exit=test.returncode,
                method="Pre-exec Apple Silicon allocation guard with 25% footprint reserve and owned-child RSS check.")


def worker(request, destination):
    from ld1828_solver import search

    before = time.process_time()
    data = read(request)
    limit = ctypes.CDLL(None).ld1828_memory_limit
    limit.restype = ctypes.c_uint64
    assert limit() == LIMIT
    assert resource.getrlimit(resource.RLIMIT_CPU) == (data["budget"], data["budget"] + 1)
    # From here the solver may read only its projected input and update its own receipt.
    allowed = {path.resolve() for path in (request, destination, destination.with_suffix(".json.tmp"))}

    def guard(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            value = args[0].decode() if isinstance(args[0], bytes) else args[0]
            path = Path(value).resolve()
            protected = ("data", "generated", "notes", "raw", "results", "scratch")
            if path not in allowed and (
                any(path.is_relative_to(ROOT / folder) for folder in protected)
                or any(part.startswith(ROOT.name + "-") for part in path.parts)
            ):
                raise PermissionError(f"Unexported puzzle data: {path}")
        if event in {"subprocess.Popen", "os.exec", "os.posix_spawn", "os.fork"}:
            raise PermissionError("Single-process puzzle solver")

    sys.addaudithook(guard)

    def update(**fields):
        write(destination, dict(cpu_seconds=time.process_time() - before, **fields))

    result = search(data["packet"], data["q"], data["unknown"], data["limit"], data["budget"], update,
                    peel=data["peel"])
    update(**result)


def launch(tag, case, unknown, budget, limit, peel, *, all_used=False):
    free = free_disk()
    if remaining() <= RESERVE:
        raise TimeoutError("Awake closeout reserve reached")
    packet, truth = load(tag)
    ensure = read(OUT / "STAGE0.json")
    if tag in CONTROLS:
        verify(ensure["shuffled_controls"][tag]["packet"])
    else:
        verify(ensure["cases"][tag]["packet"])
    verify(ensure["cases"][tag.removesuffix("-shuffle")]["evaluator"])
    if all_used:
        assert set(used_order(packet)) <= set(unknown)
        # The opening rule fixes row zero. Final-only and unused rows can
        # be completed with identity, without reading any planted row.
        rows = [list(range(packet["n"])) for _ in range(packet["a"])]
    else:
        rows = truth["T"]
    packet = dict(packet, moves=[[x, row] for x, row in enumerate(rows) if x not in unknown])
    request = WORK / f"{case}.request.json"
    destination = WORK / f"{case}.worker.json"
    log = WORK / f"{case}.log"
    write(request, dict(packet=packet, q=truth["q"], unknown=unknown, budget=budget, limit=limit, peel=peel))
    if destination.exists():
        destination.unlink()
    launched = awake()
    reason = None
    peak = threads = 0
    command = [sys.executable, "-B", __file__, "worker", str(request), str(destination)]
    with log.open("w") as stream:
        process = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                                   preexec_fn=lambda: hard_limits(budget), env=worker_env())
        try:
            while True:
                pid, status, usage = os.wait4(process.pid, os.WNOHANG)
                if pid:
                    break
                rss, cpu, thread_count = task_info(process.pid)
                peak, threads = max(peak, rss), max(threads, thread_count)
                if rss >= LIMIT or thread_count > 1 or remaining() <= RESERVE:
                    reason = "RSS" if rss >= LIMIT else "THREADS" if thread_count > 1 else "AWAKE_CAP"
                    process.kill()
                    _, status, usage = os.wait4(process.pid, 0)
                    break
                time.sleep(0.25)
        except BaseException:
            if process.poll() is None:
                process.kill()
                process.wait()
            raise
        process.returncode = os.waitstatus_to_exitcode(status)
    receipt = read(destination) or {"status": "RUNNING", "unknown": unknown, "solutions": []}
    cpu = usage.ru_utime + usage.ru_stime
    if receipt["status"] == "RUNNING" or process.returncode:
        if reason == "AWAKE_CAP":
            receipt.update(status="AWAKE_CAP")
        elif reason == "RSS" or process.returncode == 75:
            receipt.update(status="MEMORY_CAP")
        elif process.returncode == -signal.SIGXCPU or cpu >= budget - 0.25:
            receipt.update(status="CPU_CAP")
        else:
            raise RuntimeError(f"{case}: {reason or process.returncode}\n{log.read_text()}")
    solutions = receipt.pop("solutions", [])
    graded = []
    for rows in solutions:
        table = dict(packet["moves"]) | {int(x): row for x, row in rows.items()}
        key = dict(q=truth["q"], T=[table[x] for x in range(packet["a"])], plaintext=packet["crib"])
        checks = replay(packet, key, WIDTH)
        compact = {x: [[i, src] for i, src in enumerate(rows[str(x)]) if i != src] for x in unknown}
        graded.append(dict(replay=checks, changed_from_plant=[x for x in unknown if table[x] != truth["T"][x]],
                           moves=compact))
    return dict(receipt, case=case, tag=tag, withheld=unknown, witnesses=graded, budget_cpu_seconds=budget,
                worker_cpu_seconds=round(cpu, 6), worker_awake_seconds=round(awake() - launched, 6),
                peak_rss_bytes=max(peak, usage.ru_maxrss), max_sampled_threads=threads,
                hard_memory_limit_bytes=LIMIT, free_bytes_before_launch=free, request=pin(request))


def protocol():
    from ld1828_checks import check, full_width_control
    check_clock("protocol")
    guard = memory_smoke()
    controls = check()
    width_controls = {}
    for tag in TAGS:
        packet, truth = load(tag)
        width_controls[tag] = full_width_control(packet, truth, used_order(packet))
    scripts = [pin(ROOT / "scripts" / f"ld1828_{name}.py") for name in ("run", "solver", "checks")]
    write(OUT / "PROTOCOL.json", dict(
        scope="Opened synthetic W6, 83 cards, nine messages, known reset and sites, all 1027 letters supplied.",
        shots=dict(pair_cpu=60, pair_enum_limit=ENUM_LIMIT, small_ladder_cpu=300, large_ladder_cpu=900,
                   top_minimum_replay_decks=3, stage1_minimum_certified_pairs=40, stage1_maximum_cpu_caps=4),
        rule=[
            "Fold supplied actions with the 1806 position projection. Keep each glyph's first and successive sightings.",
            "Pin single free arcs from both ends, including off-support identities when all six moved sites are forced.",
            "With several free rows, enumerate small projected upper sets using the 1806 single-row code on target-only paths.",
            "Share legal width-six permutation arcs across all paths. Encode two-action paths exactly; learn sound touch clauses and exact path conflicts for longer paths.",
            "Spend two CPU seconds per open row on exact joint projection with others free, up to four distinct row witnesses.",
            "Promote only proved singleton rows. Explore complete menus smallest first, lexicographic row ID on ties, depth first with contradiction backtracking.",
            "A replayable joint witness selects its own branch first. Open lists stay unrestricted; the exact SAT backend searches their remaining choices.",
            "All-rung rows unused by updates take identity without using their planted values."
        ],
        reporting=[
            "Pair uniqueness requires exhaustive enumeration with one answer or a forced-arc proof.",
            "At the 16-witness quota the exact count is unknown. Multiple witnesses plus the verified plant certify equivalence.",
            "CPU caps count separately from the 16-witness quota. A capped pair with two full replays still has a certified nontrivial class.",
            "The two controls must be proved keyless to pass Stage 1. At the top they may be keyless or capped with no witnesses.",
            "No Eye input or recovery gate credit. All letters in this benchmark are supplied."
        ],
        solver=scripts, draws=pin(OUT / "DRAWS.json"), precheck=pin(OUT / "STAGE0.json"), finite_controls=controls,
        full_width_controls=width_controls, memory_guard=guard,
        dependencies=dict(python=sys.version.split()[0], pysat=__import__("pysat").__version__)))


def frozen_commit():
    seal = read(OUT / "PROTOCOL.json")
    for item in [*seal["solver"], seal["draws"], seal["precheck"], seal["memory_guard"]["source"],
                 seal["memory_guard"]["binary"], *read(OUT / "STAGE0.json")["reused_scripts"]]:
        verify(item)
    relative = (OUT / "PROTOCOL.json").relative_to(ROOT)
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", str(relative)], text=True).strip()
    assert commit
    stored = subprocess.check_output(["git", "show", f"{commit}:{relative}"])
    assert stored == (ROOT / relative).read_bytes()
    return commit


def stage1():
    checkpoint("STAGE1_START", status="RUNNING", freeze_commit=frozen_commit(), **check_clock(1))
    draws = read(OUT / "DRAWS.json")["cases"]
    trials = []
    for tag in (*TAGS, *CONTROLS):
        for kind, pairs in draws[tag.removesuffix("-shuffle")]["pairs"].items():
            for index, pair in enumerate(pairs, 1):
                case = f"pair-{tag}-{kind}-{index}"
                result = launch(tag, case, pair, 60, ENUM_LIMIT, False)
                witnesses = result["witnesses"]
                if tag in CONTROLS:
                    grade = "control_keyless" if result["status"] == "KEYLESS" else result["status"]
                elif result["status"] == "ENUMERATED" and len(witnesses) == 1:
                    assert not witnesses[0]["changed_from_plant"]
                    grade = "unique"
                elif any(w["changed_from_plant"] for w in witnesses):
                    assert result["status"] != "KEYLESS"
                    grade = "equivalent"
                    if result["status"] == "ENUMERATED":
                        assert any(not w["changed_from_plant"] for w in witnesses)
                else:
                    assert result["status"] in ("CPU_CAP", "AWAKE_CAP")
                    grade = "unresolved"
                trials.append(dict(result, kind=kind, grade=grade,
                                   plant_in_list=None if tag in CONTROLS else
                                   any(not w["changed_from_plant"] for w in witnesses)))
                print(case, grade, result["status"], result["worker_cpu_seconds"], flush=True)
                write(WORK / "pairs-progress.json", trials)
                if result["status"] == "AWAKE_CAP":
                    checkpoint("STAGE1", status="AWAKE_CAP", trials=trials)
                    return
    plants = [row for row in trials if row["tag"] in TAGS]
    controls = [row for row in trials if row["tag"] in CONTROLS]
    groups = {kind: dict(Counter(row["grade"] for row in plants if row["kind"] == kind))
              for kind in ("frequent", "interleaved", "random")}
    certified = sum(row["grade"] in ("unique", "equivalent") for row in plants)
    caps = sum(row["status"] == "CPU_CAP" for row in plants)
    keyless = sum(row["status"] == "KEYLESS" for row in controls)
    checkpoint("STAGE1", status="PASS" if certified >= 40 and caps <= 4 and keyless == 24 else "FAIL",
               certified=certified, plant_cpu_caps=caps, controls_keyless=keyless, groups=groups,
               cpu_seconds=round(sum(row["worker_cpu_seconds"] for row in trials), 3), trials=trials)


def stage2():
    stage1_receipt = read(OUT / "STAGE1.json")
    if stage1_receipt["status"] != "PASS":
        checkpoint("STAGE2", status="SKIPPED", reason="Stage 1 gate did not pass", trials=[])
        return
    checkpoint("STAGE2_START", status="RUNNING", freeze_commit=frozen_commit(), **check_clock(2))
    schedule = read(OUT / "DRAWS.json")["cases"]
    trials = []
    for rung in ("4", "8", "16", "all"):
        for tag in (*TAGS, *CONTROLS) if rung == "all" else TAGS:
            row_order = schedule[tag.removesuffix("-shuffle")]["withheld"][rung]
            if tag in CONTROLS:
                used = set(used_order(load(tag)[0]))
                row_order = [x for x in row_order if x in used] + sorted(used - set(row_order))
            result = launch(tag, f"ladder-{rung}-{tag}", row_order,
                            300 if rung in ("4", "8") else 900, 1, True, all_used=rung == "all")
            trials.append(dict(result, rung=rung))
            print(rung, tag, result["status"], result["rows_left"], result["worker_cpu_seconds"], flush=True)
            write(WORK / "ladder-progress.json", trials)
            if len(trials) == 1 and result["status"] != "SOLVED":
                checkpoint("STAGE2", status="POWER_CHECK_FAIL", trials=trials)
                return
            if result["status"] == "AWAKE_CAP":
                checkpoint("STAGE2", status="AWAKE_CAP", trials=trials)
                return
    top = sum(row["status"] == "SOLVED" and row["rung"] == "all" and row["tag"] in TAGS for row in trials)
    clean = all(not row["witnesses"] for row in trials if row["tag"] in CONTROLS)
    checkpoint("STAGE2", status="PASS" if top >= 3 and clean else "FAIL", top_replays=top,
               controls_without_key=clean, cpu_seconds=round(sum(row["worker_cpu_seconds"] for row in trials), 3),
               trials=trials)


def main():
    environment(WORK / "tmp")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["stage0", "protocol", "stage1", "stage2", "worker"])
    parser.add_argument("paths", nargs="*", type=Path)
    args = parser.parse_args()
    if args.mode == "worker":
        worker(*args.paths)
    else:
        globals()[args.mode]()


if __name__ == "__main__":
    main()
