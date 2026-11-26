"""Run predeclared synthetic glyph-misread pairs and crossed nulls."""
from functools import lru_cache
from hashlib import sha256
from math import comb, factorial, log2
from random import Random

from et1836_run import (CPU_CAP, FRESH, ORDER, OUT, PRIOR, WORK, begin, checked,
                        checkpoint, mask, prepare_workspace)
from et1836_tolerant import MAX_MISREADS, one_direction, split_terminal
from ft1578_runtime import ROOT, awake, pin, read, write

CASES = (0, 1, 2, "terminal", 3)
PILOT = ("fresh-en0", "fresh-fi0")
NEIGHBOURS = [tuple(x for x in range(83) if one_direction(x, g)) for g in range(83)]


def experiment_labels():
    return {
        "2": [("pilot", deck, 1, 0) for deck in PILOT],
        "3": [("main", deck, case, draw) for case in CASES
              for draw in range(2) for deck in ORDER],
        "4": [("rung840", deck, case, draw) for draw in range(2)
              for case in (1, 2) for deck in ORDER if "-fi" in deck],
    }


def case_id(row):
    cohort, deck, errors, draw = row
    return f"{cohort}-{deck}-{errors}-{draw}"


def seeds():
    return {case_id(row): {name: int.from_bytes(sha256(
        f"Noita/errtol-1836/v1/{case_id(row)}/{name}".encode()).digest()[:16], "big")
        for name in ("plant", "wrong_book_window", "wrong_key")}
        for rows in experiment_labels().values() for row in rows}


def iid_bound(supply):
    # If all 1027 in-deck observations are independent uniform draws. For
    # each complete legal key union over unsupplied letter choices as well.
    n, a, length = 83, 27, 1027
    key_count = (factorial(n) * n ** (a - 1)
                 * (1 + 2 * comb(n, 3) + 3 * comb(n, 4)) ** (a - 1))
    ball = sum(comb(length, k) * 11 ** k for k in range(4))
    log_fixed = log2(ball) - length * log2(n)
    return dict(independent_uniform_in_deck=dict(
                    fixed_witness_log2=log_fixed,
                    union_over_all_keys_and_latent_texts_log2=min(
                        0, log_fixed + log2(key_count) + (length - supply) * log2(a)),
                    terminal="Conditional on the observed framing. Each eligible extra terminal contributes no security."),
                matched_structured_null=dict(universal_probability_upper_bound=1,
                    reason="No independent-uniform assumption for a wrong book or a crossed key. "
                           "Ciphertext genuinely made from the offered text under another legal key is also a valid positive."))


def clean_encoding_control():
    from itertools import product

    from cg1426_pool import MeteredFormula
    from et1836_tolerant import GuardedReader, add_bound, observation_conflicts
    from fm1577_common import encrypt
    from wt1694_solver import solver_for

    with solver_for("stock") as solver:
        formula = MeteredFormula(solver)
        erase = [formula.fresh() for _ in range(6)]
        add_bound(formula, erase, MAX_MISREADS)
        for flags in product((False, True), repeat=len(erase)):
            assumptions = [lit if flag else -lit for lit, flag in zip(erase, flags, strict=True)]
            assert solver.solve(assumptions=assumptions) == (sum(flags) <= MAX_MISREADS)

    n, a = 7, 2
    sites = [0, 3]
    identity = list(range(n))
    rows = [identity, [1, 2, 0, 3, 4, 5, 6]]
    text = [[0, 1, 1, 0, 1], [0, 1, 0, 0, 1]]
    q = [1, 5, 2, 4, 0, 6, 3]
    packet = dict(n=n, a=a, moves=list(enumerate(rows)), names=list(enumerate(q)),
                  crib=[[x if i < 3 else None for i, x in enumerate(line)] for line in text],
                  ciphertext=encrypt(text, q, rows, sites))
    with solver_for("stock") as solver:
        pool = GuardedReader(MeteredFormula(solver), packet, [[site] for site in sites])
        pool.build()
        assert solver.solve(assumptions=[-lit for lit in pool.erased.values()])
        assert pool.model_key(solver.get_model(), full=True)["plaintext"] == text

    for deck in ORDER:
        assert not observation_conflicts(read(WORK / "decks" / f"{deck}.json"))
    return dict(cardinality_assignments=64, clean_messages=2, planted_clean_conflict_checks=4)


