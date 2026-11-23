"""Search and score one bounded suffix pool from a verified practice prefix key."""

import ctypes as ct
from math import comb
from pathlib import Path
import sys
from time import process_time

from fm1577_common import ROOT, awake, legal, read, write
from ps1648_selector import load_model
from sr1652_pool import score_profiles
from tr1663_pool import Pool

WORK = ROOT / "generated/suffixrepair770_1664"
LIBRARY = WORK / "tmp/search.dylib"
MODELS = ROOT / "results/poolselect_1648_20261123"
ROW_CAP = 200_000
POOL_SECONDS = 900
COUNTERS = ("row_catalogue", "projected_row_options", "projected_compatible_pairs",
            "paths_started", "domain_branches", "suffix_leaves", "duplicate_readings",
            "verified_witnesses", "distinct_texts", "crop_checks", "crop_witnesses")


def search(packet, key, stream, deadline, cap=ROW_CAP, repairs=2):
    n, a, sites = (packet[k] for k in ("n", "a", "sites"))
    cipher, crib = packet["ciphertext"], packet["crib"]
    assert 2 <= a <= 27 and a <= n <= 29 and len(sites) == len(set(sites)) == a
    assert all(0 <= site < n for site in sites)
    assert not packet["names"] and not packet["moves"]
    assert len(cipher) == len(crib) == 9
    assert sorted(key["q"]) == list(range(n)) and len(key["T"]) == a
    assert all(legal(row, x, sites, "W4", n) for x, row in enumerate(key["T"]))
    assert 0 <= repairs <= 2 and cap >= 0
    for body, known in zip(cipher, crib, strict=True):
        assert len(body) == len(known) and all(0 <= glyph < n for glyph in body)
        cut = next((i for i, x in enumerate(known) if x is None), len(known))
        assert all(0 <= x < a for x in known[:cut]) and all(x is None for x in known[cut:])

    native = ct.CDLL(str(LIBRARY)).sr1664_search
    native.argtypes = (
        [ct.c_int, ct.c_int] + [ct.c_char_p] * 5 +
        [ct.POINTER(ct.c_int), ct.c_char_p, ct.c_int, ct.c_int, ct.c_double,
         ct.POINTER(ct.c_uint64), ct.POINTER(ct.c_double)]
    )
    native.restype = ct.c_int
    lengths = (ct.c_int * 9)(*map(len, cipher))
    counters = (ct.c_uint64 * len(COUNTERS))()
    timings = (ct.c_double * 2)()
    status = native(n, a, bytes(key["q"]), b"".join(map(bytes, key["T"])), bytes(sites),
                    b"".join(map(bytes, cipher)),
                    b"".join(bytes(255 if x is None else x for x in body) for body in crib),
                    lengths, bytes(stream), cap, repairs, deadline, counters, timings)
    assert status in (0, 1, 2), f"Native search error {status}"
    metrics = dict(zip(COUNTERS, counters, strict=True))
    count = metrics["distinct_texts"]
    assert count == metrics["verified_witnesses"]
    assert metrics["crop_witnesses"] <= metrics["crop_checks"] <= metrics["suffix_leaves"]
    assert stream.stat().st_size == min(count, cap) * (sum(lengths) + 2 + 2*n)
    if status == 0:
        assert metrics["row_catalogue"] == (
            1 + comb(n, 2) + 2 * comb(n, 3) + 9 * comb(n, 4) if repairs else 0)
        assert count <= cap
    elif status == 1:
        assert count == cap + 1
    return dict(status=("COMPLETE", "OVERFLOW", "TIME_CAP")[status],
                projection_seconds=timings[0], suffix_search_seconds=timings[1], **metrics)


def run(request, output, deadline):
    start, cpu = awake(), process_time()
    case = read(request)
    packet, key, language = (case[k] for k in ("packet", "key", "language"))
    stream = output.with_suffix(".bin")
    sweep = search(packet, key, stream, deadline)
    start_score = awake()
    result = dict(status=sweep["status"], awake_search_seconds=start_score-start, sweep=sweep)
    write(output, result)  # Preserve counts even if scoring reaches the process watchdog.
    if sweep["status"] == "COMPLETE" and start_score < deadline:
        count = sweep["distinct_texts"]
        pool = Pool(stream, packet, key, count)
        model = load_model(MODELS / f"model_{language}.ngram.gz") if count else dict.fromkeys((3, 4, 5))
        profiles, absolute = score_profiles(model, pool.bodies, packet, count, pool.candidate, packet["crib"])
        result.update(profiles=profiles, absolute=absolute)
    result.update(scoring_seconds=awake()-start_score, awake_seconds=awake()-start,
                  cpu_seconds=process_time()-cpu)
    if awake() >= deadline:
        result["status"] = "TIME_CAP"
    write(output, result)


if __name__ == "__main__":
    request, output, deadline = sys.argv[1:]
    run(Path(request), Path(output), float(deadline))
