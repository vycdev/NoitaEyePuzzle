"""Verify name-free witnesses and compare the solver with complete tiny charts."""

import random
import time
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from runpy import run_path

from design import ARMS, BOUNDARY, HERE161, RESULTS, SOURCE_WIDTH, TYPES, WORK, load, no_doubles, record, save, utc
from residue import Residues, letter_assignment, value
from unknown_source import WIDTHS, assess

REPLAY = run_path(str(HERE161 / "replay.py"))
ENCRYPT = REPLAY["ENCRYPT"]
MATERIALIZE = REPLAY["materialize"]
MENU = REPLAY["independent_menu"]
CAPS = ("phase_budget", "letter_budget", "case_budget")


def chart(rows):
    return {(char, phase): glyph for char, phase, glyph in rows}


def literal_witness(packet, candidate, width):
    a, b, all_c = packet["observed"]
    c = all_c[:BOUNDARY + width]
    source, edited, alphabet = candidate["intact"], candidate["edited"], packet["alphabet"]
    first, shared = chart(candidate["a_chart"]), chart(candidate["shared_chart"])
    names = {(char, phase) for char in alphabet for phase in range(3)}
    for table in (first, shared):
        assert set(table) == names and set(table.values()) == set(range(3 * len(alphabet)))
    assert first != shared and len(source) == SOURCE_WIDTH
    edits = candidate["edits"]
    assert candidate["script"] == [[i, kind] for i, kind, _ in edits]
    assert MATERIALIZE(source, edits) == edited and all(site in range(4) for site, _, _ in edits)
    if len(edits) == 2:
        for choices in direct_scripts(source, alphabet, BOUNDARY, range(4), 1):
            assert edited != MATERIALIZE(source, choices)
    for site, kind, letter in edits:
        if kind == "substitution":
            assert letter != source[BOUNDARY + site]
    assert ENCRYPT(source, first)[:len(a)] == a
    assert ENCRYPT(edited, shared)[:len(b)] == b
    assert ENCRYPT(source, shared)[:len(c)] == c
    assert no_doubles(ENCRYPT(edited, shared)) and no_doubles(ENCRYPT(source, shared))


def verify_stable(packet, verdict, width):
    _, b, c = packet["observed"]
    c = c[:BOUNDARY + width]
    origins = list(range(SOURCE_WIDTH))
    for index, kind in reversed(verdict["script"]):
        at = BOUNDARY + index
        if kind == "insertion":
            origins.insert(at, None)
        elif kind == "deletion":
            origins.pop(at)
        else:
            origins[at] = None
    j, i = verdict["b"], verdict["c"]
    assert origins[j - 2:j + 1] == [i - 2, i - 1, i]
    assert b[j] != c[i]


def direct_scripts(text, alphabet, center, sites, max_edits=2):
    yield ()
    for n in range(1, max_edits + 1):
        for positions in combinations(sites, n):
            choices = []
            for site in positions:
                options = [(site, "deletion", None)]
                for char in alphabet:
                    options.append((site, "insertion", char))
                    if char != text[center + site]:
                        options.append((site, "substitution", char))
                choices.append(options)
            yield from product(*choices)


def tiny_brute(a, b, c, alphabet, length, center, sites, charts):
    """Decrypt C with every chart, append all completions and apply literal edits."""
    firsts = defaultdict(set)
    for chart_id, table in enumerate(charts):
        inverse = {glyph: char for (char, _), glyph in table.items()}
        text = "".join(inverse[glyph] for glyph in a)
        if ENCRYPT(text, table) == a:
            firsts[text].add(chart_id)

    witnessed = set()
    tested = Counter()
    for chart_id, table in enumerate(charts):
        inverse = {glyph: char for (char, _), glyph in table.items()}
        known = "".join(inverse[glyph] for glyph in c)
        if ENCRYPT(known, table) != c or not (firsts[known[:len(a)]] - {chart_id}):
            continue
        for suffix in product(alphabet, repeat=length - len(c)):
            text = known + "".join(suffix)
            if not no_doubles(ENCRYPT(text, table)):
                continue
            menu = MENU(text, alphabet, center, sites)
            for edits in direct_scripts(text, alphabet, center, sites):
                variant = MATERIALIZE(text, edits, center)
                k = "none" if not edits else edits[0][1] if len(edits) == 1 else "two_edits"
                tested["literal_edits"] += 1
                if menu[variant] != k:
                    continue
                glyphs = ENCRYPT(variant, table)
                if glyphs[:len(b)] == b and no_doubles(glyphs):
                    witnessed.add(tuple((site, kind) for site, kind, _ in edits))
    return witnessed, tested


def finite_checks():
    rng = random.Random(1610502)
    alphabet, center, sites, length = "AB", 4, (0, 1), 14
    keys = [(x, phase) for x in alphabet for phase in range(3)]
    charts = [dict(zip(keys, row)) for row in permutations(range(len(keys)))]
    totals = Counter()
    for index in range(30):
        kind = ARMS[index % len(ARMS)]
        while True:
            intact = "".join(rng.choices(alphabet, k=length))
            first, shared = rng.sample(charts, 2)
            a, full_c = ENCRYPT(intact, first)[:11], ENCRYPT(intact, shared)
            eligible = [variant for variant, k in MENU(intact, alphabet, center, sites).items()
                        if k == kind and no_doubles(ENCRYPT(variant, shared))]
            if no_doubles(full_c) and eligible:
                break
        b = ENCRYPT(rng.choice(eligible), shared)[:11]
        if index % 6 == 0:
            pinned = set(full_c[:4])
            movable = [label for label in range(6) if label not in pinned]
            reroute = dict(zip(movable, reversed(movable)))
            full_c = [reroute.get(glyph, glyph) for glyph in full_c]
        for cut in (12, 14):
            c = full_c[:cut]
            scored = assess(a, b, c, alphabet, f"tiny-{index}", length, center, sites)
            assert not any(row["status"] in CAPS for row in scored)
            direct, tested = tiny_brute(a, b, c, alphabet, length, center, sites, charts)
            assert direct == {row["script"] for row in scored if row["status"] == "viable"}
            totals.update(tested)
            totals["chart_pool_scans"] += 2 * len(charts)
            totals["registered_fixtures"] += 1
            totals["script_checks"] += len(scored)
    return totals


