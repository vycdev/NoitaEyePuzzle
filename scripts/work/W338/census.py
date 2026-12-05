"""Check first-site enrollment by independent absolute-slot enumeration."""

import argparse
from collections import Counter
import os
import subprocess
import time

from audit import source_replay
from core import (
    ALPHABET, BUDGET, BULK, DOMAINS, DONOR, LENGTHS, RESULTS, SCRIPTS,
    cpu, dump, file, ledger, load, pin, stream, unpack, utc,
)
from enroll import reserved_positions
from packets import hidden_names, historical
from replay import epic

OUT = BULK / "census"
COUNTS = ("site", "tried", "covered", "distinct", "matched", "crops")


def compile_reference(out):
    executable = out / "reference"
    subprocess.run(
        ["clang++", "-O3", "-std=c++17", "-Wall", "-Wextra", "-pedantic", SCRIPTS / "reference.cpp", "-o", executable],
        check=True, env=dict(os.environ, TMPDIR=str(BULK / "tmp")),
    )
    return executable


def absolute(executable, key, cipher, hidden, budget, donor=DONOR, all_sites=False):
    data = [
        [len(LENGTHS), donor.start, donor.stop - donor.start, int(all_sites), max(0, budget)],
        LENGTHS, key["S"], key["read"], hidden,
        [endpoint for pair in key["transpositions"] for endpoint in pair], *cipher,
    ]
    text = "\n".join(" ".join(map(str, row)) for row in data) + "\n"
    child = subprocess.run([executable], input=text, capture_output=True, text=True, check=True)
    stats, truth, *catalogue = child.stdout.splitlines()
    complete, site, tried, covered, distinct, matched, crops, collision, seconds = stats.split()
    menu = []
    for row in catalogue:
        reader, a, b, vector = row.split()
        menu.append(dict(vector=vector, witness=[int(reader), int(a), int(b)]))
    fields = dict(zip(COUNTS, map(int, (site, tried, covered, distinct, matched, crops))))
    assert len(menu) == fields["matched"]
    assert [row["vector"] for row in menu] == sorted({row["vector"] for row in menu})
    return dict(complete=bool(int(complete)), truth_collision=int(collision), cpu=float(seconds), **fields), truth, menu


def draw_independent(sampler, booked, rng):
    sampler.rng = rng
    for marks in sampler.used.values():
        marks[:] = bytes(len(marks))
    starts = {number: start for number, start, _, _ in sampler.parts}
    for number, pos, width in booked:
        local = pos - starts[number]
        assert local >= 0
        sampler.used[number][local:local + width] = bytes([1]) * width
    positions, text = [], []
    for width in LENGTHS:
        record = sampler.draw(width)
        if record is None:
            return positions, None
        position, source = record
        positions.append(position)
        text.append(source)
    return positions, text


