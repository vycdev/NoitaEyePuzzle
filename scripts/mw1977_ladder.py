"""Frozen Separator copy-window ladder, hand-offs, and matched controls."""
from importlib.metadata import version
import json
import os
from pathlib import Path
import subprocess
import sys
from time import process_time, sleep

from ft1578_runtime import ROOT, awake, free_disk, pin, read, task_info, verify, write
from mw1977_run import OUT, PILOTS, SF, WINDOWJOIN, WORK, begin, checkpoint, hand_packet, pattern_truth, run_hand

SEED_COMMIT = "edd4bf2b9"
MOVE_BINARY = WORK / "mw1977-v1.dylib"
CASE_CPU = 1200
CONTROL_CPU = 600
CLASS_CAP = 1000
PASS_CLASSES = 16
KINDS = ("W4", "L1249", "shuffle", "wrong-windows")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def packet(data, rung):
    return dict(n=83, width=16, readers=27, ciphertext=data["ciphertext"],
                windows=data["detected"] if rung == "C" else data["windows"],
                spaces=[[int(x) if rung == "A" or t < 24 else None for t, x in enumerate(line)]
                        for line in data["space_masks"]], soft=rung == "C")


def worker(path, folder, cap):
    from mw1977_model import MoveModel, Replay

    start = process_time()
    def progress(fields):
        write(folder / "progress.json", fields | {"cpu_seconds": round(process_time() - start, 3)})

    work = MoveModel(read(path), progress=progress)
    with (folder / "candidates.jsonl").open("w", buffering=1) as stream:
        result = work.enumerate(start + cap, CLASS_CAP, Replay(MOVE_BINARY),
                                lambda item: stream.write(json.dumps(item, separators=(",", ":")) + "\n"))
    work.solver.delete()
    write(folder / "solver.json", result | {"cpu_seconds": round(process_time() - start, 6)})


def load_candidates(folder):
    path = folder / "candidates.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines(keepends=True) if line.endswith("\n")]


class MoveJob:
    """Supervise exactly one solver subprocess and retain its measured CPU."""
    def __init__(self, folder, data, cap, end):
        free_disk()
        self.folder, self.data, self.end = folder, data, end
        self.started = awake()
        self.rss = self.threads = 0
        self.finished = None
        folder.mkdir(parents=True, exist_ok=True)
        self.path = folder / "input.json"
        write(self.path, data)
        with (folder / "worker.log").open("w") as log:
            self.child = subprocess.Popen(
                [sys.executable, "-B", str(Path(__file__)), "worker", str(self.path),
                 str(folder), repr(cap)], stdout=log, stderr=log)

    def poll(self, stop=False):
        if self.finished is not None:
            return self.finished
        pid, status, usage = os.wait4(self.child.pid, os.WNOHANG)
        if not pid:
            rss, _, threads = task_info(self.child.pid)
            self.rss = max(self.rss, rss)
            self.threads = max(self.threads, threads)
            stop = stop or awake() >= self.end
            if not stop:
                return None
            self.child.kill()
            _, status, usage = os.wait4(self.child.pid, 0)
        self.child.returncode = os.waitstatus_to_exitcode(status)
        self.finished = dict(process_cpu_seconds=round(usage.ru_stime + usage.ru_utime, 6),
                             process_awake_seconds=round(awake() - self.started, 6),
                             peak_rss_bytes=max(self.rss, usage.ru_maxrss),
                             peak_threads=self.threads, killed=stop, returncode=self.child.returncode)
        return self.finished

    def finish(self):
        stats = self.finished
        candidates = load_candidates(self.folder)
        result = read(self.folder / "solver.json")
        if stats["killed"] and result is None:
            result = dict(status="AWAKE_CAP", classes=len(candidates), minimum_drops=None)
        if result is None or stats["returncode"] and not stats["killed"]:
            raise RuntimeError(f"Move worker failed. See {self.folder / 'worker.log'}")
        assert result["classes"] == len(candidates)
        result.update(stats, input=pin(self.path))
        if candidates:
            result["candidates"] = pin(self.folder / "candidates.jsonl")
        domains = [sorted({item["move"][i] for item in candidates}) for i in range(self.data["n"])]
        result["observed_varying_arrows"] = {i: edges for i, edges in enumerate(domains) if len(edges) > 1}
        return result, candidates


