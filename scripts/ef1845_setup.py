"""Pin inputs and freeze the second Noita closing-field test."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import re
import secrets
import shutil
import subprocess

from ef1844_setup import (ROOT, awake, digest, framing, git, pin, read, verify)
from ef1844_stat import oracles
from el1774_model import Practice
from en1840_pilot import books as archived_books
from ls1748_data import alphabet, encode


BASE = "0e76dbd505c31e36c75ee39359a3d5d921fb3fc1"
PARENT = Path("results/endfield_1844_20261126")
REL = Path("results/endfield2_1845_20261126")
OUT = ROOT / REL
TEMP = OUT / "generated"
OWN_CODE = tuple(f"scripts/ef1845_{stem}.py" for stem in ("setup", "stat", "run"))
STAGE0_PINS = [
    PARENT / "STAGE0.json", PARENT / "PROTOCOL.json", PARENT / "PILOT.json",
    "scripts/ef1844_stat.py", "scripts/ef1844_setup.py", "scripts/ef1844_run.py",
]
PRIOR_1840 = "results/editneigh_1840_20261126/PILOT.json"
PRIOR_1842 = "results/editneigh2_1842_20261126/PILOT.json"
PURPOSES = ("text", "readers", "key", "donor", "subset", "trailer")
DONOR_WIDTH = 20


def write(name, payload):
    path = TEMP / f"ef1845_{name}.tmp"
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    path.replace(OUT / name)


def check(deadline):
    if awake() >= deadline:
        raise TimeoutError("Step 1845 awake deadline")


def checkpoint(event, deadline, **details):
    now = awake()
    start = read(REL / "START.json")["awake_anchor"]
    with (OUT / "CLOCK.jsonl").open("a") as stream:
        stream.write(json.dumps(dict(event=event, utc=datetime.now(timezone.utc).isoformat(),
                                    awake_seconds=round(now - start, 6),
                                    deadline_awake=deadline, **details)) + "\n")
    check(deadline)


def events():
    return [json.loads(line) for line in (OUT / "CLOCK.jsonl").read_text().splitlines()]


def stage(number, *, start=False, **details):
    event = f"stage{number}_start"
    matches = [row for row in events() if row["event"] == event]
    if start and not matches:
        spec = read(REL / "START.json")
        deadline = min(spec["awake_anchor"] + spec["max_awake_seconds"],
                       awake() + spec["stage_limits_seconds"][number])
        checkpoint(event, deadline, **details)
        return deadline
    deadline = matches[0]["deadline_awake"]
    check(deadline)
    return deadline


def fresh_sources(specs):
    return archived_books({"pilot": {"books": specs}})


def chosen_book(tag, books):
    lang, index = tag.split("/")
    return books[f"{lang}{int(index) // 2 % 2}"]


def donor_draw(body, seed):
    corpus = encode(body, alphabet(83))
    start, stop = len(corpus) // 4, 3 * len(corpus) // 4
    space, = encode(" ", alphabet(83))
    rng = Random(seed)
    while True:
        first = rng.randrange(start, stop - DONOR_WIDTH + 1)
        donor = corpus[first:first + DONOR_WIDTH]
        if donor[-1] != space:
            return first, donor


def source_plan(practice, books, old_records, tick):
    corpora = {number: encode(body, alphabet(83)) for number, body in books.items()}
    size = max(practice["frame"]["lengths"])
    def fragments(number, offsets):
        corpus = corpora[number]
        start = len(corpus) // 4
        return [corpus[start + off:start + off + size] for off in offsets]

    prior_fragments = set()
    for row in old_records:
        number = row["book"]
        prior_fragments.update(fragments(number, row["source_offsets"]))
        if "donor_offset" in row:
            p = row["donor_offset"]
            prior_fragments.add(corpora[number][p:p + DONOR_WIDTH])
    builder = Practice(practice["frame"], books)
    used = set()
    plan = {}
    for tag, seeds in practice["seeds"].items():
        tick()
        book = chosen_book(tag, practice["books"])
        _, offsets = builder.source(book, seeds["text"])
        donor_offset, donor = donor_draw(books[book["id"]], seeds["donor"])
        prose = fragments(book["id"], offsets)
        for fragment in (*prose, donor):
            assert fragment not in used
            assert fragment not in prior_fragments
            used.add(fragment)
        plan[tag] = dict(book=book["id"], source_offsets=offsets, donor_offset=donor_offset,
                         donor_sha256=sha256(donor).hexdigest(),
                         prose_fragment_sha256=[sha256(fragment).hexdigest() for fragment in prose])
    return plan, len(prior_fragments)


def history_audit(books, seeds, deadline):
    # Build exact path allowlists from tracked names. Only public source/seed
    # manifests and ordinary source/notes are eligible; no answer or packet files.
    names = git("ls-tree", "-r", "--name-only", BASE, "--", "notes", "scripts",
                "data/reference_texts", "results").decode().splitlines()
    safe = lambda p: not re.search(r"private|historical.answer|(?:^|/)[^/]*truth", p, re.I)
    sources = [p for p in names if safe(p) and (
        (p.startswith("notes/") and p.endswith(".md"))
        or (p.startswith("scripts/") and p.endswith((".py", ".md", ".js", ".cpp")))
        or (p.startswith("data/reference_texts/") and p.endswith((".json", ".md")))
        or (p.startswith("results/") and re.fullmatch(
            r"(?:SEEDS|BOOKS|CORPORA|SOURCES)[^/]*\.json", Path(p).name))
    )]
    sources += [
        str(PARENT / "PROTOCOL.json"), str(PARENT / "PILOT.json"),
        "results/editneigh2_1842_20261126/PROTOCOL.json",
        "results/editneigh_1840_20261126/PROTOCOL.json",
        PRIOR_1840, PRIOR_1842,
        "results/eyelike_1774_20261125/PROTOCOL.json",
    ]
    sources = sorted(set(sources))
    numbers = "|".join(str(book["id"]) for book in books.values())
    titles = "|".join(re.escape(book["title"]) for book in books.values())
    book_pattern = (rf"(pg|/ebooks/|/epub/|gutenberg.{{0,25}})({numbers})([^0-9]|$)"
                    rf'|"[a-z_]*(book|gutenberg|id)"\s*:\s*({numbers})([^0-9]|$)'
                    rf"|{titles}")
    raw_hashes = "|".join(book["raw"]["sha256"] + "|" + book["normalized_sha256"]
                          for book in books.values())
    book_match = re.compile(f"{book_pattern}|{raw_hashes}".encode(), re.I)
    seed_match = re.compile(rb"(?<![0-9])[0-9]{77,78}(?![0-9])|(?<![0-9a-fA-F])[0-9a-fA-F]{64}(?![0-9a-fA-F])")
    candidates = {str(v).encode() for v in seeds} | {f"{v:x}".encode() for v in seeds}
    hits = {"books": [], "seeds": []}
    manifest = TEMP / "ef1845_history_allowlist.txt"
    manifest.write_text("".join(f"{BASE}:{path}\n" for path in sources))
    with manifest.open("rb") as paths, subprocess.Popen(
            ["git", "cat-file", "--batch"], cwd=ROOT, stdin=paths,
            stdout=subprocess.PIPE) as proc:
        try:
            for path in sources:
                check(deadline)
                header = proc.stdout.readline().split()
                assert len(header) == 3 and header[1] == b"blob", (path, header)
                size = int(header[2])
                data = proc.stdout.read(size)
                assert len(data) == size and proc.stdout.read(1) == b"\n", path
                if book_match.search(data):
                    hits["books"].append(path)
                if any(value.lower() in candidates for value in seed_match.findall(data)):
                    hits["seeds"].append(path)
        finally:
            if proc.poll() is None:
                proc.stdout.close()
        assert proc.wait(timeout=10) == 0
    assert not hits["seeds"], hits["seeds"]
    return dict(revision=BASE, allowlisted_paths=len(sources), allowlist_sha256=digest(sources),
                source_seed_manifest_paths=sum(p.startswith("results/") for p in sources),
                matches=hits, seed_bits=256,
                scope="Published source IDs/titles/hashes and literal decimal/hex seeds in "
                      "tracked notes, script text and named provenance manifests. "
                      "Unpublished seed values and fragment offsets are not observable.")


def stage0():
    deadline = stage(0)
    assert not (OUT / "STAGE0.json").exists()
    old = read(PARENT / "STAGE0.json")
    parent = read(PARENT / "PROTOCOL.json")
    pins = [pin(path, BASE) for path in (*STAGE0_PINS, PRIOR_1840, PRIOR_1842)]
    for record in old["inputs"]:
        verify(record)
    packet, names, headers = framing()
    assert dict(names=names, lengths=list(map(len, packet)), headers=headers,
                first_body_glyph=packet[0][0], last_body_glyphs=[body[-1] for body in packet],
                glyphs=sum(map(len, packet)), physical_directions=3 * (sum(map(len, packet)) + len(names)),
                body_sha256=digest(packet)) == old["framing"]
    books = parent["practice"]["books"]
    fresh = archived_books(dict(pilot=parent["practice"]))
    tags = [f"{lang}/{i}" for lang in ("en", "fi") for i in range(10)]
    nonce = secrets.token_hex(32)
    def seed(label):
        return int.from_bytes(sha256(f"ENDFIELD1845/{nonce}/{label}".encode()).digest(), "big") | (1 << 255)
    seeds = {tag: {purpose: seed(f"{tag}/{purpose}") for purpose in PURPOSES} for tag in tags}
    shift_seed = seed("nine-independent-shifts")
    all_seeds = [shift_seed, *(value for deck in seeds.values() for value in deck.values())]
    assert len(set(all_seeds)) == 121
    used = [parent["null"]["seed"], *(value for deck in parent["practice"]["seeds"].values()
                                      for value in deck.values())]
    assert not set(all_seeds).intersection(used)
    practice = dict(frame=parent["practice"]["frame"], books=books, seeds=seeds, seed_nonce=nonce,
                    donor_width=DONOR_WIDTH)
    archived_records = [*read(PARENT / "PILOT.json")["records"], *read(PRIOR_1840)["records"]]
    for panel in read(PRIOR_1842)["panels"].values():
        archived_records.extend(panel["records"])
    plan, compared = source_plan(practice, fresh, archived_records, lambda: check(deadline))
    audit = history_audit(books, all_seeds, deadline)
    audit["earlier_fragment_sha256_crosscheck"] = dict(steps=[1840, 1842, 1844],
                                                       decks=len(archived_records),
                                                       unique_fragments=compared)
    free = shutil.disk_usage(ROOT).free
    assert free > 2 ** 30
    assert oracles() == old["statistic_controls"]
    write("STAGE0.json", dict(parent=BASE, pins=pins + old["inputs"], framing=old["framing"],
                             prior_windows_touching_last20=old["prior_windows_touching_last20"],
                             statistic_controls=old["statistic_controls"], free_bytes=free,
                             books=books, seeds=seeds, seed_nonce=nonce, shift_seed=shift_seed,
                             audit=audit, source_plan=plan, eye_score_opened=False,
                             corpus_choice="Keep all four step 1844 editions and its exact book schedule. "
                                           "Freshness comes from held-out fragments and independent seeds.",
                             rejected_audit_candidates=[78759, 78667, 41020, 40483, 79728, 79524],
                             fresh_packets_generated=False, fresh_fragment_count=sum(
                                 1 + len(row["source_offsets"]) for row in plan.values())))
    checkpoint("stage0_complete", deadline, fresh_packets_generated=False, eye_score_opened=False)


def freeze():
    deadline = stage(1)
    prior = read(PARENT / "PROTOCOL.json")
    pins = read(REL / "STAGE0.json")
    development = read(REL / "DEVELOPMENT.json")
    a = dict(score="1844 exact count of repeat-bearing bijective pairs", target=19)
    arms = {"A": a}
    selected = development["selected"]
    if selected:
        arms["B"] = dict(score=selected["score"], target=selected["target"])
    protocol = dict(
        step=1845, status="FROZEN_BEFORE_FRESH_PRACTICE_AND_EYE_SCORES", workers=1,
        pins=[pin(path) for path in (*OWN_CODE, REL / "START.json", REL / "STAGE0.json",
                                    REL / "DEVELOPMENT.json")],
        parent_pins=pins["pins"], arms=arms, dropped_B=selected is None,
        known="All nine Eye bodies, framing, copy windows and opening forks. "
              "The two-anchor compatible lengths, equality counts and scores are unopened.",
        framing=prior["framing"], arm_A_exact_parent_statistic=prior["statistic"],
        arm_B_development="Replay step 1844 only. Test candidates in declared order at "
                          "each archived dose 5 through 15. Keep the earliest dose and first candidate "
                          "with all-nine at least 9/10 per language and zeros at most 1/10 each.",
        arm_B_candidates={
            "joint_rarity": "Sum rounded -100*ln((1+h)/842), h the exact count of the "
                            "29 by 29 shift pairs with L and e both at least as large.",
            "length_sixth": "Sum L**6.",
            "length_fourth_equalities": "Sum L**4*(1+e).",
        },
        null=dict(prior["null"], seed=pins["shift_seed"]),
        reference=prior["reference"],
        power=dict(minimum_all_nine=8, maximum_zero=1, decks_per_language=10,
                   four_of_nine="Report flags without a gate.", shifted_tail=0.01),
        eye=dict(max_tail_if_two_pass=0.005, max_tail_if_one_pass=0.01,
                 decision="Same zero reference plus inclusive tail against the anchor maximum. "
                          "Open each passing arm once only and record both raw and adjusted tails.",
                 stretches="On a packet pass, retain repeat-bearing maximal templates for A. "
                           "For B retain maximal same-pattern groups containing a pair with exact "
                           "joint shifted count at most eight of 841, or the highest-weight pair "
                           "at that anchor, breaking ties by length, equalities and pair order. "
                           "Always annotate the longest and "
                           "longest repeat-bearing pairs at both anchors against archived windows."),
        location=dict(rule="At the highest-scoring anchor, ties to last, select the pair with "
                           "greatest score contribution, then longest length, most equalities, "
                           "and earliest fixed pair order. Record observed length minus planted "
                           "length, exact intersections in both messages, and success only if both "
                           "members are planted and each intersection covers at least 80 percent."),
        practice=dict(frame=prior["practice"]["frame"], books=pins["books"], seeds=pins["seeds"],
                      seed_nonce=pins["seed_nonce"], coverages=[4, 9],
                      doses=sorted({spec["target"] for spec in arms.values()}),
                      donor_width=DONOR_WIDTH, law=prior["practice"]["law"],
                      outside_trailer=prior["practice"]["outside_trailer"],
                      source=prior["practice"]["source"],
                      known_key_round_trip="Every physical packet, excluding independent trailer labels."),
        budget=read(REL / "START.json")["stage_limits_seconds"],
    )
    write("PROTOCOL.json", protocol)
    checkpoint("stage1_local_freeze", deadline, arms=arms, eye_score_opened=False)


def confirm(revision, *, practice_only=False):
    git("merge-base", "--is-ancestor", revision, "origin/main")
    pin(REL / "PROTOCOL.json", revision)
    protocol = read(REL / "PROTOCOL.json")
    for item in protocol["pins"]:
        assert {k: v for k, v in pin(item["path"], revision).items() if k != "commit"} == item
    for item in protocol["parent_pins"]:
        if not practice_only or item["path"].startswith(("scripts/", str(PARENT) + "/")):
            verify(item)
    for book in protocol["practice"]["books"].values():
        verify(next(entry for entry in (book["raw"], book["source_pin"])
                    if (ROOT / entry["path"]).is_file()))
    return protocol


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("stage0", "stage1-start", "freeze", "pushed"))
    parser.add_argument("revision", nargs="?")
    args = parser.parse_args()
    if args.action == "stage0":
        stage0()
    elif args.action == "stage1-start":
        stage(1, start=True)
    elif args.action == "freeze":
        freeze()
    else:
        deadline = stage(1)
        confirm(args.revision)
        checkpoint("stage1_pushed", deadline, revision=args.revision, eye_score_opened=False)
