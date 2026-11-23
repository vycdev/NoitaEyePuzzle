"""Stage frozen practice inputs and prepare the separate synthetic evaluator."""

import collections
from collections import Counter
from pathlib import Path
import random
import re
import shutil
import sys
import unicodedata

import numpy as np

from ch1704_native import NativeRoot, WORK
from cl1466_engine import LayoutCase
from ds1484_packets import encrypt, graph
from ft1578_runtime import ROOT, pin, read, verify, write
from nm1399_run import physical
from rr1702_inputs import GEOMETRY, generate_key, specifications
from rr1702_solver import prefixes, used_rows
import wt1694_solver as smoother

OLD = ROOT / "generated/rowrepair57_1702"
OLD_RECEIPTS = ROOT / "results/rowrepair57_1702_20261123"
LONG = ROOT / "generated/wholetextlong_1700/inputs"
HISTORY = ROOT / "results/fulltextlong_1578_20261122"
ARCHIVE = ROOT / "results/wholetext57_1694_20261123"
LADDER = ROOT / "results/decktext83_1568_20261121/STAGE0.json"
BOOK = WORK / "ch1704_pg10481.txt"
BOOK_URL = "https://raw.githubusercontent.com/GITenberg/Rautatie_10481/master/10481-8.txt"
BOOK_CATALOGUE = "https://www.gutenberg.org/ebooks/10481"
RANKER = WORK / "ch1704_rank.dylib"
FRESH = "57-fi-pilot"
REGRESSION = "43-en-prior-pilot-k2"
MAIN = ("57-fi-full", "57-fi-null", "57-en-full")
REPLAYS = ("43-en-full", *MAIN)
PLANTS = ("43-en-full", "57-fi-full", "57-en-full", "83-fi-full")
PILOTS = (("pilot-k4", 4, 170411), ("pilot-k5", 5, 170412),
          ("pilot-k6a", 6, 170413), ("pilot-k6b", 6, 170414))
SEEDS = dict(text=1704057, key=1704058)
MARGIN_SCALE = 1_000_000


def taskfile(label, suffix):
    return WORK / f"ch1704_{label}.{suffix}"


def options(label):
    return tuple(taskfile(label, suffix) for suffix in ("packet.json", "root.json", "first.json"))


def copy_verified(source, target, spec):
    verify(spec, source)
    shutil.copyfile(source, target)
    return verify(spec, target)


def stage():
    prior = read(OLD_RECEIPTS / "FREEZE.json")
    archives = prior["inputs"]
    spec83 = prior["incoming_83"]
    ranker = read(ARCHIVE / "FREEZE.json")["native_rank"]
    result = {"ranker": copy_verified(OLD / "rr1702_rank.dylib", RANKER, ranker), "cases": {}}
    for label in (*REPLAYS, "83-fi-full"):
        packet, root, _ = options(label)
        specs = spec83 if label == "83-fi-full" else archives[label]
        result["cases"][label] = [copy_verified(OLD / f"rr1702_{label}.{suffix}", path, spec)
                                   for suffix, path, spec in zip(("packet.json", "root.json"),
                                                                 (packet, root), specs[:2], strict=True)]
    reg_first = OLD / "rr1702_43-en-full-k2.first.json"
    old_pilot = read(OLD_RECEIPTS / "PILOT_INPUTS.json")
    spec = next(row["start"] for row in old_pilot["starts"] if row["label"] == "43-en-full-k2")
    result["regression_start"] = copy_verified(reg_first, taskfile(REGRESSION, "archived.json"), spec)
    last = []
    for label in REPLAYS:
        last.append((label, archives[label][2]))
    result["historical_first"] = dict(last)
    return result


def rank(case, soft):
    smoother.BINARY = RANKER
    with np.load(soft, allow_pickle=False) as values:
        moves = values["moves"]
        ranks, menus = smoother.NativeRanking().rows(case, moves)
        margins = []
        for matrix, choices in zip(moves, ranks, strict=True):
            if len(choices) == 1:
                margins.append(0)
                continue
            logs = np.log(np.maximum(matrix, 1e-250))
            positions = np.arange(case.n)
            gap = float(np.sum(logs[positions, choices[0]] - logs[positions, choices[1]]))
            margins.append(round(max(0, gap) * MARGIN_SCALE))
        proposal = dict(guess=dict(q=values["q"].tolist(), T=[rows[0] for rows in ranks]),
                        margins=margins, menu_sizes=menus)
    return proposal, ranks


def hits(case, guess):
    supplied = prefixes(case)
    enc = encrypt([text for text, _ in supplied], guess["q"], guess["T"], case.readers)
    return dict(same=sum(x == y for body, (_, cipher) in zip(enc, supplied, strict=True)
                         for x, y in zip(body, cipher, strict=True)),
                supplied=sum(len(text) for text, _ in supplied))


def first(label, archived=True):
    packet, _, destination = options(label)
    case = smoother.stock.load_case(packet)
    soft = taskfile(label, "soft.npz")
    meta = None
    if archived:
        source = OLD / f"rr1702_{label}.soft.npz"
        shutil.copyfile(source, soft)
        old = OLD / f"rr1702_{label}.first.json"
        verify(read(OLD_RECEIPTS / "FREEZE.json")["inputs"][label][2], old)
        previous = read(old)
    else:
        meta = smoother.smooth(case, soft)
        previous = None
    proposal, ranks = rank(case, soft)
    if previous is not None:
        assert previous["guess"] == proposal["guess"]
        assert previous["rankings"] == [choices[:2] for choices in ranks]
    write(destination, dict(proposal, replay=hits(case, proposal["guess"]), smoothing=meta))
    return proposal, ranks


