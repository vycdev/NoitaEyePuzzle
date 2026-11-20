"""Seal and grade a fresh four-plant synthetic puzzle panel and blind shuffle."""
from dataclasses import replace
from pathlib import Path
import json
import os
from random import Random
import secrets
import shutil
import stat
import sys

from ag1502_common import (
    CAP, LANE2, OUT, WORK, Job, batch, checkpoint, pin, publish, published, read, relocate,
    remaining, setup, stage, verify, verify_freeze, write,
)
from ag1502_run import decisions, grade_panel
from hy1497_case import LayoutCase
from hy1497_io import native_input
from hy1497_packets import graph, replay
from hy1497_run import search_set
from pf1474_archives import json_hash
from pf1474_select import paths, save_case

PLAN = OUT / "FRESH_PLAN.json"
PACKETS = OUT / "FRESH_PACKETS.json"
VAULT = WORK / "answers" / "fresh_seeds.json"
SOLVER = (WORK / "fresh_solver").resolve()
SAMPLER = Path("results/freshgate716c_1412_20261118/GENERATION_FREEZE.json")
ROOT_PIN = Path("results/known25_1493_20261120/CONTROL_INPUTS.json")
BOOK_INPUT = WORK / "fresh_candidates.json"
TAGS = ("en0", "en1", "fi0", "fi1")
NULL = "null"
READERS = [29 * x // 27 for x in range(27)]
ENTRY_MIN = 115 * 60


def admission():
    frozen = verify_freeze()
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    return frozen


def begin():
    admission()
    stage("STAGE2_START", 180)
    return checkpoint("FRESH_ENTRY", status="RESERVING", handoff=remaining() < ENTRY_MIN,
                      handoff_below_seconds=ENTRY_MIN)


def prepare():
    frozen = admission()
    import pf1474_panel as sources

    assert not PLAN.exists() and not VAULT.exists()
    stage("FRESH_SOURCE_START", 180)
    sources.PANEL = WORK / "fresh"
    candidates = read(BOOK_INPUT)["books"]
    assert [row["language"] for row in candidates] == ["en", "en", "fi", "fi"]
    assert all(row["first_publication_year"] > 1870 and row["publication_evidence"]
               for row in candidates[2:])
    books = [sources.fetch(row) for row in candidates]
    alias_audit = sources.audit(books)
    source_path = OUT / "SOURCE_RESERVATION.json"
    write(source_path, dict(books=books))
    framing = dict(read(SAMPLER)["framing"], known_prefixes=frozen["prefixes"],
                   known_characters=frozen["known"], known_fraction="3/8")
    assert framing["readers"] == READERS
    seeds = dict(plants={tag: dict(source=secrets.randbits(80), key=secrets.randbits(80)) for tag in TAGS},
                 shuffle=secrets.randbits(80), order=secrets.randbits(80))
    descriptor = os.open(VAULT, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w") as stream:
        json.dump(seeds, stream)
    checkpoint("FRESH_PLAN", status="FROZEN", source_reservation=pin(source_path), alias_audit=alias_audit,
               sampler=pin(SAMPLER), freeze=pin(OUT / "FREEZE.json"), framing=framing, books=books,
               seeds_sha256=json_hash(seeds), null_parent="en0")
    publish([OUT / "STAGE1.json", OUT / "STAGE2_START.json", OUT / "FRESH_ENTRY.json",
             OUT / "FRESH_SOURCE_START.json", source_path, PLAN],
            "Freeze fresh three-eighths Noita puzzle sources and seeds")


def generate(plan, seeds):
    from fg1389_run import match_null, model_source
    from lf1458_family import make_context

    assert json_hash(seeds) == plan["seeds_sha256"]
    framing = plan["framing"]
    model, law = model_source(framing), make_context(READERS)
    keys, packets, offsets = {}, {}, {}
    for tag, book in zip(TAGS, plan["books"], strict=True):
        seed = seeds["plants"][tag]
        prose = Path(verify(book["body"])["path"]).read_text()
        text, offsets[tag] = model["source"](prose, seed["source"])
        key, _ = law["keygen"](seed["key"], 29)
        cipher = law["encrypt"](text, key, 29)
        assert all(x != y for row in cipher for x, y in zip(row, row[1:]))
        crib = [row[:known] + [None] * (len(row) - known)
                for row, known in zip(text, framing["known_prefixes"], strict=True)]
        packets[tag] = dict(n=29, a=27, ciphertext=cipher, crib=crib, readers=READERS,
                            language=book["language"])
        keys[tag] = dict(key, plaintext=text)
        assert len(replay(packets[tag], keys[tag])) == 1027
    packets[NULL], attempts = match_null(packets[plan["null_parent"]], seeds["shuffle"])
    tags = sorted(packets)
    Random(seeds["order"]).shuffle(tags)
    labels = {f"packet_{i+1}": tag for i, tag in enumerate(tags)}
    return {name: packets[tag] for name, tag in labels.items()}, dict(keys=keys, labels=labels,
                                                                    offsets=offsets, null_attempts=attempts)


def seal():
    admission()
    published(PLAN)
    stage("FRESH_PACKET_START", 120)
    packets, truth = generate(read(PLAN), read(VAULT))
    VAULT.chmod(0)
    assert not stat.S_IMODE(VAULT.stat().st_mode)
    checkpoint("FRESH_PACKETS", status="SEALED", cases=packets, plan=pin(PLAN),
               answer_sha256=json_hash(truth), labels="opaque until grading")
    publish([OUT / "FRESH_PACKET_START.json", PACKETS], "Seal five fresh three-eighths Noita puzzle packets")


def handoff(reason):
    checkpoint("STAGE2", status="SEALED_HANDOFF", reason=reason, packets=pin(PACKETS), solver_calls=0,
               vault=str(VAULT), vault_mode="000", fresh_stage_entry=pin(OUT / "FRESH_ENTRY.json"))
    publish([OUT / "STAGE2.json"], "Hand off the sealed fresh three-eighths Noita puzzle packets")


def root_and_export(frozen, packets):
    for name in ("scripts", "inputs", "bin"):
        (SOLVER / name).mkdir(parents=True, exist_ok=True)
    files = []
    for item in frozen["engine"]:
        name = Path(verify(item)["path"]).name
        path = SOLVER / "scripts" / name
        shutil.copyfile(item["path"], path)
        files.append(verify(dict(item, path=str(path))))
    archive = relocate(read(ROOT_PIN)["root_exporter"]["binary"], LANE2)
    root_exe = SOLVER / "bin" / "root_export"
    shutil.copyfile(archive["path"], root_exe)
    root_exe.chmod(0o700)
    files.append(verify(dict(archive, path=str(root_exe))))
    entries, roots, jobs = {}, {}, []
    prefixes = frozen["prefixes"]
    for tag, packet in packets.items():
        case = LayoutCase(29, 27, {}, {0: list(range(29))}, packet["ciphertext"],
                          packet["crib"], *paths(packet["language"]), packet["readers"])
        path = SOLVER / "inputs" / f"{tag}.json"
        save_case(case, path)
        entries[tag] = dict(clause=pin(path))
        prefix = replace(case, crib=[line[:k] for line, k in zip(case.crib, prefixes, strict=True)],
                         ciphertext=[line[:k] for line, k in zip(case.ciphertext, prefixes, strict=True)])
        export = SOLVER / "inputs" / f"{tag}.root.txt"
        root = roots[tag] = SOLVER / "inputs" / f"{tag}.root.json"
        native_input(prefix, export, 90)
        files.extend((pin(path), pin(export)))
        jobs.append(Job("root_" + tag, 90,
                        lambda _, export=export, root=root: [root_exe, export, root, "root"], cwd=SOLVER))
    timing = batch(jobs)
    assert all(not row["watchdog"] and row["returncode"] == 0 and row["reaped"] for row in timing.values())
    for tag, root in roots.items():
        data = read(root)
        assert data["status"] == "ROOT_COMPLETE"
        assert len(data["root_domains"]) == (graph(packets[tag])[0] + 27) * 29
        entries[tag]["root"] = pin(root)
        files.append(entries[tag]["root"])
    assert {Path(item["path"]) for item in files} == {path for path in SOLVER.rglob("*") if path.is_file()}
    checkpoint("FRESH_ROOTS", status="PASS", cases=entries, exported=files, timing=timing)
    return entries


def solve():
    frozen = admission()
    published(PACKETS)
    if read(OUT / "FRESH_ENTRY.json")["handoff"] or remaining() < 5 * CAP + 540:
        return handoff("insufficient awake time at entry or before the full two-arm panel")
    stage("FRESH_RUN_START", 5 * CAP + 540)
    assert stat.S_IMODE(VAULT.stat().st_mode) == 0
    try:
        with VAULT.open("rb"):
            raise RuntimeError("Evaluator vault is readable")
    except PermissionError:
        pass
    packets = read(PACKETS)["cases"]
    entries = root_and_export(frozen, packets)
    settings = [(f"{tag}_{arm}", tag, arm, CAP) for tag in entries for arm in ("H59", "H14")]
    seals = search_set("fresh", entries, settings, solver_dir=SOLVER)
    paired = {tag: {arm: seals[f"{tag}_{arm}"] for arm in ("H59", "H14")} for tag in entries}
    decisions(entries, paired, frozen["candidate"], "fresh")
    publish([OUT / f"{name}.json" for name in ("FRESH_RUN_START", "FRESH_ROOTS", "FRESH_SEAL", "FRESH_DECISIONS")],
            "Seal the fresh Noita puzzle pools and agreement decisions")


def evaluate():
    admission()
    for path in (PACKETS, OUT / "FRESH_SEAL.json", OUT / "FRESH_DECISIONS.json"):
        published(path)
    stage("FRESH_GRADE_START", 155)
    VAULT.chmod(0o600)
    seeds = read(VAULT)
    plan = read(PLAN)
    packets, truth = generate(plan, seeds)
    sealed = read(PACKETS)
    assert packets == sealed["cases"] and json_hash(truth) == sealed["answer_sha256"]
    entries = read(OUT / "FRESH_ROOTS.json")["cases"]
    seals = read(OUT / "FRESH_SEAL.json")["cases"]
    paired = {tag: {arm: seals[f"{tag}_{arm}"] for arm in ("H59", "H14")} for tag in entries}
    choices = read(OUT / "FRESH_DECISIONS.json")["cases"]
    labels = truth["labels"]
    answers = {tag: truth["keys"][labels[tag]] for tag in entries if labels[tag] != NULL}
    null, = (tag for tag, label in labels.items() if label == NULL)
    write(OUT / "FRESH_REVEAL.json", dict(seeds=seeds, labels=labels, offsets=truth["offsets"],
                                         null_attempts=truth["null_attempts"], seal=pin(PACKETS)))
    return grade_panel(entries, paired, choices, answers, null, "STAGE2")


if __name__ == "__main__":
    setup()
    action, = sys.argv[1:]
    try:
        {"begin": begin, "prepare": prepare, "seal": seal, "solve": solve, "grade": evaluate}[action]()
    except Exception as error:
        checkpoint("FRESH_" + action.upper() + "_ERROR", status="ERROR", error=repr(error))
        raise
