"""Brute-force, CP, fault injection, and the pre-pilot protocol freeze."""
from importlib.metadata import version
from itertools import permutations, product
import subprocess

from ortools.sat.python import cp_model

from ca1843_inputs import (OUT, ROOT, WORK, awake, certify, checkpoint, masked,
                           pin, read, stage, write)
from ca1843_run import (CAPS, CONTROL, MAX_PRODUCT_BITS, NATIVE, apply, cp_solver, position_sample,
                        projected_queries, run_native, source_case, text_fingerprint)
from ft1578_runtime import environment

SEQUENCE = [("en1", "L93"), ("fi0", "L93"), ("fi1", "L93"),
            ("en0", "L50"), ("fi0", "L50"), ("en0", "L20"), ("fi0", "L20")]


def forward(plaintext, reset, rows, sites):
    """Literal pull model. Each step allocates an independent new deck."""
    emitted = []
    for line in plaintext:
        deck = reset[:]
        output = []
        for letter in line:
            output.append(deck[sites[letter]])
            deck = [deck[(source + 1) % len(deck)] for source in rows[letter]]
        emitted.append(output)
    return emitted


def brute_decode(cipher, crib, reset, rows, sites):
    """Brute-force read via equality at the readers, then turn the deck."""
    all_letters = []
    for message, known in zip(cipher, crib, strict=True):
        deck = reset
        text = []
        for glyph, supplied in zip(message, known, strict=True):
            matches = [x for x, site in enumerate(sites) if deck[site] == glyph]
            if not matches or (supplied is not None and matches[0] != supplied):
                return None
            letter = matches[0]
            text.append(letter)
            rotated = deck[1:] + deck[:1]
            deck = tuple(rotated[old] for old in rows[letter])
        all_letters.extend(text)
    return tuple(all_letters)


def small_cp(packet):
    """Full W4 constraints, with unrestricted reset and nonzero move rows."""
    n, a = packet["n"], packet["a"]
    model = cp_model.CpModel()
    reset = [model.new_int_var(0, n - 1, f"q_{j}") for j in range(n)]
    model.add_all_different(reset)
    moves = []
    for x in range(a):
        row = [model.new_int_var(0, n - 1, f"r_{x}_{j}") for j in range(n)]
        model.add_all_different(row)
        support = []
        for j, entry in enumerate(row):
            moved = model.new_bool_var(f"moved_{x}_{j}")
            model.add(entry != j).only_enforce_if(moved)
            model.add(entry == j).only_enforce_if(~moved)
            support.append(moved)
        model.add(sum(support) <= (4 if x else 0))
        moves.append(row)
    words = []
    for m, (cipher, crib) in enumerate(zip(packet["ciphertext"], packet["crib"], strict=True)):
        deck = reset
        for t, (glyph, supplied) in enumerate(zip(cipher, crib, strict=True)):
            x = model.new_int_var(0, a - 1, f"text_{m}_{t}")
            words.append(x)
            if supplied is not None:
                model.add(x == supplied)
            model.add_element(x, [deck[s] for s in packet["sites"]], glyph)
            if t + 1 == len(cipher):
                continue
            next_deck = [model.new_int_var(0, n - 1, f"deck_{m}_{t}_{j}") for j in range(n)]
            for j in range(n):
                source = model.new_int_var(0, n - 1, f"source_{m}_{t}_{j}")
                model.add_element(x, [row[j] for row in moves], source)
                model.add_element(source, deck[1:] + deck[:1], next_deck[j])
            deck = next_deck
    return model, words, reset, moves


def cp_texts(packet, true_text, expected):
    # Check every position explicitly, including supplied positions.
    model, words, reset, moves = small_cp(packet)
    solver = cp_solver(15)
    for p, x in enumerate(true_text):
        query = model.new_bool_var(f"change_{p}")
        model.add(words[p] != x).only_enforce_if(query)
        model.clear_assumptions()
        model.add_assumption(query)
        status = solver.solve(model)
        target_has_alternative = any(text[p] != x for text in expected)
        assert status in (cp_model.OPTIMAL, cp_model.INFEASIBLE)
        assert target_has_alternative == (status == cp_model.OPTIMAL), p

    model, words, reset, moves = small_cp(packet)
    seen = set()
    while True:
        status = solver.solve(model)
        if status == cp_model.INFEASIBLE:
            break
        assert status == cp_model.OPTIMAL
        text = tuple(solver.value(x) for x in words)
        assert text not in seen and text in expected
        key = [solver.value(value) for value in reset]
        rows = [[solver.value(value) for value in row] for row in moves]
        assert brute_decode(packet["ciphertext"], packet["crib"], tuple(key), rows, packet["sites"]) == text
        seen.add(text)
        model.add_forbidden_assignments(words, [text])
    assert seen == expected
    return seen


