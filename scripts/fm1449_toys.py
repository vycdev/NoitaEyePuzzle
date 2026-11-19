"""Exhaustively enumerate seven-card puzzle certificates independently."""
from itertools import combinations, permutations, product
import random

from fm1449_run import PREVIOUS, WORK, call, children, need, output
from lb1394_common import load, pin

N = 7
A = 3
NAMES = tuple(range(N))
READERS = tuple(N*x//A for x in range(A))
SEED = 14490000
ALL_DECKS = tuple(permutations(NAMES))


def moves_for(letter):
    yield NAMES
    if letter == 0:
        return
    for i, j, k in combinations(NAMES, 3):
        for x, y, z in ((j, k, i), (k, i, j)):
            row = list(NAMES)
            row[i], row[j], row[k] = x, y, z
            if all((row[r]+1) % N != READERS[letter] for r in READERS):
                yield tuple(row)


def play(rows, deck, sequence, *, encrypt=False):
    result = []
    for item in sequence:
        if encrypt:
            letter = item
            result.append(deck[READERS[letter]])
        else:
            reader = deck.index(item)
            if reader not in READERS:
                return None
            letter = READERS.index(reader)
            result.append(letter)
        deck = tuple(deck[(r+1) % N] for r in rows[letter])
    return tuple(result)


def instance(index):
    rng = random.Random(SEED + index)
    banks = tuple(tuple(rng.sample(list(moves_for(x)), 2 if index % 3 == 0 else 1))
                  if x else (NAMES,) for x in range(A))
    moves = tuple(rng.choice(bank) for bank in banks)
    q = rng.choice(ALL_DECKS)
    # Half of the packets leave interchangeable ciphertext names unused.
    for _ in range(1000):
        bodies = tuple(tuple(rng.randrange(A) for _ in range(i)) for i in
                       ((4, 4) if index % 2 == 0 else (7, 8)))
        cipher = tuple(play(moves, q, body, encrypt=True) for body in bodies)
        used = set().union(*map(set, cipher))
        anchored = len(used)
        if (index % 2 == 0 and anchored <= 5) or (index % 2 == 1 and anchored == N):
            break
    else:
        raise RuntimeError("Could not make seven-card naming control")
    prefix = (index % 3, (index // 3) % 3)
    crib = tuple(body[:end] + (-1,)*(len(body)-end) for body, end in zip(bodies, prefix, strict=True))
    nodes, edges, observations = {(): 0}, [], []
    for glyphs, clues, end in zip(cipher, crib, prefix, strict=True):
        path = ()
        for i, letter in enumerate(clues[:end]):
            observations.append((nodes[path], READERS[letter], glyphs[i]))
            if i+1 < end:
                child = path + (letter,)
                if child not in nodes:
                    nodes[child] = len(nodes)
                    edges.append((nodes[path], nodes[child], letter))
                path = child
    expected = set()
    for assignment in product(*banks):
        for deck in ALL_DECKS:
            text = tuple(play(assignment, deck, glyphs) for glyphs in cipher)
            if any(body is None or body[:end] != clues[:end]
                   for body, clues, end in zip(text, crib, prefix, strict=True)):
                continue
            expected.add((assignment, deck, text))
    need((moves, q, bodies) in expected, "Missing planted toy key")
    return dict(banks=banks, cipher=cipher, crib=crib, expected=expected, names=used,
                graph=(len(nodes), edges, observations))


def packet(tag, toy):
    packet_path = WORK / "inputs" / f"{tag}.txt"
    bank_path = WORK / "inputs" / f"{tag}.bank"
    states, edges, reads = toy["graph"]
    bank = [(N, A)]
    for rows in toy["banks"]:
        bank.extend([(len(rows),), *rows])
    lines = [(N, A, 4, 30, 0, SEED, 0), (-1,)*N, *((-1,)*N for _ in range(A)),
             (states, len(edges), len(reads)), *edges, *reads, (0,), (len(toy["cipher"]),)]
    for glyphs, clues in zip(toy["cipher"], toy["crib"], strict=True):
        lines.extend([(len(glyphs),), glyphs, clues])
    lines.extend([(PREVIOUS/"assets/lm_en.bin",), (1,), (bank_path,),
                  (PREVIOUS/"assets/S_en.bin", 0), ("-", 0, "frequent")])
    for path, rows in ((packet_path, lines), (bank_path, bank)):
        path.write_text("".join(" ".join(map(str, row))+"\n" for row in rows))
    return packet_path


def orbit(key, names):
    moves, deck, text = key
    available = iter(x for x in NAMES if x not in names)
    rename = {}
    for x in deck:
        if x not in names and x not in rename:
            rename[x] = next(available)
    return moves, tuple(rename.get(x, x) for x in deck), text


def run():
    toys, calls = [], []
    for i in range(24):
        tag = f"toy_{i:02d}"
        toy = instance(i)
        toys.append(toy)
        source = packet(tag, toy)
        for form in ("exact", "relabel", "wrong"):
            calls.append(call(f"{tag}_{form}", source, 30, flags=(f"--fm-{form}", "--fm-toy-keys")))
    finished = children(calls)
    results = []
    for i, toy in enumerate(toys):
        expected = toy["expected"]
        quotient = {orbit(key, toy["names"]) for key in expected}
        row = dict(index=i, anchors=len(toy["names"]), keys=len(expected), classes=len(quotient),
                   input=pin(WORK/"inputs"/f"toy_{i:02d}.txt"),
                   bank=pin(WORK/"inputs"/f"toy_{i:02d}.bank"))
        texts = {key[2] for key in expected}
        for form in ("exact", "relabel", "wrong"):
            tag = f"toy_{i:02d}_{form}"
            native, memo = load(output(tag)), load(output(tag, ".fm.json"))
            actual = set()
            for flat in native["solutions"]:
                moves = tuple(tuple((value-1) % N for value in flat[x*N:(x+1)*N]) for x in range(A))
                deck = tuple(flat[A*N:])
                text = tuple(play(moves, deck, glyphs) for glyphs in toy["cipher"])
                actual.add((moves, deck, text))
            need(native["status"] in ("ALL", "UNSAT"), f"Toy did not exhaust: {tag}")
            got = {orbit(key, toy["names"]) for key in actual}
            passed = got == quotient and {key[2] for key in actual} == texts and actual <= expected
            if form == "exact":
                passed = passed and actual == expected
            if form != "wrong":
                need(passed, f"Wrong exhaustive certificates: {tag}")
            row[form] = dict(pass_=passed, returned=len(actual), matched_classes=len(got & quotient),
                             dead_hits=memo["hits"], child=finished[tag])
        results.append(row)
    rejected = sum(not row["wrong"]["pass_"] for row in results)
    need(rejected > 0, "Deliberately wrong deck-omission canonicalization passed every toy")
    return dict(cases=results, wrong_rejected=rejected,
                total_keys=sum(row["keys"] for row in results),
                total_classes=sum(row["classes"] for row in results))
