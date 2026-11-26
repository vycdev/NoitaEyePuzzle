"""Independent finite-key checks and eight practice controls for step 1849."""
from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
from math import factorial
from random import Random
from time import process_time
from types import SimpleNamespace

from pysat.solvers import Minisat22

from rr1849_inputs import (CUTS_720, OUT, RECENT, ROOT, begin, checked, checkpoint, pin, read,
                          rotate, supplied, verify)
from rr1849_refuter import ReturnFormula, ReturnProbe

TOY_SEED = 184900
WRONG_SEED = 184901


@cache
def legal_rows(n):
    """Construct the literal permutation list independently of SAT factors."""
    identity = tuple(range(n))
    rows = [identity]
    for a, b, c in combinations(range(n), 3):
        for images in ((b, c, a), (c, a, b)):
            row = list(identity)
            row[a], row[b], row[c] = images
            rows.append(tuple(row))
    for a, b, c, d in combinations(range(n), 4):
        for partner, third, fourth in ((b, c, d), (c, b, d), (d, b, c)):
            row = list(identity)
            row[a], row[partner], row[third], row[fourth] = partner, a, fourth, third
            rows.append(tuple(row))
    assert len(rows) == len(set(rows))
    return tuple(rows)


def factor_check(n):
    identity = list(range(n))
    seen = {tuple(identity)}
    for a, b, d in combinations(range(n), 3):
        for c in range(d):
            row = identity.copy()
            row[a], row[b] = row[b], row[a]
            row[c], row[d] = row[d], row[c]
            assert tuple(row) not in seen
            seen.add(tuple(row))
    assert seen == set(legal_rows(n))
    return len(seen)


def separated(sites, n):
    return len(sites) == len(set(sites)) and all((s + 1) % n not in sites for s in sites)


def lit_encrypt(text, reset, rows, sites):
    outputs = []
    for body in text:
        deck = reset[:]
        glyphs = []
        for x in body:
            glyphs.append(deck[sites[x]])
            deck = [deck[(source + 1) % len(deck)] for source in rows[x]]
        outputs.append(glyphs)
    return outputs


def count_keys(packet, sites):
    """Enumerate every legal action tuple and count all reset completions."""
    n = packet["n"]
    rows = legal_rows(n)
    fixed = dict(packet["moves"])
    identity = tuple(range(n))
    domains = [rows if x not in fixed and x else [fixed.get(x, identity)]
               for x in range(packet["a"])]
    steps = {row: tuple((p + 1) % n for p in row) for row in rows}
    text = [[(x, glyph) for x, glyph in zip(body, cipher, strict=True) if x is not None]
            for body, cipher in zip(packet["crib"], packet["ciphertext"], strict=True)]
    # The oracle enumerates fully supplied toy sequences. The refuter also accepts
    # missing letters, in which case its independently checked projection is weaker.
    assert supplied(packet) == sum(map(len, packet["crib"]))
    total, checked_rows = 0, 0
    for key_rows in product(*domains):
        checked_rows += 1
        targets = [steps[tuple(row)] for row in key_rows]
        reset = {}
        named = set()
        valid = True
        for body in text:
            positions = identity
            for x, glyph in body:
                p = positions[sites[x]]
                if p in reset:
                    if reset[p] != glyph:
                        valid = False
                        break
                elif glyph in named:
                    valid = False
                    break
                else:
                    reset[p] = glyph
                    named.add(glyph)
                positions = tuple(positions[j] for j in targets[x])
            if not valid:
                break
        if valid:
            total += factorial(n - len(reset))
    return total, checked_rows