def run_batch(specs, cap, end):
    jobs = {}
    try:
        for tag, folder, data in specs:
            if awake() >= end:
                break
            assert len(jobs) < 2
            jobs[tag] = MoveJob(folder, data, cap, end)
        while jobs:
            for tag, job in tuple(jobs.items()):
                if job.poll() is not None:
                    del jobs[tag]
                    yield tag, job.finish()
            if jobs:
                sleep(0.5)
    finally:
        for job in jobs.values():
            job.poll(stop=True)


def run_move(folder, data, cap, end):
    _, result = next(run_batch([(folder.name, folder, data)], cap, end))
    return result


def rotate_plant(answer):
    from jl1966_cases import rotate

    return rotate(answer, answer["sites"][-1])


def drop_audit(data, candidates, truth):
    from mw1977_model import segments
    from wj1969_windows import agrees, equalities

    false = {i for i, part in enumerate(segments(data["windows"]))
             if not agrees(truth["plaintext"], equalities([part.span]))}
    rows = []
    for item in candidates:
        drop = set(item["dropped"])
        rows.append(dict(dropped_false=sorted(drop & false), dropped_true=sorted(drop - false),
                         kept_false=sorted(false - drop)))
    return dict(false_segments=sorted(false), per_candidate=rows)


def rung(letter, pilots, end, freeze_commit):
    folder = WORK / letter
    results = {}
    packets = {tag: packet(data, letter) for tag, data in pilots.items()}
    specs = [(tag, folder / tag, data) for tag, data in packets.items()]
    for tag, (result, candidates) in run_batch(specs, CASE_CPU, end):
        inputs = packets[tag]
        answer = read(WORK / f"{tag}-answer.json")
        plant = rotate_plant(answer)["separator_row"]
        result["plant_index"] = next((i for i, x in enumerate(candidates) if x["move"] == plant), None)
        result["pass"] = (result["status"] == "EXHAUSTED" and result["classes"] <= PASS_CLASSES
                          and result["plant_index"] is not None)
        if letter == "C":
            result["drops"] = drop_audit(inputs, candidates, answer)
        results[tag] = result
        checkpoint(f"RUNG_{letter}", status="RUNNING", freeze_commit=freeze_commit, cases=results)
    return checkpoint_result(f"RUNG_{letter}", freeze_commit=freeze_commit, cases=results,
                             passed=[tag for tag, item in results.items() if item["pass"]],
                             status="COMPLETE" if len(results) == len(pilots) else "AWAKE_CAP")


def checkpoint_result(stage, **result):
    checkpoint(stage, **result)
    return result


def handoff(folder, data, candidates, answer, end, cap=CASE_CPU, shared=False):
    results = []
    total = 0
    fitted = rotate_plant(answer)["separator_row"] if answer is not None else None
    for i, candidate in enumerate(candidates):
        remaining = cap - total if shared else cap
        if remaining <= 0 or awake() >= end:
            break
        native_case = hand_packet(data["ciphertext"], data["pattern"], candidate["move"])
        result = run_hand(folder / f"candidate-{i:04}", native_case,
                          pattern_truth(answer, data["pattern"]) if answer is not None else None,
                          remaining, end)
        result.update(candidate=i, planted_move=candidate["move"] == fitted)
        total += result["solver"]["cpu_seconds"]
        results.append(result)
    return dict(cases=results, candidate_count=len(candidates),
                untried=len(candidates) - len(results), cpu_seconds=total,
                reads=sum(x["read"] for x in results), mechanical_keys=sum(
                    x["solver"]["mechanical_keys"] for x in results))


