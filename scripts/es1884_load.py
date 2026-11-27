"""Read the Eye Messages supply contract and bind its geometry to practice rows."""

import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from cr1768_geometry import closure, partition, positions

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/eyesupply_1884_20261127"
WORK = ROOT / "generated/eyesupply_1884"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
CLASSES = ("opening", "fork", "window", "soft", "header", "guard")
KINDS = {"opening": {"equal"}, "fork": {"different"}, "window": {"equal"},
         "soft": {"soft-equal"}, "header": {"equal"}, "guard": {"guard", "forbidden pair"}}
CELLS = positions(LENGTHS)
INDEX = {cell: i for i, cell in enumerate(CELLS)}


def read(path):
    return json.loads(Path(path).read_bytes())


def pin(path, data=None):
    path = ROOT / path
    data = path.read_bytes() if data is None else data
    return dict(path=str(path.relative_to(ROOT)), bytes=len(data), sha256=sha256(data).hexdigest())


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def load_eye(path=OUT / "EYE_SUPPLY.json", *, verify_receipts=False):
    """Return the validated bundle. Default loading reads no glyphs or plaintext."""
    bundle = read(path)
    header = bundle["header"]
    if (bundle["schema"] != "es1884-v1" or tuple(header["lengths"]) != LENGTHS
            or tuple(header["message_order"]) != NAMES):
        raise ValueError("Unrecognized Eye supply schema or body frame")
    sources = header["receipts"]
    if verify_receipts:
        for source in sources.values():
            if pin(source["path"]) != source:
                raise ValueError(f"Changed source receipt: {source['path']}")
    windows = {w["id"]: w for w in bundle["windows"]}
    if len(windows) != len(bundle["windows"]):
        raise ValueError("Duplicate window IDs")
    seen = set()
    for item in bundle["constraints"]:
        key, kind, cells = item["class"], item["kind"], item["cells"]
        if (kind not in KINDS.get(key, ()) or len(cells) != 2
                or any(tuple(c) not in INDEX for c in cells)
                or item["receipt_sha256"] != sources[item["source"]]["sha256"]):
            raise ValueError(f"Invalid supply record: {item}")
        if item["id"] in seen:
            raise ValueError(f"Duplicate record ID: {item['id']}")
        seen.add(item["id"])
        if not set(item.get("window_ids", ())) <= windows.keys():
            raise ValueError(f"Unknown window IDs: {item}")
    if set(header["precision"]) != set(CLASSES):
        raise ValueError("Missing class-level calibration")
    return bundle


def practice_shape(cells, bundle=None):
    """Return the same coordinate records on a nine-row practice deck.

    Rows may contain glyphs or letters. This checks shape only. Key-side Eye
    witnesses remain provenance. A synthetic panel must validate corresponding
    physical clauses on its own glyphs if it wants to enforce them as deck facts.
    """
    if tuple(map(len, cells)) != LENGTHS:
        raise ValueError("Practice rows must match the nine header-stripped Eye lengths")
    shaped = deepcopy(load_eye() if bundle is None else bundle)
    shaped["header"]["binding"] = "synthetic Eye-shaped contract"
    shaped["header"]["physical_witness_scope"] = "Eye glyphs only"
    return shaped


def letter_records(bundle, treatment="hard"):
    """Select plaintext constraints only, never first-move or chart clauses."""
    return [r for r in bundle["constraints"]
            if r["relation"] in ("letter_equal", "letter_different") and r["treatment"] == treatment]


def labels_for(records):
    return partition(CELLS, [r["cells"] for r in records if r["relation"] == "letter_equal"])


def crib_seeds(labels, k):
    """Walk a shared opening first, then continue on E1 with distinct classes."""
    seen = set()
    seeds = []
    for t in range(LENGTHS[0]):
        i = INDEX[0, t]
        if labels[i] not in seen:
            seen.add(labels[i])
            seeds.append(i)
        if len(seeds) == k:
            return seeds
    raise ValueError("The E1 prefix does not contain that many distinct classes")


def crib_reach(labels, k):
    seeds = crib_seeds(labels, k)
    return dict(guesses=k, cells=[CELLS[i] for i in seeds], fixed=len(closure(labels, seeds)))


def self_test():
    eye = load_eye(verify_receipts=True)
    rows = [[None] * length for length in LENGTHS]
    other = practice_shape(rows, eye)
    assert other["constraints"] == eye["constraints"] and other["windows"] == eye["windows"]
    assert other is not eye and other["constraints"] is not eye["constraints"]
    try:
        practice_shape(rows[:-1], eye)
    except ValueError:
        pass
    else:
        raise AssertionError("Accepted missing message")
    hard = letter_records(eye)
    labels = labels_for(hard)
    assert all(labels[INDEX[tuple(r["cells"][0])]] != labels[INDEX[tuple(r["cells"][1])]]
               for r in hard if r["relation"] == "letter_different")
    recipe = read(OUT / "RECIPE.json")
    assert recipe["bundle"] == pin(OUT / "EYE_SUPPLY.json")
    assert recipe["crib"]["eye"] == json.loads(json.dumps([crib_reach(labels, k) for k in (10, 25, 50)]))
    print(f"{len(eye['constraints'])} records loaded, {len(set(labels))} hard letter-cell classes")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--self-test", action="store_true", required=True)
    cli.parse_args()
    self_test()
