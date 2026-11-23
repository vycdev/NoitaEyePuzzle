"""One-worker controller for the 43-card practice-puzzle checks."""
import os
from pathlib import Path
import shutil
import sys
from time import sleep

from ft1578_runtime import Child, ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write

OUT = ROOT / "results/shuffleproof43_1710_20261123"
WORK = ROOT / "generated/shuffleproof43_1710"
TMP = WORK / "sp1710_tmp"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
PRIOR = ROOT / "results/multistart43_1705_20261123"
OLD = LANE1 / "generated/multistart43_1705"
OPENED = LANE1 / "generated/hiddenengine43_1699"
SEALED = ROOT / "generated/prefixrepair43_1695"
ASSETS = WORK / "sp1710_assets"
PLANTS = ("43-en0-960", "43-en1-960", "43-fi0-960", "43-fi1-960")
CONTROL = "FI-1665-shuffle"
SHUFFLES = (*(f"{tag}-shuffle" for tag in PLANTS), "LJ-EN-shuffle", "EN-76681-shuffle")


def setup():
    for path in (OUT, ASSETS, TMP):
        path.mkdir(parents=True, exist_ok=True)
    environment(TMP)
    interruptible()


def remaining():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
               remaining_awake_seconds=round(remaining(), 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status"), row["awake_seconds"], flush=True)
    return row


def stage(number, seconds):
    path = OUT / f"STAGE{number}_START.json"
    if path.exists():
        return read(path)["deadline_awake"]
    now = awake()
    end = now + min(seconds, remaining() - 90)
    if end <= now:
        raise TimeoutError(number)
    checkpoint(path.stem, deadline_awake=end, free_bytes=free_disk())
    return end


def paths(tag):
    prefix = OLD / "inputs" / tag if tag.startswith("43-") else OPENED / "inputs" / tag.replace(
        "-shuffle", "-960-shuffle")
    return tuple(prefix.with_suffix(f".{field}.json") for field in ("packet", "root"))


def proposal(tag):
    return OLD / "selected" / f"{tag}.json"


def launch(entry, args, label, cap, end):
    cap = min(cap, end - awake())
    if cap < 2:
        raise TimeoutError(label)
    log = TMP / f"sp1710_{label}.log"
    worker = Child(entry, args, log, cap)
    try:
        while worker.poll("threads" if worker.peak_threads > 1 else None) is None:
            sleep(.20)
    finally:
        if worker.result is None:
            worker.poll("interrupted")
        timing = worker.result | {"log": pin(log)}
        write(log.with_suffix(".timing.json"), timing)
        print(label, timing["returncode"], timing["watchdog"], timing["awake_seconds"], flush=True)
    return timing


def good(timing):
    return timing["returncode"] == 0 and timing["watchdog"] is None


def stage0():
    from ss1686_moves import prefix_hits

    end = stage(0, 1200)
    start = read(OUT / "START.json")
    if "free_bytes_at_precheck" not in start:
        write(OUT / "START.json", start | dict(free_bytes_at_precheck=free_disk()))
    sealed = read(PRIOR / "SEALED_INPUTS.json")
    archive = read(PRIOR / "FREEZE.json")
    decisions = read(PRIOR / "SEALED_DECISIONS.json")["cases"] | read(PRIOR / "OPENED_DECISIONS.json")["cases"]
    selections = read(PRIOR / "SEALED_SELECTION.json")["selections"]
    verified = {}
    for tag in (*PLANTS, *SHUFFLES, CONTROL):
        packet, root = paths(tag)
        pins = sealed["inputs"][tag] if tag.startswith("43-") else archive["inputs"][tag]
        if tag.startswith("43-"):
            for spec, path in zip((pins["packet"], pins["root"]), (packet, root), strict=True):
                verify(spec, SEALED / "solver/inputs" / path.name)
        verified[tag] = dict(packet=verify(pins["packet"], packet), root=verify(pins["root"], root))
    for tag in (*SHUFFLES, CONTROL, PLANTS[0]):
        receipt = decisions[tag]
        raw_path = OLD / "search" / f"{tag}.json"
        raw_pin = verify(receipt["raw"], raw_path)
        raw = read(raw_path)
        assert raw["certificate"] is None
        if tag == CONTROL:
            assert receipt["status"] == raw["status"] == "UNSAT"
        else:
            assert receipt["status"] in ("TIME_CAP", "WATCHDOG_CAP")
        verified[tag].update(prior_status=receipt["status"], prior_raw_status=raw["status"],
                             prior_awake_seconds=receipt["timing"]["awake_seconds"],
                             raw=raw_pin)
    tag = PLANTS[0]
    prior = selections[tag]
    fits = []
    for item in prior["scores"]:
        if item["status"] != "COMPLETE":
            continue
        index = item["index"]
        candidate = OLD / "starts" / tag / f"{index:02d}.json"
        rank = read(candidate)
        hits = prefix_hits(read(paths(tag)[0]), rank)
        assert hits == item["hits"] == rank["prefix_hits"]
        fits.append((-hits, rank["stats"]["best_surrogate_loss"], index, candidate))
    hits, loss, index, chosen = min(fits)
    assert (-hits, index) == (938, prior["selected_start"])
    assert read(chosen) == read(proposal(tag))
    verified[tag].update(prefix_hits=-hits, selected_index=index, loss=loss, starts=len(fits),
                         selected=verify(prior["selected"], proposal(tag)))
    selected_rebuild = WORK / "sp1710_en0-rebuilt.json"
    ranking = OPENED / "assets/rank.dylib"
    verify(archive["native"]["rank.dylib"], ranking)
    shutil.copyfile(ranking, ASSETS / "rank.dylib")
    timer = OPENED / "assets/deadline.dylib"
    verify(archive["native"]["deadline.dylib"], timer)
    shutil.copyfile(timer, ASSETS / "deadline.dylib")
    roundtrips = {}
    for tag in PLANTS:
        answer = SEALED / "evaluator" / f"{tag}.answer.json"
        verify(sealed["answer_commitments"][tag], answer)
        report = WORK / f"sp1710_{tag}.known.json"
        timing = launch("he1699_engine.py", ("known", report, *paths(tag), answer),
                        f"known-{tag}", 170, end)
        assert good(timing)
        roundtrips[tag] = dict(timing=timing, test=read(report))
    timing = launch("sp1710_worker.py", ("start", *paths(PLANTS[0]), PRIOR / "FREEZE.json",
                                        selected_rebuild, index), "rebuild-en0", 210, end)
    assert good(timing)
    rebuilt, original = read(selected_rebuild), read(proposal(PLANTS[0]))
    fields = ("q", "T", "rankings", "prefix_hits", "menu_counts")
    assert all(rebuilt[key] == original[key] for key in fields)
    checkpoint("STAGE0", status="PASS", cases=verified, known_roundtrips=roundtrips,
               rebuild=dict(timing=timing, fields=fields, prefix_hits=rebuilt["prefix_hits"]))


NATIVE = ASSETS / "sp1710_root.dylib"


def output(label):
    return WORK / f"sp1710_{label}.json"


def make_first(choice, soft, target, **fields):
    import numpy as np

    margins = []
    with np.load(soft, allow_pickle=False) as payload:
        positions = np.arange(len(choice["q"]))
        for matrix, ranking in zip(payload["moves"], choice["rankings"], strict=True):
            if len(ranking) < 2:
                margins.append(0)
                continue
            logs = np.log(np.maximum(matrix, 1e-250))
            gap = float((logs[positions, ranking[0]] - logs[positions, ranking[1]]).sum())
            margins.append(round(max(0, gap) * 1_000_000))
    write(target, dict(guess={key: choice[key] for key in ("q", "T")}, margins=margins,
                       rankings=choice["rankings"], soft=pin(soft),
                       prefix_hits=choice["prefix_hits"], **fields))
    return target


def exact_proposal(tag):
    panel = "SEALED_SELECTION" if tag.startswith("43-") else "STAGE2"
    selection = read(PRIOR / f"{panel}.json")["selections"][tag]
    source = verify(selection["selected"], proposal(tag))
    choice = read(proposal(tag))
    soft = OLD / "starts" / selection["shared_proposals_from"] / f'{selection["selected_start"]:02d}.npz'
    return make_first(choice, soft, output(f"{tag}.first"), source=source,
                      selected_start=selection["selected_start"])


def run_proof(tag, mode, label, cap, end, *, pair=None, first=None):
    packet, root = pair or paths(tag)
    output_path = output(label)
    first = first or exact_proposal(tag)
    actual_cap = min(cap, end - awake() - 1)
    args = lambda invoked: ("exact", packet, root, first, ASSETS / "deadline.dylib",
                           NATIVE if mode == "repair" else "-", output_path,
                           mode, invoked, actual_cap, os.getpid())
    timing = launch("sp1710_worker.py", args, label, actual_cap, end)
    raw = read(output_path) or {}
    keep = {key: value for key, value in raw.items() if key not in ("key", "events")}
    events = [{key: value for key, value in event.items() if key != "cores"}
              | ({"seed_cores": len(event["cores"])} if "cores" in event else {})
              for event in raw.get("events", ())]
    result = keep | dict(tag=tag, timing=timing, events=events,
                         raw=pin(output_path) if output_path.exists() else None, first=pin(first))
    if timing["watchdog"] == "time" and raw.get("status") not in ("LEGAL_KEY", "PROVED_KEYLESS"):
        result.update(status="TIME_CAP", watchdog_cap=True)
    elif not good(timing):
        result.update(status="ERROR", search_status=raw.get("status"))
    if raw.get("key") is not None:
        from nj1606_common import replay

        result["independent_replay"] = replay(read(packet), raw["key"], "L1249")
    return result


def stage1():
    from collections import Counter

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = stage(1, 4200)
    tiny = OUT / "TINY_AUDIT.json"
    timing = launch("sp1710_worker.py", ("tiny", ASSETS / "deadline.dylib", tiny),
                    "tiny", 90, end)
    if not good(timing):
        raise RuntimeError(timing)
    assert read(tiny)["status"] == "PASS"
    control = run_proof(CONTROL, "shuffle", "control-lazy", 480, end)
    controls = [control]
    if control["status"] != "PROVED_KEYLESS":
        # The legacy eager formula is the second exact proof arm for the
        # full-size reference. It is kept out of the six new 480s windows.
        cap = 570
        raw_path = output("control-eager")
        args = lambda invoked: ("archive", *paths(CONTROL), proposal(CONTROL),
                                raw_path, invoked, cap, os.getpid())
        timing = launch("sp1710_worker.py", args, "control-eager", cap, end - 6*480 - 15)
        raw = read(raw_path) or {}
        controls.append(dict(status=("PROVED_KEYLESS" if good(timing) and raw.get("status")
                                     in ("BASE_ROOT_UNSAT", "UNSAT") else raw.get("status", "ERROR")),
                             timing=timing, raw=pin(raw_path) if raw_path.exists() else None,
                             final_rounds=raw.get("rounds")))
    reproduced = any(row["status"] == "PROVED_KEYLESS" for row in controls)
    checkpoint("CONTROL", status="REPRODUCED" if reproduced else "UNRESOLVED",
               outcomes=controls)
    cases = {}
    for tag in SHUFFLES:
        cases[tag] = run_proof(tag, "shuffle", tag, 480, end)
        checkpoint("STAGE1_PROGRESS", status="RUNNING", cases=cases)
    counts = Counter(row["status"] for row in cases.values())
    checkpoint("STAGE1", status="LEGAL_SHUFFLE_KEY" if counts["LEGAL_KEY"] else "COMPLETE",
               control_reproduced=reproduced, cases=cases, counts=dict(counts),
               bounded_only=sum(row.get("bound_proved") is not None and row["status"] == "TIME_CAP"
                                for row in cases.values()))


def stage2():
    from nj1606_common import grade

    assert read(OUT / "STAGE1.json") is not None
    end = stage(2, 3000)
    proof = read(ROOT / "results/exacthit57_1708_20261123/FREEZE.json")
    archived_result = ROOT / "generated/exacthit57_1708/eh1708_root.dylib"
    native_pin = next(row for row in proof["frozen_dependencies"]
                      if row["path"] == str(archived_result.relative_to(ROOT)))
    verify(native_pin, archived_result)
    shutil.copyfile(archived_result, NATIVE)
    tag = PLANTS[0]
    label = "EN0-repair"
    result = run_proof(tag, "repair", label, 2400, end)
    if result["status"] == "LEGAL_KEY":
        packet, _ = paths(tag)
        answer = SEALED / "evaluator" / f"{tag}.answer.json"
        key = read(output(label))["key"]
        score = grade(read(packet), read(answer), key, "L1249")
        fields = ("correct", "total", "hidden_correct", "hidden", "ciphertext_equivalent",
                  "forward", "decoded", "reverse", "residuals", "text_sha256")
        result["post_unseal_grade"] = {k: score[k] for k in fields}
        result["qualifies"] = score["correct"] >= 1007 and score["ciphertext_equivalent"]
    checkpoint("STAGE2", status=result["status"], result=result, original_sealed_reads="3/4",
               stage_scope="post-unsealing feasibility")


if __name__ == "__main__":
    setup()
    action = sys.argv[1]
    if action == "precheck":
        stage0()
    elif action == "shuffle":
        stage1()
    elif action == "repair":
        stage2()
    elif action == "audit":
        launch("sp1710_worker.py", ("tiny", ASSETS / "deadline.dylib", OUT / "TINY_DEV.json"),
               "tiny-dev", 90, awake()+95)
    elif action == "research":
        if read(OUT / "STAGE0.json") is None:
            stage0()
        stage1()
        stage2()
    else:
        raise ValueError(action)
