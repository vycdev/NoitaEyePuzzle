"""Independently enumerate complete seven-card keys and audit native R2 branches."""
from array import array
from hashlib import sha256
from itertools import combinations, permutations
import math
import random

from lb1394_common import FLOOR, rows
from pt1436_gate import need

SEED = 14470000
N, A = 7, 3
READERS = tuple(N*x//A for x in range(A))
IDENTITY = tuple(range(N))


def toy_table(path):
    rng = random.Random(SEED)
    values = array("d")
    for order in range(1, 5):
        for _ in range(27**(order-1)):
            mass = [.93, .06, .0099]
            rng.shuffle(mass)
            values.extend(math.log(x) for x in mass + [.0001/24] * 24)
    path.write_bytes(values.tobytes())
    return values


def play(moves, deck, *, text=None, cipher=None):
    """Return the emitted glyphs or decoded text, and the pre-emission decks."""
    result, decks = [], []
    data = text if cipher is None else cipher
    lookup = {r: x for x, r in enumerate(READERS)}
    for symbol in data:
        decks.append(deck)
        if cipher is None:
            x = symbol
            result.append(deck[READERS[x]])
        else:
            x = lookup.get(deck.index(symbol))
            if x is None:
                return None, None
            result.append(x)
        deck = tuple(deck[(r+1)%N] for r in moves[x])
    return tuple(result), decks


def domain_key(moves, q, text, nodes):
    states = [None]*len(nodes)
    for body in text:
        _, decks = play(moves, q, text=body)
        for i, deck in enumerate(decks):
            node = nodes.get(body[:i])
            if node is not None:
                states[node] = deck
    need(all(states), "Toy prefix state missing")
    permutations_ = [tuple((r+1)%N for r in move) for move in moves] + states
    flattened = [v for row in permutations_ for side in (row, tuple(row.index(x) for x in IDENTITY))
                 for v in side]
    return tuple(1 << x for x in flattened)


def sample(index, table, score):
    rng = random.Random(SEED + 100 + index)
    banks = [[IDENTITY]]
    for x in range(1, A):
        bank = [IDENTITY]
        for positions in combinations(IDENTITY, 3):
            i, j, k = positions
            for y, z, w in ((j, k, i), (k, i, j)):
                row = list(IDENTITY)
                row[i], row[j], row[k] = y, z, w
                if all((row[r]+1)%N != READERS[x] for r in READERS):
                    bank.append(tuple(row))
        banks.append(bank)
    for attempt in range(1, 201):
        q = tuple(rng.sample(IDENTITY, N))
        moves = tuple(rng.choice(bank) for bank in banks)
        planted = [tuple(rng.randrange(A) for _ in range(5 + rng.randrange(3))) for _ in range(2)]
        cipher = [play(moves, q, text=body)[0] for body in planted]
        if len(set().union(*map(set, cipher))) < N:
            continue
        prefix = (index % 3, (index // 3) % 3)
        crib = [body[:end] + (-1,)*(len(body)-end) for body, end in zip(planted, prefix, strict=True)]
        nodes, edges, observations = {(): 0}, [], []
        for body, known, end in zip(cipher, crib, prefix, strict=True):
            p = ()
            for t in range(end):
                x = known[t]
                observations.append((nodes[p], READERS[x], body[t]))
                if t+1 < end:
                    child = p + (x,)
                    if child not in nodes:
                        nodes[child] = len(nodes)
                        edges.append((nodes[p], nodes[child], x))
                    p = child
        all_certs = {}
        for deck in permutations(IDENTITY):
            text = tuple(play(moves, deck, cipher=body)[0] for body in cipher)
            if None in text or any(x != y and y >= 0 for body, known in zip(text, crib, strict=True)
                                   for x, y in zip(body, known, strict=True)):
                continue
            all_certs[(deck, text)] = (score(text, crib, table), domain_key(moves, deck, text, nodes))
        good = {cert for cert, (value, _) in all_certs.items() if value >= FLOOR}
        if good and good < all_certs.keys():
            return dict(attempt=attempt, cipher=cipher, crib=crib, moves=moves,
                        graph=(len(nodes), edges, observations), certificates=all_certs,
                        survivors=good)
    raise ValueError(f"could not generate mixed-score seven-card case {index}")


def packet(path, case, table, s_table):
    states, edges, observations = case["graph"]
    lines = [(N, A, 4, 20, 0, SEED, 0), (-1,)*N, *case["moves"],
             (states, len(edges), len(observations)), *edges, *observations, (0,), (2,)]
    for cipher, crib in zip(case["cipher"], case["crib"], strict=True):
        lines += [(len(cipher),), cipher, crib]
    lines.extend([(table,), (0,), ("-",), (s_table,), (0,), ("-", 0, "frequent")])
    path.write_text("".join(" ".join(map(str, line))+"\n" for line in lines))


def text_set(path, spec):
    actual = set()
    for row in rows(path):
        witness = row["witness"]
        q = tuple(witness["q"])
        text = tuple(map(tuple, witness["plaintext"]))
        need(tuple(map(tuple, witness["T"])) == spec["moves"] and
             [play(spec["moves"], q, text=body)[0] for body in text] == spec["cipher"],
             "Native toy certificate failed replay")
        need((q, text) not in actual, "Duplicate toy certificate")
        actual.add((q, text))
    return actual


def audit(shadow_trace, domain_trace, off, prune, spec):
    need(text_set(off, spec) == spec["certificates"].keys(), "Toy OFF exhaustive certificate set changed")
    need(text_set(prune, spec) == spec["survivors"], "Toy PRUNE cleared a different set of certificates")
    domains = [tuple(map(int, line.split())) for line in domain_trace.open()]
    bound_rows = [line.split() for line in shadow_trace.open() if line.startswith("e\t")]
    minimum_slack = math.inf
    support_checks = 0
    for row, (serial, *masks) in zip(bound_rows, domains, strict=True):
        need(int(row[1]) == serial, "Toy bound and domain serials differ")
        bound = float(row[4])
        for score, completion in spec["certificates"].values():
            if all(x & y for x, y in zip(masks, completion, strict=True)):
                need(bound >= score, f"Toy bound {bound} undercut legal score {score}")
                minimum_slack = min(minimum_slack, bound-score)
                support_checks += 1
    need(support_checks > 0 and len(spec["survivors"]) < len(spec["certificates"]),
         "Toy certificate comparison was vacuous")
    return dict(states=len(domains), supported_completions=support_checks,
                minimum_slack=minimum_slack, off=len(spec["certificates"]),
                prune=len(spec["survivors"]), attempts=spec["attempt"],
                sha256=sha256(repr(sorted(spec["survivors"])).encode()).hexdigest())