def brute_texts(packet, truth):
    n, a = packet["n"], packet["a"]
    permutations_n = list(permutations(range(n)))
    anchors = {packet["sites"][known[0]]: cipher[0]
               for cipher, known in zip(packet["ciphertext"], packet["crib"], strict=True)
               if known[0] is not None}
    resets = [row for row in permutations_n if all(row[s] == g for s, g in anchors.items())]
    identity = tuple(range(n))
    variants = [row for row in permutations_n if sum(i != j for i, j in enumerate(row)) <= 4]
    text_sets = {scope: set() for scope in ("full", "narrow", "wide")}
    original_q = tuple(truth["q"])
    original_rows = [tuple(row) for row in truth["T"]]
    planted_support = [{i for i, j in enumerate(row) if i != j} for row in original_rows]
    for nonzero in product(variants, repeat=a - 1):
        rows = (identity, *nonzero)
        touched = [x for x, row in enumerate(rows) if row != original_rows[x]]
        outside = sorted(sum(i != j and i not in planted_support[x] for i, j in enumerate(rows[x]))
                         for x in touched)
        for reset in resets:
            text = brute_decode(packet["ciphertext"], packet["crib"], reset, rows, packet["sites"])
            if text is None:
                continue
            text_sets["full"].add(text)
            reset_diff = sum(x != y for x, y in zip(reset, original_q, strict=True))
            if not touched or (reset_diff == 0 and len(touched) == 1):
                text_sets["narrow"].add(text)
            if (reset_diff == 2 and outside == [0]) or (reset_diff == 0 and outside in ([0, 0], [0, 1])):
                text_sets["wide"].add(text)
    return text_sets, len(resets) * len(variants) ** (a - 1)


def toy_checks(deadline, sites, truth, masks):
    flat = tuple(x for row in truth["plaintext"] for x in row)
    deck = dict(n=6, a=len(sites), sites=sites, names=[], moves=[[0, truth["T"][0]]])
    deck["ciphertext"] = forward(truth["plaintext"], truth["q"], truth["T"], deck["sites"])
    rows = []
    for cuts in masks:
        packet = masked(deck, truth, cuts)
        expected, trials = brute_texts(packet, truth)
        full = cp_texts(packet, flat, expected["full"])
        rounds = {}
        for mode in CAPS:
            scope, witnesses = run_native(packet, truth, position_sample(packet), mode, deadline)
            assert scope["status"] == "COMPLETE"
            decoded = set()
            for witness in witnesses:
                key = apply(truth, [witness])
                assert forward(key["plaintext"], key["q"], key["T"], deck["sites"]) == deck["ciphertext"]
                text = tuple(x for row in key["plaintext"] for x in row)
                assert text in expected["full"]
                assert all(x is None or x == y for crib, line in zip(packet["crib"], key["plaintext"], strict=True)
                           for x, y in zip(crib, line, strict=True))
                decoded.add(text)
            if mode == "wide" and len(sites) > 2:
                # The seeded rejoin arm can add legal texts beyond the
                # independently enumerated direct pairs and mixed keys.
                assert expected[mode] - {flat} <= decoded
            else:
                assert decoded == expected[mode] - {flat}, (mode, decoded, expected[mode])
            points = position_sample(packet)
            outcomes = projected_queries(points, witnesses, complete=True)
            assert all((q["status"] == "SAT") == any(
                t[sum(map(len, truth["plaintext"][:m])) + p] != truth["plaintext"][m][p]
                for t in decoded) for q, (m, p) in zip(outcomes, points, strict=True))
            rounds[mode] = dict(alternative_texts=len(decoded), certified_keys=len(witnesses),
                                direct_expected=len(expected[mode] - {flat}), kernel_counts=scope["counts"])
        rows.append(dict(alphabet=len(sites), cuts=cuts, brute_keys=trials, full_texts=[list(t) for t in sorted(full)],
                         positions_compared=len(flat), neighbourhoods=rounds))
    assert any(len(row["full_texts"]) > 1 for row in rows)
    return rows


