"""Recreate the opened formula and draw deck-size-parametrized practice plants."""
from dataclasses import asdict, replace
import ast
from collections import Counter
from pathlib import Path
import random
from random import Random
import re
import shutil
from sys import executable
import unicodedata

from dt1568_runtime import CAP, OUT, PYTHON, ROOT, SIZES, STAGE0_BUDGET, WORK
from dt1568_runtime import awake, checkpoint, child, require_success, start
from cl1466_engine import LayoutCase, load_case
from cr1413_common import definitions, opening, recipe
from cr1558_rules import direct_supports
from cs1464_engine import prefix_packet
from ds1484_packets import decrypt, encrypt, graph, legal_row, replay
from lb1394_common import load, verify_pin
from nm1399_run import physical
from sc1409_replay_io import pin, read, text_hash, verify, write

GEOMETRY = Path("results/eyegeom_1279_20261110/EYE_GEOMETRY.json")
CONTRACT = Path("results/editcells_1267_20261110/REPAIRED_CONTRACT.json")
OPENED = Path("results/easyplant360_1561_20261121/STAGE0_INVENTORY.json")
ENGINE = Path("results/blindgate360_1565_20261121")
REFERENCE = Path("results/untiedgate330_1560_20261121/STAGE0.json")
ROOT_SOURCE = Path("scripts/mb1405_decode.cpp")
WORKER = ROOT / "scripts/dt1568_worker.py"
LANGUAGES = ("en", "fi")
MODES = ("full", "7_8")

# Use only the frozen generator functions. Importing their historical entry
# points would reset the temporary-directory environment for another task.
VOTE = ROOT / "results/readvote_1454_20261119/PROTOCOL.json"
definitions(ROOT / "scripts/cr1413_prepare.py", {"source_corpus", "matched_null"}, globals())
definitions(ROOT / "scripts/lf1458_family.py", {"make_context"}, globals())
framing = {"FRACTIONS": {"7_8": (7, 8)}}
definitions(ROOT / "scripts/cr1413_common.py", {"prefix_lengths"}, framing)


def relpin(path):
    path = Path(path)
    return pin(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path)


def early_child(label, cap, command):
    end = start() + STAGE0_BUDGET
    cap = min(cap, end - awake() - 1)
    if cap <= 0:
        raise TimeoutError(f"Stage 0 has no awake time left for {label}")
    timing = child(label, cap, command, stage_deadline=end)
    require_success(timing)
    return timing


def verified_copy(spec, source, target):
    shutil.copyfile(verify(dict(spec, path=str(source)))["path"], target)
    return verify(dict(spec, path=str(target)))


def frozen_inputs():
    import pysolvers

    engine_protocol = read(ENGINE / "PROTOCOL.json")
    config = read(verify(engine_protocol["pins"])["path"])
    engine = verify(dict(engine_protocol["engine"], path="scripts/bg1565_worker.py"))
    frozen = [verify(row) for row in config["frozen"]]
    exported = {Path(row["path"]).name: row for row in config["solver_export"]
                if "/scripts/" in row["path"]}
    for receipt in [engine, *frozen]:
        name = Path(receipt["path"]).name
        if name in exported:
            assert receipt["sha256"] == exported[name]["sha256"], name
    assert any(Path(row["path"]).resolve() == Path(executable).resolve() for row in frozen)
    assert any(Path(row["path"]).resolve() == Path(pysolvers.__file__).resolve() for row in frozen)
    assert config["seed"] == engine_protocol["arm"]["seed"] == 1409
    assets = {}
    for row in config["assets"]:
        name = Path(row["path"]).name
        assets[name] = verified_copy(row, ROOT / "generated/cg1551/solver/assets" / name,
                                    WORK / "assets" / name)
    exporter = verify(dict(config["exporter"], path="generated/cg1551/root_export"))
    return dict(protocol=pin(ENGINE / "PROTOCOL.json"), record=engine_protocol["pins"],
                engine=engine, frozen=frozen, assets=assets, exporter=exporter)


def inputs_at(label):
    base = WORK / "inputs"
    return dict(packet=base / f"{label}.json", prefix=base / f"{label}.prefix.txt",
                root=base / f"{label}.root.json")


def write_case(case, path):
    row = asdict(case)
    for field in ("names", "moves"):
        row[field] = list(row[field].items())
    write(path, row)
    assert load_case(path) == case


