"""Stage read-only practice packets, reproduce first choices and export the pilot."""

import ast
import collections
from collections import Counter
from pathlib import Path
import random
import re
import shutil
import sys
import unicodedata

from cl1466_checks import toy_root
from cl1466_engine import LayoutCase
from ds1484_packets import encrypt
from ft1578_runtime import ROOT, awake, pin, read, verify, write
from nm1399_run import physical
from rr1702_solver import order_rows, used_rows
import wt1694_solver as archived

WORK = ROOT / "generated/rowrepair57_1702"
OUT = ROOT / "results/rowrepair57_1702_20261123"
LONG = ROOT / "generated/wholetextlong_1700/inputs"
LANE1 = ROOT.with_name("NoitaEyePuzzle") / "generated/wholetext57_1694"
ARCHIVE = ROOT / "results/wholetext57_1694_20261123"
RECENT = ROOT / "results/wholetextlong_1700_20261123"
HISTORY = ROOT / "results/fulltextlong_1578_20261122"
GEOMETRY = ROOT / "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"
BOOK = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
CASES = ("43-en-full", "57-fi-full", "57-fi-null", "57-en-full")
PLANTS = ("43-en-full", "57-fi-full", "57-en-full", "83-fi-full")
FRESH = "57-fi-pilot"
PILOTS = ((FRESH, 2, 170211), ("43-en-full", 2, 170212),
          (FRESH, 3, 170213), ("43-en-full", 3, 170214))
SEEDS = dict(text=1702057, key=1702058, donor_offset=10000)


def workfile(label, suffix):
    return WORK / f"rr1702_{label}.{suffix}"


def options(label):
    return [workfile(label, suffix) for suffix in ("packet.json", "root.json", "first.json", "order.json")]


def old_cores(label):
    path = ARCHIVE / f"SEAL_{label}_ranked.json"
    counts = Counter()
    if path.is_file():
        snapshot = read(path)
        for row in snapshot["snapshot"]["rounds"]:
            if row["status"] == "UNSAT":
                counts.update(set(row["rows_widened"]) | set(row["pins_dropped"]))
    return counts


def track_asset(source, name, spec):
    destination = WORK / f"rr1702_{name}"
    verify(spec, source)
    shutil.copyfile(source, destination)
    return verify(spec, destination)


def stage():
    archive = read(ARCHIVE / "FREEZE.json")
    long = read(RECENT / "FREEZE.json")
    frozen = {Path(row["path"]): row for row in long["assets"]}
    archived_files = archive["inputs"]["units"]
    assets = {}
    for label in (*CASES, "83-fi-full"):
        for field, suffix in (("packet", "packet.json"), ("root", "root.json")):
            archive_name = f"{label}{'.root' if field == 'root' else ''}.json"
            source = (HISTORY / "generated/inputs" if label[:2] == "83" else LONG / "inputs") / archive_name
            assets[f"{label}/{field}"] = track_asset(source, f"{label}.{suffix}", archived_files[label][field])
        if label in CASES[:-1]:
            name = f"{label}.soft.npz"
            source = LONG / "run" / name
            spec = frozen[source.relative_to(ROOT)]
            verify(spec, LANE1 / "run" / name)
            assets[f"{label}/soft"] = track_asset(source, name, spec)
    assets["ranker"] = track_asset(LONG / "rank.dylib", "rank.dylib", archive["native_rank"])
    sources = {}
    for spec in long["sources"]:
        source = ROOT / spec["path"]
        if source.is_relative_to(LONG / "scripts"):
            mirror = ROOT / "scripts" / source.name
            sources[mirror.name] = verify(spec, mirror)
    for name in ("wt1694_solver.py", "rx1254_soft.py", "nh1266_soft.py", "ck1571_worker.py",
                 "ck1571_transport.py", "kn25_1493_eager.py", "w4r1482_paths.py", "dt1568_paths.py"):
        copy = LONG / "scripts" / name
        spec = pin(copy)
        sources[name] = verify(spec, ROOT / "scripts" / name)
    return dict(assets=assets, formula_sources=sources)


def known_key(label):
    path = ((HISTORY / "generated/inputs" if label[:2] == "83" else LONG)
            / "evaluator" / f"{label}.json")
    spec = read(ARCHIVE / "FREEZE.json")["inputs"]["units"][label]["answer"]
    verify(spec, path)
    case = archived.stock.load_case(workfile(label, "packet.json"))
    key = read(path)
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    return key


def round_trips(destination):
    counts = {}
    for name in PLANTS:
        key = known_key(name)
        counts[name] = dict(messages=len(key["plaintext"]), letters=sum(map(len, key["plaintext"])),
                            forward=True, backward=True)
    write(destination, counts)


def first_choice(label):
    import numpy as np

    packet, _, first, order = options(label)
    soft = workfile(label, "soft.npz")
    archived.BINARY = WORK / "rr1702_rank.dylib"
    meta = None
    allowed = [packet, soft, first, order, *(x.with_suffix(".json.tmp") for x in (first, order))]
    seal = ARCHIVE / f"SEAL_{label}_ranked.json"
    if seal.exists():
        allowed.append(seal)
    archived.limit_search_reads(allowed)
    case = archived.stock.load_case(packet)
    before = awake()
    if not soft.exists():
        meta = archived.smooth(case, soft)
    with np.load(soft, allow_pickle=False) as values:
        ranks, menus = archived.NativeRanking().rows(case, values["moves"])
        q = values["q"].tolist()
    choices = [ranking[:2] for ranking in ranks]
    guess = dict(q=q, T=[row[0] for row in choices])
    write(first, dict(guess=guess, rankings=choices, smoother=meta, menu_sizes=menus,
                      preparation_seconds=awake() - before))
    write(order, order_rows(case, guess, old_cores(label)))


