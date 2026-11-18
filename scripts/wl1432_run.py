"""Verify, freeze and time lazy word branching on revealed L1249 practice."""
from datetime import datetime
import ctypes
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path

import wf1431_run as prior
import gf1430_inputs as packets
from cr1413_common import physical
from lb1394_common import GIB, ROOT, awake, evaluate_witness, load, pin, rows, verify_pin, write
from wf1431_inputs import CASES, NULL, prefix_packet, toy
from wl1432_build import materialize

WORK = ROOT / "generated/wl1432"
OUT = ROOT / "results/wordlazy_1432_20261118"
HISTORY = prior.OUT
OLD_WORK = prior.WORK
OLD_RULE = HISTORY / "FREEZE.json"
FROZEN = OUT / "FREEZE.json"
BINARY = WORK / "wordlazy"
SRC = WORK / "wordlazy.cpp"
SNAP = WORK / "wl1432_snapshots.h"
WATCH = prior.watchdog
PILOT = [("pilot_words", "pilot", 1200, True), ("pilot_letters", "pilot", 1200, False)]
PANEL = [(case, case, 1800, True) for case in CASES] + [
    (NULL, NULL, 1200, True), ("letters_fi0", "fi0", 900, False)]
RANK_CAP = 300
STAGE0_SPEED_CAP = 120
SELECTORS = ("C1", "R2", "guarded_R0")


def initialize():
    WATCH.WORK, WATCH.OUT = WORK, OUT
    start_path = OUT / "START.json"
    start = load(start_path)
    if "start_awake" not in start:
        delay = (datetime.fromisoformat(start["recorded_utc"]) -
                 datetime.fromisoformat(start["start_utc"])).total_seconds()
        start.update(start_awake=start["monotonic_ns"]/1e9-delay,
                     initial_free_bytes=start["disk_free_bytes"],
                     clock="macOS CLOCK_UPTIME_RAW", worker_limit=2,
                     rss_limit_bytes=4*GIB, min_free_bytes=6*GIB, spill_limit_bytes=15*GIB)
        write(start_path, start)
    WATCH.initialize()
    prior.WORK, prior.OUT, prior.BINARY = WORK, OUT, BINARY
    packets.WORK = WORK
    # Keep the previous build, bodies, packet bytes, witnesses, and models read-only.
    prior.model_path = model_path


def model_path(language):
    return OLD_WORK / "sources" / f"words_{language}.txt"


before, checkpoint, result, seal = WATCH.before, WATCH.checkpoint, WATCH.result, prior.seal
packet_path, answer_path, numeric_answer = prior.packet_path, prior.answer_path, prior.numeric_answer