def freeze_protocol():
    from et1836_run import REVISION
    from fs1817_stages import commit, push

    begin(2, 12600)
    baseline = read(OUT / "STAGE1.json")
    supply = baseline["working_supply"]
    assert supply and len(baseline["cases"][str(supply)]) == 4
    assert all(row["exact"] for row in baseline["cases"][str(supply)].values())
    seed_path = OUT / "SEEDS.json"
    protocol_path = OUT / "PROTOCOL.json"
    write(seed_path, seeds())
    code = [pin(ROOT / "scripts" / f"et1836_{name}.py")
            for name in ("run", "worker", "experiment", "tolerant")]
    checkpoint(
        "PROTOCOL", status="FROZEN_BEFORE_CORRUPTION", reader_revision=REVISION, code=code,
        rule=read(OUT / "STAGE0.json")["rule"], stage1=pin(OUT / "STAGE1.json"),
        implementation_controls=clean_encoding_control(),
        clean_decks=read(OUT / "STAGE0.json")["decks"], seeds=pin(seed_path),
        working_supply=supply, ordered_cases=experiment_labels(), workers=1,
        ordinary_erasures=MAX_MISREADS, terminal_limit_per_message=1,
        seed_rule="Random.sample uniform distinct body coordinates, with one uniform legal in-deck "
                  "single-direction replacement per chosen position. One random message and one uniform "
                  "label 83..124 for an appended terminal control.",
        budget="Tolerant process CPU min(900, 3*deck's measured clean reader CPU). "
               "Exact control CPU min(300, 1.5*same clean CPU). "
               "Both fit inside the measured awake deadline and a 180-second closeout reserve.",
        input_condition="Hold the clean baseline's unsolved preparation fixed across labels within each deck "
                        "and supply. It uses clean glyphs and stated crib letters. No clean recovered key or "
                        "plaintext outside the stated supply is given to either worker. Scope comparison "
                        "isolates reader acceptance conditional on those proposals.",
        search="Separate out-of-deck appended terminals by shape. Certify exact reset and repeated-action "
               "path contradictions. Four disjoint supports prove no three-erasure witness. Use the "
               "exact reader's transport and independently guarded emissions in ranked letter scopes. "
               "An exact UNSAT core and certified observation supports guide relaxation. Erasure keeps "
               "the hidden letter and same advance/move. The admissible output set is limited to "
               "single-direction neighbors. The decoder must replay every emission and all deck actions "
               "forward and backward after independent physical substitution and rule checks.",
        nulls={
            "wrong_book_window": "Pair the observation with a fresh draw of windows from the other "
                                 "same-language book, with the same source recipe and supplied lengths.",
            "wrong_key": "Pair the target's true supplied letters with the other retained same-language "
                         "deck ciphertext made by an independently drawn key for its own text. Apply "
                         "the same error count or terminal model with its independent committed seed.",
        },
        null_bound=iid_bound(supply),
        pilot="Proceed if an exact case is proved keyless or at least one tolerant case finds all "
              "alterations and exactly replays the original clean ciphertext with a legal key.",
        main_success="At each k=0,1,2 require both draws on at least 3 of 4 decks to recover the "
                     "planted key modulo global rotation, with every alteration located or "
                     "a legal key replaying the original clean ciphertext. Record equivalent but "
                     "different keys separately. Require zero null accepts and zero clean erasures. "
                     "Unresolved nulls leave rejection unproved. Report k=3 and terminal separately.",
        scope="Synthetic diagnostic on previously opened decks. No Eye run or recovery gate credit.",
    )
    paths = [protocol_path, seed_path, OUT / "STAGE0.json", OUT / "GLYPH_NEIGHBOURS.json",
             OUT / "START.json", OUT / "STAGE0_START.json", OUT / "STAGE1_START.json",
             OUT / "STAGE1.json", OUT / "STAGE2_START.json", *(ROOT / spec["path"] for spec in code)]
    commit("Freeze step 1836 glyph-misread tolerance protocol and seeds", paths)
    revision = push()
    checkpoint("PUBLISHED", status="PUSHED_BEFORE_CORRUPTION", revision=revision,
               protocol=pin(protocol_path), seeds=pin(seed_path))


def corruption(packet, kind, seed):
    rng = Random(seed)
    copied = [line.copy() for line in packet["ciphertext"]]
    altered = []
    if kind == "terminal":
        m = rng.randrange(len(copied))
        t = len(copied[m])
        glyph = rng.randrange(83, 125)
        altered.append([m, t, None, glyph])
        copied[m].append(glyph)
    else:
        positions = [(m, t) for m, line in enumerate(copied) for t in range(len(line))]
        for m, t in sorted(rng.sample(positions, kind)):
            old = copied[m][t]
            new = rng.choice(NEIGHBOURS[old])
            altered.append([m, t, old, new])
            copied[m][t] = new
    return packet | {"ciphertext": copied}, altered


