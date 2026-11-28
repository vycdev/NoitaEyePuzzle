"""Freeze practice inputs and draw the two panels inside the evaluator."""

import ast
from hashlib import sha256
from itertools import pairwise
from random import Random
import secrets
import shutil
import subprocess
import sys

from pn2020_runtime import (BUILD, DR, LANE1, OUT, ROOT, SB, SJ, WORK, begin, check,
                            checkpoint, git, read, rebuild, verify, write)
from cd1917_intake import encode
from cz1759_model import prefix_lengths
from dr2012_model import CELLS, LENGTHS, N, SPACE, corpus, draw, legal, make_key, replay
from dr2012_model import shuffle_control, w4_control
from el1774_model import universal_no_double
from jc1962_fresh import subseed
from jl1966_cases import pattern
from pl1988_model import Sheets
from ra1941_model import key as archived_key
from ra1941_practice import shuffle_match
from sj1999_cases import prepared_source
from sz1996_practice import GEOMETRY, digest
from ws1993_cases import separator_key
from ft1578_runtime import pin

FREEZE = OUT / "FREEZE.json"
TAGS = ("EN1", "FI1", "EN2", "FI2")
CONTROLS = ("EN1-W4", "FI1-shuffle")
ORDER = TAGS + CONTROLS
A_BOOKS = dict(zip(TAGS, ("EN3", "FI3", "EN4", "FI4"), strict=True))
B_BOOKS = {tag: tag[:2].lower() + "1" for tag in TAGS}
WORKER_ROOT = WORK / "worker-a"
A_PRIOR = SJ / "FRESH_DRAWS.json"
B_PRIOR = DR / "STAGE3.json"


def derive(seed, label):
    return int.from_bytes(sha256(f"{seed}/{label}".encode()).digest()[:8], "big")


def source_closure(roots):
    """Find local script imports so the solver copy contains code and no data."""
    directory = ROOT / "scripts"
    found, pending = set(), list(roots)
    while pending:
        name = pending.pop()
        path = directory / f"{name}.py"
        if path in found or not path.is_file():
            continue
        found.add(path)
        for node in ast.parse(path.read_bytes()).body:
            if isinstance(node, ast.Import):
                pending.extend(alias.name.split(".")[0] for alias in node.names)
            if isinstance(node, ast.ImportFrom) and node.module:
                pending.append(node.module.split(".")[0])
    return sorted(found)


def worker_imports():
    code = """
import sys
from pathlib import Path
import sb2005_worker
directory = Path.cwd()
for module in sys.modules.copy().values():
    if getattr(module, "__file__", None):
        path = Path(module.__file__).resolve()
        if path.is_relative_to(directory):
            print(path.name)
"""
    listing = subprocess.check_output([sys.executable, "-B", "-c", code], cwd=ROOT / "scripts",
                                      text=True, timeout=30)
    return [ROOT / "scripts" / name for name in sorted(set(listing.splitlines()))]


def copy_book(spec, source, target):
    verify(spec["raw"], source)
    shutil.copyfile(source, target)
    return {**spec, "raw": verify(spec["raw"], target)}