def pilot_handoff(letter, pilots, trials, end, label, skip_if_plant_missing=True):
    rows = {}
    for tag in sorted(trials["cases"]):
        item = trials["cases"][tag]
        if awake() >= end:
            break
        allowed = item["pass"] if skip_if_plant_missing else (
            item["status"] == "EXHAUSTED" and item["classes"] <= PASS_CLASSES)
        if allowed:
            rows[tag] = handoff(WORK / label / tag, pilots[tag],
                                load_candidates(WORK / letter / tag),
                                read(WORK / f"{tag}-answer.json"), end)
            checkpoint(label, status="RUNNING", rung=letter, cases=rows)
    passed = (len(rows) == len(pilots) and all(
        x["reads"] and not x["untried"] and all(
            y["planted_move"] or not y["solver"]["mechanical_keys"] for y in x["cases"])
        for x in rows.values()))
    return checkpoint_result(label, status="COMPLETE", rung=letter, cases=rows, passed=passed)


def old_geometry():
    return read(ROOT / read(WINDOWJOIN / "FREEZE.json")["frame"]["path"])["framing"]


def permuted_windows(cipher, windows):
    shifted = []
    for i, s, j, t, width in windows:
        new = t + 3 if t + 3 + width <= len(cipher[j]) else t - 3
        assert 0 <= new <= len(cipher[j]) - width
        shifted.append([i, s, j, new, width])
    return shifted


def controls(letter, pilots, end, freeze_commit):
    from cd1917_intake import encode
    from wj1969_cases import shuffled
    from wj1969_windows import Detector

    opening = list(map(tuple, old_geometry()["opening_pairs"]))
    key_pins = {Path(row["path"]).name: row for row in read(OUT / "FREEZE.json")["control_keys"]}
    detector = Detector(WORK) if letter == "C" else None
    rows = {}
    for index, (tag, data) in enumerate(pilots.items()):
        answer = read(WORK / f"{tag}-answer.json")
        cipher, windows = data["ciphertext"], data["windows"]
        for kind in KINDS:
            if awake() >= end:
                break
            actual_cipher, actual_windows = cipher, windows
            if kind in ("W4", "L1249"):
                spec = key_pins[f"{tag}-{kind}-key.json"]
                key = read(ROOT / verify(spec)["path"])
                actual_cipher = encode(key["sites"], key["q"], key["rows"], answer["plaintext"])
            elif kind == "shuffle":
                actual_cipher = shuffled(cipher, opening, 12, 19774001 + index)
            else:
                source_windows = data["detected"] if detector else windows
                actual_windows = permuted_windows(cipher, source_windows)
            test = data | {"ciphertext": actual_cipher, "windows": actual_windows}
            if detector:
                test["detected"] = actual_windows if kind == "wrong-windows" else detector(actual_cipher)
            name = f"{tag}-{kind}"
            folder = WORK / "controls" / name
            result, candidates = run_move(folder, packet(test, letter), CONTROL_CPU, end)
            budget = max(0, CONTROL_CPU - result["process_cpu_seconds"])
            if result["status"] == "EXHAUSTED" and candidates:
                result["handoff"] = handoff(folder / "handoff", test, candidates, None, end,
                                            cap=budget, shared=True)
            hand = result.get("handoff", {})
            result["pass"] = (result["status"] == "EXHAUSTED" and (
                result["classes"] == 0 or (hand and not hand["untried"] and not hand["mechanical_keys"]
                                           and all(x["solver"]["cap_reason"] != "AWAKE"
                                                   for x in hand["cases"]))))
            rows[name] = result
            checkpoint("STAGE5", status="RUNNING", rung=letter, freeze_commit=freeze_commit, cases=rows)
    return checkpoint_result("STAGE5", status="COMPLETE", rung=letter, freeze_commit=freeze_commit,
                             cases=rows, passed=len(rows) == len(pilots) * len(KINDS)
                             and all(item["pass"] for item in rows.values()))