def packet_sources(source, deck, kind, row_seeds, *, controls, practice, books):
    supplied = source["packet"]
    plant, changes = corruption(supplied, kind, row_seeds["plant"])
    packets = {"plant": plant}
    planted_changes = {"plant": changes}
    if controls:
        tag = deck[:-1] + str(1 - int(deck[-1]))
        wrong, _ = practice.source(books[tag], row_seeds["wrong_book_window"])
        windows = [[letter if observed is not None else None
                    for letter, observed in zip(new, old, strict=True)]
                   for new, old in zip(wrong, supplied["crib"], strict=True)]
        assert windows != supplied["crib"]
        packets["wrong_book_window"] = plant | {"crib": windows}
        donor = read(WORK / "decks" / f"{tag}.json")
        assert donor["crib"] != supplied["crib"]
        crossed = supplied | {"ciphertext": donor["ciphertext"]}
        packets["wrong_key"], planted_changes["wrong_key"] = corruption(crossed, kind, row_seeds["wrong_key"])
    return packets, planted_changes


def run_reader(h, label, data, mode, end, budget):
    from fs1815_run import checked_timing
    from fs1795_reader import certify

    source = WORK / "inputs" / f"{label}.json"
    output = WORK / "workers" / f"{label}.json"
    write(source, data)
    if mode == "exact" and split_terminal(data["packet"])[1]:
        # The exact reader's paired crib/cipher wire shape admits no extra glyph.
        return dict(status="PROVED_KEYLESS", cpu_seconds=0, internal_cpu_seconds=0,
                    proof="The supplied framing has no letter or move for the extra glyph",
                    input=pin(source))
    phase = "letter-conflicts" if mode == "exact" else "tolerant"
    timing = checked_timing(h.simple_worker(
        label, phase, budget, source, output, end, max(.05, budget - min(4, .025*budget))))
    trace = read(output) or {}
    if timing["status"] == "FINISHED":
        status = trace["status"]
    else:
        status = timing["status"]
    proof = None
    if status == "LEGAL_KEY":
        proof = trace.get("proof")
        if mode == "exact":
            proof = certify(data["packet"], trace["key"]) | dict(misreads=[])
    return dict(status=status, cpu_seconds=timing["cpu_seconds"], input=pin(source),
                output=pin(output) if trace else None, timing=timing, proof=proof,
                internal_cpu_seconds=trace.get("cpu_seconds"))


@lru_cache(maxsize=4)
def opened_answer(deck):
    from fs1822_fresh import reveal

    return reveal(read(FRESH / "FRESH_INPUTS.json")["answers"][deck])


def grade_plant(record, deck, planted):
    from fs1808_diagnose import rotated_witness
    from fs1795_reader import certify

    if record.get("status") != "LEGAL_KEY":
        return None
    data = checked(record["input"])
    trace = checked(record["output"])
    key = trace["key"]
    clean = read(WORK / "decks" / f"{deck}.json")
    clean = clean | {"crib": data["packet"]["crib"]}
    (anchor,) = [i for i, menu in enumerate(data["menus"]) if menu == [0]]
    reference = rotated_witness(clean, opened_answer(deck), anchor)
    exact_key = all(key[field] == reference[field] for field in ("sites", "q", "T"))
    correct = sum(x == y for a, b in zip(key["plaintext"], reference["plaintext"], strict=True)
                  for x, y in zip(a, b, strict=True))
    expected = [row[:2] for row in planted if row[2] is not None]
    terminals = [row[:2] for row in planted if row[2] is None]
    proof = record.get("proof") or {}
    located = proof.get("misreads") == expected and [row[:2] for row in proof.get("terminals", [])] == terminals
    try:
        certify(clean, key)
        equivalent = True
    except AssertionError:
        equivalent = False
    return dict(exact_key=exact_key, correct_letters=correct, decoded=1027, located=located,
                replays_clean_cipher=equivalent, expected_misreads=expected, expected_terminals=terminals)