def audit_root(root, case, key):
    n, a = case.n, case.a
    states, edges, _ = graph(case.packet())
    decks = [key["q"]]
    for parent, target, letter in edges:
        assert target == len(decks)
        decks.append([decks[parent][(old + 1) % n] for old in key["T"][letter]])
    assignment = [(old + 1) % n for row in key["T"] for old in row]
    assignment.extend(card for row in decks for card in row)
    masks = root["root_domains"]
    assert root["status"] == "ROOT_COMPLETE" and root["root_consistent"]
    assert len(masks) == len(assignment) == (states + a) * n
    assert all(0 < mask < 1 << n and mask & (1 << value)
               for mask, value in zip(masks, assignment, strict=True))
    return dict(states=states, masks=len(masks), highest_mask_bit=max(m.bit_length() for m in masks))


def wide_exporter():
    source = ROOT_SOURCE.read_text()
    original = "for(int p=0;p<a+1;++p)for(int r=0;r<n;++r)"
    replacement = "for(int p=0;p<a+states;++p)for(int r=0;r<n;++r)"
    assert source.count(original) == 1
    source = source.replace(original, replacement)
    expected = read("results/satmove83_1408_20261118/STAGE1.json")["generated_source"]
    old = WORK / "archive/root_export_1408.cpp"
    old.write_text(source)
    verify(dict(expected, path=str(old)))
    legacy = "readers[x]=(n==83&&a==27)?3*x:n*x/a;"
    assert source.count(legacy) == 1
    cpp = WORK / "archive/root_export_floor.cpp"
    cpp.write_text(source.replace(legacy, "readers[x]=n*x/a;"))
    binary = WORK / "archive/root_export_floor"
    timing = early_child("root-build", 120, ["clang++", "-O3", "-std=c++17",
                          "-Wno-deprecated-declarations", "-I", "scripts", cpp, "-o", binary])
    return dict(stock_source=relpin(old), floor_source=relpin(cpp), binary=relpin(binary), timing=timing)


def archived_formula():
    reference = read(REFERENCE)
    files = {}
    for field in ("packet", "root"):
        row = reference["pilot"][field]
        local = ROOT / row["path"]
        if not local.is_file():
            local = ROOT.with_name("NoitaEyePuzzle") / row["path"]
        files[field] = verified_copy(row, local, WORK / "archive" / Path(row["path"]).name)
    output = WORK / "outputs/archive.json"
    timing = early_child("archive", 180, [PYTHON, "-B", WORKER, "archive",
                                         files["packet"]["path"], files["root"]["path"], output])
    formulas = read(output)
    assert formulas["frozen"] == formulas["wide"] == reference["check"]["formula"]
    return dict(reference=pin(REFERENCE), copied_inputs=files, formula=formulas["frozen"],
                both_mask_paths_match=True, timing=timing)


def wrong_row(case, text, key, ring, seed):
    readers, cards = case.readers, case.n
    common = sorted(set.intersection(*(set(row) for row in text)) - {0})
    assert common
    for attempt in range(32):
        donor, _ = ring["keygen"](seed + attempt, cards)
        for letter in common:
            alternative = donor["T"][letter]
            if alternative == key["T"][letter]:
                continue
            assert legal_row(alternative, letter, readers, cards)
            moves = key["T"].copy()
            moves[letter] = alternative
            changed = encrypt(text, key["q"], moves, readers)
            differences = [sum(a != b for a, b in zip(before, after, strict=True))
                           for before, after in zip(case.ciphertext, changed, strict=True)]
            if all(differences):
                return dict(letter=letter, donor_seed=seed + attempt, changed_per_message=differences,
                            legal_row=True)
    raise AssertionError("No legal one-row negative control changed all nine messages")