def frozen_seed_packet():
    return json.loads(git("show", f"{SEED_COMMIT}:results/windowjoin_1969_20261128/SEEDS.json"))


def fresh(letter, end, freeze_commit):
    from jl1966_cases import pattern
    from wj1969_cases import book_tokens, copied_draw, physical, shuffled
    from wj1969_windows import Detector

    detector = Detector(WORK) if letter == "C" else None
    config = read(WINDOWJOIN / "FREEZE.json")
    pinned = read(ROOT / config["source_plan"]["path"])["book_pins"]
    frame = old_geometry()
    opening = list(map(tuple, frame["opening_pairs"]))
    seeds = frozen_seed_packet()["seeds"]
    rows = {}
    for index, (tag, seed) in enumerate(seeds.items()):
        if awake() >= end:
            break
        edition = tag.removeprefix("fresh-")
        answer, offsets = copied_draw(frame, book_tokens(config["public_corpora"][edition], pinned[edition]), seed)
        cipher = physical(answer, frame)
        plain = answer["plaintext"]
        prefixes, _ = pattern([x[:12] for x in plain], 26)
        data = dict(ciphertext=cipher, windows=frame["planted_windows"], pattern=prefixes,
                    space_masks=[[int(x == 26) for x in row] for row in plain])
        if detector:
            data["detected"] = detector(cipher)
        folder = WORK / "fresh" / tag
        result, cand = run_move(folder, packet(data, letter), CASE_CPU, end)
        planted = rotate_plant(answer)["separator_row"]
        result.update(seed=seed, source_offsets=offsets, plant_present=any(
            item["move"] == planted for item in cand))
        if result["status"] == "EXHAUSTED" and 0 < len(cand) <= PASS_CLASSES:
            result["handoff"] = handoff(folder / "handoff", data, cand, answer, end)
        result["read"] = bool(result.get("handoff", {}).get("reads", 0))
        if awake() < end:
            null = data | {"ciphertext": shuffled(cipher, opening, 12, 19776001 + index)}
            if detector:
                null["detected"] = detector(null["ciphertext"])
            null_path = folder / "shuffle"
            control, cand = run_move(null_path, packet(null, letter), CONTROL_CPU, end)
            if control["status"] == "EXHAUSTED" and cand:
                control["handoff"] = handoff(null_path / "handoff", null, cand, None, end,
                                             cap=max(0, CONTROL_CPU - control["process_cpu_seconds"]),
                                             shared=True)
            result["shuffle"] = control
        rows[tag] = result
        checkpoint("STAGE6", status="RUNNING", rung=letter, freeze_commit=freeze_commit, cases=rows)
    count = sum(item["read"] for item in rows.values())
    quiet = all(x.get("shuffle", {}).get("status") == "EXHAUSTED" and (
        x["shuffle"]["classes"] == 0 or (x["shuffle"].get("handoff")
        and not x["shuffle"]["handoff"]["untried"] and not x["shuffle"]["handoff"]["mechanical_keys"]))
        for x in rows.values())
    return checkpoint_result("STAGE6", status="COMPLETE", rung=letter, freeze_commit=freeze_commit,
                             cases=rows, reads=count, passed=len(rows) == 4 and count >= 3 and quiet)