def run(stage):
    from fs1817_stages import git
    from lr1776_data import source_practice

    freeze = read(OUT / "PROTOCOL.json")
    for spec in freeze["code"]:
        checked_bytes = git("show", f"origin/main:{spec['path']}").stdout.encode()
        assert checked_bytes == (ROOT / spec["path"]).read_bytes()
    assert git("show", f"origin/main:{(OUT / 'PROTOCOL.json').relative_to(ROOT)}").stdout.encode() == (
        OUT / "PROTOCOL.json").read_bytes()
    assert git("show", f"origin/main:{(OUT / 'SEEDS.json').relative_to(ROOT)}").stdout.encode() == (
        OUT / "SEEDS.json").read_bytes()
    if stage == "3":
        assert read(OUT / "STAGE2.json")["status"] == "PASS"
    if stage == "4":
        assert read(OUT / "STAGE3.json")["status"] == "COMPLETE"
        assert freeze["working_supply"] > 840

    end = begin(stage, 1800 if stage == "4" else 12600)
    h, fit, panels = prepare_workspace(end)
    reader_freeze = read(PRIOR / "PANEL_FREEZE.json")
    stage1 = read(OUT / "STAGE1.json")["cases"]
    working = freeze["working_supply"]
    supply = 840 if stage == "4" else working
    row_seeds = read(OUT / "SEEDS.json")
    controls = stage == "3"
    cases = {}
    status = "COMPLETE"
    books = read(FRESH / "FRESH_BOOKS.json")["books"]
    practice = source_practice(books) if controls else None
    plan = experiment_labels()[stage]
    for group in plan:
        if awake() >= end:
            status = "AWAKE_LIMIT"
            break
        case = case_id(group)
        _, deck, kind, _ = group
        if stage == "4":
            # Re-mask existing 840-letter preparation or prepare it directly from
            # only those letters, once per deck. Budget retains its working-rung cap.
            row = stage1.get("840", {}).get(deck)
            cached = WORK / "inputs" / f"et1836-rung840-{deck}-base.json"
            if row:
                data = checked(row["input"])
            elif cached.exists():
                data = read(cached)
            else:
                from unittest.mock import patch

                clean = read(WORK / "decks" / f"{deck}.json")
                packet, _ = mask(clean, supply, reader_freeze["model"]["cuts"])
                rule = checked(reader_freeze["rule"])
                try:
                    with patch.object(panels, "WORK", WORK):
                        data, _ = panels.prepare(h, fit, reader_freeze, f"et1836-rung840-{deck}", packet, rule)
                except TimeoutError:
                    status = "AWAKE_LIMIT"
                    break
                data["rule"] = rule
                write(cached, data)
        else:
            data = checked(stage1[str(working)][deck]["input"])

        clean_cpu = stage1[str(working)][deck]["cpu_seconds"]
        budget = min(900, 3 * clean_cpu)
        packets, changes = packet_sources(data, deck, kind, row_seeds[case],
                                          controls=controls, practice=practice, books=books)
        result = dict(deck=deck, kind=kind, draw=group[-1], seeded_changes=changes,
                      supply=supply, clean_reader_cpu=clean_cpu, budget=budget, arms={})
        cases[case] = result
        runs = [("plant", "exact"), ("plant", "tolerant")]
        if controls:
            runs += [("wrong_book_window", "tolerant"), ("wrong_key", "tolerant")]
        for arm, mode in runs:
            if awake() >= end:
                status = "AWAKE_LIMIT"
                break
            label = f"et1836-{case}-{arm}-{mode}"
            verdict = run_reader(h, label, data | {"packet": packets[arm]}, mode,
                                 end, budget if mode == "tolerant" else min(CPU_CAP, 1.5 * clean_cpu))
            result["arms"][f"{arm}_{mode}"] = verdict
            checkpoint(f"STAGE{stage}", status="RUNNING", cases=cases)
        if status == "AWAKE_LIMIT":
            break

    checkpoint(f"STAGE{stage}_SEALED", status="SEALED_BEFORE_GRADING",
               plan_status=status, cases=cases,
               unstarted=[case_id(group) for group in plan if case_id(group) not in cases])
    for row in cases.values():
        for mode in ("exact", "tolerant"):
            verdict = row["arms"].get(f"plant_{mode}")
            if verdict:
                verdict["grade"] = grade_plant(verdict, row["deck"], row["seeded_changes"]["plant"])
    if stage == "2" and status == "COMPLETE":
        passed = any(
            row["arms"]["plant_exact"]["status"] == "PROVED_KEYLESS"
            or ((row["arms"]["plant_tolerant"].get("grade") or {}).get("replays_clean_cipher", False)
                and (row["arms"]["plant_tolerant"].get("grade") or {}).get("located", False))
            for row in cases.values())
        status = "PASS" if passed else "PILOT_STOP"
    return checkpoint(f"STAGE{stage}", status=status, cases=cases, working_supply=supply)


if __name__ == "__main__":
    import sys

    from ft1578_runtime import environment

    environment(WORK / "tmp")
    (freeze_protocol if sys.argv[1] == "freeze" else lambda: run(sys.argv[1]))()
