"""Synthetic packets and independent replay for the move-only chain."""
import ast
import collections
from hashlib import sha256
from itertools import combinations, pairwise
import math
from random import Random
import re
import shutil
from urllib.request import urlopen

from cz1759_model import prefix_lengths
from dc2006_model import legal_unit, reverse_replay
from el1774_model import paired_moves
from fm1577_common import decrypt
from fs1883_geometry import LENGTHS, scan
from ft1578_runtime import ROOT, pin, read, verify, write
from ls1748_data import encode as tokens
from nj1775_run import parse_body
from ra1941_model import derangement
from wb2008_model import detector_edges, encode, replay, score
from wd2007_model import affine_distance, inverse
from wj1969_cases import copied_draw
from wj1969_windows import agrees, equalities

OUT = ROOT / "results/movedeck_2014_20261128"
WORK = OUT / "generated"
ARCHIVES = {
    "wb": (ROOT.with_name("NoitaEyePuzzle-lane2"), "results/windowbank_2008_20261128"),
    "co": (ROOT.with_name("NoitaEyePuzzle-lane3"), "results/cipheronly_2000_20261128"),
}
PLANTS = ("en1", "en2", "fi1", "fi2")
PILOT = ("en1", "en2", "fi1", "fi2", "W4", "shuffle", "wrong")
FRESH = (*PLANTS, *(f"{case}-{kind}" for case in PLANTS for kind in ("W4", "shuffle")))
N, SPACE = 83, 26
FRESH_PLAN = ROOT / "results/seedjoin_1999_20261128/FREEZE.json"
DRAW_PLAN = ROOT / "results/joinlow_1966_20261128/FREEZE.json"
A27 = ROOT / "results/marathon101_1175_20261107/READABILITY1175.json"
A27_MODEL = ROOT / "scripts/fs1076_readability.py"
A27_FEATURES = ROOT / "scripts/m74g_1014_v3.py"


def seed(label):
    return int.from_bytes(sha256(f"md2014-v1/{label}".encode()).digest()[:8], "big")


def receipt(archive, name):
    return read(ROOT / ARCHIVES[archive][1] / name)


