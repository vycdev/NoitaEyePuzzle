"""Sequential controls and opened 770-letter practice runs."""

from collections import Counter
from contextlib import contextmanager
import json
import os
from pathlib import Path
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
from shutil import disk_usage
import subprocess
import sys
from time import process_time
from unittest.mock import patch

from fm1577_common import LENGTHS, ROOT, awake, decrypt, draw_row, encrypt, read, replay, utc, write
from ore1638_checks import legal_witness
from ore1638_search import constraints
import ore1638_run as recipe
import ps1648_run as history
from ps1648_selector import Profile, decide
from s770_1650_pool import HIST, WORK, pin

OUT = ROOT / "results/select770_1650_20261123"
START = read(OUT / "START.json")
STOP = START["start_awake"] + START["cap_seconds"]
RULE = read(HIST / "FREEZE.json")["rule"]
CUTS = (74, 76, 88, 76, 102, 92, 88, 89, 85)
SITES = [29 * x // 27 for x in range(27)]
ENV = os.environ | {k: "1" for k in ("PYTHONDONTWRITEBYTECODE", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
                                    "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
                                    "BLIS_NUM_THREADS")} | {k: str(WORK / "tmp") for k in ("TMPDIR", "TMP", "TEMP")}
ENV.update(XDG_CACHE_HOME=str(WORK / "cache"), MallocSpaceEfficient="1")


def append(name, row):
    with (OUT / f"{name}.jsonl").open("a") as stream:
        stream.write(json.dumps(row) + "\n")


def checkpoint(stage, status, **details):
    now = awake()
    row = dict(stage=stage, status=status, utc=utc(), awake_seconds=now - START["start_awake"],
               remaining_awake_seconds=STOP - now, **details)
    append("STAGES", row)
    print(stage, status, round(row["awake_seconds"], 2), flush=True)
    if status == "START" and now >= STOP - 180:
        raise TimeoutError("Measured-awake limit reached the closeout reserve")


@contextmanager
def stage(name):
    start = process_time()
    checkpoint(name, "START")
    try:
        yield
    except Exception as error:
        checkpoint(name, "FAILED", error=str(error), controller_cpu_seconds=process_time()-start)
        raise
    else:
        checkpoint(name, "DONE", controller_cpu_seconds=process_time()-start)


def child(label, command, cap, uses_deadline=False, allowed_cap=False):
    free = disk_usage(WORK).free
    if free < 6 << 30:
        raise RuntimeError(f"{label} child requires 6 GiB free, saw {free} bytes")
    now, cpu = awake(), getrusage(RUSAGE_CHILDREN)
    deadline = min(now + cap, STOP - 180)
    if deadline <= now:
        raise TimeoutError("Closeout reserve reached")
    args = list(map(str, command(deadline) if uses_deadline else command))
    log = WORK / "tmp" / f"{label}.log"
    record = dict(label=label, cap_seconds=cap, started_utc=utc(), free_disk_bytes=free)
    print(label, "child start", flush=True)
    with log.open("wb") as stream:
        try:
            result = subprocess.run(args, cwd=ROOT, env=ENV, stdout=stream, stderr=subprocess.STDOUT,
                                    timeout=max(.01, deadline-awake()))
        except subprocess.TimeoutExpired:
            status, code = "TIME_CAP", None
        else:
            code = result.returncode
            status = "EXIT" if code == 0 else "ERROR"
    done = getrusage(RUSAGE_CHILDREN)
    record.update(status=status, exit=code, reaped=True, awake_seconds=awake()-now,
                  cpu_seconds=done.ru_utime+done.ru_stime-cpu.ru_utime-cpu.ru_stime)
    append("CHILDREN", record)
    print(label, status, round(record["awake_seconds"], 2), flush=True)
    if status == "ERROR" or status == "TIME_CAP" and not allowed_cap:
        raise RuntimeError(f"{label}: {status}, see {log}")
    return record


def assert_pin(path, spec):
    actual = pin(path)
    assert all(actual[field] == spec[field] for field in ("bytes", "sha256")), (actual, spec)


def input_paths(label):
    return tuple(WORK / "tmp" / f"{label}-{role}.json" for role in ("input", "output"))


def pool(label, packet, key, fixed, weak, language):
    request, output = input_paths(label)
    write(request, dict(packet=packet, language=language, key=key, fixed=fixed, weak=weak))
    receipt = child(label, lambda stop: [sys.executable, "-B", "scripts/s770_1650_pool.py", request,
                                        output, stop], 300, uses_deadline=True, allowed_cap=True)
    result = read(output) if output.exists() else {}
    if result.get("status") != "COMPLETE" or receipt["status"] != "EXIT":
        return dict(result, status="TIME_CAP", request=pin(request), run=receipt)
    return result | dict(request=pin(request), run=receipt)


def decision(result, references):
    if result["status"] != "COMPLETE":
        return None, "pool reached its 300-second cap", {}
    row = result["profiles"][str(RULE["order"])]
    profile = Profile(**row["evidence"], winner=0 if row["best"] is not None else None)
    refs = [ref for ref in references if ref["best"] is not None]
    index, reason = decide(profile, references, RULE)
    checks = dict(informative_nulls=len(refs), matched_null_floor=max(
        (ref["best"] + RULE["null_margin"] for ref in refs), default=None), rule=RULE)
    return (row["best"] if index is not None else None), reason, checks


def pack(text):
    return recipe.shape(text) | dict(crib=[body[:c] + [None]*(len(body)-c)
                                           for body, c in zip(text, CUTS, strict=True)])


def toy():
    rng = Random(1650007)
    text = [[rng.randrange(27) for _ in range(size)] for size in LENGTHS]
    key = dict(q=rng.sample(range(29), 29), T=[draw_row(rng, 29, "W4") for _ in SITES], plaintext=text)
    packet = pack(text)
    packet["ciphertext"] = encrypt(text, key["q"], key["T"], SITES)
    assert legal_witness(packet, key) == replay(packet, key, "W4") == 9
    assert sum(x is not None for body in packet["crib"] for x in body) == 770
    return dict(known_letters=770, glyphs=sum(LENGTHS), bodies=9, seed=1650007)


def checks():
    frozen = read(HIST / "FREEZE.json")
    pins = [*frozen["models"], *frozen["code"], *(frozen[name] for name in (
        "sources", "protocol", "stock_commitment", "development", "checks"))]
    for spec in pins:
        assert_pin(ROOT / spec["path"], spec)
    assert RULE == dict(order=5, null_margin=1.0, min_lift=3.5, min_lead=0.03, min_nulls=2, min_variable=4)
    native = {}
    for spec, source in zip(frozen["native"], ("ore1638_search", "ps1648_replay"), strict=True):
        path = WORK / "tmp" / Path(spec["path"]).name
        if not path.exists():
            child(f"build-{path.stem}", ["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra",
                  "-pedantic", "-dynamiclib", ROOT / f"scripts/{source}.cpp", "-install_name",
                  ROOT / spec["path"], "-o", path], 60)
        assert_pin(path, spec)
        native[source] = pin(path)

    label = "test-en0"
    item = next(row for row in frozen["test_schedule"] if row["label"] == label)
    source = read(HIST / "SOURCES.json")["test"]["en"][0]
    local = WORK / "sources/pg2524.txt"
    if not local.exists():
        child("fetch-2524", ["curl", "-fsSL", "--max-time", "55", source["fetch_url"], "-o", local], 60)
    assert_pin(local, source["raw"])
    stock_source = history.source(item["work"])
    with patch.object(history, "source", return_value=(local, *stock_source[1:])):
        packet, _, key, weak, construction = history.fresh_plant("en", item["work"], item["seeds"], awake()+90)
    inputs = next(row for row in read(HIST / "TEST_INPUTS.json") if row["label"] == label)
    assert construction == inputs["construction"]
    with patch.dict(recipe.CONTROL_SEEDS, {label: item["shuffle_seed"]}):
        control, shuffle = recipe.make_control(packet, weak, label)
    assert json.loads(json.dumps(shuffle)) == inputs["shuffle"]
    fixed = constraints(packet, key["plaintext"], weak)
    seal = read(HIST / "TEST_SEAL.json")[label]
    verified = {}
    for role, target in (("plant", packet), ("control", control)):
        result = pool(f"check-{role}", target, recipe.key_only(key), fixed, weak, "en")
        assert result["status"] == "COMPLETE"
        assert result["request"]["sha256"] == inputs["requests"][role]["request"]["sha256"]
        prior = seal["pool"][role]
        assert result["sweep"] == prior["sweep"]
        for new, archived in zip(result["streams"], prior["native_streams"], strict=True):
            assert (new["sha256"], new["bytes"]) == (archived["sha256"], archived["bytes"])
        assert {k: v["evidence"] for k, v in result["profiles"].items()} == prior["evidence"]
        row = result["profiles"]["5"]
        assert row["sha256"] == prior["highest_sha256"]
        selected, reason, _ = decision(result, list(seal["references"].values()))
        assert reason == prior["reason"]
        assert json.loads(json.dumps(recipe.compact(selected))) == prior["selected_key"]
        assert (row["sha256"] if selected else None) == prior["selected_sha256"]
        verified[role] = dict(candidates=result["sweep"]["distinct_texts"], selected=selected is not None,
                              reason=reason, selected_sha256=prior["selected_sha256"],
                              independent_body_replays=result["independent_body_replays"],
                              streams=result["streams"])
    write(OUT / "CHECKS.json", dict(status="PASS", matched_pins=len(pins)+len(native),
                                   freeze=pin(HIST / "FREEZE.json"), rule=RULE, native=native,
                                   source=pin(local), replays=verified, toy=toy()))


if __name__ == "__main__":
    with stage("stage 1 frozen replay and toy"):
        checks()
