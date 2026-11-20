"""Qualify, publish and execute the frozen opened-packet seed pilot."""
from pathlib import Path
import json
import sys

from st1500_common import (CAP, LABELS, MINIMUM, OUT, PYTHON, RESERVE, TEXT_LIMIT, WORK,
                           checkpoint, child, clock, pin, publish, read, setup, verify)

setup()

from cl1466_engine import load_case
from ds1484_packets import replay
from es1487_run import THRESHOLDS
from lr1434_score import Model, select
from nm1399_run import physical
from sc1409_replay_io import text_hash, write
from st1500_inputs import prepare
from st1500_native import compile_helper

CODE = [Path("scripts") / f"st1500_{name}.py" for name in
        ("common", "inputs", "seed", "worker", "run", "native")]
WORKER = CODE[3]
OUTPUTS = WORK / "outputs"
HELPER = WORK / "cache/clause_shuffle.dylib"


def pilot_order():
    return [(name, seed) for seed in (1, 2, 3, 4) for name in LABELS
            if not (seed > 2 and name.startswith("C"))]


def stage0():
    checkpoint("STAGE0_START", status="RUNNING")
    assert clock()["free_bytes"] >= 6 * (1 << 30)
    compile_helper(HELPER.parent)
    entries = prepare()
    checks = {}
    for label in ("toys", *LABELS):
        output = OUTPUTS / f"check_{label}.json"
        arguments = ["toys", output] if label == "toys" else ["real", label, OUT / "INPUTS.json", output]
        measurement = OUTPUTS / f"check_{label}.timing.json"
        if output.exists() and measurement.exists():
            timing = read(measurement)
            assert label != "toys" or read(output)["inverse_clause_multisets_equal"] == 4
        else:
            timing = child(f"check_{label}", 360, lambda _: [PYTHON, "-B", WORKER, *arguments])
        assert timing["returncode"] == 0 and timing["watchdog"] is None, timing
        checks[label] = dict(result=read(output), timing=timing, output=pin(output))
        print(f"{label} correctness passed in {timing['awake_seconds']:.1f}s", flush=True)
    attempts = sorted(OUTPUTS.glob("check_M1_attempt*.timing.json"))
    checkpoint("STAGE0", status="PASS", checks=checks, preliminary_loader_timeouts=list(map(pin, attempts)),
               original_300={label: row["baseline_300"] for label, row in entries.items()})
    freeze = checkpoint("FREEZE", status="FROZEN_BEFORE_PILOT", inputs=pin(OUT / "INPUTS.json"),
                        qualification=pin(OUT / "STAGE0.json"), code=list(map(pin, CODE)), loader=pin(HELPER),
                        arm="E+P", solver="CaDiCaL 3.0.0", builder="b06879a83",
                        seed_transform="Fisher-Yates using mt19937_64(seed): shuffle variables 1..N, then clause indices, then each mapped clause; CaDiCaL seed=seed; map phases, assumptions, results and blockers",
                        budget_seconds=CAP, budget_includes_process_start_build_and_transform=True,
                        per_run_text_cap=TEXT_LIMIT, order=pilot_order(),
                        metrics=["time to first model from child invocation", "distinct physical nine-message certificates",
                                 "best correct characters", "at least 1007 correct with exact legal replay",
                                 "peak child RSS", "C1 as descriptive reading diagnostic, not pilot requirement"],
                        continue_rule="At least two misses qualify (any model M1/M4, >=1007 certified M2/M3), and both contrasts find a model.",
                        drop_order=["contrast seed 2", "miss seed 4", "Stage 2 handoff instead of solving"],
                        omissions_cannot_count_as_success=True)
    revision = publish("Freeze the Noita seed restart pilot",
                       [*CODE, *[OUT / f"{name}.json" for name in ("START", "STAGE0_START", "INPUTS", "STAGE0", "FREEZE")]])
    write(WORK / "published_freeze.json", dict(revision=revision, freeze=pin(OUT / "FREEZE.json")))
    return freeze


def run_search(name, entry, seed, limit=TEXT_LIMIT, arm="E+P"):
    output, journal = OUTPUTS / f"{name}.json", OUTPUTS / f"{name}.jsonl"
    measured = OUTPUTS / f"{name}.timing.json"
    if measured.exists():
        timing = read(measured)
        assert timing["reaped"] and timing["command"][4:6] == [
            entry["clause"]["path"], entry["root"]["path"]]
        assert timing["command"][-3:] == [str(seed), str(limit), arm]
    elif output.exists() or journal.exists():
        raise RuntimeError(f"Refusing to overwrite existing solver output for {name}")
    else:
        timing = child(name, CAP, lambda begin: [PYTHON, "-B", WORKER, "search",
                       entry["clause"]["path"], entry["root"]["path"], output, journal,
                       begin, begin + CAP - .65, seed, limit, arm])
    return dict(timing=timing, result=pin(output) if output.is_file() else None,
                journal=pin(journal) if journal.is_file() else None)


def records(artifact):
    path = verify(artifact["journal"]) if artifact["journal"] else None
    if path is None:
        return []
    with path.open() as stream:
        rows = []
        for line in stream:
            # A killed child can leave one incomplete final record.
            if not line.endswith("\n"):
                assert artifact["timing"]["watchdog"] in {"time", "memory"}
                break
            row = json.loads(line)
            if row["seconds"] <= CAP:
                rows.append(row)
    return rows