def copy_pin(spec, source_root, destination):
    source = source_root / spec["path"]
    if not source.is_file():
        source = ROOT / spec["path"]
    verify(spec, source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        shutil.copyfile(source, destination)
    return verify(spec, destination)


def zero_doubles(glyphs):
    return all(a != b for body in glyphs for a, b in pairwise(body))


def serialize(rows):
    return "".join(" ".join(map(str, row)) + "\n" for row in rows)


def wb_wire(mode, packet, move, budget, deadline, label, deck=None):
    glyphs = packet["ciphertext"]
    offsets = [0]
    for body in glyphs:
        offsets.append(offsets[-1] + len(body))
    edges = detector_edges(packet["windows"])
    rows = [[mode, seed(label), budget, deadline], [len(glyphs), len(edges)]]
    rows.extend([len(body), *body] for body in glyphs)
    rows.extend([offsets[i] + s, offsets[j] + t] for (i, s), (j, t) in edges)
    rows.append(move)
    if deck is not None:
        rows.append(deck)
    return serialize(rows)


def candidates(lines):
    assert len(lines) % 4 == 0
    result = []
    for i in range(0, len(lines), 4):
        match, guide, pairs, flags, site = map(int, lines[i + 1].split())
        assert flags == 0
        result.append(dict(cpu_s=float(lines[i]), score=match, guide=guide,
                           raw_pairs=pairs, site=site, deck=list(map(int, lines[i + 2].split())),
                           move=list(map(int, lines[i + 3].split()))))
    return result


def reader_key(lines):
    name, coverage, bits = lines[0].split()
    assert name == "selected"
    deck, bank, row = (list(map(int, line.split())) for line in lines[1:4])
    return dict(deck=deck, readers=bank, move=row, coverage=int(coverage), bits=float(bits))


def audit(packet, item, size=27):
    deck, move, site = (item[k] for k in ("deck", "move", "site"))
    assert sorted(deck) == sorted(move) == list(range(len(deck)))
    value = replay(packet["ciphertext"], deck, move, site, size=size)
    assert bool(value) == (item["score"] >= 0)
    if not value:
        return None
    trace, bank = value
    assert score(trace, detector_edges(packet["windows"])) == item["score"] == item["raw_pairs"]
    readers = [p for p in bank if p != site] + [site]
    names = {p: a for a, p in enumerate(readers)}
    plain = [[names[p] for p in body] for body in trace]
    assert encode(plain, deck, move, readers) == packet["ciphertext"]
    return readers


def support(move):
    return {p for p, q in enumerate(move) if p != q}


def random_move(label, overlap_with=None):
    rng = Random(seed(label))
    if overlap_with is None:
        positions = rng.sample(range(N), 16)
    else:
        group = support(overlap_with)
        positions = [*rng.sample(sorted(group), 12), *rng.sample(sorted(set(range(N)) - group), 4)]
    result = derangement(rng, positions)
    assert len(support(result)) == 16
    if overlap_with is not None:
        assert len(support(result) & support(overlap_with)) == 12
    return result


def pilot_input():
    archive, _ = ARCHIVES["wb"]
    plants = receipt("wb", "DEV_DRAWS.json")["cases"]
    controls = receipt("wb", "CONTROL_DRAWS.json")["cases"]
    folder = WORK / "stage2"
    packet_dir, eval_dir = (folder / name for name in ("packets", "evaluator"))
    packet_dir.mkdir(parents=True, exist_ok=True)
    eval_dir.mkdir(exist_ok=True)
    prepared = {}
    for name in PILOT:
        label = "en2" if name == "wrong" else name
        spec = (plants | controls)[label]
        source = archive / spec["packet"]["path"]
        verify(spec["packet"], source)
        case = read(source)
        truth_pin = None
        if name in PLANTS:
            truth_pin = copy_pin(spec["answer"], archive, eval_dir / f"{name}.json")
            move = read(ROOT / truth_pin["path"])["separator_row"]
        elif name == "wrong":
            move = random_move("stage2/wrong/move", read(eval_dir / "en2.json")["separator_row"])
        else:
            move = random_move(f"stage2/{name}/move")
        assert tuple(map(len, case["ciphertext"])) == LENGTHS and zero_doubles(case["ciphertext"])
        assert [list(w) for w in scan(case["ciphertext"])] == case["windows"]
        path = packet_dir / f"{name}.json"
        write(path, case | {"move": move})
        prepared[name] = dict(packet=pin(path), answer=truth_pin, archive_packet=spec["packet"],
                              supplied_move_seed=None if name in PLANTS else seed(f"stage2/{name}/move"))
    return prepared


def book_sources():
    archived = receipt("wb", "PROTOCOL.json")
    dev = archived["input_pins"]["sources"]["EN1"]
    dev_id = dev["id"]
    dev_spec = dev["raw"]
    picker = read(FRESH_PLAN)["books"]
    specs = {case: picker[case.upper()] for case in PLANTS}
    dev_ids = {x["id"] for x in archived["input_pins"]["sources"].values()}
    trained = {int(book) for books in receipt("co", "PROTOCOL.json")["training_pins"].values()
               for book in books}
    assert all(row["id"] not in dev_ids | trained for row in specs.values())
    deck_book = copy_pin(dev_spec, ARCHIVES["wb"][0], WORK / "books" / f"pg{dev_id}.txt")
    for name, row in specs.items():
        source = copy_pin(row["raw"], ROOT, WORK / "books" / f"pg{row['id']}.txt")
        specs[name] = row | {"raw": source}
    return {"intake": dict(id=dev_id, raw=deck_book, encoding="utf-8-sig",
                           normalized_sha256=dev["normalized_sha256"]), **specs}


def load_corpus(spec):
    raw = (ROOT / verify(spec["raw"])["path"]).read_text(encoding=spec["encoding"])
    body = parse_body(raw)[1]
    assert sha256(body.encode()).hexdigest() == spec["normalized_sha256"]
    corpus = list(tokens(body, 27))
    return corpus[len(corpus) // 4:3 * len(corpus) // 4]


def draw(frame, corpus, label, check):
    for attempt in range(256):
        check()
        identity = seed(f"draw/{label}/{attempt}")
        answer, offsets = copied_draw(frame, corpus, identity)
        deck, move, readers, plain = (answer[k] for k in ("q", "separator_row", "sites", "plaintext"))
        if not legal_unit(deck, readers, move):
            continue
        glyphs = encode(plain, deck, move, readers)
        if not zero_doubles(glyphs):
            continue
        assert reverse_replay(glyphs, deck, readers, move) == plain
        assert tuple(map(len, glyphs)) == LENGTHS
        assert prefix_lengths(glyphs) == prefix_lengths(plain) == list(map(tuple, frame["opening_pairs"]))
        assert agrees(plain, equalities(frame["planted_windows"]))
        return glyphs, answer, dict(seed=identity, retry=attempt, offsets=offsets)
    raise RuntimeError(f"no zero-double draw in 256 attempts for {label}")


def matched_shuffle(glyphs, protected, label, check):
    rng = Random(seed(label))
    result, attempts = [], []
    for i, body in enumerate(glyphs):
        mutable = [t for t in range(len(body)) if (i, t) not in protected]
        pool = [body[t] for t in mutable]
        trial = body.copy()
        for attempt in range(1, 20001):
            check()
            rng.shuffle(pool)
            for t, g in zip(mutable, pool, strict=True):
                trial[t] = g
            if zero_doubles([trial]) and (len(set(pool)) < 2 or trial != body):
                break
        else:
            raise RuntimeError(f"Matched shuffle did not finish for {label}/{i}")
        assert collections.Counter(trial) == collections.Counter(body)
        result.append(trial)
        attempts.append(attempt)
    assert result != glyphs and prefix_lengths(result) == prefix_lengths(glyphs)
    return result, attempts


def fresh_input(plan, check):
    frame = read(ROOT / verify(plan["frame"])["path"])["framing"]
    folder = WORK / "stage3"
    packet_dir, eval_dir = (folder / name for name in ("packets", "evaluator"))
    packet_dir.mkdir(parents=True, exist_ok=True)
    eval_dir.mkdir(exist_ok=True)
    prepared = {}

    def save(name, glyphs, move, answer=None, **details):
        path = packet_dir / f"{name}.json"
        assert zero_doubles(glyphs)
        write(path, dict(ciphertext=glyphs, windows=scan(glyphs), move=move))
        prepared[name] = dict(packet=pin(path), answer=answer, **details)

    for name in PLANTS:
        glyphs, answer, detail = draw(frame, load_corpus(plan["books"][name]), f"fresh/{name}", check)
        answer_path = eval_dir / f"{name}.json"
        write(answer_path, answer)
        save(name, glyphs, answer["separator_row"], pin(answer_path), draw=detail)
        readers, deck, plain = (answer[k] for k in ("sites", "q", "plaintext"))
        w4_seed = seed(f"stage3/{name}/W4/source")
        _, _, rows, _, rejected = paired_moves("W4", readers, readers, w4_seed, check)
        from cd1917_intake import encode as physical_encode
        w4 = physical_encode(readers, deck, rows, plain)
        assert decrypt(w4, deck, rows, readers) == plain
        assert prefix_lengths(w4) == prefix_lengths(glyphs)
        save(name + "-W4", w4, random_move(f"stage3/{name}/W4/move"),
             source_seed=w4_seed, rejected=rejected)
        protected = set()
        for i, j, depth in frame["opening_pairs"]:
            protected.update((m, p) for m in (i, j) for p in range(depth + 1))
        for i, s, j, t, width in [*frame["planted_windows"], *scan(glyphs)]:
            protected.update((m, p+k) for m, p in ((i, s), (j, t)) for k in range(width))
        shuffle_seed = seed(f"stage3/{name}/shuffle/source")
        shuffled, retries = matched_shuffle(glyphs, protected, f"stage3/{name}/shuffle/source", check)
        save(name + "-shuffle", shuffled, random_move(f"stage3/{name}/shuffle/move"),
             source_seed=shuffle_seed, retries=retries)
    return prepared


def grade_read(glyphs, candidate, answer):
    from scipy.optimize import linear_sum_assignment

    plain, original = candidate["plaintext"], answer["plaintext"]
    deck, bank, move = (candidate[k] for k in ("deck", "readers", "move"))
    counts = [[0] * SPACE for _ in range(SPACE)]
    for body, target in zip(plain, original, strict=True):
        for a, b in zip(body, target, strict=True):
            if a < SPACE and b < SPACE:
                counts[a][b] += 1
    rows, cols = linear_sum_assignment(counts, maximize=True)
    rename = dict(zip(map(int, rows), map(int, cols), strict=True)) | {SPACE: SPACE}
    renamed_sites = [bank[a] for a in inverse([rename[a] for a in range(SPACE + 1)])]
    aligned = [[rename[a] for a in body] for body in plain]
    assert reverse_replay(glyphs, deck, renamed_sites, move) == aligned
    assert reverse_replay(glyphs, answer["q"], answer["sites"], answer["separator_row"]) == original
    residuals = [[i, j, a, b] for i, (after, before) in enumerate(zip(aligned, original, strict=True))
                 for j, (a, b) in enumerate(zip(after, before, strict=True)) if a != b]
    total = sum(map(len, glyphs))
    return dict(read=(total - len(residuals) >= math.ceil(.98 * total)), total=total,
                aligned_correct=total-len(residuals),
                named_correct=sum(a == b for x, y in zip(plain, original) for a, b in zip(x, y)),
                rename=[rename[a] for a in range(SPACE+1)], residuals=residuals,
                renamed_readers=renamed_sites, reencrypted_bodies=len(glyphs))


def a27_score(plain, plan):
    """Run the frozen A27 v3 functions in this step's generated directory."""
    import numpy as np

    history = read(ROOT / verify(plan["receipt"])["path"])
    work = WORK / "a27"
    (work / "books").mkdir(parents=True, exist_ok=True)
    for spec in history["training"]:
        item, book = spec["normalized"], spec["book"]
        dest = work / "books" / f"TRAIN{book}.txt"
        if not dest.exists():
            local = next((base / item["path"] for base in (ROOT, *(v[0] for v in ARCHIVES.values()))
                          if (base / item["path"]).is_file()), None)
            if local:
                verify(item, local)
                shutil.copyfile(local, dest)
            else:
                url = f"https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt"
                with urlopen(url, timeout=25) as response:
                    raw = response.read(2_000_000).decode("utf-8-sig")
                start = re.search(r"\*\*\* START OF .*?\*\*\*", raw)
                end = re.search(r"\*\*\* END OF .*?\*\*\*", raw)
                assert start and end
                dest.write_text(" ".join(re.sub("[^a-z]+", " ", raw[start.end():end.start()].lower()).split()))
        verify(item, dest)
    scope = dict(G=work, ABC="abcdefghijklmnopqrstuvwxyz ", collections=collections, np=np, math=math, _MODEL=None)
    for source, names in ((plan["model"], {"model"}), (plan["features"], {"features", "independent_features"})):
        path = ROOT / verify(source)["path"]
        tree = ast.parse(path.read_text(), filename=str(path))
        tree.body = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
        exec(compile(tree, str(path), "exec"), scope)
    primary, independent = (scope[name](plain) for name in ("features", "independent_features"))
    verify(history["table"], work / "lm27.npy")
    assert all(abs(primary[k] - independent[k]) < 1e-7 for k in primary)
    return primary


def toy_brute(cipher, center, move, count):
    """Enumerate every neighboring deck and every possible bank independently."""
    n = len(center)
    swaps = list(combinations(range(n), 2))
    decks = {tuple(center)}
    for i, (a, b) in enumerate(swaps):
        one = center.copy()
        one[a], one[b] = one[b], one[a]
        decks.add(tuple(one))
        for c, d in swaps[i+1:]:
            two = one.copy()
            two[c], two[d] = two[d], two[c]
            decks.add(tuple(two))
            if len({a, b, c, d}) == 3:
                two = center.copy()
                two[c], two[d] = two[d], two[c]
                two[a], two[b] = two[b], two[a]
                decks.add(tuple(two))
    allowed = []
    for sites in combinations(range(n), count):
        if any((p+1) % n in sites for p in sites):
            continue
        for space in sites:
            if any((move[p]+1) % n == space for p in sites):
                continue
            allowed.append((space, tuple(p for p in sites if p != space)+(space,)))
    hits = set()
    for deck in decks:
        for space, readers in allowed:
            text = []
            names = {p: a for a, p in enumerate(readers)}
            for body in cipher:
                current = list(deck)
                decoded = []
                for glyph in body:
                    p = current.index(glyph)
                    if p not in names:
                        break
                    decoded.append(names[p])
                    current = current[1:] + current[:1]
                    if p == space:
                        current = [current[q] for q in move]
                else:
                    text.append(decoded)
            if len(text) == len(cipher):
                assert encode(text, list(deck), move, readers) == cipher
                hits.add((deck, space))
    return hits, len(decks) * len(allowed)
