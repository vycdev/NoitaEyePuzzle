"""Read only the explicit synthetic input paths for the reset-first trial."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from shutil import disk_usage
from time import process_time

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, write

OUT = ROOT / "results/resetfirst_1913_20261127"
WORK = ROOT / "generated/resetfirst_1913"
ROUTE = ROOT / "results/routeprop_1912_20261127/rp1912_STAGE0.json"
JOINT = ROOT / "results/jointmenu_1896_20261127/jm1896_FREEZE.json"
LADDER = ROOT / "results/finladder_1887_20261127/fl1887_RUNG_480_INPUTS.json"
LANE3 = ROOT.parent / "NoitaEyePuzzle-lane3/generated/wide360_1909"
JOINT_INPUTS = ROOT / "generated/jointmenu_1896/inputs"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
AWAKE_CAP = 12_600
CPU_CAP = 6_000


def receipt(name):
    return OUT / f"rf1913_{name}.json"


def remaining():
    return read(receipt("START"))["start_awake"] + AWAKE_CAP - awake()


def checkpoint(name, **fields):
    path = receipt(name)
    if path.exists():
        raise ValueError(f"Preserve the existing checkpoint {path.name}")
    item = dict(utc=utc(), **fields, awake_seconds=round(AWAKE_CAP - remaining(), 3))
    write(path, item)
    print(name, item.get("status"), item["awake_seconds"], flush=True)
    return item


def begin(name):
    if remaining() <= 90:
        raise TimeoutError(f"Awake budget before {name}")
    checkpoint(name + "_START", status="RUNNING", free_bytes=disk_usage(ROOT).free)


def exact_bytes(path, expected):
    assert ROOT / expected["path"] == path, path
    data = path.read_bytes()
    assert len(data) == expected["bytes"]
    assert sha256(data).hexdigest() == expected["sha256"], path
    return data


def compare(left, right):
    assert (left["bytes"], left["sha256"]) == (right["bytes"], right["sha256"])


def stage0():
    from lw1780_layout import physical

    started = process_time()
    begin("STAGE0")
    route, joint, ladder = map(read, (ROUTE, JOINT, LADDER))
    local = {entry["path"]: entry for entry in route["verified"]}
    specs = {}
    packets = {}
    for base in ("FA", "FB"):
        label = f"{base}-360"
        expected = route["decks"][label]
        known = {
            "packet": LANE3 / "inputs" / f"jm1896_{label}-frozen.packet.json",
            "mask": LANE3 / "inputs" / f"jm1896_{label}-frozen.mask.json",
            "truth": LANE3 / "evaluator" / f"jm1896_{base}.answer.json",
        }
        specs[label] = {field: expected[field] for field in known}
        for field, path in known.items():
            data = exact_bytes(path, expected[field])
            if field == "packet":
                packets[label] = json.loads(data)
            if field == "mask":
                mask = json.loads(data)["mask"]
            if label == "FA-360" and field == "truth":
                # This opened truth is used here only for the required replay.
                fa_replay = physical(packets[label], json.loads(data), frozen_law=False)
        assert sum(code == 1 for line in mask for code in line) == 360
        assert all((x is not None) == (code in (1, 2))
                   for line, codes in zip(packets[label]["crib"], mask, strict=True)
                   for x, code in zip(line, codes, strict=True))
        for field in ("packet", "mask"):
            compare(expected[field], joint["data"][label][field])

    path480 = JOINT_INPUTS / "jm1896_FA-480-frozen.packet.json"
    truth480 = JOINT_INPUTS / "jm1896_FA.answer.json"
    mask480 = JOINT_INPUTS / "jm1896_FA-480-frozen.mask.json"
    specs["FA-480"] = {field: local[str(path.relative_to(ROOT))]
                       for field, path in (("packet", path480), ("truth", truth480), ("mask", mask480))}
    compare(specs["FA-480"]["packet"], ladder["entries"]["fl1887_FA-480"]["packet"])
    compare(specs["FA-480"]["truth"], specs["FA-360"]["truth"])
    for field, path in (("packet", path480), ("truth", truth480), ("mask", mask480)):
        data = exact_bytes(path, specs["FA-480"][field])
        if field == "packet":
            packets["FA-480"] = json.loads(data)
        if field == "mask":
            mask = json.loads(data)["mask"]
    assert sum(code == 1 for line in mask for code in line) == 480
    assert all((x is not None) == (code in (1, 2))
               for line, codes in zip(packets["FA-480"]["crib"], mask, strict=True)
               for x, code in zip(line, codes, strict=True))

    label = "FA-360-shuffle"
    expected = route["decks"][label]
    path = LANE3 / "inputs/jm1896_shuffle-360.packet.json"
    shuffled = json.loads(exact_bytes(path, expected["packet"]))
    specs[label] = dict(packet=expected["packet"], mask=expected["mask"],
                        reset_source="FA-360")
    compare(expected["mask"], specs["FA-360"]["mask"])
    source = packets["FA-360"]
    assert all(shuffled[field] == value for field, value in source.items() if field != "ciphertext")
    changed = 0
    for line, gibberish, crib in zip(source["ciphertext"], shuffled["ciphertext"], source["crib"], strict=True):
        assert Counter(line) == Counter(gibberish)
        assert all(left != right for left, right in zip(gibberish, gibberish[1:]))
        assert all(x == y or known is None for x, y, known in zip(line, gibberish, crib, strict=True))
        changed += sum(x != y for x, y in zip(line, gibberish, strict=True))
    assert changed == expected["changed_glyphs"] > 0
    packets[label] = shuffled
    for packet in packets.values():
        assert tuple(map(len, packet["ciphertext"])) == LENGTHS
        assert tuple(map(len, packet["crib"])) == LENGTHS

    rng = Random(191300)
    n = source["n"]
    reset = rng.sample(range(n), n)
    rows = [list(range(n)) for _ in source["sites"]]
    for row in rows[1:]:
        support = rng.sample(range(n), rng.choice((0, 2, 3, 4)))
        for dest, old in zip(support, support[1:] + support[:1], strict=True):
            row[dest] = old
    text = [[rng.randrange(len(rows)) for _ in range(length)] for length in LENGTHS]
    ciphertext = []
    for line in text:
        deck = reset[:]
        out = []
        for x in line:
            out.append(deck[source["sites"][x]])
            advanced = deck[1:] + deck[:1]
            deck = [advanced[p] for p in rows[x]]
        ciphertext.append(out)
    trial = source | dict(crib=text, ciphertext=ciphertext)
    round_trip = physical(trial, dict(q=reset, T=rows, plaintext=text), frozen_law=False)
    checkpoint("STAGE0", status="PASS", cpu_seconds=round(process_time() - started, 6),
               inputs=specs, reference_receipts=[pin(p) for p in (ROUTE, JOINT, LADDER)],
               known_key_round_trip=round_trip | dict(seed=191300, lengths=LENGTHS),
               fa360_true_key_replay=fa_replay, shuffled_glyphs=changed,
               free_bytes=disk_usage(ROOT).free,
               copy_counts={name: sum(x is not None for line in packet["crib"] for x in line)
                            for name, packet in packets.items()},
               prior_scope="1882 proposal-free L1249 with unknown reset; 1896 W4 menu search; "
                           "1912 W4 route ranking; no duplicate frozen-reset native W4 panel found.")


if __name__ == "__main__":
    environment(WORK / "tmp")
    stage0()