def freeze():
    begin("STAGE1")
    assert not FREEZE.exists() and read(OUT / "STAGE0.json")["status"] == "PASS"
    builds = rebuild()
    checkpoint("STAGE0_EXACT_BUILDS", "PASS", **builds)
    archived_a = read(SJ / "FREEZE.json")
    archived_b = read(DR / "FREEZE.json")
    books = WORK / "books"
    books.mkdir(exist_ok=True)
    a_specs = {}
    for tag in A_BOOKS.values():
        spec = archived_a["books"][tag]
        a_specs[tag] = copy_book(spec, LANE1 / spec["raw"]["path"], books / f'pg{spec["id"]}.txt')
    b_specs = {}
    for tag in sorted(set(B_BOOKS.values())):
        spec = archived_b["books"][tag]
        name = f'pg{spec["id"]}.txt'
        b_specs[tag] = copy_book(spec, DR / "generated/books" / name, books / name)
    draft = read(WORK / "protocol-draft.json")
    root_seed = draft["seed_root"] if draft else secrets.token_hex(16)
    worker_sources = worker_imports()
    controller_sources = source_closure(("pn2020_run", "pn2020_runtime", "pn2020_sheets"))
    source_paths = sorted(set(worker_sources + controller_sources + [
        ROOT / "scripts" / name for name in
        ("jl1966_limit.c", "sh1723_limit.c", "dr2012_v1.cpp", "eg1279_generator.py")
    ]))
    stage_0 = pin(OUT / "STAGE0.json")
    plan = dict(
        step=2020, scope="Synthetic Separator practice sheets only",
        intake=stage_0, builds=builds, source=[pin(path) for path in source_paths],
        baseline_freezes=[pin(SB / "FREEZE.json"), pin(SJ / "FREEZE.json"), pin(DR / "FREEZE.json")],
        worker_sources=[pin(path) for path in worker_sources],
        seed_root=root_seed, order=ORDER, plants=TAGS, controls=CONTROLS,
        framing=dict(lengths=LENGTHS, cells=CELLS, bodies=9, reader_count=27, deck_cards=83,
                     zero_doubles=True),
        awake=dict(hard_seconds=12600, closeout_seconds=150, workers=2, threads_per_worker=1),
        A=dict(reader="js2005-v1", move_size=16, cpu_seconds=1800, pattern_cells_per_body=30,
               frame=archived_a["frame"], previous_draws=pin(A_PRIOR), books=a_specs, assignments=A_BOOKS,
               seeds={tag: f'{derive(root_seed, "A/plant/" + tag):032x}' for tag in TAGS},
               generator="Step 1999 middle-half practice tree, RNG and m=16 key sampler. "
                         "Keep original proposed move first, then derive move-only retries until "
                         "universally zero doubles. Source retries only for duplicate windows. "
                         "Both retry caps are 1,000. No solver-dependent filtering.",
               controls="Step 1999 W4 with same reset, readers and plaintext, rejecting proposals "
                        "until zero observed doubles (1,000 draws max). Shuffle from the Finnish "
                        "parent preserves all first 30 glyphs per body, exact counts, fork tree "
                        "and adjacent-pair counts.",
               supplied=["nine glyph bodies", "30 equality cells per body with a reserved space token",
                         "family size 16 and reader count 27"],
               naming="One global crib-anchored bijection, maximum agreement among unnamed letters, "
                      "as in step 1999. Report the anonymous reader outcome under this gauge.",
               selection="The first full replaying key from the frozen worker."),
        B=dict(reader="co2012-v1", size_draw_range=[22, 35], solver_range=[2, 35], cpu_seconds=1200,
               frame=pin(ROOT / GEOMETRY), previous_draws=pin(B_PRIOR), books=b_specs, assignments=B_BOOKS,
               plant_labels={tag: f"2026-11-28/noita-eye-practice/step-2020/{root_seed}/B/{tag}" for tag in TAGS},
               size_seed=derive(root_seed, "B/sizes"),
               size_law="Uniform ordered draws from 22..35 for all four sheets, reject the tuple "
                        "unless at least one size is 30 or greater. No other size filtering.",
               worker_seeds={tag: derive(root_seed, "B/worker/" + tag) for tag in ORDER},
               control_seeds={tag: derive(root_seed, "B/control/" + tag) for tag in CONTROLS},
               generator="Step 2012 Sheets, normalized middle half, copied windows, duplicate-source "
                         "filter and independent deck, advance, reader and universal-zero-double move draws.",
               controls="Step 2012 matched W4 from EN1 and matched glyph shuffle from FI1. "
                        "Both preserve deck, advance, opening tree, per-body counts and zero doubles. "
                        "W4 shares the bank and uses exact-count completion.",
               supplied=["nine glyph bodies", "starting deck", "advance", "both frozen language models",
                         "standard search seed, CPU cap and awake deadline", "zero crib cells"],
               selection="Highest native n-gram score among the emitted legal full keys.",
               size_equivalence="Require the same moved-site count as the planted move. Coordinate "
                                "conjugation preserves this count, as in the step 2012 development grade."),
        verdict=dict(minimum_reads=3, maximum_legal_control_keys=0, correct_minimum=1007,
                     certification="Both texts encrypt to identical glyphs under their legal keys. "
                                   "Check all nine bodies using independent coordinate and physical replay. "
                                   "List every difference. Cap with no key is a gate miss, and is unresolved "
                                   "for exclusion. A control passes if it yields zero legal keys."),
        vault="Only after the freeze commit is reachable from origin/main may sheets be generated. "
              "The evaluator keeps answers in process memory. Workers get opaque packets in a "
              "task-local solver area with no answer artifacts. Hash and seal every terminal "
              "case before persisting or grading any answer. A restarted controller may regenerate "
              "memorized answers from the frozen seeds after verifying packet commitments, and "
              "may finish unlaunched cases. Completed and interrupted launched calls are never "
              "retried. Seal an interrupted panel as incomplete.",
        optional=dict(condition="A passed and at least 2,400 hard-awake seconds remain",
                      pattern_cells_per_body=27, cpu_seconds=1800,
                      cases="Same Panel A sheets and both controls, crop their packets and recanonicalize.",
                      grade="Development information only."),
        order_of_panels=["B", "A", "A27 if eligible"],
    )
    write(FREEZE, plan)
    checkpoint("STAGE1", "FROZEN_AWAITING_PUSH", protocol=pin(FREEZE), source_count=len(source_paths))