def draw(cards, language, corpus, geometry, branches, assets):
    lang = LANGUAGES.index(language)
    base = 1568000000 + cards * 1000 + lang * 100
    seeds = {name: base + j for j, name in enumerate(("text", "key", "branch", "shuffle", "wrong"))}
    branch = Random(seeds["branch"]).randrange(len(branches))
    edits = branches[branch]
    layout = geometry["S3"]
    holes = set(map(tuple, edits))
    retained = [pair for pair in direct_supports(layout["windows"]) if not holes.intersection(pair)]
    env = recipe()
    env["geometry"] = lambda: dict(geometry, S3=dict(layout, edit_cells=edits,
                                                     retained_copy_equalities=retained))
    text, provenance = env["source"](corpus, seeds["text"], "P")
    readers = [cards * x // 27 for x in range(27)]
    ring = make_context(readers)
    key, retries = ring["keygen"](seeds["key"], cards)
    key["plaintext"] = text
    ciphertext = ring["encrypt"](text, key, cards)
    assert ciphertext == encrypt(text, key["q"], key["T"], readers)
    assert decrypt(ciphertext, key["q"], key["T"], readers, [[None] * len(row) for row in text]) == text
    assert opening(ciphertext, geometry["opening_pairs"], env["lcp"])
    assert all(x != y for row in ciphertext for x, y in zip(row, row[1:]))
    case = LayoutCase(cards, 27, {}, {0: list(range(cards))}, ciphertext, text,
                      assets[f"lm_{language}.bin"]["path"], assets[f"S_{language}.bin"]["path"], readers)
    assert len(replay(case.packet(), key)) == 1027
    physical(case.packet(), key, text, case.names, case.moves)
    return case, key, dict(seeds=seeds, rejected_rows=sum(retries) - len(retries),
                           branch=branch, geometry_edits=edits, provenance=provenance,
                           readers=readers, exact_messages=9, plaintext_sha256=text_hash(text),
                           ciphertext_sha256=text_hash(ciphertext),
                           one_row=wrong_row(case, text, key, ring, seeds["wrong"]))


def stage0():
    checkpoint("STAGE0_START", status="RUNNING")
    pins = frozen_inputs()
    archive = archived_formula()
    toy_path = WORK / "outputs/toy.json"
    toy_timing = early_child("toy", 90, [PYTHON, "-B", WORKER, "toy", toy_path])
    wide = wide_exporter()
    geometry, contract = read(GEOMETRY), read(CONTRACT)["selections"]["S3"]
    branches = contract["optimal_edit_sets"]
    assert contract["enumeration_status"] == "COMPLETE" and len(branches) == 940
    windows = geometry["S3"]["windows"]
    assert len(windows) == 18
    assert [{field: row[field] for field in ("id", "i", "s", "j", "t", "n")}
            for row in windows] == contract["original_windows"]
    assert contract["background"] == geometry["S3"]["fixed_background"]
    open_works = {row["language"]: row["book"] for row in read(OPENED)["plants"]
                  if row["cohort"] == "1554" and row["tag"] in {"en0", "fi0"}}
    corpora = {language: source_corpus(book) for language, book in open_works.items()}
    books = {lang: {name: book[name] for name in ("id", "title", "author", "body")}
             for lang, book in open_works.items()}
    cuts = framing["prefix_lengths"](geometry["lengths"], "7_8")
    assert sum(cuts) == 899
    plants = {}
    for cards in SIZES:
        exporter = ROOT / (wide["binary"]["path"] if cards == 83 else pins["exporter"]["path"])
        for lang in LANGUAGES:
            label = f"{cards}-{lang}"
            case, key, record = draw(cards, lang, corpora[lang], geometry, branches, pins["assets"])
            answer = WORK / "answers" / f"{label}.json"
            write(answer, key)
            modes = {}
            for mode in MODES:
                if mode == "full":
                    framed = case
                else:
                    crib = [row[:cut] + [None] * (len(row) - cut)
                            for row, cut in zip(case.crib, cuts, strict=True)]
                    framed = replace(case, crib=crib)
                paths = inputs_at(f"{label}-{mode}")
                write_case(framed, paths["packet"])
                prefix_packet(framed, paths["prefix"], 90)
                timing = early_child(f"root-{label}-{mode}", 90, [exporter, paths["prefix"], paths["root"], "root"])
                audit = audit_root(read(paths["root"]), framed, key)
                modes[mode] = dict(files={k: relpin(p) for k, p in paths.items()}, root_check=audit,
                                   root_timing=timing, known=sum(x is not None for row in framed.crib for x in row))
            plants[label] = dict(record, answer=relpin(answer), modes=modes)
    checkpoint("STAGE0", status="PASS", frozen=pins, archived_formula=archive,
               toy=dict(read(toy_path), timing=toy_timing), floor_exporter=wide,
               geometry=pin(GEOMETRY), geometry_contract=pin(CONTRACT), source_inventory=pin(OPENED),
               floor_reader_formula="floor(n*x/27)", copy_ties=0, books=books,
               partial_prefixes=cuts, plants=plants, search_runs=0)
