"""Pin framing, prior windows and the stage-1844 protocol before scoring."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
from math import ceil
import json
from pathlib import Path
import re
import subprocess
import time

from ef1844_stat import DRAW_COUNT, SHIFTS, oracles

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/endfield_1844_20261126"
REL = OUT.relative_to(ROOT)
TEMP = OUT / "generated"
BASE = "3abd093236a050f5632a0ea696ae4537ec46a995"
PRIOR = "results/editneigh2_1842_20261126/PROTOCOL.json"
PRIOR_COMMIT = "a3928b49ba01c18d47bfd49875dbeaf2331ac95a"
BUILDERS = {"scripts/el1774_model.py": "5002df50e", "scripts/nj1775_model.py": "e0a7eebed"}
LEDGER = ("notes/IDEAS.md", "data/research-map.json")
CSV = "data/derived/trigrams.csv"
MESSAGES = "data/derived/messages.json"
WINDOWS = "results/overlap_1251_20261110/WINDOWS.json"
REPAIRS = "results/editcells_1267_20261110/REPAIRED_CONTRACT.json"
PRIOR_1246 = "results/extraties_1246_20261110/PINS1246.json"
FILES = ("scripts/ef1844_stat.py", "scripts/ef1844_setup.py", "scripts/ef1844_run.py")
LAST = [48, 18, 34, 16, 24, 70, 19, 30, 41]
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]


def git(*args):
    return subprocess.check_output(["git", *map(str, args)], cwd=ROOT, timeout=60)


def read(path):
    return json.loads((ROOT / path).read_bytes())


def write(name, payload):
    temp = TEMP / f"ef1844_{name}.tmp"
    temp.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    temp.replace(OUT / name)


def digest(payload):
    return sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def pin(path, revision=None):
    payload = (ROOT / path).read_bytes()
    record = dict(path=str(path), sha256=sha256(payload).hexdigest(), bytes=len(payload))
    if revision:
        record["commit"] = git("rev-parse", revision).decode().strip()
        assert payload == git("show", f"{revision}:{path}"), path
    return record


def verify(record):
    assert pin(record["path"], record.get("commit")) == record


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def check(deadline):
    if awake() >= deadline:
        raise TimeoutError("Step 1844 awake deadline")


def clock(event, deadline, **details):
    now = awake()
    start = read(OUT / "START.json")["awake_anchor"]
    with (OUT / "CLOCK.jsonl").open("a") as stream:
        stream.write(json.dumps(dict(event=event, utc=datetime.now(timezone.utc).isoformat(),
                                    awake_seconds=round(now-start, 6), deadline_awake=deadline,
                                    **details)) + "\n")
    check(deadline)


def deadline_for(stage, *, start=False):
    record = read(OUT / "START.json")
    if start:
        assert stage > 0
        deadline = min(record["awake_anchor"] + record["max_awake_seconds"],
                       awake() + record["stage_limits_seconds"][stage])
        clock(f"stage{stage}_start", deadline)
        return deadline
    rows = [json.loads(line) for line in (OUT / "CLOCK.jsonl").read_text().splitlines()]
    return next(row["deadline_awake"] for row in rows if row["event"] == f"stage{stage}_start")


def seed(label):
    return int.from_bytes(sha256(f"ENDFIELD1844/{label}".encode()).digest()[:8], "big")


def q90(values):
    return sorted(values)[ceil(0.9 * len(values)) - 1]


def framing():
    # Use 1842's geometry-to-CSV reconstruction, with an independent CSV grouping.
    from en1840_measure import rebuild
    import csv

    packet, names, headers, physical = rebuild()
    by_name = {name: {} for name in names}
    with (ROOT / CSV).open(newline="") as stream:
        for row in csv.DictReader(stream):
            i = int(row["index"])
            assert i not in by_name[row["message"]]
            by_name[row["message"]][i] = int(row["value"])
    for body, name, header in zip(packet, names, headers, strict=True):
        assert sorted(by_name[name]) == list(range(len(body) + 1))
        assert [header, *body] == [by_name[name][i] for i in range(len(body) + 1)]
    assert list(map(len, packet)) == LENGTHS and sum(LENGTHS) == 1027
    assert [row[-1] for row in packet] == LAST and physical == 3108
    return packet, names, headers


def prior_art(names):
    stable = read(WINDOWS)
    edited = read(REPAIRS)
    kept = [stable["windows"][i] for i in stable["selections"]["S3"]]
    assert len(kept) == 18 and kept == edited["selections"]["S3"]["original_windows"]
    others = edited["selections"]["U"]["original_windows"]
    assert [row for row in others if row["id"] < 18] == kept
    hits = []
    for window in others:
        over = []
        spans = []
        for message, offset in ((window["i"], window["s"]), (window["j"], window["t"])):
            end = offset + window["n"]
            assert end <= LENGTHS[message]
            cutoff = LENGTHS[message] - 20
            spans.append([names[message], offset, end])
            over.append(max(0, end - max(cutoff, offset)))
        if any(over):
            hits.append(dict(id=window["id"], span=spans, last20_cells=over,
                             gaps_to_last=[LENGTHS[i] - s[2] for i, s in
                                           zip((window["i"], window["j"]), spans, strict=True)],
                             in_original_18=window["id"] < 18))
    return hits


def stage0():
    deadline = deadline_for(0)
    # These terms were reviewed in the pinned ledger and map before any score.
    regex = r"\b(?:endings?|closing|suffix)\b|end[- ]aligned|end[- ]anchored"
    term = re.compile(regex, flags=re.I)
    ledger = {}
    for path in LEDGER:
        lines = git("show", f"{BASE}:{path}").decode().splitlines()
        counts = {}
        for query in ("ending", "closing", "suffix", "end-aligned", "end-anchored"):
            counts[query] = sum(len(re.findall(rf"\b{query}s?\b", line, re.I)) for line in lines)
        ledger[path] = dict(match_lines=sum(bool(term.search(line)) for line in lines), counts=counts)
    packet, names, headers = framing()
    parent = read(PRIOR)
    public_sources = {}
    for tag, book in parent["pilot"]["books"].items():
        raw = next(entry for entry in (book["raw"], book["source_pin"])
                   if (ROOT / entry["path"]).is_file())
        assert pin(raw["path"]) == raw
        public_sources[tag] = raw
    archived = {
        PRIOR: PRIOR_COMMIT, PRIOR_1246: "0ec1c5d06", WINDOWS: "e993ae0e5", REPAIRS: "6c56d1b48",
        CSV: "f81a0c52a", MESSAGES: BASE, "scripts/en1840_measure.py": "3efbea9ce",
        "scripts/en1840_pilot.py": "3efbea9ce", **BUILDERS,
    }
    scripts = (
        "tq1283_common", "wd1259_model", "eg1279_generator", "cz1759_packets", "cz1760_packets",
        "cz1759_model", "cz1759_sources", "fm1577_common", "ft1578_runtime", "ls1748_data",
        "cr1413_common", "jp1746_model", "rr1769_measure", "rn1770_audit", "rn1770_measure",
        "zr1750_data", "rs1752_solver",
    )
    archived.update({f"scripts/{name}.py": BASE for name in scripts})
    write("STAGE0.json", dict(
        base=BASE, ledger_terms=regex, ledger=ledger, ledger_pins=[pin(path, BASE) for path in LEDGER],
        ledger_finding="No previous real-glyph end-aligned equality-pattern test found in these ledgers.",
        related_ledger_items=["Step 835 EOF-reset and step 837 audit: synthetic constructions.",
                              "Steps 1831/1833: endpoint labels, checksum/index menus.",
                              "Step 1272: post-opening literal matches, counted out to the shorter end."],
        inputs=[pin(path, revision) for path, revision in archived.items()],
        practice_books=public_sources, statistic_controls=oracles(),
        framing=dict(names=names, lengths=LENGTHS, headers=headers, first_body_glyph=66,
                     last_body_glyphs=LAST, glyphs=1027, physical_directions=3108,
                     body_sha256=digest(packet)),
        prior_windows_touching_last20=prior_art(names), eye_score_opened=False, practice_scored=False))
    clock("stage0_complete", deadline, eye_score_opened=False, practice_scored=False)


def freeze():
    deadline = deadline_for(1)
    check(deadline)
    parent = read(PRIOR)
    stage = read(OUT / "STAGE0.json")
    tags = [f"{lang}/{i}" for lang in ("en", "fi") for i in range(10)]
    purposes = ("text", "readers", "key", "donor", "subset", "trailer")
    seeds = {tag: {purpose: seed(f"{tag}/{purpose}") for purpose in purposes} for tag in tags}
    used = [value for deck in seeds.values() for value in deck.values()]
    shift_seed = seed("nine-independent-shifts")
    assert len(set([*used, shift_seed])) == len(used) + 1
    for file in ("results/editneigh_1840_20261126/PILOT.json",
                 "results/editneigh2_1842_20261126/SEEDS.json"):
        previous = set(re.findall(r"\b\d{12,20}\b", (ROOT / file).read_text()))
        assert previous.isdisjoint(map(str, [*used, shift_seed]))
        stage["inputs"].append(pin(file, BASE))
    write("PROTOCOL.json", dict(
        step=1844, status="FROZEN_BEFORE_PRACTICE_OR_EYE_SCORES", workers=1,
        pins=[pin(path) for path in FILES] + [pin(REL / name) for name in ("START.json", "STAGE0.json")],
        input_pins=stage["inputs"], public_book_pins=stage["practice_books"],
        prediction="Repeat-bearing suffixes compatible with a single glyph bijection across "
                   "more message pairs than independently shifted alignments. All nine public "
                   "messages and framing, opening and arbitrary-offset prior art are previously exposed. "
                   "Their end-aligned L/e values and scores are unexamined.",
        framing="Strip the first physical glyph, as in 1842. Test both the final retained glyph "
                "and its predecessor. Body length/coordinate convention matches 1251 and 1267.",
        statistic="For all 36 unordered pairs at each anchor, walk backward to the first violation "
                  "of functionality in either direction. L is the accepted length. e is the number "
                  "of unordered equal-position pairs in that common suffix (sum choose(count,2)). "
                  "Each pair with e>=1 contributes one; pairs with e=0 contribute zero. "
                  "Score is the max of the 36-pair sums across the two anchors. "
                  "The full L/e values are kept for each anchor.",
        null=dict(draw_count=DRAW_COUNT, seed=shift_seed, offsets=[SHIFTS.start, SHIFTS.stop-1],
                  draw="Draw nine iid discrete uniform offsets with Python Random.choice over "
                       "2..30, in fixed message order, with replacement. Use the same vector for "
                       "both anchors and every pair, and reuse the entire shift bank across packets. "
                       "Equal offsets are allowed. Score each vector with the same anchor max.",
                  tail="Inclusive (1 + count >= observed)/(1 + draw_count). Report raw per-anchor "
                       "tails descriptively and tails against the max null for both anchors. "
                       "Offsets overlap, retain the original bodies, and give an empirical reference."),
        reference="Nearest-rank 90th percentiles. Require score strictly above the maximum of "
                  "every eligible zero-plant deck's shifted max-score q90 and the per-language "
                  "unshifted zero-plant q90s. For each practice deck and all its paired arms, "
                  "exclude its own zero-plant deck from both references. Use all 20 for the Eye pass.",
        decision=dict(max_shifted_tail=0.01, minimum_flags_10_each_language=8,
                      maximum_flags_0_each_language=1,
                      eye_opening="Practice failure closes stage 3. No repeated Eye scoring.",
                      sensitivity="Report smallest tested 5..20 length reaching 8/10 in both "
                                  "languages for each cohort size, and per language."),
        practice=dict(frame=parent["pilot"]["frame"], books=parent["pilot"]["books"], seeds=seeds,
                      seed_rule="First 64 bits of SHA256('ENDFIELD1844/' + label), big endian.",
                      language_decks=10, law="L1249 for even deck index, W4 for odd index, "
                      "both use 1842's conditioned rows and 1775 non-adjacent reader bank. "
                      "Choose book index (index // 2) % 2, as in 1842.",
                      outside_trailer="Use a trailing frame when (index % 4) is 2 or 3 or index is 9; "
                      "thus 5/10 per language. Remove one hidden token before planting, then append "
                      "a separate label drawn uniformly without replacement, repeating the whole "
                      "draw if it makes an adjacent double. Other decks retain all hidden tokens.",
                      doses=list(range(5, 21)), coverages=[4, 9],
                      source="Use Practice.source with the 1842 S3 windows and opening tree. "
                      "Replace the final k hidden tokens in the selected messages with the same "
                      "suffix of one length-20 book window. Draw its start uniformly in the "
                      "encoded middle half of that deck's book, redrawing only if the window "
                      "ends with a space. No repeat-density or appearance conditioning. Verify "
                      "all untouched S3 prefixes and the planted shared suffix physically. "
                      "Pick the four-message subset once per deck by uniform sampling. "
                      "Zero plant uses the same source and key without shared replacement.",
                      synthetic_checks="Round-trip every arm with the supplied key, check "
                                       "lengths, exact opening relationships, no doubles and "
                                       "physical relabelling in the surviving copy windows."),
        budget=dict(stage_seconds=[1200, 1200, 3000, 1200], max_awake_seconds=9000)))
    clock("stage1_local_freeze", deadline, eye_score_opened=False, practice_scored=False)


def confirm(revision, *, practice_only=False):
    git("merge-base", "--is-ancestor", revision, "origin/main")
    pin(REL / "PROTOCOL.json", revision)
    protocol = read(OUT / "PROTOCOL.json")
    for record in protocol["pins"]:
        assert {k: v for k, v in pin(record["path"], revision).items() if k != "commit"} == record
    inputs = protocol["input_pins"]
    if practice_only:
        inputs = [record for record in inputs if record["path"].startswith("scripts/")]
    for record in inputs + list(protocol["public_book_pins"].values()):
        verify(record)
    return protocol


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "stage1-start", "freeze", "pushed"))
    parser.add_argument("revision", nargs="?")
    args = parser.parse_args()
    if args.stage == "stage0":
        stage0()
    elif args.stage == "stage1-start":
        deadline_for(1, start=True)
    elif args.stage == "freeze":
        freeze()
    else:
        confirm(args.revision)
        clock("stage1_pushed", deadline_for(1), revision=args.revision)