def specifications(file, names, scope):
    path = ROOT / "scripts" / file
    nodes = [node for node in ast.parse(path.read_text()).body if getattr(node, "name", None) in names]
    assert {node.name for node in nodes} == names
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), scope)


def pilot_plant():
    geometry = read(GEOMETRY)
    scope = dict(collections=collections, random=random, L=geometry["lengths"], A=27,
                 NODES=geometry["opening_tree"], PAIRS=geometry["opening_pairs"], geometry=lambda: geometry)
    specifications("eg1279_common.py", {"Union", "partition"}, scope)
    specifications("eg1279_priors.py", {"lcp"}, scope)
    specifications("eg1279_generator.py", {"source", "tree_source"}, scope)
    manifest = read(BOOK.with_name("kalevala_manifest.json"))[0]
    source_pin = verify(dict(bytes=manifest["size_bytes"], sha256=manifest["sha256"]), BOOK)
    body = BOOK.read_text(encoding="utf-8-sig")
    start = re.search(r"\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*", body, flags=re.I)
    end = re.search(r"\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK", body, flags=re.I)
    assert start and end and start.end() < end.start()
    body = unicodedata.normalize("NFKD", body[start.end():end.start()].lower())
    body = re.sub("[^a-z]+", " ", "".join(c for c in body if not unicodedata.combining(c))).strip()
    assert len(body) > 5000
    text, _ = scope["source"]([26 if c == " " else ord(c) - 97 for c in body], SEEDS["text"], "P")
    n, a = 57, 27
    readers = [n * x // a for x in range(a)]
    key = generate_key(n, readers, SEEDS["key"])
    key["plaintext"] = text
    cipher = encrypt(text, key["q"], key["T"], readers)
    case = LayoutCase(n, a, {}, {0: list(range(n))}, cipher, text, "-", "-", readers)
    physical(case.packet(), key, text, case.names, case.moves)
    assert all(scope["lcp"](cipher[i], cipher[j]) == depth for i, j, depth in scope["PAIRS"])
    packet, root, _, _ = options(FRESH)
    write(packet, dict(vars(case), names=[], moves=[[0, case.moves[0]]]))
    write(root, toy_root(case))
    answer = workfile(FRESH, "evaluator.json")
    write(answer, key)
    answer.chmod(0o600)
    write(workfile(FRESH, "provenance.json"),
          dict(public_book=manifest["catalogue"], source_pin=source_pin, seeds=SEEDS,
               plant=dict(packet=pin(packet), root=pin(root), answer=pin(answer)),
               messages=9, letters=1027, roundtrip=True))


def generate_key(n, readers, seed):
    context = dict(random=random, readers=lambda n, a: readers)
    specifications("tq1283_common.py", {"inverse", "defect", "legal", "keygen"}, context)
    return context["keygen"](seed, n)[0]


def pilot_inputs():
    fresh_key = read(workfile(FRESH, "evaluator.json"))
    english_key = known_key("43-en-full")
    receipt = []
    for label, k, seed in PILOTS:
        truth = fresh_key if label == FRESH else english_key
        packet, root, first, _ = options(label)
        case = archived.stock.load_case(packet)
        rng = random.Random(seed)
        changed = sorted(rng.sample(used_rows(case), k))
        rows = truth["T"].copy()
        for x in changed:
            for offset in range(32):
                donor = generate_key(case.n, case.readers,
                                     SEEDS["donor_offset"] + seed * 1000 + 32 * x + offset)
                trial = truth["T"].copy()
                trial[x] = donor["T"][x]
                if encrypt(case.crib, truth["q"], trial, case.readers) != case.ciphertext:
                    rows[x] = trial[x]
                    break
            else:
                raise ValueError("No independently detectable donor row")
        label_run = f"{label}-k{k}"
        guess = dict(q=truth["q"], T=rows)
        ranks = [[row, *[alt for alt in choices if alt != row][:1]]
                 for row, choices in zip(rows, read(first)["rankings"], strict=True)]
        proposal = workfile(label_run, "first.json")
        order = workfile(label_run, "order.json")
        write(proposal, dict(guess=guess, rankings=ranks))
        write(order, order_rows(case, guess, old_cores(label)))
        evaluator = workfile(label_run, "evaluator.json")
        write(evaluator, dict(changed_rows=changed, k=k, seed=seed))
        evaluator.chmod(0o600)
        # The order uses only the public packet, start and historical core counts.
        receipt.append(dict(label=label_run, packet=pin(packet), root=pin(root),
                            start=pin(proposal), order=pin(order), evaluator=pin(evaluator)))
    write(workfile("pilot", "assets.json"), receipt)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "stage":
        write(Path(args[0]), stage())
    elif action == "roundtrip":
        round_trips(Path(args[0]))
    elif action == "first":
        first_choice(args[0])
    elif action == "plant":
        pilot_plant()
    elif action == "pilot":
        pilot_inputs()
    else:
        raise ValueError(action)