def make_freeze():
    deadline = stage(1, 3000)
    source = read(OUT / "STAGE0.json")
    assert source["status"] == "PASS"
    compiler = ["clang++", "-O3", "-std=c++17", "-Wall", "-Wextra", "-Werror",
                "scripts/ca1843_search.cpp", "-o", str(NATIVE.relative_to(ROOT))]
    subprocess.run(compiler, check=True, timeout=120)
    toy = toy_checks(deadline, [0, 3], dict(q=[2, 0, 5, 3, 1, 4],
                     T=[list(range(6)), [2, 1, 4, 3, 5, 0]],
                     plaintext=[[0, 1, 0], [1, 0, 1], [0, 1]]), ([0, 0, 0], [1, 1, 1]))
    toy += toy_checks(deadline, [0, 2, 4], dict(q=[2, 0, 5, 3, 1, 4],
                      T=[list(range(6)), [2, 1, 4, 3, 5, 0], [1, 0, 4, 3, 2, 5]],
                      plaintext=[[0, 1, 2], [1, 2, 0], [2, 1, 0]]), ([1, 1, 1], [2, 2, 1]))

    # An actual full-size physical replay rejects one altered glyph.
    packet, truth = source_case("en0", "L93", source, {})
    certify(packet, truth)
    mutant = dict(packet, ciphertext=[row[:] for row in packet["ciphertext"]])
    mutant["ciphertext"][0][-1] = (mutant["ciphertext"][0][-1] + 1) % packet["n"]
    try:
        certify(mutant, truth)
    except AssertionError:
        pass
    else:
        raise AssertionError("Physical replay accepted the edited ciphertext")

    # All target disequalities directly contradict the supplied cells.
    packet = masked(packet, truth, list(map(len, truth["plaintext"])))
    queries = [(m, p) for m, row in enumerate(packet["crib"]) for p in range(len(row))]
    assert len(queries) == 1027 and all(packet["crib"][m][p] == truth["plaintext"][m][p] for m, p in queries)
    full = projected_queries(queries, [], complete=True)
    assert all(q["status"] == "UNSAT" for q in full)
    native, witnesses = run_native(packet, truth, queries, "narrow", deadline)
    assert native["status"] == "COMPLETE" and not witnesses
    checkpoint("STAGE1", status="PASS", toy=toy, wrong_glyph_rejected=True,
               wrong_glyph_witness="Full-size planted EN0 key/text against one changed last glyph of message 0.",
               supplied_full=dict(witnesses=0, contradictory_queries=len(full), native=native))

    older = read(ROOT / "results/prefixw4_1837_20261126/STAGE0.json")["opening_geometry"]
    openings = [max(d for i, j, d in older["opening_pairs"] if m in (i, j)) for m in range(9)]
    cuts = {f"L{length}": [min(n, max(length, opening))
                            for n, opening in zip(older["lengths"], openings, strict=True)]
            for length in (93, 50, 20)}
    samples, supplies = {}, {}
    for name, rung in [(CONTROL, "floor720"), ("en0", "L93"), *SEQUENCE]:
        packet, truth = source_case(name, rung, source, cuts)
        sample = position_sample(packet)
        if name != CONTROL:
            expected = masked(packet, truth, cuts[rung])
            assert expected["crib"] == packet["crib"]
        if rung == "L93":
            assert len(sample) >= 60
        key = f"{rung}-{name}"
        samples[key] = sample
        supplies[key] = sum(x is not None for row in packet["crib"] for x in row)

    assert awake() < deadline
    software = ["scripts/ca1843_inputs.py", "scripts/ca1843_run.py",
                "scripts/ca1843_checks.py", "scripts/ca1843_search.cpp"]
    write(OUT / "FREEZE.json", dict(
        status="FROZEN_BEFORE_PILOT", puzzle="W4 83 cards, common reset, fixed supplied readers, advance +1 then pull move, identity row 0",
        provenance=pin(OUT / "STAGE0.json"), controls=pin(OUT / "STAGE1.json"),
        code=[pin(ROOT / file) for file in software], compiler=compiler, native=pin(NATIVE),
        ortools=version("ortools"), workers=1, cp_wall_s_per_position=4,
        stage_order=["floor720-floor-en1", "L93-en0"], stage3_order=SEQUENCE,
        control_stop_fraction=0.02, power="Compare floor and EN0; >10% EN0 is informative alone. Near-zero cases report neighbourhood UNSAT and cap rates.",
        cuts=cuts, shared_opening_depths=openings, supplies=supplies, samples=samples,
        mask_rule="Cut each body at min(body length, max(L, maximum shared opening depth for that body)).",
        sample_rule="Per body select seven evenly spaced ranks of hidden positions, including both ends, or all hidden positions if fewer than seven. Integer quantiles round down.",
        neighbourhoods={
            "narrow": dict(cpu_s=CAPS["narrow"], rules=[
                "Any one unfixed nonzero W4 move row, with all reset names and other rows planted.",
                "Any permutation of unfixed reset names, with all rows planted."]),
            "wide": dict(cpu_s=CAPS["wide"], rules=[
                "Two unfixed nonzero rows, with one row restricted to its planted moved sites and the other allowed at most one moved site outside its planted support.",
                "One such row plus an arbitrary transposition between unfixed reset names.",
                "One unfixed nonzero row with at most one moved site outside its planted support, plus the unique legal second row proposed by immediately rejoining the full planted deck after the first changed legal read in a seed message. Run each proposed key over all messages."]),
        }, per_deck_cpu_s=sum(CAPS.values()), cap_scope="Shared by all position queries in each round. CPU time is process CPU. A missed target remains capped when either round was incomplete.",
        widen_rule="Once when at least one target lacks a witness.",
        witness_retention="First 128 distinct texts in each round plus the least-changing encountered key per sampled target in that round. Verify every retained certificate independently.",
        product_rule=f"Greedy minimum-change order; require disjoint changed text positions and letter names, move rows and reset sites. Independently replay all subsets, at most {MAX_PRODUCT_BITS} product bits. Also count the union with the direct witnesses.",
        neighbourhood_limits="UNSAT is confined to the union of the enumerated key neighbourhoods. No inference of global uniqueness from a negative. No language prior.",
    ))


if __name__ == "__main__":
    environment(WORK / "tmp")
    make_freeze()