def frozen():
    relative = str(FREEZE.relative_to(ROOT))
    expected = FREEZE.read_bytes()
    assert git("show", f"HEAD:{relative}") == expected, "Freeze missing from local HEAD"
    assert git("show", f"origin/main:{relative}") == expected, "Freeze push is required before drawing"
    commit = git("log", "origin/main", "-1", "--format=%H", "--", relative).decode().strip()
    plan = read(FREEZE)
    for item in [
        *plan["source"], *plan["baseline_freezes"], plan["intake"], *plan["builds"]["binaries"].values(),
        *plan["builds"]["models"], plan["builds"]["backend"], plan["A"]["frame"],
        plan["B"]["frame"], plan["A"]["previous_draws"], plan["B"]["previous_draws"],
        *(spec["raw"] for panel in ("A", "B") for spec in plan[panel]["books"].values()),
    ]:
        verify(item)
    directory = WORKER_ROOT / "scripts"
    directory.mkdir(parents=True, exist_ok=True)
    for item in plan["worker_sources"]:
        source = ROOT / item["path"]
        target = directory / source.name
        if not target.exists():
            shutil.copyfile(source, target)
        verify(item, target)
    return plan, commit


def zeros(glyphs):
    return [sum(a == b for a, b in pairwise(row)) for row in glyphs]


def layout(glyphs, opening):
    assert list(map(len, glyphs)) == LENGTHS
    assert prefix_lengths(glyphs) == opening
    assert zeros(glyphs) == [0] * 9


def unseen_fragments(middle, offsets, seen):
    fragments = {sha256(bytes(middle[offset:offset + max(LENGTHS)])).hexdigest() for offset in offsets}
    return len(fragments) == len(offsets) and seen.isdisjoint(fragments)


