"""Check stored bank and verdict journals or regenerate the ignored bank."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from random import Random
import sqlite3

from ctr2129_controls import source_inputs
from ctr2129_harvest import BANK, BITS, build_bank, row_records, source_for
from ctr2129_precheck import ALT, PREVIOUS, journal, practice, verify_frozen
from ctr2129_protocol import (
    CAPPED, CONSISTENT, LANE1, OUT, RANGES, REFUTED, awake, begin, check,
    checkpoint, measure, packed_packet, pin, read, run_all, verified, worker_pool,
)
from ctr2129_tree import DEPTH, exact_tree, pattern


def hash_order(connection, stop):
    hasher = sha256()
    total = 0
    for seq, key in connection.execute("SELECT seq, pattern FROM bank ORDER BY seq"):
        total += 1
        assert len(key) == 270 and seq == total
        hasher.update(key)
        if total % 10000 == 0:
            check(stop)
    return total, hasher.hexdigest()


def verify_bank():
    started = measure()
    stop = begin("BANK_AUDIT")
    harvest = read(OUT / "HARVEST.json")
    verified(harvest["bank"])
    geom, _, groups = source_inputs(stop)
    with sqlite3.connect(f"file:{BANK}?mode=ro", uri=True) as connection:
        total, digest = hash_order(connection, stop)
        assert total == harvest["deduplicated"]
        rng = Random("ctr2129/independent-bank-audit/v1")
        sample = rng.sample(range(1, total+1), min(total, 1024))
        by_scope = Counter()
        for seq in sample:
            row, = row_records(connection, seq, seq)
            provenance, heads = source_for(groups, row)
            assert exact_tree(heads, geom["opening_pairs"])
            key = pattern(heads) if harvest["deduplication"] == "joint-pattern" else b"".join(heads)
            assert key == row[1]
            origins = {r["book"] for r in provenance["units"]}
            assert (len(origins) > 1) == (provenance["scope"] == "secondary")
            assert row[4] & BITS[provenance["language"]]
            by_scope[provenance["scope"]] += 1
    checkpoint("BANK_AUDIT", status="PASS", rows=total, order_sha256=digest,
               inspected_source_assignments=dict(by_scope), controller_cpu_s=measure()-started)


def verify_transport():
    from unittest.mock import patch

    started = measure()
    stop = begin("TRANSPORT_TEST")
    archive, _ = verify_frozen()
    array_pin = read(PREVIOUS / "SAMPLER.json")["archive_arrays"]
    cribs = read(verified(array_pin, LANE1))
    historical = journal(ALT / "STAGE1_CALLS.jsonl")
    jobs, expected = [], []
    for sheet, variant in (("base-8", "base"), ("V1-low", "V1"), ("base-8", "base")):
        glyphs = practice(ALT, sheet)["ciphertext"]
        rows = [r for r in historical if r["sheet"] == sheet and r["kind"] == "wrong"
                and r.get("reason") in (
                    "Incompatible cyclic reader offsets", "Two labelled readers forced to the same site",
                    "A crib board requires two glyphs at one slot")]
        for r in rows[:16]:
            key = b"".join(map(bytes, cribs[r["bank_index"]]["pattern"]))
            info = dict(sequence=len(expected), sheet=sheet, bank_index=r["bank_index"])
            jobs.append((info, packed_packet(glyphs, key, variant)))
            expected.append({field: r[field] for field in ("status", "reason", "ranges")})
    with patch("ctr2129_protocol.WORKERS", 1), worker_pool(
        archive, "transport", accelerate=True
    ) as workers:
        actual = run_all(workers, jobs, stop)
    assert len(actual) == 48
    for row in actual:
        assert all(row[k] == v for k, v in expected[row["sequence"]].items())
    checkpoint("TRANSPORT_TEST", status="PASS", matched=len(actual),
               sheet_switches=2, worker_cpu_s=sum(r["cpu_s"] for r in actual),
               controller_cpu_s=measure()-started)


def verify_eye():
    started = measure()
    start = read(OUT / "START.json")
    stop = start["start_clock_ns"] / 1e9 + start["hard_limit_awake_s"] - 60
    check(stop)
    checkpoint("FINAL_AUDIT_START", status="RUNNING", deadline_awake=stop)
    stage = read(OUT / "STAGE2.json")
    if stage["status"] == "GATED_BY_STAGE1":
        assert not (OUT / "EYE_ACCESS.json").exists()
        assert stage["eye_calls"] == 0
        return checkpoint("AUDIT", status="PASS", eye_calls=0, stage2=stage["status"],
                          controller_cpu_s=measure()-started)
    journal = verified(stage["eye_verdict_journal"])
    width = 2
    counts = {v: Counter() for v in RANGES}
    total = read(OUT / "HARVEST.json")["deduplicated"]
    masks = bytearray(total)
    survivors = bytearray(total)
    variant_bit = {"base": 1, "V1": 2}
    band_counts = {k: Counter() for k in stage["interval_verdicts"]}
    cpu = Counter()
    seen = 0
    for seen, line in enumerate(journal.open(), 1):
        seq, variant, verdict, used, _, band_statuses, _ = json.loads(line)
        assert 1 <= seq <= total and not masks[seq - 1] & variant_bit[variant]
        masks[seq - 1] |= variant_bit[variant]
        if verdict != REFUTED:
            survivors[seq - 1] = 1
        for band, band_status in band_statuses.items():
            band_counts[band][band_status] += 1
        counts[variant][verdict] += 1
        cpu[variant] += used
        if seen % 200000 == 0:
            check(stop)
    assert seen == stage["eye_calls"] == sum(map(Counter.total, counts.values()))
    assert {v: {s: c[s] for s in (REFUTED, CAPPED, CONSISTENT)} for v, c in counts.items()} == stage["verdicts"]
    assert {b: dict(c) for b, c in band_counts.items()} == stage["interval_verdicts"]
    assert masks.count((1 << width) - 1) == stage["fully_screened"]
    assert survivors.count(1) == stage["survivors"]
    partial = min(2000, total)
    assert survivors[:partial].count(1) == stage["first_sample"]["survivors"]
    if stage["status"] == "COMPLETE":
        fact = read(OUT / "FACT190.json")
        assert all(m == 3 for m in masks) and fact["screened"] == stage["fully_screened"]
        assert fact["survivors"] == stage["survivors"]
    checkpoint("AUDIT", status="PASS", independently_checked_eye_calls=seen,
               distinct_survivor_ids=survivors.count(1), stage2=stage["status"],
               worker_cpu_from_journal_s=dict(cpu), controller_cpu_s=measure()-started)


def regenerate():
    """Rebuild the selected source ranks without rewriting the frozen receipts."""
    stop = awake() + 14400
    _, _, groups = source_inputs(stop)
    harvest = read(OUT / "HARVEST.json")
    from unittest.mock import patch

    with patch("ctr2129_harvest.checkpoint"):
        result = build_bank(groups, harvest["deduplication"], stop)
    reference = read(OUT / "BANK_AUDIT.json")
    with sqlite3.connect(f"file:{BANK}?mode=ro", uri=True) as connection:
        total, digest = hash_order(connection, stop)
    assert total == result["deduplicated"] == reference["rows"]
    assert digest == reference["order_sha256"]
    print(pin(BANK), flush=True)


if __name__ == "__main__":
    from ctr2129_protocol import environment

    environment()
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("bank", "transport", "eye", "regenerate"))
    {"bank": verify_bank, "transport": verify_transport,
     "eye": verify_eye, "regenerate": regenerate}[parser.parse_args().stage]()