def algebra_checks():
    rng = random.Random(1610503)
    totals = Counter()
    for _ in range(160):
        n = rng.randrange(1, 6)
        equal = [rng.choices(range(3), k=n) for _ in range(rng.randrange(5))]
        unequal = [rng.choices(range(3), k=n) for _ in range(rng.randrange(5))]
        encode = lambda row: tuple(sum(1 << i for i, v in enumerate(row) if v == x) for x in (1, 2))
        form = Residues(n, [encode(row) for row in equal], [encode(row) for row in unequal],
                        float("inf"))
        dot = lambda row, vector: sum(x * y for x, y in zip(row, vector)) % 3
        expect = {assignment for assignment in product(range(3), repeat=n)
                  if all(dot(row, assignment) == 0 for row in equal)
                  and all(dot(row, assignment) != 0 for row in unequal)}
        actual = {tuple(value((1 << i, 0), form.vector(j)) for i in range(n))
                  for j in range(form.count)}
        assert actual == expect
        totals["residue_systems"] += 1
        ranks = [rng.randrange(3) for _ in range(n)]
        masks = [rng.randrange(1, 8) for _ in range(n)]
        slots = [tuple(range(2 * i, 2 * i + 2)) for i in range(3)]
        pairs = list(combinations(range(n), 2))
        clauses = [rng.sample(pairs, rng.randrange(1, min(len(pairs), 3) + 1))
                   for _ in range(rng.randrange(4))] if pairs else []
        found, capped = letter_assignment(ranks, masks, slots, clauses, float("inf"))
        expected = any(
            all(letters[i] != letters[j] or not (masks[i] & masks[j]) for i, j in pairs)
            and all(any(letters[i] != letters[j] for i, j in clause) for clause in clauses)
            for letters in product(*(slots[r] for r in ranks))
        )
        assert not capped and expected == (found is not None)
        totals["letter_systems"] += 1
    return totals


def main():
    utc_begin, clock = utc(), time.perf_counter()
    seal = load(RESULTS / "source_free_seal.json")
    assert seal["answers"] == record(WORK / "source_free_calls.json")
    assert seal["packets"] == record(WORK / "anonymous.json")
    truth = load(WORK / "edits.json")
    manifest = load(RESULTS / "inputs.json")
    assert manifest["edit_manifest"] == record(WORK / "edits.json")
    main = load(RESULTS / "grades.json")
    packets, calls = (load(WORK / f"{name}.json") for name in ("anonymous", "source_free_calls"))
    statuses, tally, detail = Counter(), defaultdict(Counter), {}
    for ident, packet in packets.items():
        answer = truth[ident]
        arm = answer["arm"]
        planting = [[site, kind] for site, kind, _ in answer["edits"]]
        detail[ident] = {"arm": arm, "widths": {}}
        for width in WIDTHS:
            entries = calls[ident][str(width)]
            witness = Counter()
            capped = Counter()
            for row in entries:
                status = row["status"]
                statuses[status] += 1
                if status == "viable":
                    literal_witness(packet, row, width)
                    witness[row["class"]] += 1
                elif status in CAPS:
                    capped[row["class"]] += 1
                elif status == "stable_glyph_conflict":
                    verify_stable(packet, row, width)
            planted, = [row for row in entries if row["script"] == planting]
            assert planted["status"] == "viable" or planted["status"] in CAPS
            potential = set(witness) | set(capped)
            assert set(main["cases"][ident]["counts"][f"C{width}"]) <= potential
            all_types_named = set(witness) == potential
            if len(potential) == len(witness) == 1:
                declared, = potential
            else:
                declared = None
            detail[ident]["widths"][str(width)] = {"call": declared, "witnesses": witness, "caps": capped,
                                                  "planted_script": planted["status"]}
            counts = tally[width, arm]
            counts["cases"] += 1
            counts["correct"] += declared == arm
            counts["wrong_one_edit"] += declared in TYPES and declared != arm
            counts["proven_rival"] += any(kind != arm for kind in witness)
            counts["proven_true_plus_rival"] += arm in witness and any(kind != arm for kind in witness)
            counts["unresolved_classes"] += not all_types_named
            counts["planted_script_capped"] += planted["status"] in CAPS
    assert statuses == seal["statuses"]
    audit = finite_checks() | algebra_checks()
    out = {
        "tally": {str(width): {arm: tally[width, arm] for arm in ARMS} for width in WIDTHS},
        "statuses": statuses, "cases": detail, "audits": audit,
        "start_utc": utc_begin, "end_utc": utc(), "seconds": time.perf_counter() - clock,
    }
    save(RESULTS / "source_free_grades.json", out)
    print({"tally": out["tally"], "statuses": statuses, "audits": audit, "seconds": out["seconds"]})


if __name__ == "__main__":
    main()
