"""Produce and score an exact two-row pool for the practice puzzle."""

import ctypes as ct
import json
from math import comb
from pathlib import Path
import sys
from time import process_time

import numpy as np

from fm1577_common import ROOT, awake, legal, read, write
from sr1652_pool import score_profiles
from ps1648_selector import load_model

WORK = ROOT / "generated/tworow770_1663"
LIBRARY = WORK / "tmp/search.dylib"
MODELS = ROOT / "results/poolselect_1648_20261123"
ROW_CAP = 200_000
POOL_SECONDS = 300
METRICS = ("x", "y", "unary_x", "unary_y", "combinations", "crop_keys", "full_keys", "new_readings")


def search(packet, key, stream, deadline, cap=ROW_CAP):
    n, a, sites = (packet[k] for k in ("n", "a", "sites"))
    ciphertext, crib = packet["ciphertext"], packet["crib"]
    assert 2 <= a <= 27 and a <= n <= 29 and len(sites) == len(set(sites)) == a
    assert all(0 <= site < n for site in sites)
    assert not packet["names"] and not packet["moves"]
    assert len(ciphertext) == len(crib) == 9
    assert sorted(key["q"]) == list(range(n)) and len(key["T"]) == a
    assert all(legal(row, letter, sites, "W4", n) for letter, row in enumerate(key["T"]))
    counts = [0] * a
    for body, known in zip(ciphertext, crib, strict=True):
        assert len(body) == len(known) and all(0 <= glyph < n for glyph in body)
        cut = next((i for i, x in enumerate(known) if x is None), len(known))
        assert all(x is None for x in known[cut:])
        for symbol in known[:cut]:
            assert 0 <= symbol < a
            counts[symbol] += 1
    expected_pairs = sorted(((x, y) for x in range(a) for y in range(x + 1, a)),
                            key=lambda pair: (sum(counts[x] for x in pair), *pair))
    native = ct.CDLL(str(LIBRARY)).tr1663_search
    native.argtypes = [ct.c_int, ct.c_int] + [ct.c_char_p] * 5 + [ct.POINTER(ct.c_int), ct.c_char_p,
                                                                    ct.c_int, ct.c_double,
                                                                    ct.POINTER(ct.c_uint64)]
    native.restype = ct.c_int
    lengths = (ct.c_int * 9)(*map(len, ciphertext))
    metrics = (ct.c_uint64 * (5 + len(expected_pairs) * len(METRICS)))()
    status = native(n, a, bytes(key["q"]), b"".join(map(bytes, key["T"])), bytes(sites),
                    b"".join(map(bytes, ciphertext)),
                    b"".join(bytes(255 if x is None else x for x in body) for body in crib),
                    lengths, bytes(stream), cap, deadline, metrics)
    assert status in (0, 1, 2), f"Native search error {status}"
    pairs, started, complete, distinct, options = metrics[:5]
    assert options == 1 + comb(n, 2) + 2 * comb(n, 3) + 9 * comb(n, 4)
    assert pairs == len(expected_pairs) and complete <= started <= pairs
    assert 0 <= started - complete <= 1
    records = [dict(zip(METRICS, metrics[5 + i * len(METRICS):5 + (i+1) * len(METRICS)], strict=True))
               for i in range(started)]
    assert [(r["x"], r["y"]) for r in records] == expected_pairs[:started]
    assert sum(r["new_readings"] for r in records) == distinct
    assert all(r["full_keys"] <= r["crop_keys"] <= r["combinations"] for r in records)
    if status == 0:
        assert complete == pairs and distinct <= cap
        assert stream.stat().st_size == distinct * (sum(lengths) + 2 + 2*n)
    if status == 1:
        assert distinct == cap + 1
    return dict(status=("COMPLETE", "OVERFLOW", "TIME_CAP")[status], total_pairs=pairs,
                pairs_started=started, pairs_complete=complete, row_catalogue=options,
                distinct_texts=distinct, pair_records=records,
                **{name: sum(row[name] for row in records) for name in ("combinations", "crop_keys", "full_keys")})


class Pool:
    def __init__(self, stream, packet, key, count):
        self.n = n = packet["n"]
        self.key = key
        self.lengths = list(map(len, packet["crib"]))
        self.records = np.fromfile(stream, dtype=np.uint8).reshape(count, 2 + 2*n + sum(self.lengths))
        stops = np.cumsum([2 + 2*n, *self.lengths])
        self.bodies = [np.ascontiguousarray(self.records[:, lo:hi]) for lo, hi in zip(stops[:-1], stops[1:])]

    def candidate(self, index):
        record = self.records[index]
        x, y = map(int, record[:2])
        rows = self.key["T"].copy()
        rows[x] = record[2:2 + self.n].tolist()
        rows[y] = record[2 + self.n:2 + 2*self.n].tolist()
        return dict(q=self.key["q"], T=rows, plaintext=[body[index].tolist() for body in self.bodies])


def run(request, output, deadline):
    start, cpu = awake(), process_time()
    case = read(request)
    packet, key, language = (case[k] for k in ("packet", "key", "language"))
    stream = output.with_suffix(".bin")
    search_stats = search(packet, key, stream, deadline)
    write(output.with_suffix(".pairs.json"), search_stats)
    result = dict(status=search_stats["status"], awake_search_seconds=awake()-start,
                  sweep={k: v for k, v in search_stats.items() if k != "pair_records"})
    if result["status"] == "COMPLETE":
        count = search_stats["distinct_texts"]
        pool = Pool(stream, packet, key, count)
        model = load_model(MODELS / f"model_{language}.ngram.gz") if count else dict.fromkeys((3, 4, 5))
        profiles, absolute = score_profiles(model, pool.bodies, packet, count, pool.candidate, packet["crib"])
        result.update(profiles=profiles, absolute=absolute, independent_body_replays=9*count)
    result.update(awake_seconds=awake()-start, cpu_seconds=process_time()-cpu)
    if awake() >= deadline:
        result["status"] = "TIME_CAP"
    write(output, result)
    print(json.dumps({k: result[k] for k in ("status", "awake_seconds", "cpu_seconds", "sweep")}), flush=True)


if __name__ == "__main__":
    request, output, deadline = sys.argv[1:]
    run(Path(request), Path(output), float(deadline))
