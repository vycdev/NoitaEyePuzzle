"""Frozen settings and storage for the W305 supplied-vector experiment."""

from contextlib import contextmanager
import gzip
import json
from pathlib import Path
import random
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
for work in ("W268", "W144"):
    sys.path.insert(0, str(ROOT / "scripts/work" / work))

from packets import ALPHABETS, LENGTHS, dump, load, pin

ALPHABET = ALPHABETS["FI"]
DOMAINS = ("prose", "verse")
OUT = ROOT / "generated/work_W305/primary"
RESULTS = ROOT / "results/work/W305"
N = 24
BUDGET = 60.0
TOL = 1e-10
OFFSET = 32
WIDTH = 32
NAME_NONE = 255
TALES = "data/raw/gutenberg_45046_finnish.txt"
VERSE = "data/reference_texts/kalevala_finnish_pg7000.txt"
NOTE = "notes/work/WORK_W305.md"


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def stream(*parts):
    return random.Random(":".join(map(str, ("W305", 20261204, *parts))))


def file(kind, ticket, zipped=False):
    extension = ".json.gz" if zipped else ".json"
    return OUT / f"{ticket:02d}.{kind}{extension}"


def pack(path, obj):
    with path.open("xb") as handle:
        raw = json.dumps(obj, separators=(",", ":"), allow_nan=False).encode("utf-8")
        handle.write(gzip.compress(raw, compresslevel=3, mtime=0))


def unpack(path):
    return json.loads(gzip.decompress(path.read_bytes()))


class TicketCap(Exception):
    pass


@contextmanager
def cap(remaining):
    def expired(signum, frame):
        raise TicketCap("paired-ticket CPU cap")

    if remaining <= 0:
        raise TicketCap("paired-ticket CPU cap")
    previous = signal.signal(signal.SIGPROF, expired)
    signal.setitimer(signal.ITIMER_PROF, remaining)
    started = time.process_time()
    try:
        yield
        if time.process_time() - started >= remaining:
            raise TicketCap("paired-ticket CPU cap")
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, previous)


def phase(kind, previous, work):
    begun = time.monotonic()
    prior = dict() if previous is None else {
        row["ticket"]: row for row in load(OUT / (previous + ".json"))["tickets"]
    }
    tickets = []
    for ticket in range(1, N + 1):
        earlier = prior.get(ticket, {})
        used = earlier.get("aggregate_cpu", 0.0)
        if earlier and earlier["status"] != "complete":
            tickets.append(dict(ticket=ticket, status="prior-capped", aggregate_cpu=used))
            continue
        started = time.process_time()
        try:
            with cap(BUDGET - used):
                info = work(ticket)
        except TicketCap as failure:
            row = dict(status="capped", reason=str(failure))
        else:
            row = dict(status="complete", **info)
        cpu = time.process_time() - started
        tickets.append(dict(ticket=ticket, cpu=cpu, aggregate_cpu=cpu + used, **row))
    manifest = OUT / (kind + ".json")
    dump(manifest, dict(finished_utc=utc(), wall=time.monotonic() - begun, tickets=tickets))
    print(kind, pin(manifest), "complete", sum(row["status"] == "complete" for row in tickets),
          "max aggregate CPU", max(row["aggregate_cpu"] for row in tickets), flush=True)
    return tickets