def freeze():
    begin("FREEZE")
    assert read(OUT / "STAGE0.json")["status"] == read(OUT / "STAGE1.json")["status"] == "PASS"
    used = [ROOT / "scripts" / f"{name}.py" for name in (
        "bc1958_run", "bi1954_run", "cd1917_intake", "cz1760_packets", "ft1578_runtime",
        "jc1962_cases", "jl1966_cases", "ls1748_data", "mf1956_model", "ra1941_practice",
        "ss1942_inputs", "wj1969_cases", "wj1969_windows")]
    used.extend((ROOT / "scripts").glob("mw1977_*"))
    used.append(ROOT / "scripts/eg1279_detect.cpp")
    used.extend(OUT / name for name in ("START.json", "STAGE0.json", "STAGE0_CEILING.json", "STAGE1.json"))
    config = read(WINDOWJOIN / "FREEZE.json")
    used += [ROOT / config[k]["path"] for k in ("frame", "source_plan")]
    used += [WINDOWJOIN / name for name in ("FREEZE.json", "PILOT_CIPHERTEXT.json",
                                          "PILOT_PATTERNS.json", "STAGE1.json", "DETECTOR_RULE.json",
                                          "INTAKE_GEOMETRY.json", "SEEDS.json")]
    used += [WORK / "pilots.json", WORK / "eg1279_detector.dylib", SF, MOVE_BINARY]
    checkpoint("FREEZE", status="FROZEN", solver="mw1977-v1", handoff="sf1965-v1",
               sources=[pin(path) for path in sorted(used)], compiler=subprocess.check_output(
                   ["clang++", "--version"], text=True).splitlines()[0],
               python=sys.version, pysat=version("python-sat"), scipy=version("scipy"),
               cpu_case=CASE_CPU, cpu_control=CONTROL_CPU, cap_classes=CLASS_CAP,
               class_equivalence="Identical complete pull permutation in the space-zero rotation gauge; "
                                 "quotient all reset, bank, latent schedule, and switch-network witnesses. "
                                 "A distinct pull differs on some labelled deck after one space.",
               control_keys=[spec for spec in config["control_inputs"]
                             if spec["path"].endswith(("-W4-key.json", "-L1249-key.json"))],
               public_corpora=config["public_corpora"],
               inputs="Known advance by one, emit first, permute only after a space, reset per body, "
                      "27 nonadjacent site bank including space. Use glyph values only at observed copy cells. "
                      "The move stage receives no opening letter identities or equality pattern.",
               solve="Exact finite-domain CaDiCaL model. The shared move is a rearrangeable switch network. "
                     "All-known schedules use eager transitions. Unknown schedules use incremental "
                     "guarded arc clauses until a full witness replays. Count by projected blocking.",
               mask_rule={"A": "All positions", "B": "First 24 in each body; otherwise existential",
                          "C": "Same as B"},
               windows={"A": "All 18 oracle windows required", "B": "All 18 oracle windows required",
                        "C": "Frozen detector, globally minimize dropped four-cell segments"},
               class_gate="Exhausted at 1–16 distinct moves and planted move present. A failure in both "
                          "pilots closes B onward; otherwise run B on both. Select B if at least one "
                          "pilot passes B, else A. Hand off all candidates on qualifying decks.",
               handoff_rule="12 opening characters per body, anchored equality pattern, no sites, "
                            "reset or language ranks. Select first legal representative. One best "
                            "bijection respecting crib classes and space, at least 98% agreement, "
                            "certified residuals and exact physical replay across all nine messages. "
                            "Stage 3 passes when both decks read and wrong moves yield no complete key.",
               c_rule="When any B pilot passes, test C on both. Hand off any fully enumerated set "
                      "of at most sixteen classes, including if the plant was absent.",
               control_rule="Run both pilot geometries at the lowest passing rung. W4 and L1249 apply "
                            "their original generators to projected plaintext. Shuffle after the "
                            "shared tree with seeds 19774001/2. Wrong-window right starts shift +3, "
                            "or -3 if out of range. Use C if both C pilots clear both gates; "
                            "re-run its frozen detector on control glyphs except wrong windows. "
                            "Pass an exhausted zero-move trial or all fitted "
                            "moves tried with no hand-off key. Share 600 CPU seconds per control.",
               fresh_rule="Only after both pilot hand-offs and all controls pass. At least 3/4 opened "
                          "reads, all four matched post-fork shuffles quiet. No sealed recovery gate.",
               fresh_seed_commit=git("rev-parse", SEED_COMMIT).decode().strip(),
               seed_packet=frozen_seed_packet(), fresh_shuffle_seeds=list(range(19776001, 19776005)),
               a_stop_diagnostic="After sealing A, test image exchanges and coordinate transpositions "
                                 "around each revealed plant with an independently validated known-move "
                                 "projection. Budget 60 CPU seconds per plant. This certifies local "
                                 "lower bounds and variable arrows without affecting the gate.",
               workers="At most two single-threaded solver children. Pilot pairs run in parallel; "
                       "hand-offs and controls run sequentially.",
               scope="Synthetic puzzle practice only. No Eye glyph solver and no recovery-gate credit.")