def run_children(calls):
    """Monitor at most two owned, single-process solver invocations."""
    assert 1 <= len(calls) <= 2
    libproc = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
    inspect = libproc.proc_pidinfo
    inspect.argtypes = (ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int)
    inspect.restype = ctypes.c_int
    active, finished = {}, {}

    def reap(tag, reason):
        proc, start, cap, disk, peak = active[tag]
        if reason and proc.poll() is None:
            proc.kill()
        code = proc.wait()
        finished[tag] = dict(returncode=code, watchdog=reason, seconds=awake()-start,
                             launch_free_bytes=disk, peak_rss_bytes=peak, awake_limit=cap)
        del active[tag]

    try:
        for tag, call, cap in calls:
            receipt = before(f"LAUNCH_{tag}", cap)
            with (WORK / "tmp" / f"{tag}.log").open("w") as log:
                start = awake()
                proc = subprocess.Popen(list(map(str, call)), cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
            active[tag] = (proc, start, cap, receipt["free_bytes"], 0)
        while active:
            disk_free = shutil.disk_usage(ROOT).free
            awake_time = awake()
            for tag, (proc, start, cap, disk, peak) in list(active.items()):
                if proc.poll() is not None:
                    reap(tag, None)
                    continue
                task = WATCH.TaskInfo()
                size = inspect(proc.pid, 4, 0, ctypes.byref(task), ctypes.sizeof(task))
                if size <= 0:
                    # A child can exit between poll and the kernel sample.
                    try:
                        proc.wait(timeout=.1)
                    except subprocess.TimeoutExpired:
                        size = inspect(proc.pid, 4, 0, ctypes.byref(task), ctypes.sizeof(task))
                    if proc.poll() is not None:
                        reap(tag, None)
                        continue
                peak = max(peak, task.resident)
                active[tag] = (proc, start, cap, disk, peak)
                reason = None
                if size <= 0:
                    reason = "memory watchdog could not inspect live child"
                elif peak >= 4*GIB:
                    reason = "4 GiB RSS"
                elif awake_time-start >= cap or WATCH.elapsed() >= WATCH.HARD-WATCH.CLOSEOUT:
                    reason = "awake time"
                elif disk_free < 6*GIB:
                    reason = "6 GiB disk"
                if reason:
                    reap(tag, reason)
            if active:
                time.sleep(.5)
    finally:
        for tag in list(active):
            reap(tag, "controller cleanup")
        for tag, fields in finished.items():
            spill = result(tag, "deferred")
            size = spill.stat().st_size if spill.is_file() else 0
            assert size <= 15*GIB
            checkpoint(f"CHILD_{tag}", **fields, spill_file_bytes=size)
            spill.unlink(missing_ok=True)
    for tag, fields in finished.items():
        if fields["returncode"] or fields["watchdog"]:
            log = (WORK / "tmp" / f"{tag}.log").read_text()[-2000:]
            raise RuntimeError(f"{tag} {fields}: {log}")


def launch(calls, *, strict=False):
    try:
        run_children(calls)
    except (RuntimeError, TimeoutError) as error:
        if strict:
            raise
        checkpoint("ERROR_" + calls[0][0], reason=str(error))


def command(tag, native, cap, *flags, lazy=True):
    if result(tag).exists():
        raise FileExistsError(result(tag))
    tail = ("--wl-lazy",) if lazy else ()
    return tag, [BINARY, native, result(tag), "--w4", "--w4-index", "--gf-l1249", *flags, *tail], cap+12


def search(tag, case, cap, words=True, *flags, key=None, keep=False, lazy=True):
    packet = load(packet_path(case))
    native = packets.packet_native(tag, packet, cap, key=key, keep=keep)
    model = ("--wf-words", model_path(packet["language"])) if words else ("--wf-letters",)
    return command(tag, native, cap, *model, *flags, lazy=lazy)


def inputs():
    previous = load(HISTORY / "INPUTS.json")
    record = dict(cases={}, letter_tables=previous["letter_tables"],
                  models={lang: specs["model"] for lang, specs in load(HISTORY / "CORPUS.json")["models"].items()})
    for spec in [*record["letter_tables"].values(), *record["models"].values()]:
        verify_pin(spec)
    for case, specs in previous["cases"].items():
        source = Path(specs["packet"]["path"])
        verify_pin(specs["packet"])
        packet_path(case).write_bytes((ROOT / source).read_bytes())
        packet = load(packet_path(case))
        item = dict(packet=verify_pin(specs["packet"], packet_path(case)))
        expected = specs["historical"]
        if "packet_source" in expected:
            native, spec = packets.port_packet(case)
            verify_pin(expected["packet_source"])
            assert native == packet
            item["independent_practice_source"] = spec
        else:
            item["independent_practice_source"] = verify_pin(expected["pinned_packet"], packet_path(case))
            verify_pin(expected["pinned_answer"], ROOT / f"generated/gf1430/inputs/{case}.answer.json")
        assert sum(x>=0 for row in packet["crib"] for x in row) == 385
        if case != NULL:
            verify_pin(specs["witness"])
            answer_path(case).write_bytes((ROOT / specs["witness"]["path"]).read_bytes())
            item["witness"] = verify_pin(specs["witness"], answer_path(case))
            assert len(evaluate_witness(load(answer_path(case)), packet)) == 1027
        record["cases"][case] = item
    pilot = load(HISTORY / "STAGE0.json")["pilot_packet"]["packet"]
    verify_pin(pilot)
    packet_path("pilot").write_bytes((ROOT / pilot["path"]).read_bytes())
    record["pilot"] = verify_pin(pilot, packet_path("pilot"))
    checkpoint("INPUTS", **record)


def build():
    src = verify_pin(load(HISTORY / "STAGE0.json")["source"])
    old = load(OLD_RULE)
    for spec in old["sources"]:
        verify_pin(spec)
    snapshot_header = ROOT / "scripts/ro1421_order.h"
    source, snapshots = materialize((ROOT / src["path"]).read_text(), snapshot_header.read_text())
    SRC.write_text(source)
    SNAP.write_text(snapshots)
    launch([("build_wordlazy", ["clang++", *WATCH.FLAGS, SRC, "-lcompression", "-o", BINARY], 120)],
           strict=True)
    return dict(old_materialized=src, snapshots_foundation=pin(snapshot_header),
                materialized=pin(SRC), snapshots=pin(SNAP), binary=pin(BINARY))


def coverage():
    # Same coverage calculation as 1431 on the byte-identical panel.
    from wf1431_inputs import coverage as original
    return original()


def first_metrics(tag, packet):
    terminal = load(result(tag))
    assert terminal["status"] == "FIRST" and terminal["certified_completions"] == 1, (tag, terminal["status"])
    record, = rows(result(tag, "alltexts.jsonl"))
    certificate, = rows(result(tag, "certificates.jsonl"))
    witness = record["witness"]
    text = bytes(symbol for body in witness["plaintext"] for symbol in body)
    assert physical(witness["plaintext"], witness, n=7, a=2) == packet["ciphertext"]
    assert all(clue < 0 or clue == symbol
               for crib, body in zip(packet["crib"], witness["plaintext"], strict=True)
               for clue, symbol in zip(crib, body, strict=True))
    assert len(text) == sum(map(len, packet["ciphertext"]))
    return certificate["text_sha256"], text, witness, dict(
        expanded=terminal["expanded"], first=certificate["seconds"], seal=seal(tag),
        word=load(result(tag, "word.json")), lazy=load(result(tag, "lazy.json")))


def stage0():
    before("STAGE0_START", 900)
    inputs()
    built = build()
    packet, expected, texts, tried, wrong = toy()
    model = WORK / "inputs/toy.words"
    model.write_text("2 0\nababbaab 2\nbbaab 1\n")
    native = packets.packet_native("toy", packet, 60, n=7, a=2, keep=True)
    bad = packets.packet_native("wrong", packet, 30, n=7, a=2, key=wrong, keep=True)
    launch([command("toy", native, 60, "--wf-words", model, "--all-keys"),
            command("wrong", bad, 30, "--wf-words", model, "--all-keys")], strict=True)
    census, negative = load(result("toy")), load(result("wrong"))
    keys = [tuple(key) for key in census["solutions"]]
    actual = {bytes(sum(r["witness"]["plaintext"], [])) for r in rows(result("toy", "alltexts.jsonl"))}
    assert census["status"] == "ALL" and census["certified_completions"] == len(expected)
    assert len(keys) == len(expected) and set(keys) == expected and actual == texts
    metric = load(result("toy", "word.json"))
    assert metric["word_children"] > 0 and metric["letter_children"] > 0
    assert negative["status"] == "UNSAT" and negative["certified_completions"] == 0
    checkpoint("CONTROL_TOY", keys=len(keys), texts=len(actual), brute_force_candidates=tried,
               wrong_row="UNSAT", seals=seal("toy")+seal("wrong"), metrics=metric)
    supplied, paths = {}, {}
    for pair in (CASES[:2], CASES[2:]):
        launch([search(f"round_{case}", case, 45, True, "--all-keys",
                       key=load(answer_path(case)), keep=True) for case in pair], strict=True)
        for case in pair:
            tag = f"round_{case}"
            terminal = load(result(tag))
            record, = rows(result(tag, "alltexts.jsonl"))
            actual = record["witness"]
            assert terminal["status"] == "ALL" and terminal["certified_completions"] == 1
            assert actual["plaintext"] == load(answer_path(case))["plaintext"]
            assert len(evaluate_witness(actual, load(packet_path(case)))) == 1027
            supplied[case] = dict(correct=1027, replayed=9, seal=seal(tag))
        # Independently compare the real lazy stream walk against 1431's walk.
        launch([search(f"reach_{case}", case, 180, True, "--wf-reach", numeric_answer(case))
                for case in pair], strict=True)
        for case in pair:
            output = result(f"reach_{case}")
            previous = load(HISTORY / "STAGE0.json")["planted_paths"][case]["path"]
            paths[case] = verify_pin(previous, output)
    checkpoint("CONTROL_REPLAY", supplied_keys=supplied, planted_paths=paths)

    first = small_first_control(packet, expected, texts, model)
    speed_check(built, first)


def speed_check(built, first):
    launch([search(f"speed_{mode}", "pilot", STAGE0_SPEED_CAP, lazy=lazy)
            for mode, lazy in (("lazy", True), ("eager", False))], strict=True)
    speed = {}
    for mode in ("lazy", "eager"):
        tag = f"speed_{mode}"
        state = load(result(tag))
        assert state["status"] in ("CAPPED", "ALL") and state["expanded"] > 0
        speed[mode] = dict(expanded=state["expanded"], seconds=state["elapsed_seconds"],
                           per_second=state["expanded"]/state["elapsed_seconds"], seal=seal(tag),
                           word=load(result(tag, "word.json")), lazy=load(result(tag, "lazy.json")))
    speed["ratio"] = speed["lazy"]["per_second"]/speed["eager"]["per_second"]
    checkpoint("STAGE0", status="PASS", built=built, speed=speed, lexicon_coverage=coverage(),
               toy=pin(OUT / "CONTROL_TOY.json"), replay=pin(OUT / "CONTROL_REPLAY.json"),
               first=pin(OUT / "CONTROL_FIRST.json"), first_known=first["known"],
               inputs=pin(OUT / "INPUTS.json"))


def small_first_control(packet, expected, texts, model):
    # The larger EN_a probes lacked a pair of certificates. Check agreement
    # on a small high-known variant with an independent exact witness set.
    flat, = texts
    sizes = list(map(len, packet["ciphertext"]))
    text = [list(flat[sum(sizes[:i]):sum(sizes[:i+1])]) for i in range(len(sizes))]
    counts = [7*size//8 for size in sizes]
    packet = prefix_packet(packet, text, counts)
    native = packets.packet_native("small_first", packet, 60, n=7, a=2)
    launch([command(f"small_first_{mode}", native, 60, "--wf-words", model, "--wl-first", lazy=lazy)
            for mode, lazy in (("eager", False), ("lazy", True))], strict=True)
    eager_hash, eager_text, eager_key, eager = first_metrics("small_first_eager", packet)
    lazy_hash, lazy_text, lazy_key, lazy = first_metrics("small_first_lazy", packet)
    assert eager_hash == lazy_hash and eager_text == lazy_text == flat
    assert packets.flat_key(eager_key, 7) == packets.flat_key(lazy_key, 7)
    assert packets.flat_key(lazy_key, 7) in expected
    return checkpoint("CONTROL_FIRST", hash=lazy_hash, same_certificate_text=True, same_key=True,
                      known=sum(counts), total=len(flat), correct=len(flat), deck=7, input=pin(native),
                      eager=eager, lazy=lazy)


def freeze():
    before("STAGE1_START", 60)
    stage0 = load(OUT / "STAGE0.json")
    assert stage0["status"] == "PASS"
    old = load(OLD_RULE)
    r2 = load(ROOT / old["r2"]["path"])
    assert (r2["chosen_rule"], r2["k"], r2["R2_agreement"], r2["readability_floor"]) == ("R2", 20, .98, -2.46)
    dependencies = [*old["sources"], *[pin(ROOT / "scripts" / filename) for filename in
                    ("wl1432_run.py", "wl1432_build.py", "wl1432_search.h", "bl1427_run.py", "ro1421_order.h")]]
    checkpoint("FREEZE", status="FROZEN_BEFORE_STAGES_2_AND_3", previous_rule=pin(OLD_RULE),
               stage0=pin(OUT / "STAGE0.json"), inputs=pin(OUT / "INPUTS.json"),
               build=stage0["built"], sources=dependencies, r2=old["r2"],
               guarded_r0_cutoffs=old["guarded_r0_cutoffs"], selection=old["selection"],
               science_rule=old["science_rule"], readability_floor=old["readability_floor"],
               minimum_correct=1007, pilot=PILOT, panel=PANEL, ranking_seconds=RANK_CAP,
               language=old["language"],
               search="One queue item per live successor stream. Merge raw model scores by emitted length "
                      "under the 1431 path priority: cumulative log2 score per explicit character "
                      "plus 1.5 times the decided fraction. The proposal credits the parent and explicit "
                      "emissions; unknowable forced progress is credited after propagation. "
                      "Tie by proposed progress, depth and queue serial; model score ties within a length "
                      "use lexical order and word precedence. No lookahead propagation. Pop, advance the "
                      "parent cursor, apply all explicit emissions with the exact 1428 transitions, then "
                      "close implied prefixes. A surviving child immediately expands at its realized "
                      "priority, which is at least the popped proposal score. Key-only splitting "
                      "and the fallback restriction follow 1431. A pop can reject a prefix if "
                      "an earlier pop proved the same prefix contradictory at the same parent. "
                      "No beam or candidate limits.",
               rank="Follow each planted path using 1431's exact trie and fallback oracle. "
                    "Sum log2 of surviving raw child ranks per decision; prefer the planted word "
                    "when present. Compare with the 1430 letter costs. Diagnostic only.",
               stage2_rule="Report results and always proceed to Stage 3.",
               control_EN_a="Uses the five-eighths letter arm from Stage 2.",
               answers=old["answers"], spill_bytes=15*GIB, watchdog_rss_bytes=4*GIB,
               concurrency=2, disk_floor_bytes=6*GIB,
               optional_seconds=1200, optional_known=253)


def verified():
    rule = load(FROZEN)
    committed = subprocess.check_output(["git", "show", f"origin/main:{FROZEN.relative_to(ROOT)}"],
                                        cwd=ROOT, timeout=30)
    assert committed == FROZEN.read_bytes(), "freeze must reach origin/main before benchmarking"
    for spec in [rule["stage0"], rule["inputs"], rule["r2"], rule["guarded_r0_cutoffs"],
                 rule["previous_rule"], *rule["sources"], *rule["build"].values()]:
        verify_pin(spec)
    inventory = load(OUT / "INPUTS.json")
    for spec in [inventory["pilot"], *inventory["models"].values(), *inventory["letter_tables"].values(),
                 *[case["packet"] for case in inventory["cases"].values()]]:
        verify_pin(spec)
    return rule


def grade(tag, case, truth, cap, rule):
    child_path = OUT / f"CHILD_{tag}.json"
    child = load(child_path) if child_path.is_file() else {}
    try:
        row = prior.grade(tag, case, truth, cap, rule)
    except (AssertionError, OSError, ValueError) as error:
        if not child.get("watchdog"):
            raise
        # A watchdog may interrupt either certificate stream between writes.
        # Keep the atomic terminal counters and leave that pool ungraded.
        terminal = load(result(tag)) if result(tag).is_file() else {}
        row = dict(certificates=None, expanded=terminal.get("expanded"),
                   selections=dict.fromkeys(SELECTORS), grading_error=f"{type(error).__name__}: {error}")
    lazy_path = result(tag, "lazy.json")
    lazy = load(lazy_path) if lazy_path.is_file() else {}
    if child.get("watchdog"):
        row["status"] = "WATCHDOG"
        row["null_clean"] = None
    row.update(watchdog=child.get("watchdog"), lazy_stats=lazy, spill_capped=lazy.get("spill_capped", False))
    return row


def trials(label, specs, rule, *, truth_map=None):
    calls = [search(tag, case, cap, words) for tag, case, cap, words in specs]
    checkpoint(label + "_INPUTS", native={tag: pin(command[1]) for tag, command, _ in calls})
    for start in range(0, len(calls), 2):
        batch = calls[start:start+2]
        launch(batch)
        checkpoint(label + f"_BATCH_{start//2+1}", outputs={tag: seal(tag) for tag, _, _ in batch})
    checkpoint(label + "_SEAL", outputs={tag: seal(tag) for tag, *_ in specs})
    return {tag: grade(tag, case, (truth_map or {}).get(case, case), cap, rule)
            for tag, case, cap, _ in specs}


def stage2():
    rule = verified()
    before("STAGE2_START", 1200+2*rule["ranking_seconds"]+60)
    pilot = trials("PILOT", rule["pilot"], rule, truth_map={"pilot": "EN_a"})
    checkpoint("PILOT", grades=pilot)
    previous = load(prior.PRIOR / "STAGE1.json")["cases"]
    ranked = {}
    cap = rule["ranking_seconds"]
    for pair in (CASES[:2], CASES[2:]):
        launch([search(f"rank_{case}", case, cap, True, "--wf-rank", numeric_answer(case))
                for case in pair])
        for case in pair:
            tag = f"rank_{case}"
            file = result(tag)
            child_file = OUT / f"CHILD_{tag}.json"
            child = load(child_file) if child_file.is_file() else {}
            values = [tuple(map(int, line.split())) for line in file.read_text().splitlines()] if file.is_file() else []
            assert all(1 <= row[4] <= row[5] for row in values)
            complete = child.get("returncode") == 0
            cost = sum(math.log2(row[4]) for row in values)
            ranked[case] = dict(complete=complete, word_bits=cost if complete else None,
                                partial_bits=cost, old_letter_bits=previous[case]["left_control"]["cost_bits"],
                                choices=len(values), word_choices=sum(row[3] for row in values),
                                output=pin(file) if file.is_file() else None,
                                coverage=load(OUT / "STAGE0.json")["lexicon_coverage"][case])
    checkpoint("STAGE2", status="REPORTED", grades=pilot, ranks=ranked)


def stage3():
    rule = verified()
    before("STAGE3_START", 2*1800+1200+90)
    grades = trials("PANEL", rule["panel"], rule)
    passed = {selector: sum(bool((grades[case]["selections"][selector] or {}).get("reaches_98"))
                            for case in CASES) for selector in SELECTORS}
    clean = grades[NULL]["null_clean"] if "null_clean" in grades[NULL] else None
    go = passed["C1"] >= 3 and clean is True
    checkpoint("STAGE3", status="PROPOSE_FRESH_GATE" if go else "PRACTICE_BENCHMARK_MISSED",
               grades=grades, passing=passed, null_clean=clean, fresh_gate_handoff=go, owner_gate_credit=0)
    if go:
        handoff(rule)


def handoff(rule):
    checkpoint("HANDOFF", proposed_only=True, no_packets_made=True, seal_lane=3,
               request="Seal a fresh three-eighths-known L1249 synthetic gate with four new plants "
                       "and matched shuffles, using the frozen solver, C1, 1,800 seconds and the "
                       "owner's 98% plus proven ciphertext-equivalence rule.",
               freeze=pin(FROZEN), practice=pin(OUT / "STAGE3.json"))
    cap = rule["optional_seconds"]
    if WATCH.elapsed()+cap+360 > WATCH.HARD:
        checkpoint("OPTIONAL", status="WITHHELD_AWAKE_TIME")
        return
    before("OPTIONAL_START", cap+20)
    specs, truth = [], {}
    for case in ("EN_a", "fi0"):
        tag = f"quarter_{case}"
        packet = load(packet_path(case))
        counts = [len(row)//4 for row in packet["crib"]]
        assert sum(counts) == rule["optional_known"]
        write(packet_path(tag), prefix_packet(packet, load(answer_path(case))["plaintext"], counts))
        specs.append((tag, tag, cap, True))
        truth[tag] = case
    checkpoint("OPTIONAL", status="DEVELOPMENT_ONLY", grades=trials("QUARTER", specs, rule, truth_map=truth))


if __name__ == "__main__":
    initialize()
    stage = sys.argv[1]
    try:
        {"stage0": stage0, "freeze": freeze,
         "stage2": stage2, "stage3": stage3}[stage]()
    except Exception as error:
        checkpoint("BLOCKED_" + stage.upper(), reason=f"{type(error).__name__}: {error}")
        raise
