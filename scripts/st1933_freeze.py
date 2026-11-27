"""Freeze window rules, direct-letter draws, matched shuffles and finite checks."""

import json
from random import Random

from cd1917_intake import audit, pin, read
from dw1923_run import brute, projected_key
from lf1927_inputs import direct_cells, policy_for, reduce_crib, same_bytes, shuffle
from lw1929_freeze import cipher_ties, false_window_toy, new_wire, tie_grade, toy_case
from st1933_intake import (
    begin, checkpoint, compile_engine, DECKS, ENGLISH, ENGINE, finish_native, G_ENGINE,
    G_SOURCE, intake, materials, OLD, OUT, PLACEMENT, ROOT, setup, SOURCE, start_native, WORK,
)
from st1933_preferences import build_source, INCLUDE

ARMS = ("G", "GP", "GI")
DRAWS = ("R1", "R2", "R3")
RUNGS = (240, 160, 100, 60, 0)
CAPS = (10, 60, 300)
PILOT = (("FA-360", "R1", 240), ("FB-360", "R1", 160))
R3_SEED = 193301
TOY_SEED = 193302
MISPLACE_OFFSET = 7


def pairs(windows, trim=0, body_lengths=None):
    return sorted({
        (b, t + k, c, u + k if body_lengths is None else (u + k + MISPLACE_OFFSET) % body_lengths[c])
        for b, t, c, u, width in windows for k in range(trim, width - trim)
    })


def coverage(ties):
    return len({cell for b, t, c, u in ties for cell in ((b, t), (c, u))})


