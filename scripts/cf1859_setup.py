"""Timing, provenance, and the previous counting-field gate for step 1859."""
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from resource import RUSAGE_CHILDREN, getrusage
from shutil import disk_usage
import subprocess
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/countfield2_1859_20261126"
WORK = OUT / "generated"
OLD = ROOT / "results/countfield_1856_20261126"
START_UTC = "2026-11-26T16:42:51Z"
START_AWAKE = 1234283.0
LIMIT = 9000
FREEZE_1856 = "ecf7f3c5a83405af5869b27b4572dddb9ecfb923"
CLOSE_1856 = "d218b1e85bab08f67122e1f6ff82b309f5ef562b"
LEDGERS = tuple(ROOT / path for path in (
    "notes/IDEAS.md", "data/research-map.json", "notes/HEADERIN_20261126.md",
    "notes/FRAMESUM_20261126.md", "notes/FRAMESUM2_20261126.md",
    "notes/ENDFIELD_20261126.md", "notes/ENDFIELD2_20261126.md",
    "notes/FORM_TEMPLATES_20261102.md", "notes/CRIBTREE_20261108.md",
    "notes/KALEVALA_TREE_CRIBS_20261104.md", "notes/COUNTFIELD_20261126.md",
    "notes/pending/step1856_IDEAS_ROWS.md",
))


def tick():
    elapsed = clock_gettime(CLOCK_UPTIME_RAW) - START_AWAKE
    if not 0 <= elapsed < LIMIT:
        raise TimeoutError(f"Step 1859 awake limit at {elapsed:.3f} seconds")
    return elapsed


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def checkpoint(event, **payload):
    row = dict(event=event, utc=datetime.now(timezone.utc).isoformat(),
               awake_seconds=round(tick(), 3), **payload)
    with (OUT / "cf1859_clock.jsonl").open("a") as stream:
        stream.write(json.dumps(row) + "\n")
    print(row, flush=True)


def save(name, payload):
    path = WORK / f"cf1859_{name}.tmp"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    path.replace(OUT / f"cf1859_{name}.json")


def read(path):
    return json.loads(path.read_text())


def receipt(name):
    return read(OUT / f"cf1859_{name}.json")


def digest(data):
    return sha256(data).hexdigest()


def pin(path):
    raw = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(raw), sha256=digest(raw))


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args], cwd=ROOT, timeout=75)