def run(primary_digest):
    begun = time.monotonic()
    report = RESULTS / "primary.json"
    assert pin(report)["sha256"] == primary_digest
    prep = load(ledger("prepare"))
    primary = load(report)
    OUT.mkdir(exist_ok=False)
    exe = compile_reference(OUT)
    snap = OUT / "protocol.md"
    snap.write_bytes((SCRIPTS.parents[2] / "notes/work/WORK_W338.md").read_bytes())
    proofs = {row["ticket"]: row for row in primary["tickets"]}
    samplers, booked = source_replay(), reserved_positions()
    helpers = historical()
    hidden = hidden_names(epic()[:16], ALPHABET)
    ids = {c: i for i, c in enumerate(ALPHABET)}
    receipts = []
    for row in prep["tickets"]:
        ticket = row["ticket"]
        used = proofs[ticket]["aggregate_cpu"]
        start = cpu()
        deadline = start + BUDGET - used
        assert pin(file("history", ticket)) == row["history"]
        history = unpack(file("history", ticket))
        kept = unpack(file("answer", ticket))["domains"] if row["status"] == "complete" else {}
        stats = {domain: Counter() for domain in DOMAINS}
        first_caps = {}
        for attempt, record in enumerate(history, 1):
            if cpu() >= deadline:
                break
            key = helpers["single83"](stream("key", ticket, attempt), len(ALPHABET))
            ring = helpers["ring_key"](key)
            sites_by_name = {name: site for site, name in enumerate(ring["lambda_"]) if name >= 0}
            for domain, old in record.items():
                dest = stats[domain]
                positions, source = draw_independent(samplers[domain], booked[domain],
                                                     stream("windows", domain, ticket, attempt))
                assert positions == old["positions"]
                dest["source_replays"] += 1
                if source is None:
                    assert old["sampler_cap"]
                    continue
                if not old["complete"]:
                    dest["original_native_cap"] += 1
                    continue
                named = [[ids[c] for c in text] for text in source]
                cipher = helpers["physical"](key, named)
                truth = bytes(sites_by_name[i] for text in named for i in text).hex()
                reference, literal, menu = absolute(exe, key, cipher, hidden, deadline - cpu())
                if not reference["complete"] or cpu() >= deadline:
                    first_caps[domain] = attempt
                    break
                assert literal == truth
                assert all(reference[k] == old[k] for k in COUNTS), (ticket, attempt, domain, old, reference)
                dest.update({k: reference[k] for k in ("tried", "covered", "distinct", "matched")})
                distinct_alternatives = {m["vector"] for m in menu}
                assert len(distinct_alternatives) == reference["matched"] and truth not in distinct_alternatives
                donor = lambda v: bytes.fromhex(v)[DONOR]
                wanted = donor(truth)
                collision = sum(donor(v) == wanted for v in distinct_alternatives)
                assert collision + 1 == reference["truth_collision"]
                assert len({wanted, *(donor(v) for v in distinct_alternatives)}) == reference["crops"]
                dest["complete"] += 1
                if reference["matched"]:
                    dest["any_matched"] += 1
                    dest["has_truth_crop_collision"] += collision > 0
                    dest["all_matched_same_truth_crop"] += collision == reference["matched"]
                if len(menu) >= 9:
                    dest["full_menu"] += 1
                    dest["full_menu_collides_with_truth"] += any(donor(m["vector"]) == wanted for m in menu[:9])
                    dest["full_menu_all_same_crop"] += all(donor(m["vector"]) == wanted for m in menu[:9])
                    dest["full_menu_no_collision"] += not any(donor(m["vector"]) == wanted for m in menu[:9])
                    dest["full_menu_ten_distinct_crops"] += len({wanted, *(donor(m["vector"]) for m in menu[:9])}) == 10
                if kept and attempt == len(history):
                    answer = kept[domain]
                    assert literal == answer["truth"] and source == answer["text"]
                    assert cipher == answer["ciphertext"] and menu[:9] == answer["menu"]
                    dest["retained_witness_replays"] += len(answer["menu"])
            if first_caps:
                break
        for domain, answer in kept.items():
            booked[domain].extend(answer["positions"])
        receipt = dict(ticket=ticket, checks=stats, caps=first_caps, cpu=cpu() - start,
                       aggregate_cpu=used + cpu() - start)
        receipts.append(receipt)
        print("census", ticket, "replays", sum(s["complete"] for s in stats.values()),
              f"{receipt['aggregate_cpu']:.3f}s cumulative", flush=True)
    totals = {domain: sum((Counter(row["checks"][domain]) for row in receipts), Counter()) for domain in DOMAINS}
    result = dict(primary=pin(report), protocol=pin(snap), script=pin(SCRIPTS / "census.py"),
                  reference=pin(SCRIPTS / "reference.cpp"), executable=pin(exe), finished_utc=utc(),
                  wall_seconds=time.monotonic() - begun, totals=totals, tickets=receipts)
    dump(RESULTS / "census.json", result)
    print("CENSUS", totals, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("primary_digest")
    run(parser.parse_args().primary_digest)
