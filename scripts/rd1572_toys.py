"""Brute-force finite key sets with unknown resets, then exhaust each formula."""
from dataclasses import asdict
from itertools import permutations, product
from random import Random
import sys

from cl1466_checks import toy_root
from cl1466_engine import LayoutCase
from ds1484_checks import banks, signature
from ds1484_packets import decrypt, encrypt
from kn25_1493_checks import extract
import kn25_1493_eager as eager
from pysat.solvers import Cadical300
from rd1572_domains import add_domains, check_membership, codes, expand
from rd1572_runtime import WORK
from sc1409_replay_io import read, write
from sc1409_sat import SEED


def fixture(n, trial):
    seed = 15720700 + n * 10 + trial
    rng = Random(seed)
    a = 3 if trial == 3 else 2
    readers = [n * x // a for x in range(a)]
    legal = banks(n, tuple(readers))
    row = list(rng.choice([row for row in legal[1]
                           if sum(i != old for i, old in enumerate(row)) == (0, 3, 4, 3)[trial]]))
    moves = [list(range(n)), row]
    if a == 3:
        moves.append(list(rng.choice(legal[2])))
    q = rng.sample(range(n), n)
    text = [[rng.randrange(a) for _ in range(size)] for size in (12, 14)]
    if trial == 3:
        # Two unknown rows, with two masked suffixes and the reset partly supplied.
        known = [body[:-2] + [None, None] for body in text]
        names = dict(enumerate(q[:4]))
    else:
        known, names = text, {}
    cipher = encrypt(text, q, moves, readers)
    case = LayoutCase(n, a, names, {0: list(range(n))}, cipher, known, "-", "-", readers)
    return seed, case, dict(q=q, T=moves, plaintext=text)


def exhaustive_keys(case):
    """Try every permutation row and every compatible completion of the reset."""
    allowed = banks(case.n, tuple(case.readers))
    choices = [allowed[x] if x not in case.moves else [case.moves[x]] for x in range(case.a)]
    result = {}
    for moves in product(*choices):
        # With moves fixed, a known read is an exact equation on a reset slot.
        by_site = dict(case.names)
        by_glyph = {glyph: site for site, glyph in by_site.items()}
        valid = True
        for cipher, known in zip(case.ciphertext, case.crib, strict=True):
            slots = list(range(case.n))
            for glyph, letter in zip(cipher, known, strict=True):
                if letter is None:
                    break
                site = slots[case.readers[letter]]
                if by_site.get(site, glyph) != glyph or by_glyph.get(glyph, site) != site:
                    valid = False
                    break
                by_site[site] = glyph
                by_glyph[glyph] = site
                slots = [slots[(old + 1) % case.n] for old in moves[letter]]
            if not valid:
                break
        if not valid:
            continue
        open_sites = sorted(set(range(case.n)) - by_site.keys())
        for fill in permutations(sorted(set(range(case.n)) - by_glyph.keys())):
            assigned = by_site | dict(zip(open_sites, fill, strict=True))
            q = [assigned[site] for site in range(case.n)]
            text = decrypt(case.ciphertext, q, moves, case.readers, case.crib)
            if text is not None:
                result[signature(q, moves)] = tuple(map(tuple, text))
    return result


def formula_keys(case, root, domain=None):
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = eager.build(solver, case, root, "E+P")
        if domain is not None:
            add_domains(model, domain)
        result = {}
        while solver.solve():
            key, pushes = extract(model, solver, "eager")
            entry = signature(key["q"], key["T"])
            assert entry not in result
            result[entry] = tuple(map(tuple, key["plaintext"]))
            model.block(key, pushes)
        return result, model.formula.family_counts().get("rowdom", {})


def generate():
    for n in (7, 9):
        for trial in range(4):
            stem = WORK / "inputs" / f"toy-{n}-{trial}"
            seed, case, truth = fixture(n, trial)
            packet = asdict(case)
            for field in ("names", "moves"):
                packet[field] = list(packet[field].items())
            write(stem.with_suffix(".json"), packet)
            write(stem.with_suffix(".root.json"), toy_root(case))
            write(WORK / "answers" / f"{stem.name}.json", dict(seed=seed, **truth))


def verify_panel(output):
    from rd1572_worker import local_case

    results = []
    for n in (7, 9):
        for trial in range(4):
            label = f"toy-{n}-{trial}"
            stem = WORK / "inputs" / label
            case, root = local_case(stem.with_suffix(".json")), read(stem.with_suffix(".root.json"))
            truth = read(WORK / "answers" / f"{label}.json")
            domain = read(WORK / "runs" / f"{label}.domain.json")
            retained = WORK / "runs" / f"{label}.retained"
            expected = exhaustive_keys(case)
            assert signature(truth["q"], truth["T"]) in expected
            check_membership(domain, retained, truth)
            legal = banks(n, tuple(case.readers))
            with retained.open("rb") as stream:
                survivors = []
                for letter, stats in enumerate(domain["rows"]):
                    actual = {expand(code, n) for code in codes(stream, stats["surviving"])}
                    assert len(actual) == stats["surviving"]
                    assert stats["legal"] == len(legal[letter])
                    assert actual <= set(legal[letter])
                    survivors.append(actual)
                assert not stream.read(1)
            assert all(all(row in survivors[x] for x, row in enumerate(moves)) for _, moves in expected)
            original, _ = formula_keys(case, root)
            pruned, extra = formula_keys(case, root, domain)
            assert original == expected == pruned
            results.append(dict(label=label, seed=truth["seed"], cards=n,
                                partial=trial == 3, supplied_names=len(case.names),
                                move_sizes=[sum(x != y for x, y in enumerate(row)) for row in truth["T"]],
                                keys=len(expected), texts=len(set(expected.values())),
                                root_rows=[row["after_root"] for row in domain["rows"]],
                                surviving_rows=[row["surviving"] for row in domain["rows"]],
                                added=extra, residual_exclusions=sum(
                                    row["excluded_after_arc_units"] for row in domain["rows"])))
    assert sum(row["added"].get("clauses", 0) for row in results) > 0
    write(output, results)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    {"generate": generate, "verify": verify_panel}[action](*args)
