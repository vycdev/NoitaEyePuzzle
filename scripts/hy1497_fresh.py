"""Reserve, seal and grade a fresh synthetic hybrid panel after development passes."""
from dataclasses import replace
from pathlib import Path
import os
import secrets
import shutil
import sys

from hy1497_case import LayoutCase
from hy1497_grade import grade_all, pick_all
from hy1497_io import native_input, pin, read, verify, write
from hy1497_packets import graph, replay
from hy1497_run import (LANE2, MINIMUM, PREFIXES, SOLVE_CAP, TEXT_CAP, TYPEPROBE, batch, publish,
                        published, relocate, search_set, verify_freeze)
from hy1497_watch import GIB, Job, OUT, PYTHON, WORK, checkpoint, remaining, setup

PLANTS = ("fresh_en0", "fresh_en1", "fresh_fi0", "fresh_fi1")
NULL = "fresh_null_en"
ORDER = (PLANTS[0], PLANTS[2], PLANTS[1], PLANTS[3], NULL)
READERS = [29 * x // 27 for x in range(27)]
SAMPLER = Path("results/freshgate716c_1412_20261118/GENERATION_FREEZE.json")
BOOKS = OUT / "SOURCE_RESERVATION.json"
CANDIDATES = WORK / "fresh_candidates.json"
PLAN = OUT / "FRESH_PLAN.json"
PACKETS = OUT / "FRESH_PACKETS.json"
SEEDS = WORK / "answers" / "fresh_seeds.json"
SOLVER = (WORK / "fresh_solver").resolve()
SOLVER_MODULES = ("blocks", "case", "engine", "formula", "io", "paths", "physical", "pool", "sat", "transport")


def enter():
    frozen = verify_freeze()
    panel = read(OUT / "STAGE2.json")
    assert panel["status"] == "PASS"
    return frozen, panel["arm"]


def digest(value):
    from pf1474_archives import json_hash

    return json_hash(value)


def begin():
    enter()
    entry_remaining = remaining()
    checkpoint("STAGE3_START", status="RESERVING", entry_remaining_seconds=entry_remaining,
               handoff=entry_remaining < 6000)


def prepare():
    frozen, arm = enter()
    started = read(OUT / "STAGE3_START.json")
    assert started["status"] == "RESERVING" and not PLAN.exists()
    assert shutil.disk_usage(WORK).free >= 6 * GIB and remaining() > 360
    import pf1474_panel as sources

    sources.PANEL = WORK / "fresh"
    candidates = read(CANDIDATES)["books"]
    assert [book["language"] for book in candidates] == ["en", "en", "fi", "fi"]
    assert all(book["first_publication_year"] > 1870 and book["publication_evidence"]
               for book in candidates[2:])
    books = [sources.fetch(book) for book in candidates]
    audit = sources.audit(books)
    write(BOOKS, dict(books=books))
    protocol = read(SAMPLER)
    for item in protocol["source_model_pins"]:
        verify(item)
    framing = dict(protocol["framing"], known_prefixes=list(PREFIXES), known_characters=sum(PREFIXES),
                   known_fraction="3/8")
    assert framing["readers"] == READERS
    assert not SEEDS.exists()
    seeds = {tag: dict(source_seed=secrets.randbits(80), key_seed=secrets.randbits(80)) for tag in PLANTS}
    seeds[NULL] = secrets.randbits(80)
    write(SEEDS, seeds)
    SEEDS.chmod(0o600)
    checkpoint("FRESH_PLAN", status="FROZEN", freeze=pin(OUT / "FREEZE.json"), generator=pin(SAMPLER),
               framing=framing, cases=dict(zip(PLANTS, books, strict=True)), alias_audit=audit,
               seeds_sha256=digest(seeds), null_parent=PLANTS[0], arm=arm,
               solver_seconds=frozen["panel_awake_seconds"], text_cap=TEXT_CAP, minimum=MINIMUM,
               c1_passes_required=3, exact_messages_required=9, require_silent_shuffle=True)
    publish([OUT / "STAGE2.json", OUT / "STAGE3_START.json", BOOKS, PLAN],
            "Freeze the fresh hybrid puzzle sources and seed commitments")


def generate(plan):
    from fg1389_run import match_null, model_source
    from lf1458_family import make_context

    seeds = read(SEEDS)
    assert digest(seeds) == plan["seeds_sha256"]
    model, law = model_source(plan["framing"]), make_context(READERS)
    packets, keys, offsets = {}, {}, {}
    for label, book in plan["cases"].items():
        prose = Path(verify(book["body"])["path"]).read_text()
        text, offsets[label] = model["source"](prose, seeds[label]["source_seed"])
        key, _ = law["keygen"](seeds[label]["key_seed"], 29)
        cipher = law["encrypt"](text, key, 29)
        assert all(x != y for line in cipher for x, y in zip(line, line[1:]))
        crib = [line[:k] + [None] * (len(line) - k) for line, k in zip(text, PREFIXES, strict=True)]
        packets[label] = dict(n=29, a=27, ciphertext=cipher, crib=crib, readers=READERS,
                              language=book["language"])
        keys[label] = dict(key, plaintext=text)
        assert len(replay(packets[label], keys[label])) == 1027
    packets[NULL], attempts = match_null(packets[plan["null_parent"]], seeds[NULL])
    return packets, keys, offsets, attempts


def seal():
    enter()
    published(PLAN)
    packets, keys, _, attempts = generate(read(PLAN))
    checkpoint("FRESH_PACKETS", status="SEALED", plan=pin(PLAN), cases=packets,
               answer_sha256={tag: digest(key) for tag, key in keys.items()}, null_attempts=attempts)
    publish([PACKETS], "Seal the fresh hybrid puzzle givens")


def handoff():
    note = OUT / "FRESH_HANDOFF.md"
    note.write_text("# Fresh hybrid handoff\n\nThe four plants and one shuffle are sealed in `FRESH_PACKETS.json`. "
                    "The original sources and seed commitment are in `FRESH_PLAN.json`. "
                    "Use a new lane-local awake clock when continuing. Transfer the evaluator seed file "
                    "separately from the solver inputs and keep it closed through publication of "
                    "the solver and C1 output commitments. The commands are in `REPRODUCE.md`.\n")
    checkpoint("STAGE3", status="SEALED_HANDOFF", packets_generated=5, solver_calls=0, handoff=pin(note))
    publish([note, OUT / "STAGE3.json"], "Hand off the sealed fresh hybrid puzzle panel")


def export(frozen, sealed):
    from pf1474_select import paths, save_case

    for folder in ("scripts", "inputs"):
        (SOLVER / folder).mkdir(parents=True, exist_ok=True)
    pins = {item["path"]: item for item in frozen["sources"]}
    exported = []
    for module in SOLVER_MODULES:
        path = Path("scripts") / f"hy1497_{module}.py"
        item = verify(pins[str(path)])
        local = SOLVER / path
        shutil.copyfile(path, local)
        exported.append(verify(dict(item, path=str(local))))
    native = read(TYPEPROBE / "PINS.json")
    binary = relocate(native["root_binary"], LANE2)
    source = relocate(native["root_source"], LANE2)
    entries, roots, jobs = {}, {}, []
    for label in ORDER:
        packet = sealed["cases"][label]
        case = LayoutCase(29, 27, {}, {0: list(range(29))}, packet["ciphertext"], packet["crib"],
                          *paths(packet["language"]), packet["readers"])
        path = SOLVER / "inputs" / f"{label}.json"
        save_case(case, path)
        entries[label] = dict(clause=pin(path))
        prefix = replace(case, crib=[line[:k] for line, k in zip(case.crib, PREFIXES, strict=True)],
                         ciphertext=[line[:k] for line, k in zip(case.ciphertext, PREFIXES, strict=True)])
        root_in = SOLVER / "inputs" / f"{label}.root.txt"
        root = roots[label] = SOLVER / "inputs" / f"{label}.root.json"
        native_input(prefix, root_in, 90)
        jobs.append(Job("fresh_root_" + label, 90, lambda _, root_in=root_in, root=root:
                        [binary["path"], root_in, root, "root"], cwd=SOLVER))
    timing = batch(jobs)
    assert all(not row["watchdog"] and row["returncode"] == 0 for row in timing.values())
    for label, root in roots.items():
        packet = sealed["cases"][label]
        info = read(root)
        assert info["status"] == "ROOT_COMPLETE"
        assert len(info["root_domains"]) == (graph(packet)[0] + 27) * 29
        entries[label]["root"] = pin(root)
    checkpoint("FRESH_ROOTS", status="PASS", cases=entries, timing=timing, source=source,
               binary=binary, exported=exported)
    return entries


def solve(resume=False):
    frozen, arm = enter()
    published(PACKETS)
    if resume:
        assert os.environ.get("HY1497_HANDOFF_CLOCK") == "1"
        assert read(OUT / "STAGE3.json")["status"] == "SEALED_HANDOFF"
    elif read(OUT / "STAGE3_START.json")["handoff"] or remaining() < 3 * SOLVE_CAP + 720:
        return handoff()
    checkpoint("FRESH_RUN_START", status="RUNNING", cases=ORDER)
    entries = export(frozen, read(PACKETS))
    counts = OUT / "FRESH_COUNT_INPUTS.json"
    write(counts, dict(cases=entries, count_order=ORDER))
    target = WORK / "outputs" / "fresh_counts.json"
    timing = batch([Job("fresh_counts", 300, lambda _: [PYTHON, "-B", "scripts/hy1497_checks.py",
                                                        "estimate", target, counts, arm])])
    assert timing["fresh_counts"]["watchdog"] is None
    size = read(OUT / "SIZE.json")
    max_clauses = max(row["full_routes"]["clauses"] for row in read(target).values())
    estimate = size["bytes_per_fully_routed_clause"] * max_clauses + size["extra_bytes"]
    checkpoint("FRESH_SIZE", status="PASS" if estimate < 3.5 * GIB else "ESTIMATE_STOP",
               estimated_peak_rss_bytes=estimate, counts=read(target), timing=timing)
    if estimate >= 3.5 * GIB:
        return checkpoint("STAGE3", status="SEALED_MEMORY_STOP", packets_generated=5, solver_calls=0)
    if remaining() < 3 * SOLVE_CAP + 360:
        return handoff()
    settings = [(label, label, arm, SOLVE_CAP) for label in ORDER]
    seals = search_set("fresh", entries, settings, solver_dir=SOLVER)
    pick_all("fresh", entries, seals)
    publish([OUT / f"{name}.json" for name in ("FRESH_RUN_START", "FRESH_ROOTS", "FRESH_COUNT_INPUTS",
                                               "FRESH_SIZE", "FRESH_SEAL", "FRESH_DECISIONS")],
            "Seal fresh hybrid puzzle outputs and C1 choices")


def grade():
    enter()
    for name in ("FRESH_SEAL", "FRESH_DECISIONS"):
        published(OUT / f"{name}.json")
    sealed = read(PACKETS)
    packets, answers, offsets, attempts = generate(read(verify(sealed["plan"])["path"]))
    assert packets == sealed["cases"] and attempts == sealed["null_attempts"]
    assert {tag: digest(key) for tag, key in answers.items()} == sealed["answer_sha256"]
    from hy1497_grade import solution_pool, solver_output

    entries = read(OUT / "FRESH_ROOTS.json")["cases"]
    seals = read(OUT / "FRESH_SEAL.json")["cases"]
    decisions = read(OUT / "FRESH_DECISIONS.json")["cases"]
    pools = {label: {"full": solution_pool(entries[label], solver_output(seals[label]), SOLVE_CAP)}
             for label in ORDER}
    grades = grade_all(seals, decisions, pools, answers, MINIMUM)
    passes = sum(grades[label]["full"]["passed"] for label in PLANTS)
    silent = grades[NULL]["full"]["null_silent"]
    return checkpoint("STAGE3", status="PASS" if passes >= 3 and silent else "FAIL", cases=grades,
                      c1_passes=passes, null_silent=silent, offsets=offsets, seeds=read(SEEDS))


if __name__ == "__main__":
    setup()
    action, = sys.argv[1:]
    try:
        {"begin": begin, "prepare": prepare, "seal": seal, "solve": solve,
         "resume": lambda: solve(resume=True), "grade": grade}[action]()
    except Exception as error:
        checkpoint("FRESH_" + action.upper() + "_ERROR", status="ERROR", error=repr(error))
        raise