def build_a(plan):
    spec = plan["A"]
    lengths, opening, recipe, corpora = prepared_source(spec)
    assert lengths == LENGTHS
    prior = read(ROOT / spec["previous_draws"]["path"])["draws"]
    plants, cases = {}, {}
    for tag in TAGS:
        check()
        edition, seed = spec["assignments"][tag], spec["seeds"][tag]
        subs = {name: subseed(seed, name) for name in ("source", "bank", "move", "W4", "shuffle")}
        book = corpora[edition]
        seen = {sha256(bytes(book[offset:offset + max(LENGTHS)])).hexdigest()
                for offset in prior[edition]["source_offsets"]}
        for source_retry in range(1000):
            proposal = subs["source"] if not source_retry else subseed(seed, f"source/{source_retry}")
            plain, offsets = recipe["tree_source"](book, proposal, "P")
            if unseen_fragments(book, offsets, seen):
                break
        else:
            raise RuntimeError("Step 1999 source draw duplicate cap")
        for move_retry in range(1000):
            proposal = subs["move"] if not move_retry else subseed(seed, f"move/{move_retry}")
            deck, moves, bank = separator_key(subs["bank"], proposal, 16)
            if universal_no_double(moves[SPACE], SPACE, bank):
                break
        else:
            raise RuntimeError("Step 1999 zero-double move draw cap")
        glyphs = encode(bank, deck, moves, plain)
        layout(glyphs, opening)
        assert all(prev["plaintext"] != plain for prev in plants.values())
        replay(make_key(deck, 1, bank, moves[SPACE]), plain, glyphs)
        answer = dict(q=deck, sites=bank, separator_row=moves[SPACE], plaintext=plain)
        plants[tag] = answer
        cases[tag] = dict(role="plant", glyphs=glyphs, answer=answer, subs=subs,
                          source=dict(book=spec["books"][edition]["id"], offsets=offsets,
                                      source_rejections=source_retry, move_rejections=move_retry))
    parent = cases["EN1"]
    truth = parent["answer"]
    for w4_retry in range(1000):
        check()
        proposal = parent["subs"]["W4"] if not w4_retry else subseed(spec["seeds"]["EN1"], f"W4/{w4_retry}")
        _, moves, bank = archived_key("W4", parent["subs"]["bank"], proposal)
        assert bank == truth["sites"]
        glyphs = encode(bank, truth["q"], moves, truth["plaintext"])
        if not any(zeros(glyphs)):
            break
    else:
        raise RuntimeError("Step 1999 W4 zero-double draw cap")
    layout(glyphs, opening)
    cases["EN1-W4"] = dict(role="W4", glyphs=glyphs, answer=truth,
                           control=dict(generator_rows=moves, rejections=w4_retry))
    parent = cases["FI1"]
    fixed = [(i, j) for i in range(9) for j in range(30)]
    glyphs, attempts = shuffle_match(parent["glyphs"], fixed, opening, parent["subs"]["shuffle"])
    layout(glyphs, opening)
    assert all(row[:30] == prev[:30] for row, prev in zip(glyphs, parent["glyphs"], strict=True))
    cases["FI1-shuffle"] = dict(role="shuffle", glyphs=glyphs, answer=parent["answer"],
                               control=dict(attempts=attempts, locked_opening_cells=270))
    return cases


def a_packet(case, depth):
    crib, _ = pattern([row[:depth] for row in case["answer"]["plaintext"]], SPACE)
    return dict(n=N, width=16, reader_count=27, ciphertext=case["glyphs"], pattern=crib)


def build_b(plan):
    spec = plan["B"]
    frame = read(ROOT / spec["frame"]["path"])["geometry"]["frame"]
    factory = Sheets(frame, ())
    for tag in TAGS:
        row = read(ROOT / spec["previous_draws"]["path"])["rows"][tag.lower()]["source"]
        book = spec["books"][spec["assignments"][tag]]
        middle = corpus(ROOT / book["raw"]["path"], book["normalized_sha256"])
        for offset in row["offsets"]:
            factory.known_fragments.add(sha256(bytes(middle[offset:offset + factory.width])).hexdigest())
    rng = Random(spec["size_seed"])
    for attempt in range(1000):
        sizes = [rng.randint(*spec["size_draw_range"]) for _ in TAGS]
        if max(sizes) >= 30:
            break
    else:
        raise RuntimeError("Conditioned move-size tuple draw cap")
    cases = {}
    for tag, size in zip(TAGS, sizes, strict=True):
        book = spec["books"][spec["assignments"][tag]]
        cases[tag] = draw(factory, book, ROOT / book["raw"]["path"],
                          spec["plant_labels"][tag], size, check)
        assert legal(cases[tag]["key"])
        cases[tag]["source"]["size_tuple_rejections"] = attempt
    cases["EN1-W4"] = w4_control(cases["EN1"], spec["control_seeds"]["EN1-W4"], check)
    cases["FI1-shuffle"] = shuffle_control(cases["FI1"], spec["control_seeds"]["FI1-shuffle"])
    for case in cases.values():
        layout(case["glyphs"], factory.forks)
    return cases
