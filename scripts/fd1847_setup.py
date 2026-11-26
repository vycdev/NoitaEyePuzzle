"""Rebuild and pin the public Noita framing and practice inputs for step 1847."""

from collections import Counter, defaultdict
from datetime import datetime, timezone
from functools import cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv
import json
import re
import shutil
import subprocess
import time

from ef1844_run import inspect_round_trip, render_trailer
from el1774_model import Practice, paired_moves, verify_archive_predicates
from en1840_measure import rebuild
from en1840_pilot import books as archived_books
from nj1775_model import bank, separated

ROOT = Path(__file__).resolve().parents[1]
REL = Path("results/forkdrift_1847_20261126")
OUT = ROOT / REL
BASE = "fefa0488cb05b33ad0eb84a5c3d2590b9d4fa4dc"
INHERITED = "a1675abc3"
CSV = "data/derived/trigrams.csv"
MESSAGES = "data/derived/messages.json"
WINDOWS = "results/overlap_1251_20261110/WINDOWS.json"
REPAIRS = "results/editcells_1267_20261110/REPAIRED_CONTRACT.json"
PINS1246 = "results/extraties_1246_20261110/PINS1246.json"
LEDGERS = ("notes/IDEAS.md", "data/research-map.json")
HISTORY = {
    1840: "results/editneigh_1840_20261126",
    1842: "results/editneigh2_1842_20261126",
    1844: "results/endfield_1844_20261126",
    1845: "results/endfield2_1845_20261126",
}
PACKET_PIN = {
    "PILOT": "results/eyelike_1774_20261125/STAGE1.json",
    "MAIN": "results/eyelike_1774_20261125/STAGE2.json",
}
PRIOR_ART = {
    "notes/POST_DIVERGENCE_RETURNS_20261029.md": "Earlier reset-family return bins and source-dependent power.",
    "notes/SHIFTED_RETURNS_20261029.md": "Step 103 signed lag surface and indel pilot on older source/deck families.",
    "notes/EYE_POSTFORK_OCCUPANCY_INDEPENDENT_RECOUNT_20261030.md":
        "Steps 487/497 recurrent occupancy and first-return risk, using older source/move families.",
    "notes/K0_POSTFORK_LAG_PROFILE_20261030.md": "Step 563 K0 lag profile and E8 occupancy.",
    "notes/TC_LAG_PROFILE_20261029.md": "TC return hazard and occupancy, with older source and move priors.",
    "notes/POSTDIV_20261110.md": "Step 1272 fork-inclusive raw and five-node counts, fixed 3a readers, no S3 mask on score.",
    "notes/POSTDIVTEXT_20261110.md": "Step 1274 C0nd comparison and complete list of 98 matches, using 1272 framing/statistic.",
    "notes/PDTIES_20261111.md": "Step 1306 models the precision of the 98 old ties with fixed 3a readers.",
    "notes/PDSHAPE_20261111.md": "Step 1308 excludes already tied classes and compares joint run/distance shapes with older priors.",
    "notes/DIVOFF_20261125.md": "Step 1782 primary was one-clock displacement; same-clock Eye secondary stayed gated.",
    "notes/HEADERIN_20261126.md": "Step 1827 checks opening survival under an encrypted first glyph.",
}
CODE = tuple(f"scripts/fd1847_{name}.py" for name in ("setup", "stat", "run"))
LANGS = ("en", "fi")
LAWS = ("L1249", "W4", "W6", "W8", "C0nd")


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *map(str, args)],
                                   cwd=ROOT, timeout=30)


def read(path):
    return json.loads((ROOT / path).read_bytes())


def write(name, value):
    target = OUT / name
    assert not target.exists(), target
    tmp = OUT / "generated" / f"fd1847_{name}.tmp"
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    tmp.replace(target)


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def pin(path, revision=None):
    payload = (ROOT / path).read_bytes()
    if revision:
        assert payload == git("show", f"{revision}:{path}"), path
    return dict(path=str(path), bytes=len(payload), sha256=sha256(payload).hexdigest())


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def check(deadline):
    if awake() >= deadline:
        raise TimeoutError("Step 1847 awake deadline")


def checkpoint(event, deadline, **details):
    elapsed = awake() - read(REL / "START.json")["awake_anchor"]
    now = datetime.now(timezone.utc).isoformat()
    check(deadline)
    with (OUT / "CLOCK.jsonl").open("a") as stream:
        stream.write(json.dumps(dict(event=event, utc=now, awake_seconds=round(elapsed, 3),
                                     deadline_awake=deadline, **details)) + "\n")


def stage(number):
    start = read(REL / "START.json")
    anchor = start["awake_anchor"]
    deadline = min(anchor + start["total_seconds"],
                   (awake() if number else anchor) + start["caps_seconds"][number])
    checkpoint(f"stage{number}_start", deadline)
    return deadline


def seed(label):
    return int.from_bytes(sha256(f"FORKDRIFT1847/{label}".encode()).digest(), "big")


@cache
def prior_protocol(step):
    return read(f"{HISTORY[step]}/PROTOCOL.json")