def toy_checks(bridge, stop):
    rng = Random(TOY_SEED)
    results = []
    for n, a in ((7, 3), (9, 4), (11, 5), (13, 5)):
        layouts = [sites for others in permutations(range(2, n - 1), a - 1)
                   if separated(sites := (0, *others), n)]
        for trial in range(12):
            sites = rng.choice(layouts)
            legal = legal_rows(n)
            rows = [legal[0], *(rng.choice(legal) for _ in range(a - 1))]
            if trial % 4 == 0:
                rows[-1] = legal[0]
            reset = rng.sample(range(n), n)
            text = [[rng.randrange(a) for _ in range(length)] for length in (4, 7, 13, 22)]
            fixed = [[0, list(rows[0])]]
            if n != 7:
                open_row = rng.randrange(1, a)
                fixed += [[x, list(rows[x])] for x in range(1, a) if x != open_row]
            packet = dict(n=n, a=a, names=[], moves=fixed, crib=text,
                          ciphertext=lit_encrypt(text, reset, rows, sites))
            formula = ReturnFormula(packet, {0: 0})
            key = dict(sites=sites, T=rows)
            choices = rng.sample([other for other in layouts if other != sites], min(8, len(layouts)) - 1)
            with ReturnProbe(formula, bridge, stop) as probe:
                with Minisat22(bootstrap_with=formula.cnf) as witness_check:
                    assert witness_check.solve(assumptions=formula.physical_pins(key))
                for layout in [sites, *choices]:
                    started = process_time()
                    exact, enumerated = count_keys(packet, layout)
                    row = probe.check(dict(enumerate(layout)))
                    assert not exact or row["status"] == "SURVIVES", (n, trial, exact, row)
                    assert layout != sites or exact
                    results.append(dict(n=n, a=a, trial=trial, layout=layout, planted=layout == sites,
                                        exact_keys=exact, row_assignments=enumerated,
                                        verdict=row["status"], detail=row["detail"],
                                        cpu_seconds=round(process_time() - started, 7)))
    counts = Counter((row["exact_keys"] > 0, row["verdict"]) for row in results)
    assert len(results) >= 200 and counts[True, "REFUTED"] == 0
    return dict(seed=TOY_SEED, rows=results, feasible=counts[True, "SURVIVES"],
                infeasible_refuted=counts[False, "REFUTED"],
                infeasible_survived=counts[False, "SURVIVES"],
                exact_row_assignments=sum(row["row_assignments"] for row in results),
                legal_move_counts={n: factor_check(n) for n in range(7, 14)})


def practice_cases():
    stage0 = read(OUT / "STAGE0.json")
    pilot = read(RECENT / "PILOT_INPUTS.json")
    grade = read(RECENT / "STAGE2.json")["cases"]
    previous = read(ROOT / "results/freesite9_1830_20261126/GRADE1820.json")
    oracle = read(RECENT / "STAGE1.json")["decision"]
    known = read(RECENT / "STAGE0.json")["known"]["input"]
    cases = [
        ("840-en-1839", stage0["case"], stage0["witness"], "exact archive replay"),
        ("840-en-oracle-1822", oracle["input"], oracle["witness"], "exact archive replay"),
        ("840-fi-sealed-1820", *[
            verify(previous["cases"]["sealed-fi1"]["decision"][part],
                   ROOT / "generated/freesite9_1830/grade1820" /
                   ("inputs" if part == "input" else "workers") /
                   previous["cases"]["sealed-fi1"]["decision"][part]["path"].rsplit("/", 1)[-1])
            for part in ("input", "witness")], "exact archive replay"),
        ("840-fi-opened-1817", pilot["sources_840"]["opened-fi0"],
         grade["opened-fi0"]["evaluation_reference"], "exact archive replay"),
        ("720-en-known-reslice", known, None, "planted key, resliced at 720"),
        ("720-en-dev-1822", grade["dev-en-2"]["decision"]["input"],
         grade["dev-en-2"]["decision"]["witness"], "legal archive replay, 1,025/1,027"),
        ("720-fi-dev-1822", grade["dev-fi-1"]["decision"]["input"],
         grade["dev-fi-1"]["decision"]["witness"], "exact archive replay"),
        ("720-fi-fresh-1822", stage0["panel720"]["fresh-fi0"]["input"],
         stage0["panel720"]["fresh-fi0"]["reference_witness"], "legal archive replay, 1,025/1,027"),
    ]
    for label, source, witness, origin in cases:
        record = checked(source)
        packet = record["packet"]
        key = checked(witness) if witness else record["key"]
        if witness is None:
            packet = packet | {"crib": [b[:s] + [None] * (len(b) - s)
                                        for b, s in zip(packet["crib"], CUTS_720, strict=True)]}
        assert supplied(packet) == int(label[:3])
        yield label, packet, key, dict(input=source, witness=witness, provenance=origin)


