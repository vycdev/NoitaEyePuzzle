"""Awake deadlines, input pins and the inherited range-tier audit."""
from ctypes import CDLL
import json
import os
import sys
from time import process_time

from eb2125_protocol import verify_archive
from rc2124_protocol import (
    ARCHIVE, LANE1, ROOT, audit_imports, awake, check, json_at, pin, read, utc, verified, write,
)

OUT = ROOT / "results/opentree_2126_20261130"
WORK = OUT / "generated"
GEOMETRY = LANE1 / "results/windowmove_2068_20261129/GEOMETRY.json"
BANK_FREEZE = ROOT / "results/eyebank_2125_20261130/FREEZE.json"
RANGE_TOYS = ROOT / "results/rangecheck_2124_20261130/STAGE0_TOYS.json"
BANK_TOYS = BANK_FREEZE.with_name("STAGE0_TOYS.json")
WIDTH = [8, 16]
DEPTHS = (5, 10, 15, 20, 25, 30)
BOOKS = {"EN1": 308, "EN2": 345, "FI1": 13663, "FI2": 13445}
SEED = "ot2126/20261130/v1"
PILOT_CAP = 1.0
ENUM_CAP = 1800
RESERVE = 300


def environment():
    cache = WORK / "tmp"
    cache.mkdir(parents=True, exist_ok=True)
    os.environ.update({key: str(cache) for key in
                       ("TMPDIR", "TEMP", "TMP", "PYTHONPYCACHEPREFIX", "XDG_CACHE_HOME")})
    os.environ.update({key: "1" for key in
                       ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                        "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS")})
    os.environ.update(PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0")
    sys.dont_write_bytecode = True
    CDLL(None).pthread_set_qos_class_self_np(9, 0)


def elapsed():
    return awake() - read(OUT / "START.json")["start_awake"]


def limit():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_s"] - RESERVE


def receipt(name, **fields):
    used = elapsed()
    row = dict(utc=utc(), awake_s=round(used, 3), awake_s_remaining=round(14400 - used, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_s"], flush=True)
    return row


def begin(stage):
    deadline = limit()
    check(deadline)
    receipt(f"{stage}_START", status="RUNNING", deadline_awake=deadline)
    return deadline


def inherited():
    bank = read(BANK_FREEZE)
    for spec in (*bank["harness"], bank["parent_freeze"], bank["archive"], bank["stage0"]):
        verified(spec)
    return verify_archive()


def archive_toys():
    cpu = process_time()
    deadline = begin("ARCHIVE")
    archive = inherited()
    from sf2097_oracle import audit

    result = json.loads(json.dumps(audit(lambda: check(deadline))))
    references = (json_at(archive["archived_oracle"], LANE1), read(RANGE_TOYS), read(BANK_TOYS))
    for field in ("rows", "fixed_comparisons", "legal_keys"):
        assert all(result[field] == record[field] for record in references), field
    assert result["status"] == "PASS"
    receipt("ARCHIVE", **(result | dict(cpu_s=process_time() - cpu)),
            source_hashes=len(archive["source"]), archive=pin(ARCHIVE / "TG2103_V1.json", LANE1),
            bank_freeze=pin(BANK_FREEZE), builds=archive["builds"], backend=archive["backend"],
            imports=audit_imports(archive))


if __name__ == "__main__":
    environment()
    archive_toys()