def audited(case, candidates):
    texts = []
    for row in candidates:
        key = row["witness"]
        assert text_hash(key["plaintext"]) == row["text_sha256"]
        physical(case.packet(), key, key["plaintext"], case.names, case.moves)
        texts.append(bytes(x for line in key["plaintext"] for x in line))
    assert len(texts) == len(set(texts))
    return texts


def c1(case, candidates):
    if not candidates:
        return None, 0
    selection, scores = select(Model(case), candidates, read(THRESHOLDS)["scoring_rule"]["thresholds"])
    decision = selection["C1"]
    readable = sum(row["old4"] >= -2.46 for row in scores)
    return scores[decision] if decision is not None else None, readable


def grade(entry, artifact, include_c1=True):
    candidates = records(artifact)
    case = load_case(verify(entry["clause"]))
    reference = replay(case.packet(), read(verify(entry["answer"])))
    texts = audited(case, candidates)
    scores = [sum(x == y for x, y in zip(text, reference, strict=True)) for text in texts]
    chosen, readable = c1(case, candidates) if include_c1 else (None, None)
    if chosen:
        rank = next(i for i, row in enumerate(candidates) if row["text_sha256"] == chosen["sha256"])
        chosen = chosen | {"correct": scores[rank]}
    measured = read(verify(artifact["result"])) if artifact["result"] else {}
    timing = artifact["timing"]
    first = measured.get("first_model_seconds")
    if first is None and candidates:
        first = candidates[0]["seconds"]
    if first is not None and first > CAP:
        first = None
    return dict(status=timing["watchdog"] or measured.get("status", "ERROR"),
                valid=timing["watchdog"] == "time" or (
                    timing["watchdog"] is None and timing["returncode"] == 0),
                first_model_seconds=first, certificates=len(texts), best_correct=max(scores, default=None),
                found_98=any(score >= MINIMUM for score in scores), exact_planted=1027 in scores,
                readable=readable, C1=chosen, peak_rss_bytes=timing["peak_rss_bytes"],
                disk_before=timing["free_bytes_before"], build_seconds=measured.get("build_seconds"),
                elapsed=timing["awake_seconds"])


def stage1():
    freeze = read(verify(read(WORK / "published_freeze.json")["freeze"]))
    intake = read(verify(freeze["inputs"]))
    entries = intake["cases"]
    checks = read(verify(freeze["qualification"]))["checks"]
    for item in freeze["code"] + intake["code"]:
        verify(item)
    verify(freeze["loader"])
    checkpoint("STAGE1_START", status="RUNNING")
    results, artifacts, omissions = {}, {}, []
    schedule = [tuple(item) for item in freeze["order"]]
    for index, (label, seed) in enumerate(schedule):
        state = clock()
        available = state["remaining_seconds"] - RESERVE
        pending = schedule[index:]
        priority = [item for item in pending if item[0].startswith("C") and item[1] == 2]
        priority += [item for item in pending if item[0].startswith("M") and item[1] == 4]
        priority += list(reversed([item for item in pending if item not in priority]))
        drop = max(0, len(pending) - int(available // CAP))
        name = f"pilot_{label}_s{seed}"
        previously_run = (OUTPUTS / f"{name}.timing.json").is_file()
        if not previously_run and ((label, seed) in priority[:drop] or state["free_bytes"] < 6 * (1 << 30)):
            omissions.append(dict(case=label, seed=seed, reason="disk" if
                                  state["free_bytes"] < 6 * (1 << 30) else "awake budget"))
            continue
        print(f"Starting {label} seed {seed}", flush=True)
        artifact = run_search(name, entries[label], seed)
        if artifact["result"]:
            assert read(verify(artifact["result"]))["source_stream"] == checks[label]["result"]["source_stream"]
        result = grade(entries[label], artifact)
        artifacts[name] = artifact
        results.setdefault(label, {})[str(seed)] = result
        write(WORK / "pilot_progress.json", dict(results=results, artifacts=artifacts, omissions=omissions))
        print(f"{name}: {result['status']}, first={result['first_model_seconds']}, "
              f"certificates={result['certificates']}, best={result['best_correct']}", flush=True)
    misses = {tag: any(row["valid"] and (row["found_98"] if tag in {"M2", "M3"}
                  else row["first_model_seconds"] is not None) for row in results.get(tag, {}).values())
              for tag in LABELS[:4]}
    contrasts = {tag: any(row["valid"] and row["first_model_seconds"] is not None
                          for row in results.get(tag, {}).values()) for tag in LABELS[4:]}
    advance = sum(misses.values()) >= 2 and all(contrasts.values())
    incomplete = bool(omissions) or any(not row["valid"] for rows in results.values() for row in rows.values())
    return checkpoint("STAGE1", status="CONTINUE" if advance else "STOP",
                      verdict="CONTINUE" if advance else "E+P losses are seed-independent at 300 s",
                      evaluated_complete=not incomplete, misses=misses, contrasts=contrasts,
                      results=results, artifacts=artifacts, omissions=omissions,
                      original_300={label: row["baseline_300"] for label, row in entries.items() if label.startswith("M")})


if __name__ == "__main__":
    {"stage0": stage0, "stage1": stage1}[sys.argv[1]]()
