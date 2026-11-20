"""Prepare source-audited withheld inputs and regenerate answers after sealing."""
import json
import os
from pathlib import Path
from random import Random
from secrets import randbits
import sys

from ds1484_packets import replay
from fg1389_run import match_null
from ro25_inputs import LAYOUTS, NULL, PREFIXES, frame, from_data, menu, solver_data, verify_shuffle
from ro25b_runtime import (
    OUT, PYTHON, ROOT, WORK, Job, checked, checkpoint, committed, git, pair_jobs, pin, publish,
    read, remaining, setup, write,
)
from sg1470_packets import materialize, normalized_hash, scope

HERE = Path(__file__).resolve()
SOURCE_RECEIPT = OUT / "FRESH_SOURCES.json"
PROTOCOL = OUT / "FRESH_PROTOCOL.json"
PACKETS = OUT / "FRESH_PACKETS.json"
INPUT_SEAL = OUT / "FRESH_INPUT_SEAL.json"
SECRET = WORK / "evaluator" / "seed.json"
SOURCE_SEED = 15060029


def sources():
    import ro1475_sources as prior

    cached = read(ROOT / "results/readersoff_1475_20261119/SOURCES.json")
    prior.WORK = WORK
    prior.SOURCE_SEED = SOURCE_SEED
    prior.CATALOG = checked(cached["catalog"])
    prior.FI_ARCHIVE = checked(cached["national_library_archive"])
    prior.FI_MARKER = checked(cached["national_library_md5"])
    (WORK / "sources").mkdir(exist_ok=True)
    write(SOURCE_RECEIPT, prior.select_sources(tuple(LAYOUTS)))