def verify_freeze():
    path = OUT / "FREEZE.json"
    rule = read(path)
    for spec in rule["sources"]:
        verify(spec)
    relative = path.relative_to(ROOT)
    assert git("show", f"origin/main:{relative}") == path.read_bytes()
    return git("log", "-1", "--format=%H", "origin/main", "--", str(relative)).decode().strip()


def experiment():
    freeze_commit = verify_freeze()
    pilots = read(WORK / "pilots.json")
    end = begin("STAGE2")
    ceiling = rung("A", pilots, end, freeze_commit)
    if not ceiling["passed"]:
        from mw1977_diagnostic import check

        reason = "Neither pilot met the frozen A class gate."
        checkpoint("STAGE2", status="STOP_A", freeze_commit=freeze_commit, reason=reason)
        for stage in ("RUNG_B", "STAGE3", "RUNG_C", "STAGE4", "STAGE5", "STAGE6"):
            checkpoint(stage, status="GATED_OUT", reason=reason)
        end = begin("A_ANATOMY", 180)
        rows = {}
        for tag, data in pilots.items():
            if awake() >= end:
                break
            planted = rotate_plant(read(WORK / f"{tag}-answer.json"))["separator_row"]
            rows[tag] = check(MOVE_BINARY, packet(data, "A"), planted,
                              WORK / "A-anatomy" / tag, end)
            checkpoint("A_ANATOMY", status="RUNNING", cases=rows)
        checkpoint("A_ANATOMY", status="COMPLETE" if len(rows) == len(pilots) else "AWAKE_CAP",
                   cases=rows)
        return
    lower = rung("B", pilots, end, freeze_commit)
    selected = "B" if lower["passed"] else "A"
    checkpoint("STAGE2", status="COMPLETE", rung=selected, freeze_commit=freeze_commit)
    end = begin("STAGE3")
    hand = pilot_handoff(selected, pilots, lower if selected == "B" else ceiling, end, "STAGE3")
    if selected == "B":
        end = begin("STAGE4")
        found = rung("C", pilots, end, freeze_commit)
        c_hand = pilot_handoff("C", pilots, found, end, "STAGE4", skip_if_plant_missing=False)
        if c_hand["passed"] and len(found["passed"]) == len(pilots):
            selected = "C"
    else:
        checkpoint("STAGE4", status="GATED_OUT", reason="B did not pass")
    end = begin("STAGE5")
    ctrl = controls(selected, pilots, end, freeze_commit)
    if hand["passed"] and ctrl["passed"]:
        end = begin("STAGE6")
        fresh(selected, end, freeze_commit)
    else:
        checkpoint("STAGE6", status="GATED_OUT", reason="Pilot hand-off or control gate did not pass")


if __name__ == "__main__":
    from ft1578_runtime import environment, interruptible

    environment(WORK / "tmp")
    interruptible()
    operation, *args = sys.argv[1:]
    if operation == "worker":
        worker(Path(args[0]), Path(args[1]), float(args[2]))
    else:
        {"freeze": freeze, "experiment": experiment}[operation]()
