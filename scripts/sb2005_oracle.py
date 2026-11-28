"""Exhaustively check the new clauses against physical Separator toy decks."""
from hashlib import sha256
from itertools import chain, combinations, permutations
from math import factorial
from pathlib import Path
from random import Random
import sys
from time import process_time

from ft1578_runtime import write
from jc1962_cases import absent_letters, replay_class
from jc1962_toys import moves, toy_encode
from jl1966_cases import at_zero, hide, pattern, rotate
from jl1966_model import IncrementalJoin, next_key
from sb2005_model import BoundJoin, UnorderedJoin, build

SEED = 2005000
LAYOUTS = ((4, 3, 2, 0), (4, 3, 3, 1), (5, 3, 2, 2), (5, 4, 2, 1),
           (5, 4, 3, 3), (6, 3, 2, 2), (6, 4, 3, 2), (7, 4, 2, 3))


def toy(seed, layout):
    n, readers, width, k = layout
    rng = Random(seed)
    sites = rng.sample(range(n), readers)
    reset = rng.sample(range(n), n)
    move = rng.choice(list(moves(n, width)))
    shared = [0, readers - 1]
    plain = [shared + rng.choices(range(readers), k=rng.randrange(4, 8)) for _ in range(3)]
    cipher = toy_encode(sites, reset, move, plain)
    named = dict(n=n, reader_count=readers, width=width, ciphertext=cipher,
                 prefixes=[line[:k] for line in plain])
    packet = hide(named)
    names = pattern(named["prefixes"], readers - 1)[1]
    for a, b in zip(sorted(set(range(readers)) - set(names)),
                    sorted(set(range(readers)) - set(names.values())), strict=True):
        names[a] = b
    renamed = [[names[a] for a in row] for row in plain]
    new_sites = [sites[next(a for a in names if names[a] == b)] for b in range(readers)]
    assert toy_encode(new_sites, reset, move, renamed) == cipher
    alternative = list(reversed(range(readers - 1))) + [readers - 1]
    assert hide(dict(named, prefixes=[[alternative[a] for a in row]
                                      for row in named["prefixes"]])) == packet
    return at_zero(packet), dict(q=reset, sites=new_sites, separator_row=move, plaintext=renamed)


def fingerprint(reset, sites, move):
    return tuple(reset), tuple(sites), tuple(move)


def independent_decode(case, reset, sites, move):
    output = []
    space = len(sites) - 1
    for row, crib in zip(case["ciphertext"], case["prefixes"], strict=True):
        deck = list(reset)
        plain = []
        for t, glyph in enumerate(row):
            location = deck.index(glyph)
            if location not in sites:
                return None
            a = sites.index(location)
            if t < len(crib) and crib[t] != a:
                return None
            plain.append(a)
            advanced = deck[1:] + deck[:1]
            deck = [advanced[p] for p in move] if a == space else advanced
        output.append(plain)
    return output


def physical_keys(case):
    n, count, width = (case[k] for k in ("n", "reader_count", "width"))
    identity = tuple(range(n))
    absent = absent_letters(case)
    found = {}
    for move in moves(n, width):
        for sites in permutations(identity, count):
            slots, glyphs = {}, {}
            for row, crib in zip(case["ciphertext"], case["prefixes"], strict=True):
                deck = identity
                for glyph, token in zip(row, crib):
                    slot = deck[sites[token]]
                    if slots.setdefault(slot, glyph) != glyph or glyphs.setdefault(glyph, slot) != slot:
                        break
                    advanced = deck[1:] + deck[:1]
                    deck = tuple(advanced[p] for p in move) if token == count - 1 else advanced
                else:
                    continue
                break
            else:
                free = [p for p in identity if p not in slots]
                for rest in permutations(g for g in identity if g not in glyphs):
                    reset = [None] * n
                    for i, glyph in chain(slots.items(), zip(free, rest, strict=True)):
                        reset[i] = glyph
                    text = independent_decode(case, reset, sites, move)
                    if text is not None:
                        found[fingerprint(reset, sites, move)] = replay_class(text, absent)
    return found


def cnf_keys(case, model_type):
    model = build(case, "second", model_type=model_type)
    found = {}
    absent = absent_letters(case)
    shape = model.shape()
    try:
        while (key := next_key(model)) is not None:
            reset, sites, move = (key[k] for k in ("q", "sites", "separator_row"))
            text = independent_decode(case, reset, sites, move)
            assert text == key["plaintext"]
            assert toy_encode(sites, reset, move, text) == case["ciphertext"]
            item = fingerprint(reset, sites, move)
            assert item not in found
            found[item] = replay_class(text, absent)
            model.block_joint_key(reset, move, sites)
    finally:
        model.solver.delete()
    return found, shape