def stage0():
    start = cpu()
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    free = disk_usage(ROOT).free
    checkpoint("stage0_start", free_bytes=free)
    if free < 6 * 2**30:
        save("stage0", dict(status="DISK_STOP", free_bytes=free))
        return
    frozen_names = ("MENU.json", "PROTOCOL.json", "STAGE0.json", "STAGE1.json",
                    "SOURCE_AUDIT.json", "SOURCES.json")
    closed_names = ("PILOT.json", "STAGE3.json", "CLOSEOUT.json", "CLOCK.jsonl")
    files = [OLD / name for name in (*frozen_names, *closed_names)]
    for path in files:
        reference = FREEZE_1856 if path.name in frozen_names else CLOSE_1856
        assert path.read_bytes() == git("show", f"{reference}:{path.relative_to(ROOT)}"), path

    close = read(OLD / "CLOSEOUT.json")
    book_pins = []
    for old_pin in close["generated_files"]:
        path = ROOT / old_pin["path"]
        # The superseded preflight directory contains a separate synthetic snapshot.
        if path.suffix not in (".txt", ".jsonl"):
            continue
        current = pin(path)
        assert all(current[key] == old_pin[key] for key in ("sha256", "bytes")), path
        book_pins.append(current)
    actual_editions = [book for books in read(OLD / "SOURCES.json")["books"].values()
                       for book in books]
    from cf1856_setup import normalized
    for book in actual_editions:
        path = OLD / "generated" / Path(book["raw"]["path"]).name
        text = normalized(path.read_bytes())
        assert len(text) == book["normalized_chars"]
        assert digest(text.encode()) == book["normalized_sha256"]

    pilot = read(OLD / "PILOT.json")
    score = read(OLD / "STAGE3.json")
    assert score["pilot"]["sha256"] == pin(OLD / "PILOT.json")["sha256"]
    assert score["pilot"]["bytes"] == pin(OLD / "PILOT.json")["bytes"]
    log = [json.loads(line) for line in (OLD / "CLOCK.jsonl").read_text().splitlines()]
    gate_events = [row["event"] for row in log if row["event"].startswith("stage3")]
    eye_markers = [path.name for path in (OLD / "generated").iterdir()
                   if path.name.startswith("cf1856_eye")]
    blind = (score["status"] == "CLOSED_BY_PILOT" and set(score) == {"status", "eye_score_opened", "pilot"}
             and pilot["status"] == "STOP_PILOT" and close["stage3"] == "CLOSED_BY_PILOT"
             and all(row["eye_score_opened"] is False for row in (pilot, score, close))
             and read(OLD / "STAGE0.json")["eye_scored"] is False
             and read(OLD / "STAGE1.json")["eye_score_opened"] is False
             and gate_events == ["stage3_gate_checked", "stage3_closed"]
             and not eye_markers
             and all(re.fullmatch(r"(?:[ABCD]|clean)/\d+", row["label"]) for row in pilot["records"]))
    if not blind:
        save("stage0", dict(status="BLINDNESS_STOP", gate_events=gate_events, eye_markers=eye_markers))
        checkpoint("stage0_complete", status="BLINDNESS_STOP", cpu_seconds=round(cpu() - start, 3))
        return

    counts = {}
    for name in ("A", "B", "C", "D", "clean"):
        rows = [r for r in pilot["records"] if r["label"].split("/")[0] == name]
        tally = Counter()
        for row in rows:
            tests = row["tests"]
            for cell in tests.values():
                assert cell["p"] == (cell["at_least"] + 1) / (cell["draws"] + 1)
                assert cell["flag"] == (20 * (cell["at_least"] + 1) <= cell["draws"] + 1)
            assert row["flag"] == all(c["flag"] for c in tests.values())
            tally.update(key for key, cell in tests.items() if cell["flag"])
            tally["joint"] += row["flag"]
        counts[name] = dict(n=len(rows), joint=tally["joint"], books=tally["books"],
                            permutation=tally["permutation"])
        assert counts[name] == dict(n=20 if name == "clean" else 10,
                                    joint=10 if name in "ABD" else 0,
                                    books=0 if name == "clean" else 10,
                                    permutation=10 if name in "ABD" else 0)
        saved = pilot["pilot_counts"][name]
        assert [saved[k] for k in ("count", "flags", "book_flags", "permutation_flags")] == list(
            counts[name].values())

    revision = git("rev-parse", "HEAD").decode().strip()
    ledger = dict(
        exact_duplicate=False,
        decisions={
            "1856": "Same menu, but only a synthetic pilot ran. No natural sibling calibration or "
                    "class-specific Eye score ran.",
            "HEADERIN 1827": "First-move survival and reset clauses; no counting-field statistic.",
            "FRAMESUM 1831/1833": "Endpoint and checksum prediction; no body-length congruence pilot.",
            "ENDFIELD 1844/1845": "Closing matches and their rarity; no length-minus-count score.",
            "FORM_TEMPLATES 944": "Literal grammar/corpus templates and full-key feasibility; "
                                  "no numeric prefix LCP rank on varying sibling trees.",
            "CRIBTREE 1195": "Literal crib feasibility and power; no opening-counter LCP rank.",
            "KALEVALA_TREE_CRIBS 1000": "Exact fixed-tree compatibility of literal verse-line cribs; "
                                        "no variable labeled-tree null.",
            "IDEAS/map": "Header-length rank correlation, CASESTENCIL action legality and natural-tree "
                         "capacity/census use different predictors or a fixed target tree.",
        },
    )
    save("stage0", dict(status="BLINDNESS_CONFIRMED", start_utc=START_UTC, start_awake=START_AWAKE,
                        hard_awake_seconds=LIMIT, revision=revision, free_bytes=free,
                        old_receipts=[pin(path) for path in files], old_generated=book_pins,
                        earlier_normalized_books=[dict(id=b["id"], sha256=b["normalized_sha256"])
                                                  for b in actual_editions],
                        earlier_pilot=counts, gate_events=gate_events, eye_markers=eye_markers,
                        ledger_inputs=[pin(path) for path in LEDGERS], ledger=ledger))
    checkpoint("stage0_complete", status="BLINDNESS_CONFIRMED", pilot=counts,
               cpu_seconds=round(cpu() - start, 3))


if __name__ == "__main__":
    stage0()