def framing():
    packet, names, headers, cells = rebuild()
    by_name = defaultdict(dict)
    with (ROOT / CSV).open(newline="") as stream:
        for row in csv.DictReader(stream):
            by_name[row["message"]][int(row["index"])] = int(row["digits_base5"], 5)
    assert [list(map(by_name[name].__getitem__, range(len(body) + 1)))
            for name, body in zip(names, packet, strict=True)] == [
                [header, *body] for header, body in zip(headers, packet, strict=True)]
    frame = prior_protocol(1842)["pilot"]["frame"]
    for n in (1844, 1845):
        assert prior_protocol(n)["practice"]["frame"] == frame
    assert frame["lengths"] == list(map(len, packet)) and sum(frame["lengths"]) == 1027
    pairs = []
    for a, b in combinations(range(len(names)), 2):
        split = next(depth for depth, children in frame["opening_tree"]
                     if any(a in group for group in children) and any(b in group for group in children)
                     and not any(a in group and b in group for group in children))
        assert split == next(p for p, (x, y) in enumerate(zip(packet[a], packet[b])) if x != y)
        pairs.append([a, b, split])
    assert pairs == frame["opening_pairs"]
    assert Counter(p[2] for p in pairs) == {2: 18, 5: 9, 9: 3, 20: 3, 24: 3}
    window_receipt = read(WINDOWS)
    windows = [window_receipt["windows"][i] for i in window_receipt["selections"]["S3"]]
    assert windows == read(REPAIRS)["selections"]["S3"]["original_windows"]
    coords = [[w[k] for k in "isjtn"] for w in windows]
    assert coords == frame["planted_windows"] and len(coords) == 18
    masks = [set() for _ in names]
    for a, p, b, q, n in coords:
        assert p + n <= len(packet[a]) and q + n <= len(packet[b])
        masks[a].update(range(p, p+n))
        masks[b].update(range(q, q+n))
    # Hand check the top split using known labels from fact 106.
    assert [row[:3] for row in (packet[0], packet[3])] == [[66, 5, 48], [66, 5, 49]]
    return packet, dict(names=names, headers=headers, frame=frame, physical_directions=cells,
                        body_sha256=digest(packet), masks=list(map(sorted, masks)),
                        copy_covered_cells=sum(map(len, masks)),
                        hand_pair=dict(names=[names[0], names[3]], fork_position=2,
                                       shared_prefix=packet[0][:2], fork_labels=[48, 49],
                                       direct_csv_indices=[1, 2, 3], masked_cells=[len(masks[0]), len(masks[3])]))


def source_inputs():
    specs = prior_protocol(1845)["practice"]["books"]
    assert prior_protocol(1844)["practice"]["books"] == specs
    assert prior_protocol(1842)["pilot"]["books"] == specs
    bodies = archived_books({"pilot": {"books": specs}})
    return specs, bodies


def book_for(specs, lang, index):
    return specs[f"{lang}{index // 2 % 2}"]


def make_packet(source, model, readers, law, key_seed, trailer_seed, tick):
    assert len(readers) == 27 and separated(readers, 83)
    reset, _, moves, _, rejected = paired_moves(law, readers, readers, key_seed, tick)
    verify_archive_predicates(law, reset, moves, readers)
    # Check all 1,027 generated glyphs with the inherited inverse-position decoder.
    cipher = model.replay(source, reset, moves, readers)
    if trailer_seed is not None:
        # This independently drawn frame was used by 1844/1845.
        body_source = [row[:-1] for row in source]
        cipher = [row[:-1] for row in cipher]
        frame = dict(opening_pairs=model.pairs, planted_windows=model.windows)
        inspect_round_trip(body_source, cipher, reset, moves, readers, frame, list(map(len, cipher)))
        cipher = render_trailer(cipher, trailer_seed, len(reset), tick)
    assert all(x != y for row in cipher for x, y in zip(row, row[1:]))
    return cipher, dict(physical_round_trip=1027, frame_labels=9 if trailer_seed is not None else 0,
                        key_sha256=digest([reset, moves, readers]), glyph_sha256=digest(cipher),
                        rejected_move_rows=rejected)


def has_trailer(index):
    return index % 4 in (2, 3) or index == 9


def known_packets(frame, specs, bodies, deadline):
    model = Practice(frame, bodies)
    result = []
    for step in (1844, 1845):
        sets = {r["tag"]: r for r in read(f"{HISTORY[step]}/PILOT.json")["records"]}
        for lang, i in (("en", 0), ("en", 3), ("fi", 1), ("fi", 2)):
            tag = f"{lang}/{i}"
            archived = sets[tag]
            seeds = prior_protocol(step)["practice"]["seeds"][tag]
            book = book_for(specs, lang, i)
            source, offsets = model.source(book, seeds["text"])
            assert offsets == archived["source_offsets"] and book["id"] == archived["book"]
            law = "W4" if i % 2 else "L1249"
            readers = bank("no-adjacent", seeds["readers"])
            trailer = seeds["trailer"] if has_trailer(i) else None
            _, meta = make_packet(source, model, readers, law, seeds["key"], trailer,
                                  lambda: check(deadline))
            assert archived["key_sha256"] == meta["key_sha256"]
            assert archived["arms"]["0/0"]["glyph_sha256"] == meta["glyph_sha256"]
            result.append(dict(step=step, tag=tag, law=law, **meta))
    return result


