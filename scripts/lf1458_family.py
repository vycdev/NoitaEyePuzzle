"""Construct the preregistered finite family and regenerate synthetic plants."""
import ast
import random
from pathlib import Path

from fg1412_sources import serialize
from lb1394_common import parse_packet
from lf1458_build import VOTE
from lf1458_common import ANSWERS, OFF, PACKETS, ROOT, WORK, load, verify_pin, write
from rv1454_grade import verify

SEEDS = dict(layout=(145820261119, 145820261120),
             key=(11458003000000, 11458003000001), search=(1458004000, 1458004001))


def family(n, a):
    layouts = {}
    for kind, choices in (("stride", range(1, n)), ("floor", range(a))):
        for reverse in (False, True):
            indices = range(a-1, -1, -1) if reverse else range(a)
            for value in choices:
                sites = [value*x if kind == "stride" else (n*x+value)//a for x in indices]
                coordinates = tuple((r-sites[0]) % n for r in sites)
                assert len(set(coordinates)) == a
                name = f"{kind}-{value:02d}" + ("-rev" if reverse else "")
                layouts.setdefault(coordinates, []).append(name)
    return [dict(id=aliases[0], aliases=aliases, readers=sites, row_zero_legal=n-1 not in sites)
            for sites, aliases in layouts.items()]


def make_context(readers):
    path = ROOT / "scripts/tq1283_common.py"
    verify_pin(next(p for p in load(VOTE)["pins"] if p["path"] == "scripts/tq1283_common.py"), path)
    names = {"inverse", "defect", "legal", "keygen", "encrypt", "decrypt"}
    nodes = [node for node in ast.parse(path.read_text()).body
             if isinstance(node, ast.FunctionDef) and node.name in names]
    assert {node.name for node in nodes} == names
    scope = dict(random=random, readers=lambda n, a: readers)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), scope)
    return scope


def replant(original, case, readers, layout_seed, key_seed, search_seed):
    old = parse_packet(PACKETS / f"{original}.txt")
    plaintext = load(ANSWERS / f"{original}.json")["plaintext"]
    scope = make_context(readers)
    key, rejected = scope["keygen"](key_seed, 29)
    ciphertext = scope["encrypt"](plaintext, key, 29)
    assert scope["decrypt"](ciphertext, key, 29) == plaintext
    assert all(x != y for row in ciphertext for x, y in zip(row, row[1:]))
    packet = dict(old, ciphertext=ciphertext, readers=readers)
    target, answer = PACKETS / f"{case}.txt", ANSWERS / f"{case}.json"
    framed = serialize(target, packet, search_seed)
    witness = dict(key, readers=readers, plaintext=plaintext, row_rejections=rejected,
                   layout_seed=layout_seed, key_seed=key_seed, source=original)
    assert len(verify(witness, framed, "free")) == 1027
    write(answer, witness)
    return target, answer


def historical_replants():
    receipt = VOTE.with_name("STAGE2.json")
    seeds = load(VOTE)["bite"]
    specs = {Path(p["path"]).name: p for row in load(receipt)["rows"] if row["case"] in OFF
             for p in (row["packet"], row["witness"])}
    result = {}
    for i, (case, original) in enumerate(zip(OFF, ("en0", "fi0"), strict=True)):
        layout_seed, key_seed, search_seed = (seeds[name+"_seeds"][i] for name in ("layout", "key", "search"))
        readers = (0, *random.Random(layout_seed).sample(range(1, 28), 26))
        assert readers not in {tuple(row["readers"]) for row in family(29, 27)}
        target, answer = replant(original, case, readers, layout_seed, key_seed, search_seed)
        result[case] = [verify_pin(specs[p.name], p) for p in (target, answer)]
    return result


def new_replants():
    from lf1458_common import IN, pin

    candidates = [row for row in family(29, 27) if row["row_zero_legal"] and row["id"] != "floor-00"]
    result = {}
    for i, (case, original) in enumerate(zip(IN, ("en0", "fi0"), strict=True)):
        layout_seed, key_seed, search_seed = (SEEDS[key][i] for key in ("layout", "key", "search"))
        layout = random.Random(layout_seed).choice(candidates)
        paths = replant(original, case, layout["readers"], layout_seed, key_seed, search_seed)
        result[case] = dict(layout=layout["id"], files=list(map(pin, paths)), exact_messages=9)
    return result