def evaluator_path(label):
    if label == FRESH:
        return taskfile(label, "evaluator.json")
    if label == "83-fi-full":
        return HISTORY / "generated/inputs/evaluator" / f"{label}.json"
    return LONG / "evaluator" / f"{label}.json"


def read_truth(label, case):
    path = evaluator_path(label)
    if label != FRESH:
        verify(read(ARCHIVE / "FREEZE.json")["inputs"]["units"][label]["answer"], path)
    key = read(path)
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    return key


def audit_domains(case, root, key):
    n = case.n
    masks = root["root_domains"]
    _, edges, _ = graph(case.packet())
    decks = [key["q"]]
    for parent, child, letter in edges:
        assert child == len(decks)
        decks.append([decks[parent][(old + 1) % n] for old in key["T"][letter]])
    supplied = [(old + 1) % n for row in key["T"] for old in row]
    supplied.extend(glyph for deck in decks for glyph in deck)
    assert all(mask & (1 << value) for mask, value in zip(masks, supplied, strict=True))
    return len(masks)


def evaluate_roundtrips():
    rows = {}
    for label in PLANTS:
        packet, root, _ = options(label)
        case = smoother.stock.load_case(packet)
        key = read_truth(label, case)
        mask_count = audit_domains(case, read(root), key)
        rows[label] = dict(messages=len(case.crib), letters=sum(map(len, case.crib)),
                           forward=True, backward=True, masks_allow_key=mask_count)
    return rows


def prepare_archive():
    receipt = stage()
    for label in REPLAYS:
        first(label)
    replay = {label: read(options(label)[2])["replay"] for label in REPLAYS}
    assert [r["same"] for r in replay.values()] == [985, 488, 243, 213]
    assert [r["supplied"] for r in replay.values()] == [1027, 1027, 899, 1027]
    a = read(taskfile(REGRESSION, "archived.json"))
    packet, root, first_path = options("43-en-full")
    case = smoother.stock.load_case(packet)
    dest = options(REGRESSION)[2]
    write(dest, dict(guess=a["guess"], margins=read(first_path)["margins"],
                     replay=hits(case, a["guess"])))
    return dict(receipt, first_choice=replay, regression_inputs=list(map(pin, (packet, root, dest))))


def prepare_pilot():
    sky = read(GEOMETRY)
    scope = dict(collections=collections, random=random, L=sky["lengths"], A=27,
                 NODES=sky["opening_tree"], PAIRS=sky["opening_pairs"], geometry=lambda: sky)
    specifications("eg1279_common.py", {"Union", "partition"}, scope)
    specifications("eg1279_priors.py", {"lcp"}, scope)
    specifications("eg1279_generator.py", {"source", "tree_source"}, scope)
    body = BOOK.read_text(encoding="iso-8859-1")
    start = re.search(r"\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*", body, flags=re.I)
    end = re.search(r"\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*", body, flags=re.I)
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
    packet, root, _ = options(FRESH)
    write(packet, dict(vars(case), names=[], moves=[[0, case.moves[0]]]))
    result = NativeRoot(taskfile(FRESH, "native.base")).propagate(case, key["T"], ())
    assert result and result["status"] == "ROOT_COMPLETE"
    write(root, dict(status="ROOT_COMPLETE", root_domains=result["root_domains"]))
    mask_count = audit_domains(case, result, key)
    truth = evaluator_path(FRESH)
    write(truth, key)
    truth.chmod(0o600)
    return dict(source=pin(BOOK), catalogue=BOOK_CATALOGUE, seeds=SEEDS, masks_allow_key=mask_count,
                known_key_replay=True, files=list(map(pin, (packet, root, truth))))


def make_starts():
    packet, root, _ = options(FRESH)
    case = smoother.stock.load_case(packet)
    proposal, ranks = first(FRESH, archived=False)
    # The answer is read only by this evaluator after the real proposal is saved.
    # The search receives the resulting starts and never sees the mutation list.
    key = read_truth(FRESH, case)
    eligible = {}
    for x in used_rows(case):
        for rank_id, row in enumerate(ranks[x][2:], start=3):
            if row == key["T"][x]:
                continue
            trial = key["T"].copy()
            trial[x] = row
            if encrypt(case.crib, key["q"], trial, case.readers) != case.ciphertext:
                eligible[x] = (rank_id, row)
                break
    starts = []
    evaluator = {}
    signatures = set()
    for label, k, seed in PILOTS:
        rng = random.Random(seed)
        changed = sorted(rng.sample(sorted(eligible), k))
        assert tuple(changed) not in signatures
        signatures.add(tuple(changed))
        damaged = key["T"].copy()
        for x in changed:
            damaged[x] = eligible[x][1]
        guess = dict(T=damaged, q=proposal["guess"]["q"])
        assert sum(damaged[x] != row for x, row in enumerate(key["T"])) == k
        where = options(label)[2]
        write(where, dict(guess=guess, margins=proposal["margins"], replay=hits(case, guess)))
        evaluator[label] = dict(rows=changed, alternative_ranks=[eligible[x][0] for x in changed])
        starts.append(dict(label=label, corruptions=k, inputs=list(map(pin, (packet, root, where)))))
    grading = taskfile("pilot-starts", "evaluator.json")
    write(grading, evaluator)
    grading.chmod(0o600)
    return dict(starts=starts, evaluator=pin(grading),
                real_first=dict(inputs=list(map(pin, options(FRESH))), replay=hits(case, proposal["guess"])))


if __name__ == "__main__":
    action, destination = sys.argv[1:]
    task = {"archive": prepare_archive, "roundtrips": evaluate_roundtrips,
            "plant": prepare_pilot, "starts": make_starts,
            "first83": lambda: first("83-fi-full", archived=False)[0]}
    write(Path(destination), task[action]())