def history_audit(corpora):
    """Read only named public provenance receipts, plus pinned 1774 score rows."""
    prior_seeds, old_frames, intervals = set(), set(), defaultdict(set)
    sizes, missing = {}, []

    def consume(rows, step, *, offset_key="source_offsets", seed_keys=()):
        sizes[str(step)] = sizes.get(str(step), 0) + len(rows)
        for row in rows:
            if "seed" in row:
                prior_seeds.update(row["seed"].values())
            prior_seeds.update(row[k] for k in seed_keys)
            book = row["book"]
            assert book in corpora
            start = len(corpora[book]) // 4
            for offset in row[offset_key]:
                lo = start + offset
                hi = lo + 136
                fragment = corpora[book][lo:hi]
                assert len(fragment) == 136
                old_frames.add(sha256(fragment).digest())
                intervals[book].add((lo, hi))
            if "donor_offset" in row:
                lo = row["donor_offset"]
                intervals[book].add((lo, lo+20))
    for step, base in HISTORY.items():
        receipt = read(f"{base}/PILOT.json")
        if step == 1842:
            for panel in receipt["panels"].values():
                consume(panel["records"], step)
            archival_seeds = {f"{name}/{tag}": row for name, panel in read(f"{base}/SEEDS.json")["decks"].items() for tag, row in panel.items()}
        else:
            consume(receipt["records"], step)
            if step in (1844, 1845):
                archival_seeds = prior_protocol(step)["practice"]["seeds"]
            else:
                continue
        for values in archival_seeds.values():
            prior_seeds.update(values.values())
    for kind, receipt in PACKET_PIN.items():
        archived = read(receipt)["scores"]
        path = ROOT / archived["path"]
        if not path.is_file():
            missing.append(archived["path"])
            continue
        assert pin(archived["path"]) == archived
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        consume(rows, f"1774/{kind}", offset_key="offsets", seed_keys=("text_seed", "bank_seed", "key_seed"))
    summary = dict(receipt_rows=sizes, unique_prior_seeds=len(prior_seeds),
                   unique_prior_fragment_hashes=len(old_frames), missing_optional_1774_rows=missing)
    return prior_seeds, old_frames, intervals, summary


def stage0():
    deadline = stage(0)
    ledger = {}
    terms = r"position.aligned|equal.position|\bkappa\b|\baligned\b|post.fork|post.divergence|same.clock"
    for path in LEDGERS:
        payload = git("show", f"{BASE}:{path}").decode()
        ledger[path] = dict(pin=pin(path, BASE),
                            matching_lines=sum(bool(re.search(terms, line, re.I))
                                               for line in payload.splitlines()))
    _, geometry = framing()
    specs, bodies = source_inputs()
    sources = []
    for spec in specs.values():
        raw = next(candidate for candidate in (spec["raw"], spec["source_pin"])
                   if (ROOT / candidate["path"]).is_file())
        assert pin(raw["path"]) == raw
        sources.append(raw)
    dependencies = {p["path"]: p for p in read(f"{HISTORY[1844]}/STAGE0.json")["inputs"]}
    for record in dependencies.values():
        current = pin(record["path"], record.get("commit"))
        assert current == {k: v for k, v in record.items() if k != "commit"}
    inputs = {
        *dependencies, CSV, MESSAGES, WINDOWS, REPAIRS, PINS1246,
        "scripts/ef1844_run.py", "scripts/ef1844_setup.py", "scripts/ef1844_stat.py",
        "scripts/ef1845_run.py", "scripts/ef1845_setup.py",
        *PACKET_PIN.values(), f"{HISTORY[1842]}/SEEDS.json",
        *(f"{p}/{file}.json" for p in HISTORY.values() for file in ("PILOT", "PROTOCOL")),
    }
    pinned_inputs = [pin(p, INHERITED) for p in sorted(inputs)]
    for path in PRIOR_ART:
        pin(path, BASE)
    roundtrips = known_packets(geometry["frame"], specs, bodies, deadline)
    free = shutil.disk_usage(ROOT).free
    assert free > 1024 ** 3
    write("STAGE0.json", dict(
        geometry=geometry, ledger_commit=BASE, ledger_terms=terms, ledger=ledger,
        ledger_result="No exact duplicate of the fork-exclusive, 18-window mask, shifted-null power test "
                      "using the 1842/1844/1845 conditioned non-adjacent practice decks. Published raw Eye "
                      "matches overlap this target; this is new calibration of exposed geometry.",
        prior_art=PRIOR_ART, additional_prior_steps=[487, 497, 563, 621, 702, 703],
        known_key_round_trips=roundtrips, free_disk_bytes=free,
        sources=sources, input_pins=pinned_inputs, eye_score_opened=False))
    checkpoint("stage0_complete", deadline, round_trips=len(roundtrips),
               eye_framing_reads=1, eye_scores=0, copy_covered_cells=geometry["copy_covered_cells"])


if __name__ == "__main__":
    stage0()
