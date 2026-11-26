"""Verify the public Noita framing and replay step 1847 practice controls."""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json
import shutil
import time

from el1774_model import Practice
from fd1847_run import SHIFT_SEED, design_info
from fd1847_setup import book_for, digest, framing, git, has_trailer, make_packet, pin, read, source_inputs
from fd1847_stat import ShiftDesign, aligned
from nj1775_model import bank

ROOT = Path(__file__).resolve().parents[1]
BASE = "1c158b7120f5f9dfd7f6576c75d492ef4fbd069d"
OLD = Path("results/forkdrift_1847_20261126")
REL = Path("results/forkdrift2_1848_20261126")
OUT = ROOT / REL
GENERATED = OUT / "generated"
CODE = tuple(f"scripts/fd1848_{name}.py" for name in ("setup", "sources", "stat", "run"))


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def elapsed():
    return awake() - read(REL / "START.json")["awake_anchor"]


def check():
    if elapsed() >= 7200:
        raise TimeoutError("Step 1848 reached its 7,200-second awake cap")


def checkpoint(event, **details):
    check()
    row = dict(event=event, utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
               awake_seconds=round(elapsed(), 3), **details)
    with (OUT / "CLOCK.jsonl").open("a") as stream:
        stream.write(json.dumps(row) + "\n")


def write(name, payload):
    target = OUT / name
    assert not target.exists(), target
    temp = GENERATED / (target.name + ".tmp")
    temp.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    temp.replace(target)


def seed(label):
    return int.from_bytes(sha256(f"FORKDRIFT1848/{label}".encode()).digest(), "big")


def archive():
    """Read the published practice inputs and regenerate their packets on demand."""
    old_protocol = read(OLD / "PROTOCOL.json")
    dev = read(OLD / "DEVELOPMENT.json")
    pilot = read(OLD / "PILOT.json")
    return old_protocol, dev, pilot


def replay_packet(model, specs, row, law):
    lang, index = row["lang"], row["index"]
    seeds = row["seeds"]
    book = book_for(specs, lang, index)
    source, offsets = model.source(book, seeds["text"])
    assert offsets == row["offset"] and book["id"] == row["book"]
    assert digest(source) == row["source_sha256"]
    readers = bank("no-adjacent", seeds["readers"])
    trailer = seeds["trailer"] if has_trailer(index) else None
    packet, meta = make_packet(source, model, readers, law, seeds["key"], trailer, check)
    assert meta["key_sha256"] in row["key_sha256s"]
    return packet, meta


def stage0():
    checkpoint("stage0_start")
    assert git("rev-parse", "1c158b712").decode().strip() == BASE
    git("merge-base", "--is-ancestor", BASE, "HEAD")
    free = shutil.disk_usage(ROOT).free
    assert free >= 6 * 1024**3, free
    receipts = [pin(OLD / f"{name}.json", BASE) for name in ("STAGE0", "PROTOCOL", "DEVELOPMENT", "PILOT")]
    old = read(OLD / "STAGE0.json")
    proto, _, pilot = archive()
    assert old["geometry"] == proto["geometry"]
    for record in proto["own_pins"]:
        assert pin(record["path"], BASE) == record
    for record in old["input_pins"]:
        assert pin(record["path"], BASE) == record
    for record in old["sources"]:
        assert pin(record["path"]) == record
    _, geometry = framing()
    assert geometry == old["geometry"]
    forks = geometry["frame"]["opening_pairs"]
    assert len(forks) == 36 and geometry["copy_covered_cells"] == 363
    assert sum(geometry["frame"]["lengths"]) == 1027
    specs, bodies = source_inputs()
    model = Practice(geometry["frame"], bodies)
    design = ShiftDesign(geometry, proto["k"], SHIFT_SEED)
    assert design_info(design) == pilot["shift_design"] == proto["shifts"]["design"]
    replays = []
    for record in pilot["records"]:
        lang, index, law = (record[k] for k in ("lang", "index", "law"))
        if not ((lang == "fi" and law == "C0nd" and record["flags"]) or
                (law == "L1249" and index == 0)):
            continue
        provenance = next(r for r in pilot["fresh_source_records"] if (r["lang"], r["index"]) == (lang, index))
        packet, meta = replay_packet(model, specs, provenance, law)
        assert all(record[key] == value for key, value in meta.items())
        profile = aligned(packet, geometry)["matches"]
        assert profile == record["profile"]
        score = design.score(packet, sum(profile[:design.k]), audit=True)
        assert all(record[key] == value for key, value in score.items())
        replays.append(dict(lang=lang, index=index, law=law, **meta, **score))
    assert Counter(r["law"] for r in replays) == {"C0nd": 2, "L1249": 2}
    write("STAGE0.json", dict(base=BASE, geometry=geometry, parent_receipts=receipts,
                               base_input_pins=old["input_pins"], public_corpora_pins=old["sources"],
                               framing_hashes=dict(body=geometry["body_sha256"], forks=digest(forks),
                                                   copy_cells=digest(geometry["masks"])),
                               directory_free_bytes=free, old_replays=replays,
                               aligned_eye_score_opened=False))
    checkpoint("stage0_complete", verified_practice_replays=len(replays), aligned_eye_scores=0)
    print([(r["lang"], r["law"], r["index"], r["count"], r["tail"]) for r in replays])


if __name__ == "__main__":
    stage0()