def force_key(model, reset, sites, move):
    """Solve the full CNF with one candidate deck, bank and move fixed."""
    assumptions = [row[g] for row, g in zip(model.reset_map, reset, strict=True)]
    assumptions += [row.get(p, 0) for row, p in zip(model.site, sites, strict=True)]
    assumptions += [row.get(p, 0) for row, p in zip(model.moves, move, strict=True)]
    if 0 in assumptions:
        return "excluded_domain"
    assumptions = [lit for lit in assumptions if lit is not None]
    while model.solver.solve(assumptions=assumptions):
        assignment = bytearray(v > 0 for v in [0, *model.solver.get_model()])
        if not model.complete(assignment, move):
            return "accepted"
    return "unsat"


def mutations(case, planted):
    absent = sorted(absent_letters(case))
    key = rotate(planted, planted["sites"][-1], name_order=absent)
    reset, sites, move = (key[k] for k in ("q", "sites", "separator_row"))
    model = build(case, "second")
    rejected = []
    try:
        assert force_key(model, reset, sites, move) == "accepted"
        for a, b in combinations(range(len(reset)), 2):
            changed = reset[:]
            changed[a], changed[b] = changed[b], changed[a]
            if independent_decode(case, changed, sites, move) is not None:
                continue
            assert force_key(model, changed, sites, move) == "unsat"
            rejected.append([a, b])
            if len(rejected) == 3:
                break
    finally:
        model.solver.delete()
    return fingerprint(reset, sites, move), rejected


def compare(case, planted):
    absent = sorted(absent_letters(case))
    raw = physical_keys(case)
    ungauged = {}
    for anchor in range(case["n"]):
        found, _ = cnf_keys(dict(case, space_site=anchor), UnorderedJoin)
        ungauged.update(found)
    assert raw == ungauged
    expected = {key: label for key, label in raw.items() if key[1][-1] == 0
                and all(key[1][a] < key[1][b] for a, b in zip(absent, absent[1:]))}
    kept, shape = cnf_keys(case, IncrementalJoin)
    new, new_shape = cnf_keys(case, BoundJoin)
    assert expected == kept == new
    classes = set(raw.values())
    assert classes == set(new.values())
    factor = case["n"] * factorial(len(absent))
    assert len(raw) == factor * len(new)
    rejected = []
    if planted is not None:
        canonical, rejected = mutations(case, planted)
        assert canonical in new
    return dict(raw_keys=len(raw), archived_keys=len(kept), kept_keys=len(new),
                classes=len(classes), removed_factor=factor,
                class_sha256=sha256(repr(sorted(classes)).encode()).hexdigest(),
                original_clauses=shape.get("clauses"), new_clauses=new_shape.get("clauses"),
                order_counts=new_shape.get("cumulative_reader_order"),
                planted_accepted=planted is not None, rejected_reset_swaps=rejected)


def main(path):
    start = process_time()
    rows = []
    for j in range(2):
        for i, layout in enumerate(LAYOUTS):
            seed = SEED + j * 100 + i
            case, planted = toy(seed, layout)
            row = dict(seed=seed, layout=layout, **compare(case, planted))
            rows.append(row)
            print(seed, row["raw_keys"], row["kept_keys"], row["classes"], flush=True)
    for j in range(2):
        case, _ = toy(SEED + 200 + j, LAYOUTS[-1])
        case["prefixes"][1][0] = 1
        rows.append(dict(seed=SEED + 200 + j, impossible=True, **compare(case, None)))
    tested = sum(len(row["rejected_reset_swaps"]) for row in rows)
    assert tested >= 15 and sum(row["planted_accepted"] for row in rows) == 16
    assert any(row["kept_keys"] > row["classes"] > 1 for row in rows)
    assert all(row["raw_keys"] == 0 for row in rows if row.get("impossible"))
    write(path, dict(status="PASS", cases=rows, mutations_rejected=tested,
                     raw_keys=sum(r["raw_keys"] for r in rows),
                     archived_keys=sum(r["archived_keys"] for r in rows),
                     kept_keys=sum(r["kept_keys"] for r in rows), classes=sum(r["classes"] for r in rows),
                     process_cpu_seconds=round(process_time() - start, 6)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