def protocol():
    assert read(OUT / "DEV_GRADE.json")["status"] == "PASS"
    checkpoint("FRESH_PREP_START", status="VERIFYING_UNUSED_PUBLIC_WORKS",
               handoff_required=remaining() < 9000)
    if not SOURCE_RECEIPT.exists():
        _, = pair_jobs(Job(WORK / "fresh-source-worker", 540,
                           lambda _: [PYTHON, "-B", HERE, "sources"]))
    rows = [row for row in menu() if row["row_zero_legal"]]
    stride = [row["id"] for row in rows if row["id"].startswith("stride-")
              and not any(alias.startswith("floor-") for alias in row["aliases"])]
    floor = [row["id"] for row in rows if row["id"] not in stride]
    assert len(stride) == 2 and len(floor) == 4
    SECRET.parent.mkdir(mode=0o700, exist_ok=True)
    fd = os.open(SECRET, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as stream:
        json.dump({field: randbits(64) for field in ("layout", "draws", "null")}, stream, sort_keys=True)
        stream.write("\n")
    checkpoint("FRESH_PROTOCOL", status="FROZEN", freeze=pin(OUT / "FREEZE.json"),
               qualified_dev=pin(OUT / "DEV_GRADE.json"), sources=pin(SOURCE_RECEIPT),
               seed_sha256=pin(SECRET)["sha256"], layout_candidates=dict(stride=stride, floor=floor),
               layout_draw="Use both distinct stride layouts and sample two floor layouts, then shuffle all four.",
               source_and_moves="1475 source generator and key law with unchanged framing, shortened to 2/5.",
               null="Fresh EN0 suffix shuffle using fg1389 match_null at the 410-character framing.",
               null_admission="No C1 selection, no above-floor eligible certificate, evaluable union.",
               success="At least three of four at 1007 of 1027 correct, legal exact nine-message replay, "
                       "all residuals ciphertext-equivalent, shuffle silent, zero wrong-layout picks.",
               synthetic_only=True)
    publish([SOURCE_RECEIPT, PROTOCOL, OUT / "FRESH_PREP_START.json", OUT / "DEV_GRADE.json"],
            "Freeze fresh readers-withheld synthetic panel")


def audit_shuffle(parent, shuffled, seed):
    verify_shuffle(from_data(parent), from_data(shuffled))
    random = Random(seed)
    for original, actual, cutoff in zip(parent["ciphertext"], shuffled["ciphertext"], PREFIXES, strict=True):
        suffix = original[cutoff:]
        ix = list(range(len(suffix)))
        for _ in range(100000):
            for i in range(len(ix)-1, 0, -1):
                j = random.randrange(i+1)
                ix[i], ix[j] = ix[j], ix[i]
            projected = [suffix[i] for i in ix]
            if (projected != suffix and projected[0] != original[cutoff-1]
                    and all(a != b for a, b in zip(projected, projected[1:]))):
                assert actual == original[:cutoff] + projected
                break
        else:
            raise AssertionError("Independent shuffle replay exhausted")


def generate():
    config = read(PROTOCOL)
    assert pin(SECRET)["sha256"] == config["seed_sha256"]
    saved = read(SECRET)
    books = read(checked(config["sources"]))["books"]
    rng = Random(saved["layout"])
    chosen = config["layout_candidates"]["stride"] + rng.sample(config["layout_candidates"]["floor"], 2)
    rng.shuffle(chosen)
    family = {row["id"]: row for row in menu()}
    assert len(set(chosen)) == 4
    source, _ = scope()
    draws = Random(saved["draws"])
    packets, answers = {}, {}
    for label, name, book in zip(LAYOUTS, chosen, books, strict=True):
        assert book["case"] == label
        row = dict(case=label, readers=family[name]["readers"], source_seed=draws.getrandbits(64),
                   key_seed=draws.getrandbits(64))
        _, raw, answer, offsets, tries, _ = materialize(row, book, source)
        readers = raw.pop("sites")
        case = frame(from_data(raw))
        packet = dict(case.packet(), readers=readers)
        assert len(replay(packet, answer)) == 1027
        withheld = solver_data(case)
        language = label[:2]
        withheld.update(lm=f"lm_{language}.bin", source_model=f"S_{language}.bin")
        assert not {"readers", "sites"} & withheld.keys()
        packets[label] = withheld
        answers[label] = dict(layout=name, key=answer, packet=packet, offsets=offsets, row_rejections=tries)
        if label == "en0":
            null, tries = match_null(packet, saved["null"])
            packets[NULL] = dict(withheld, ciphertext=null["ciphertext"])
            audit_shuffle(withheld, packets[NULL], saved["null"])
    return packets, answers


def seal():
    git("fetch", "origin", "main")
    revision = committed(PROTOCOL, "origin/main")
    packets, answers = generate()
    PACKETS.write_text(json.dumps(packets, separators=(",", ":")) + "\n")
    checkpoint("FRESH_INPUT_SEAL", status="SEALED", protocol_commit=revision, packet=pin(PACKETS),
               answer_sha256={label: normalized_hash(answer) for label, answer in answers.items()},
               reader_positions_absent=True, plaintext_answers_on_disk=False,
               independent_nine_message_replays=4, independently_verified_matched_shuffles=1)


def read_inputs():
    git("fetch", "origin", "main")
    revision = committed(INPUT_SEAL, "origin/main")
    packet = checked(read(INPUT_SEAL)["packet"])
    assert committed(packet, "origin/main") == revision
    return revision, read(packet)


def open_answers():
    assert read(OUT / "FRESH_GRADE_START.json")["status"] == "OPENING_SEALED_OUTPUTS"
    _, packets = read_inputs()
    regenerated, answers = generate()
    assert packets == json.loads(json.dumps(regenerated))
    assert all(normalized_hash(row) == read(INPUT_SEAL)["answer_sha256"][label]
               for label, row in answers.items())
    return {label: (row["layout"], row["packet"], row["key"]) for label, row in answers.items()}


def prepare():
    # Capture the branch once before packet generation so a later delay cannot
    # turn a handoff-only start into an unplanned solving run.
    handoff = remaining() < 9000
    protocol()
    pair_jobs(Job(WORK / "fresh-packet-worker", 180,
                  lambda _: [PYTHON, "-B", HERE, "seal"]))
    if handoff:
        note = OUT / "FRESH_HANDOFF.md"
        note.write_text(
            "# READERSOFF25B fresh handoff\n\n"
            "Fewer than 150 measured minutes remained at fresh preparation. "
            "The four reader-withheld packets and matched shuffle are sealed. "
            "The evaluator seed is local at `generated/ro25b_1506/evaluator/seed.json`. "
            "Keep it outside the solver job directories. Run the frozen census and solver in this clone "
            "with the archived 1504 binaries and score tables available.\n\n"
            "    ~/eyeloop/venv/bin/python -B scripts/ro25b_run.py resume-fresh\n"
        )
    else:
        note = None
    publish([PACKETS, INPUT_SEAL, *([note] if note else [])], "Seal fresh READERSOFF25B puzzle packets")
    checkpoint("FRESH_PREPARED", status="HANDOFF" if handoff else "READY", handoff=handoff)


if __name__ == "__main__":
    setup()
    action, = sys.argv[1:]
    {"sources": sources, "seal": seal, "prepare": prepare}[action]()