def practice_checks(bridge, stop):
    from fs1795_reader import certify

    rng = Random(WRONG_SEED)
    controls = {}
    for label, packet, key, refs in practice_cases():
        n = packet["n"]
        key = rotate(key, key["sites"][26], n)
        replay = certify(packet, key)
        formula = ReturnFormula(packet, {26: 0})
        pins = dict(enumerate(key["sites"]))
        candidates = [(x, p) for x in range(26) for p in range(n) if pins[x] != p
                      and separated(list((pins | {x: p}).values()), n)]
        assert candidates
        faults = rng.sample(candidates, min(6, len(candidates)))
        with Minisat22(bootstrap_with=formula.cnf) as witness_check:
            assert witness_check.solve(assumptions=formula.physical_pins(key)), label
        with ReturnProbe(formula, bridge, stop) as probe:
            verdict = probe.check(pins, propagation_only=True)
            assert verdict["status"] == "SURVIVES", (label, verdict)
            root_faults = []
            root_begin = process_time()
            for x, p in candidates:
                mutation = probe.check(pins | {x: p}, propagation_only=True)
                if mutation["status"] == "REFUTED":
                    root_faults.append(mutation)
            root_cpu = process_time() - root_begin
            wrong = [dict(letter=x, site=p, result=probe.check(pins | {x: p})) for x, p in faults]
        controls[label] = dict(**refs, replay=replay, formula=formula.fingerprint(),
                               true_layout_verdict=verdict, physical_support_witness=True,
                               wrong_injections=wrong, root_faults_checked=len(candidates),
                               root_faults_refuted=len(root_faults), root_faults_cpu_seconds=root_cpu,
                               root_faults=root_faults)
        checkpoint("STAGE1_PROGRESS", status="RUNNING", controls=controls)
        print(label, verdict["detail"], sum(row["result"]["status"] == "REFUTED" for row in wrong),
              "/", len(wrong), "bounded; root", len(root_faults), "/", len(candidates), flush=True)
    assert len(controls) == 8
    assert any(case["root_faults"] or any(row["result"]["status"] == "REFUTED"
                                        for row in case["wrong_injections"])
               for case in controls.values())
    return controls


def proof_smoke(bridge, stop):
    """Require a real proof addition for a contradiction beyond unit propagation."""
    formula = SimpleNamespace(cnf=[[1], *[[-2, a, b] for a in (-3, 3) for b in (-4, 4)]],
                              assumptions=lambda partial: [partial[0]])
    with ReturnProbe(formula, bridge, stop) as probe:
        verdict = probe.check({0: 2})
        assert verdict["detail"] == "proved-unsat" and verdict["certificate"]["rup_additions"] > 0
        assert probe.check({0: -2})["status"] == "SURVIVES"
    return verdict


def main():
    stop = begin(1)
    stage0 = read(OUT / "STAGE0.json")
    assert stage0["status"] == "PASS"
    bridge = verify(stage0["deadline_bridge"])["path"]
    proof = proof_smoke(bridge, stop)
    toys = toy_checks(bridge, stop)
    checkpoint("STAGE1_TOYS", status="PASS", **toys)
    print("toys", len(toys["rows"]), toys["feasible"], toys["infeasible_refuted"], flush=True)
    controls = practice_checks(bridge, stop)
    row = checkpoint("STAGE1", status="PASS", toy_receipt=pin(OUT / "STAGE1_TOYS.json"),
                     controls=controls, wrong_seed=WRONG_SEED, proof_smoke=proof)
    print("Stage 1", row["status"], row["awake_seconds"], flush=True)


if __name__ == "__main__":
    main()
