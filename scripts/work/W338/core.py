"""Shared immutable W338 paths, dimensions and artifact helpers."""

from pathlib import Path
import random
import resource
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "scripts/work/W338"
sys.path.insert(0, str(ROOT / "scripts/work/W305"))
from common import (
    ALPHABET, DOMAINS, LENGTHS, TALES, TOL, VERSE, TicketCap, cap, dump, load, pack, pin,
    unpack, utc,
)

BULK = ROOT / "generated/work_W338"
OUT = BULK / "primary"
RESULTS = ROOT / "results/work/W338"
NOTE = ROOT / "notes/work/WORK_W338.md"
N = 24
ATTEMPTS = 128
BUDGET = 65.0
DONOR = slice(32, 64)
HOLDOUT = tuple(i for i in range(sum(LENGTHS)) if not DONOR.start <= i < DONOR.stop)
ARMS = ("pairwise", "full", "wrong_pairwise", "wrong_full")
PRIOR = tuple(f"results/work/W305/{name}.json" for name in ("primary", "interaction", "orders"))


def stream(*parts, stage="primary"):
    return random.Random(":".join(map(str, ("W338", 20261205, stage, *parts))))


def file(kind, ticket):
    return OUT / f"{ticket:02d}.{kind}.json.gz"


def ledger(kind):
    return OUT / f"{kind}.json"


def cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + children.ru_utime + children.ru_stime


def phase(kind, previous, work):
    start = time.monotonic()
    prior = {} if previous is None else {row["ticket"]: row for row in load(ledger(previous))["tickets"]}
    records = []
    for ticket in range(1, N + 1):
        earlier = prior.get(ticket, {})
        used = earlier.get("aggregate_cpu", 0.0)
        if earlier and earlier["status"] != "complete":
            records.append(dict(ticket=ticket, status="prior-" + earlier["status"], aggregate_cpu=used))
            continue
        begun = cpu()
        try:
            with cap(BUDGET - used):
                info = work(ticket, begun + BUDGET - used)
            status = info.pop("status", "complete")
        except TicketCap as failure:
            status, info = "capped", {"reason": str(failure)}
        used_here = cpu() - begun
        if status == "complete" and used + used_here >= BUDGET:
            status = "capped"
        row = dict(ticket=ticket, status=status, cpu=used_here, aggregate_cpu=used + used_here, **info)
        records.append(row)
        print(kind, ticket, status, f"{row['aggregate_cpu']:.3f}s cumulative", flush=True)
    target = ledger(kind)
    dump(target, dict(finished_utc=utc(), wall_seconds=time.monotonic() - start, tickets=records))
    print(kind, pin(target), flush=True)


def native(executable, ring, cipher, hidden_sites, budget, donor=DONOR):
    rows = [
        [len(LENGTHS), donor.start, donor.stop - donor.start, max(0, budget)],
        LENGTHS, ring["phi"], ring["bank"], hidden_sites,
        [endpoint for pair in zip(ring["x"], ring["y"]) for endpoint in pair], *cipher,
    ]
    text = "\n".join(" ".join(map(str, row)) for row in rows) + "\n"
    process = subprocess.run([executable], input=text, capture_output=True, text=True, check=True)
    stats, truth, *catalogue = process.stdout.splitlines()
    complete, site, tried, covered, distinct, matched, crops, seconds = stats.split()
    menu = []
    for row in catalogue:
        a, b, vector = row.split()
        menu.append(dict(vector=vector, witness=[int(site), int(a), int(b)]))
    record = dict(complete=bool(int(complete)), site=int(site), tried=int(tried), covered=int(covered),
                  distinct=int(distinct), matched=int(matched), crops=int(crops), native_cpu=float(seconds))
    assert len(menu) == min(9, record["matched"])
    assert [row["vector"] for row in menu] == sorted({row["vector"] for row in menu})
    return record, truth, menu


def signature(vector, hidden, crop=DONOR):
    donor = vector[crop]
    return tuple(donor.count(site) for site in hidden)