def trim_from_fa():
    previous = read(OLD / "TIES.json")["decks"]["FA-360"]
    wrong = set(map(tuple, previous["relabelled"]["wrong"]))
    trials = []
    for t in range(1 + max(window[-1] for window in previous["windows"]) // 2):
        retained = pairs(previous["windows"], t)
        trials.append(dict(t=t, count=len(retained), wrong=len(wrong.intersection(retained))))
        if retained and trials[-1]["wrong"] == 0:
            return t, trials
    raise AssertionError("No nonempty error-free trim on the FA calibration audit")


def write_wire(path, packet, policy, arm, ties, reset=None):
    reset = [-1] * packet["n"] if reset is None else reset
    new_wire(path, packet, reset, policy, ties if arm == "GI" else [])
    if arm == "GP":
        with path.open("a") as stream:
            stream.write(f"{len(ties)}\n")
            stream.writelines(f"{b} {t} {c} {u}\n" for b, t, c, u in ties)
    return pin(path)


def wire_panel(trim):
    previous = read(PLACEMENT)
    old = read(OLD / "FREEZE.json")
    draws, profiles, wires = {}, {}, {}
    for index, deck in enumerate((*DECKS, ENGLISH)):
        packet, mask, truth = materials(deck)
        pool = direct_cells(packet, mask, truth, 600 if deck == ENGLISH else 360)
        draws[deck] = {draw: previous["placement"][deck]["cell_order"][draw] for draw in DRAWS[:2]}
        draws[deck]["R3"] = Random(R3_SEED + 100 * index).sample(pool, len(pool))
        assert all(set(map(tuple, seq)) == set(pool) and len(seq) == len(pool)
                   for seq in draws[deck].values())
        profiles[deck] = {}
        windows, opening, raw = cipher_ties(packet["ciphertext"])
        trimmed = pairs(windows, trim)
        assert raw == pairs(windows)
        profiles[deck] = dict(windows=windows, opening=tie_grade(opening, truth["plaintext"]),
                              raw=tie_grade(raw, truth["plaintext"]) | dict(cells=coverage(raw)),
                              trimmed=tie_grade(trimmed, truth["plaintext"]) | dict(cells=coverage(trimmed)),
                              retained_windows=sum(w[-1] > 2 * trim for w in windows))
        policy = policy_for(packet, truth, "all")
        for draw in DRAWS if deck in DECKS else ("R1",):
            rungs = (360, *RUNGS) if deck in DECKS else (100, 60, 0)
            for rung in rungs:
                tag = f"{deck}_{draw}_all_{rung}"
                plant = reduce_crib(packet, map(tuple, draws[deck][draw][:rung]))
                seed = previous["seeds"]["shuffle"] + 1000 * index + rung
                null, changed = shuffle(plant, seed)
                wires[tag] = dict(shuffle_seed=seed, shuffle_changed=changed, files={})
                for kind, puzzle in (("plant", plant), ("shuffle", null), ("misplaced", plant)):
                    hits = cipher_ties(null["ciphertext"])[0] if kind == "shuffle" else windows
                    lengths = list(map(len, puzzle["ciphertext"])) if kind == "misplaced" else None
                    files = wires[tag]["files"][kind] = {}
                    for arm in ARMS if kind != "misplaced" else ("GP", "GI"):
                        ties = [] if arm == "G" else pairs(hits, trim if arm == "GI" else 0, lengths)
                        if lengths is not None:
                            assert len(ties) == len(trimmed if arm == "GI" else raw)
                        path = WORK / "wires" / tag / f"{kind}.{arm}.txt"
                        files[arm] = write_wire(path, puzzle, policy, arm, ties) | dict(ties=len(ties))
                        if arm == "G" and tag in old["wires"]:
                            same_bytes(files[arm], old["wires"][tag]["files"][kind]["G"])
    return draws, profiles, wires


def finite_checks(deadline, trim):
    rng = Random(TOY_SEED)
    cases = []
    for index in range(36):
        packet, reset, policy, plant = (toy_case if index < 30 else false_window_toy)(rng, index)
        if index >= 30:
            # One body identifies every reset slot through the known identity
            # rows. The other is withheld and carries deliberately false ties.
            packet["crib"][0] = plant[0]
        windows, _, raw = cipher_ties(packet["ciphertext"])
        trimmed = pairs(windows, trim)
        expected, trials = brute(packet, reset, policy)
        false_raw = len(tie_grade(raw, plant)["wrong"])
        false_trimmed = len(tie_grade(trimmed, plant)["wrong"])
        if index >= 30:
            assert false_trimmed and len(expected) == 1
        row = dict(index=index, tested_tuples=trials, false_raw=false_raw,
                   false_trimmed=false_trimmed,
                   supplied=sum(x is not None for body in packet["crib"] for x in body))
        for arm, ties in zip(ARMS, ([], raw, trimmed), strict=True):
            accepted = {key for key in expected if arm != "GI" or not tie_grade(ties, key[2])["wrong"]}
            directory = WORK / "toys" / f"{index:02d}_{arm}"
            wire = directory / "puzzle.txt"
            write_wire(wire, packet, policy, arm, ties, reset)
            engine = ENGINE if arm == "GP" else G_ENGINE
            observed = {}
            for mode in ("all", "two", "first"):
                dest = directory / mode
                child = start_native(engine, wire, dest, deadline, mode=mode, cap=10)
                stats, keys = finish_native(child, dest, deadline)
                assert stats["status"] in ("ENUMERATED", "KEYLESS", "TWO_KEYS", "KEY"), (index, arm, stats)
                found = []
                for key in keys:
                    replay = audit(packet, key)
                    partial = key["q_partial"]
                    used = set(replay["replay_starting_slots"]) | {p for p, g in enumerate(reset) if g >= 0}
                    assert {p for p, g in enumerate(partial) if g >= 0} == used
                    assert all(g < 0 or g == key["q"][p] for p, g in enumerate(partial))
                    found.append(projected_key(partial, key["T"], key["plaintext"]))
                if mode == "all":
                    assert set(found) == accepted and len(found) == len(accepted), (index, arm)
                else:
                    assert found == observed["all"]["keys"][:(2 if mode == "two" else 1)]
                if index >= 30 and mode == "first" and arm == "GP":
                    assert keys[0]["plaintext"] == plant
                observed[mode] = dict(keys=found, status=stats["status"], cpu=stats["solver_cpu_seconds"])
            row[arm] = dict(keys=len(accepted), first=observed["first"]["status"],
                            two=observed["two"]["status"], cpu=sum(m["cpu"] for m in observed.values()))
        cases.append(row)
    assert sum(row["supplied"] == 0 for row in cases) >= 8
    assert any(row["G"]["keys"] == 0 for row in cases)
    assert all(row["GI"]["first"] == "KEYLESS" for row in cases[30:])
    checkpoint("TOYS", status="PASS", cases=cases, tuples=sum(row["tested_tuples"] for row in cases),
               zero_letter=sum(row["supplied"] == 0 for row in cases),
               wrong_window=6, keyless={arm: sum(row[arm]["keys"] == 0 for row in cases) for arm in ARMS},
               cpu=sum(row[arm]["cpu"] for row in cases for arm in ARMS))


def freeze():
    setup()
    deadline = begin("STAGE1")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    trim, calibration = trim_from_fa()
    checkpoint("TRIM_RULE", status="FROZEN_FROM_FA_1929_ONLY", trim=trim, calibration=calibration,
               audit=pin(OLD / "TIES.json"), rule="Smallest symmetric end trim with nonzero FA pairs and zero FA errors.")
    build_source()
    compile_engine(SOURCE, ENGINE, deadline)
    draws, profiles, wires = wire_panel(trim)
    checkpoint("DRAWS", status="FROZEN_BEFORE_SOLVES", r3_seed=R3_SEED,
               rule="Step 1927 Random(seed + 100*deck index).sample on body/clock-ordered direct cells.",
               prior=pin(PLACEMENT), draws=draws)
    checkpoint("TIES", status="OPENED_SYNTHETIC_AUDIT", trim=trim, decks=profiles,
               r3_scope="R3 is a fresh direct-glyph selection from the same two ciphertexts. Tie precision is fixed per deck.")
    finite_checks(deadline, trim)
    code = [pin(ROOT / "scripts" / name) for name in (
        "st1933_intake.py", "st1933_preferences.py", "st1933_freeze.py", "st1933_run.py",
        "lf1927_inputs.py", "lf1927_run.py", "cd1917_intake.py", "cd1917_run.py", "dw1923_run.py",
        "cd1917_search.cpp", "dw1923_search.patch", "lw1929_search.patch", "lw1929_global.inc",
        "lw1929_freeze.py", "cz1759_model.py")]
    checkpoint("FREEZE", status="FROZEN", version="lw1933-v1", trim=trim, code=code,
               g_source=pin(G_SOURCE), g_binary=pin(G_ENGINE), source=pin(SOURCE),
               include=pin(INCLUDE), binary=pin(ENGINE), draws=pin(OUT / "DRAWS.json"),
               ties=pin(OUT / "TIES.json"), trim_rule=pin(OUT / "TRIM_RULE.json"),
               intake=pin(OUT / "STAGE0.json"), toys=pin(OUT / "TOYS.json"), wires=wires,
               protocol=dict(
                   scope="Opened synthetic. Reset deck withheld. All actual moved positions and reader sites supplied.",
                   G="Exact lw1929-v1 binary and traversal. Zero added ties.",
                   GP="All raw window pairs vote both ways; prefer more singleton partners after smallest domain. "
                      "Try feasible letters by descending supporting votes, then numeric ID. No added pruning.",
                   GI="Use the original exact reader with hard equality for trimmed window pairs.",
                   pilot=dict(cases=PILOT, arms=ARMS[1:], caps=CAPS,
                              closed="If neither reads, run G once on FA-240 R3 at 300 CPU seconds and close."),
                   ladder=dict(decks=DECKS, draws=DRAWS, arms=ARMS, rungs=RUNGS, cap=300,
                               stop="After two consecutive caps per deck/draw/arm. Stop scheduling at total CPU ceiling."),
                   grading="First key plus independent full forward, backward and decoding replay; at least 98% "
                           "of the 1027 letters must match planted text. List each replay-equivalent difference.",
                   ambiguity="On any first key at or below 160, seek two projected keys with the first-read cap. "
                             "Recheck alternate completions of unobserved reset slots.",
                   shuffle="Step 1927 seed/rules. Run at 300 CPU seconds on every read. Re-detect ties. "
                           "Any legal shuffle key disqualifies the paired read.",
                   misplaced="At gains below G's shared floor, shift the second endpoint +7 cells cyclically within "
                             "its body for every retained pair, preserving pair count per window and overall. "
                             "Use the read's cap. A read on misplaced ties disqualifies the gain.",
                   english="If any Finnish case reads at or below 100, choose lowest rung, then G/GP/GI, FA/FB, "
                           "R1/R2/R3. Run the same arm and rung on EN1-600 R1 plus shuffle.",
                   eye="After the pilot or ladder, count raw and trimmed window pairs and coverage on public "
                       "ciphertext only. No plaintext or key fitting."),
               toy_seed=TOY_SEED)
    checkpoint("STAGE1", status="PASS", freeze=pin(OUT / "FREEZE.json"))


if __name__ == "__main__":
    freeze()
