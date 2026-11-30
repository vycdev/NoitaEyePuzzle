"""Pinned inputs and awake-time limits for the Eye opening bank screen."""

from ctypes import CDLL
from random import Random
from pathlib import Path
import json
import os
import sys
from time import process_time

from rc2124_protocol import (
    ARCHIVE, CAP, EYE, LANE1, MEMORY, ROOT, WIDTH, WORKERS, audit_imports,
    awake, check, free_disk, json_at, load_archive, pin, read, utc, verified, write,
)

OUT = ROOT / "results/eyebank_2125_20261130"
WORK = OUT / "generated"
PREVIOUS = ROOT / "results/rangecheck_2124_20261130"
ARCHIVE_PROTOCOL = ARCHIVE / "TG2103_V1.json"
FREEZE = OUT / "FREEZE.json"
SIZES = tuple(range(WIDTH[0], WIDTH[1] + 1))
REFUTED, CAPPED, CONSISTENT = "REFUTED", "SURVIVES_CAPPED", "SURVIVES_CONSISTENT"
OUTCOMES = (REFUTED, CAPPED, CONSISTENT)
SEED = "eb2125/20261130/bank-order/v1"
PLANT_SEED = "eb2125/20261130/bank-plants/v1"
BOOKS = {"EN": 21137, "FI": 44423}
CHUNK = 250
TOTAL = 8240


def environment():
    cache = WORK / "tmp"
    cache.mkdir(parents=True, exist_ok=True)
    os.environ.update({name: str(cache) for name in
                       ("TMPDIR", "TEMP", "TMP", "XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX")})
    os.environ.update(PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0",
                      VECLIB_MAXIMUM_THREADS="1", UV_THREADPOOL_SIZE="1")
    for name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{name}_NUM_THREADS"] = "1"
    sys.dont_write_bytecode = True
    CDLL(None).pthread_set_qos_class_self_np(9, 0)


def deadlines():
    start = read(OUT / "START.json")
    hard = start["start_awake"] + start["hard_awake_seconds"]
    return hard, hard - start["eye_closeout_reserve_seconds"]


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    now = awake()
    _, limit = deadlines()
    row = dict(utc=utc(), awake_s=round(now - start["start_awake"], 3),
               eye_awake_s_left=round(limit - now, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_s"], flush=True)
    return row


def verify_archive():
    old = read(PREVIOUS / "FREEZE.json")
    assert old["call_cap_cpu_s"] == CAP and old["memory_bytes"] == MEMORY
    assert old["width"] == WIDTH and old["workers"] == WORKERS
    assert old["eye_input"] == EYE and set(old["outcomes"]) == set(OUTCOMES)
    for spec in (*old["harness"], old["sources"], old["sampler"], old["sheets"]):
        verified(spec)
    imported = json_at(old["sources"])
    for spec in imported["archive_receipts"]:
        verified(spec, LANE1)
    archive = load_archive()
    assert len(archive["source"]) == 106
    for prior, current in (("source", "source"), ("binaries", "builds"),
                           ("oracle", "archived_oracle"), ("backend", "backend")):
        assert imported[prior] == archive[current], (prior, current)
    return archive


def toys():
    _, deadline = deadlines()
    check(deadline)
    free = free_disk()
    checkpoint("STAGE0_START", status="VERIFYING", free_bytes=free, deadline_awake=deadline)
    started = process_time()
    archive = verify_archive()
    from sf2097_oracle import audit

    result = json.loads(json.dumps(audit(lambda: check(deadline))))
    original = json_at(archive["archived_oracle"], LANE1)
    previous = read(PREVIOUS / "STAGE0_TOYS.json")
    for field in ("rows", "fixed_comparisons", "legal_keys"):
        assert result[field] == original[field] == previous[field], field
    assert result["status"] == "PASS"
    checkpoint("STAGE0_TOYS", source_hashes=len(archive["source"]),
               builds=archive["builds"], backend=archive["backend"], archive=pin(ARCHIVE_PROTOCOL, LANE1),
               total_cpu_s=round(process_time() - started, 6), imported=audit_imports(archive), **result)


def bank():
    from cd2089_banks import digest, tree_ok

    prior = read(PREVIOUS / "SAMPLER.json")
    assert prior["pool"] == prior["eligible"] == TOTAL
    order = json_at(prior["archive_order"], LANE1)
    census = json_at(prior["census"], LANE1)
    geometry = json_at(order["geometry"], LANE1)
    manifest = [(group["bank"], *fields) for group in order["banks"] for fields in group["rows"]]
    arrays = json_at(prior["archive_arrays"], LANE1)
    assert census["order"] == prior["archive_order"] and len(census["rows"]) == TOTAL
    assert len(arrays) == len(manifest) == len({row["sha256"] for row in arrays}) == TOTAL
    assert manifest == [(row["bank"], row["id"], row["sha256"]) for row in arrays]
    excluded = set(prior["excluded_patterns"])
    assert all(row["sha256"] not in excluded for row in arrays)
    assert all(digest(row["pattern"]) == row["sha256"] and tree_ok(row["pattern"], geometry)
               and len(row["pattern"]) == 9 and all(len(line) == 30 for line in row["pattern"])
               for row in arrays)
    assert all(sample == dict(arrays[sample["bank_index"]], bank_index=sample["bank_index"])
               for sample in prior["ordered_sample"])
    return arrays, geometry


def frozen_order():
    return Random(SEED).sample(range(TOTAL), TOTAL)


if __name__ == "__main__":
    environment()
    try:
        toys()
    except Exception as error:
        checkpoint("STAGE0_ERROR", status="STOPPED", error=f"{type(error).__name__}: {error}")
        raise
