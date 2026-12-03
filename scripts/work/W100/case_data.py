"""Inputs and paired control packets for W100's fixed-partition test."""

import hashlib
import json
import random
import sys
from pathlib import Path
from time import process_time

ROOT = Path(__file__).resolve().parents[3]
W061 = ROOT / "results/work/W061"
OUTPUT = ROOT / "results/work/W100"
WITNESS_PATH = W061 / "neighborhood.json"
RECEIPT_SHA = "2549409a1d9a1a4cd9583df3650b7748a60e09c21c3fb2a7f6fbcc08b7e14a5b"
WITNESS_SHA = "18a74c0f2ef69373c4bdf87306db894b22250582cb68a146e270694a6d81aa00"
CUTOFF = 24
LENGTHS = (74, 78, 93, 77, 112, 99, 94, 95, 89)
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
SEEDS = range(100001, 100009)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def json_digest(value):
    return digest(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def write_receipt(filename, receipt):
    with (OUTPUT / filename).open("x", encoding="utf-8") as handle:
        json.dump(receipt, handle, indent=2)
        handle.write("\n")


def read_receipt(filename):
    return json.loads((OUTPUT / filename).read_bytes())


def w061_modules():
    sys.path.insert(0, str(ROOT / "scripts/work/W061"))
    import neighborhood
    import verify_neighborhood

    return neighborhood, verify_neighborhood


def load_witness(verify_original=False):
    original = WITNESS_PATH.is_file()
    source = WITNESS_PATH if original else OUTPUT / "w061_regenerated.json"
    if original:
        raw = source.read_bytes()
        assert digest(raw) == RECEIPT_SHA
        receipt = json.loads(raw)
    else:
        if not source.is_file():
            neighborhood, _ = w061_modules()
            write = neighborhood.screen.write_receipt
            try:
                neighborhood.screen.write_receipt = lambda _, value: write_receipt(source.name, value)
                neighborhood.main()
            finally:
                neighborhood.screen.write_receipt = write
        receipt = read_receipt(source.name)
    assert receipt["upper_bound"] == 42
    witness = receipt["witness"]
    assert json_digest(witness) == WITNESS_SHA
    pools = tuple(map(tuple, witness["pools"]))
    clamped = tuple((label, gap - CUTOFF) for label, gap in witness["insertions"])
    assert len(pools) == 42 and sorted(label for pool in pools for label in pool) == list(range(83))
    assert len(clamped) == len(LENGTHS)

    if verify_original:
        _, verifier = w061_modules()
        write = verifier.screen.write_receipt
        try:
            verifier.screen.write_receipt = lambda _, value: write_receipt("w061_replay.json", value)
            if not original:
                from unittest.mock import patch

                read_text = Path.read_text
                def read_w061(path, *args, **kwargs):
                    return read_text(source if path == WITNESS_PATH else path, *args, **kwargs)

                with patch.object(Path, "read_text", read_w061):
                    verifier.main()
            else:
                verifier.main()
        finally:
            verifier.screen.write_receipt = write
    return pools, clamped


def csv_suffixes():
    _, verifier = w061_modules()
    bodies, source_sha = verifier.screen.strict.load_csv()
    assert verifier.screen.CUTOFF == CUTOFF
    suffixes = tuple(tuple(body[CUTOFF:]) for body in bodies)
    assert tuple(map(len, suffixes)) == LENGTHS
    return suffixes, source_sha


def physical_suffixes():
    _, verifier = w061_modules()
    source = verifier.verify.INPUT.read_bytes()
    bodies, cells = verifier.verify.physical_bodies(source)
    suffixes = tuple(tuple(body[CUTOFF:]) for body in bodies)
    assert tuple(map(len, suffixes)) == LENGTHS
    return suffixes, tuple(row[CUTOFF:] for row in cells), digest(source)


def pool_index(pools):
    return {label: index for index, pool in enumerate(pools) for label in pool}


def check_deadline(deadline):
    if process_time() >= deadline:
        raise TimeoutError("W100 CPU cap reached")


def repairs(labels, length):
    yield None
    for label in labels:
        for gap in range(length + 1):
            yield label, gap


def restore(body, repair):
    if repair is None:
        return tuple(body)
    label, gap = repair
    assert 0 <= gap <= len(body)
    return (*body[:gap], label, *body[gap:])


def draw_order(pool, rng):
    return (pool[0], *rng.sample(pool[1:], len(pool) - 1))


def control_pair(pools, seed):
    rng = random.Random(seed)
    shared = tuple(draw_order(pool, rng) for pool in pools)
    pool_tickets = tuple(pool_index(pools).values())
    packets = {"shared": [], "independent": []}
    for length in LENGTHS:
        schedule = rng.choices(pool_tickets, k=length + 1)
        phases = [rng.randrange(len(pool)) for pool in pools]
        omission = rng.randrange(length + 1)
        independent = tuple(draw_order(pool, rng) for pool in pools)
        for arm, orders in (("shared", shared), ("independent", independent)):
            cursor = phases.copy()
            emitted = []
            for index in schedule:
                emitted.append(orders[index][cursor[index]])
                cursor[index] = (cursor[index] + 1) % len(orders[index])
            body = tuple(emitted[:omission] + emitted[omission + 1:])
            packets[arm].append((body, (emitted[omission], omission), orders))
    return packets
