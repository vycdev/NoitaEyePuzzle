"""Verify the open synthetic inputs referenced by the step 1584 receipts."""
from datetime import datetime
from pathlib import Path
import sys

from fm1577_common import GIB, ROOT, awake, read, replay, utc, write
from gp1581_runtime import pin
from ws1584_plants import LANGUAGES, SIZES, paths
from ws1584_scale import grade
from wt1586_runtime import resources

WORK = ROOT / "generated/sl1588"
OUT = ROOT / "results/w4slot33_1588_20261122"
PRIOR = ROOT / "results/w4scale2_1584_20261122"
OPEN = ROOT / "results/w4gatepack_1581_20261122"
TAIL = ROOT / "results/w4tail33_1586_20261122"
LIMIT = 12600


def checked(path, record):
    assert pin(path) == record, path
    return read(path)


def open29(lang):
    # The 1584 path helper resolves its 29-card pins to exact open 1581
    # development files. Verify the null through its pinned source packet.
    plant, key, shuffle = paths(29, lang)
    tag = f"W4-29-{lang}dev-floor"
    pool = read(OPEN / "STAGE1.json")
    keyed = read(PRIOR / f"RUN_W4-29-{lang}-keyed.json")
    packet = checked(plant, keyed["input"])
    answer = checked(key, pool["answers"][tag])
    snapshot = checked(ROOT / keyed["output"]["path"], keyed["output"])
    assert all(answer[field] == value for field, value in snapshot["certificate"].items())
    original = pool["packets"][tag + "-shuffle"]
    assert original["path"] == f"generated/gp1581/development/{tag}-shuffle.json"
    archived = checked(ROOT / original["path"], original)
    assert archived["n"] == packet["n"] and archived["a"] == packet["a"]
    assert archived["sites"] == packet["sites"]
    assert read(shuffle) == dict(packet, ciphertext=archived["ciphertext"])
    return dict(shuffle_source=original, keyed_snapshot=keyed["output"])


def check_case(n, lang, manifest):
    plant, key, shuffle = paths(n, lang)
    tag = f"W4-{n}-{lang}"
    receipt = open29(lang) if n == 29 else {}
    roles = dict(zip(("plant", "key", "shuffle"), (plant, key, shuffle), strict=True))
    actual = {role: pin(path) for role, path in roles.items()}
    if n != 29:
        expected = {r["path"]: r for r in manifest[tag]["files"]}
        assert all(r == expected[r["path"]] for r in actual.values()), tag
    query, answer, null = map(read, roles.values())
    assert query["n"] == null["n"] == n
    assert not query["moves"] and not query["names"]
    assert query["sites"] == [n * x // query["a"] for x in range(query["a"])]
    assert null["ciphertext"] != query["ciphertext"]
    assert null == dict(query, ciphertext=null["ciphertext"])
    assert replay(query, answer, "W4") == 9
    return dict(receipt, **actual)


def main(initial_utc, initial_awake, disk_bytes, page_bytes, free, inactive):
    start = float(initial_awake)
    assert datetime.fromisoformat(initial_utc).tzinfo
    fields = dict(start_utc=initial_utc, start_awake=start, hard_awake_seconds=LIMIT,
                  clock="macOS CLOCK_UPTIME_RAW", disk_free_bytes=int(disk_bytes),
                  vm_page_bytes=int(page_bytes), free_pages=int(free), inactive_pages=int(inactive),
                  free_plus_inactive_bytes=int(page_bytes) * (int(free) + int(inactive)))
    write(OUT / "START.json", fields)
    current = resources()
    write(OUT / "STAGE0_START.json", dict(utc=utc(), elapsed_awake_seconds=awake() - start,
                                         cap_seconds=900, resources=current))
    pins = {}
    try:
        assert current["disk_free_bytes"] >= 6 * GIB, "Free disk below 6 GiB"
        manifest = read(PRIOR / "STAGE1.json")["plants"]
        for n in SIZES:
            for lang in LANGUAGES:
                tag = f"W4-{n}-{lang}"
                pins[tag] = check_case(n, lang, manifest)
        record = read(TAIL / "RUN_s2-29-EN-plant-seed-a.json")
        plant, key, _ = paths(29, "EN")
        certificate = checked(ROOT / record["output"]["path"], record["output"])["certificate"]
        result = grade(read(plant), read(key), certificate)
        assert result == record["grade"] and result["passed"] and result["messages"] == 9
        assert awake() - start < 900, "Stage 0 awake cap"
        status = "PASS"
        fields = dict(replay=result, replay_snapshot=record["output"], solver_searches=0)
    except (AssertionError, KeyError, OSError, ValueError) as error:
        status = "STAGE0-FAIL"
        fields = dict(error=repr(error))
    write(OUT / "STAGE0.json", dict(status=status, utc=utc(), pins=pins,
                                    elapsed_awake_seconds=awake() - start, **fields))
    print(status, fields, flush=True)
    return status != "PASS"


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
