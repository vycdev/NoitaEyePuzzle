"""Freeze and run the opened Finnish L1249 menu-union study."""

from itertools import chain
from math import prod
import sys

import pysat

from ft1578_runtime import ROOT, pin, read, verify, write
from jl1906_intake import (
    ARM_CPU, CASES, CPU_LIMIT, OUT, WORK, answers, begin, checkpoint, cpu, invoke, setup,
)
from jl1906_solver import legal_domains
from jl1906_toys import checks
from jm1896_solver import CONFLICT_BATCH, EXTENSION, PREFIX_SWEEPS, TIERS
from ml1870_data import OUT as START_ARCHIVE, cuts
from rc1879_moves import equivalent_row, key_grade
from rf1892_rank import rank
from rf1892_run import OUT as ROWFREE, archive, locked
from se1731_panel import checked, confirm_pushed
from wr1784_rule import bans

VERSION = "jl1906-v1 / jm1896"
FRONTIER = (600, 480)
MAIN = ("S3", "S1", "S4", "shuffle")
READABLE = {"exact key", "equivalence-class key"}


def load(spec):
    return read(checked(spec))


def ordered(start):
    return -start["hits"], start["loss"], start["index"]


def read_starts(entries):
    starts = []
    for entry in sorted(entries, key=ordered):
        proposal = load(entry["proposal"])
        assert proposal["prefix_hits"] == entry["hits"]
        assert proposal["stats"]["best_surrogate_loss"] == entry["loss"]
        starts.append(entry | {"rows": proposal["T"], "rankings": proposal["rankings"]})
    assert len(starts) == 19 and len({start["index"] for start in starts}) == 19
    return starts


def frozen_rank(case, starts, diagnostics, events):
    return [row["row"] for row in rank(case, starts, diagnostics, events)]


def read_rank(case, starts, solver, fallback):
    raw = load(solver)
    events = load(fallback).get("events", []) if fallback else []
    return frozen_rank(case, starts, raw["ranking"], events)


def union_menus(starts):
    """Use 1896's ordering and collapse only identical full-deck transitions."""
    held = starts[0]["rows"]
    union = [{} for _ in held]
    for index, start in enumerate(starts):
        for x, (row, choices) in enumerate(zip(start["rows"], start["rankings"], strict=True)):
            assert row in choices
            for position, choice in enumerate(choices):
                move = tuple(choice)
                previous = union[x].get(move)
                if previous is None:
                    union[x][move] = (position, -1, index)
                else:
                    best, count, first = previous
                    union[x][move] = (min(best, position), count - 1, first)
    return [[list(move) for move in sorted(choices, key=lambda move: (move != tuple(row), *choices[move]))]
            for row, choices in zip(held, union, strict=True)]


def menu_specs(tag, supply, packet_spec, starts, flags):
    assert sorted(flags) == list(range(27))
    case = load(packet_spec)
    chosen = starts[0]["rows"]
    domains = union_menus(starts)
    # Every stored option has the same exact transition as its deduplicated representative.
    assert legal_domains(case, domains) == domains
    specs = {}
    for arm, width in (("A", 6), ("B", 10)):
        released = flags[:width]
        assert not set(released).intersection(dict(case["moves"]))
        menus = [domain if x in released else [chosen[x]] for x, domain in enumerate(domains)]
        dest = WORK / f"menu-{supply}-{tag}-{arm}.json"
        write(dest, menus)
        sizes = list(map(len, menus))
        specs[arm] = dict(flags=released, sizes=sizes, product=prod(sizes), menu=pin(dest))
    return dict(packet=packet_spec, selected_index=starts[0]["index"], full_priority=flags,
                starts=[{k: s[k] for k in ("index", "hits", "loss", "proposal")} for s in starts],
                union_sizes=list(map(len, domains)), arms=specs)


def freeze():
    begin("stage1")
    started = cpu()
    intake = read(OUT / "stage0.json")
    assert intake["status"] == "PASS"
    locked()
    protocol_path = ROWFREE / "rf1892_protocol.json"
    ranking_path = ROWFREE / "rf1892_rankings.json"
    confirm_pushed(protocol_path)
    confirm_pushed(ranking_path)
    assert verify(read(protocol_path)["rankings"]) == pin(ranking_path)
    accepted = read(ranking_path)["rankings"]
    toys = checks()
    decks = {}
    for tag in CASES:
        entry = intake["inputs"][tag]
        starts = read_starts(entry["starts"])
        assert starts[0]["index"] == entry["selected"]
        report = load(entry["decision"])
        flags = read_rank(load(entry["packet"]), starts, report["solver"], report["fallback"])
        expected = [row["row"] for row in accepted["S1" if tag == "shuffle" else tag]]
        assert flags == expected, (tag, flags, expected)
        decks[tag] = menu_specs(tag, 600, entry["packet"], starts, flags)
    locked()
    checkpoint("stage1", status="PASS", controls=toys, frozen_decks=len(decks),
               cpu_seconds=round(cpu() - started, 6))
    dependencies = ["jl1906_intake", "jl1906_solver", "jl1906_toys", "jl1906_run", "jl1906_lower",
                    "jm1896_solver", "jm1896_toys", "ft1578_runtime", "rf1892_rank", "ml1870_arm",
                    "ml1870_data", "rc1879_moves", "lw1780_layout", "wr1784_rule"]
    checkpoint(
        "freeze", status="FROZEN_BEFORE_L1249_SOLVES", version=VERSION, family="83-card L1249",
        code=[pin(ROOT / "scripts" / f"{stem}.py") for stem in dependencies],
        study="Opened archived synthetic experiments, zero owner-gate credit.",
        intake=pin(OUT / "stage0.json"), checks=pin(OUT / "stage1.json"), decks=decks,
        ranking=dict(protocol=pin(protocol_path), table=pin(ranking_path),
                     shuffle="Use the shuffle's own 1885 diagnostics and assigned starts. "
                             "Their rank reproduces the S1 rank used by 1892."),
        menus="Union all ranked moves from the 19 starts for each released row, ordered exactly as in 1896. "
              "An identical permutation, including its shared advance, defines identical replay on every "
              "deck. Keep distinct permutations even when they may coincide on a particular hidden text.",
        arms="Top six for A and top ten for B. Hold the other rows at the 1885 consensus winner "
             "(most hits, then least loss, then lowest start index). Run B only after A proves keyless. "
             "Shuffle gets A only. The planted evaluator is never an input or branch selector.",
        search=dict(version=pysat.__version__, engine="CaDiCaL 1.9.5", prefix_sweeps=PREFIX_SWEEPS,
                    suffix_extension=EXTENSION, conflict_batch=CONFLICT_BATCH, rank_tiers=TIERS,
                    proof_rule="Only the full arm can prove keylessness."),
        budget=dict(arm_cpu_seconds=ARM_CPU, total_cpu_seconds=CPU_LIMIT, simultaneous_children=1,
                    controller_threads=1, accounting="Reserve a full A allowance for the shuffle. "
                    "Launch other arms only if their full allowance fits. Stop lower supply if fewer "
                    "than three plants read, shuffle returns a key, or both S2 arms prove keyless "
                    "with the planted key excluded from A. Complete the separately specified 600 panel."),
        score="Require legal exact re-encryption of all nine messages and at least 98% letter agreement. "
              "Every difference is certified by replay. Any legal shuffle key voids the result. "
              "A shuffle capped by its CPU allowance counts as clean at that allowance.",
        lower=dict(cuts=cuts(480), method="Scale the 1885 basis by largest remainder, ties by message index. "
                   "Keep the first letters at these cuts. Use 480-only 1885 proposals and recompute "
                   "1892's root conflicts and initial route cores directly for the winning proposal. "
                   "Reuse the matched control's archived shuffled glyphs and the new assigned S1 proposals "
                   "only after the 480 prefix signatures match.",
                   gate="At least 3 of 4 at 600, clean shuffle, and no S2 pilot ladder stop."),
        optional="Opened EN0 at 600, compute membership only from the archived 19 L1249 starts and "
                 "1889 ciphertext diagnostics if the files and budget remain. No EN0 solver trial.")


def verified_freeze():
    protocol = read(OUT / "freeze.json")
    conf = confirm_pushed(OUT / "freeze.json")
    prior = read(OUT / "freeze_pushed.json")
    if prior is None:
        checkpoint("freeze_pushed", status="ORIGIN_VERIFIED", commit=conf)
    else:
        assert prior["commit"] == conf
    for spec in protocol["code"]:
        verify(spec)
    return protocol


def membership(case, truth, menus, selected):
    """Grade literal inclusion and look for an exact-text witness at the planted reset."""
    planted = truth["T"]
    missing = [x for x, rows in enumerate(menus) if planted[x] not in rows]
    absent_from_union = [x for x in missing if x in selected]
    held_outside = [x for x in missing if x not in selected]
    observed = bans(case["crib"], case["ciphertext"], case["a"])
    independent_missing = []
    for x in missing:
        if not any(equivalent_row(case, truth, x, row, observed[x]) for row in menus[x]):
            independent_missing.append(x)

    rows = [planted[x] if x in selected else values[0] for x, values in enumerate(menus)]
    if key_grade(case, None, truth | {"T": rows})["status"] != "key found":
        rows = planted.copy()
    for x in missing:
        if rows[x] in menus[x]:
            continue
        current = truth | {"T": rows}
        match = next((row for row in menus[x] if equivalent_row(case, current, x, row, observed[x])), None)
        if match is None:
            break
        rows[x] = match
    witness = all(row in options for row, options in zip(rows, menus, strict=True))
    result = dict(planted_key_in_arm=not missing, exact_text_witness_constructed=witness,
                  literal_rows_absent_from_released_union=absent_from_union,
                  literal_rows_excluded_by_held_choice=held_outside,
                  rows_without_individual_replay_equivalent_option=independent_missing)
    if witness:
        replay = key_grade(case, None, truth | {"T": rows})
        assert replay["status"] == "key found"
        result.update(replay=replay["replay"], replaced_rows=[x for x in missing if rows[x] != planted[x]])
    return result


def previous_cpu():
    receipts = ("stage0", "stage0_intake_correction", "stage1", "stage2", "stage3",
                "stage4_prepare", "stage4", "preliminary_checks")
    return sum((read(OUT / f"{label}.json") or {}).get("cpu_seconds", 0) for label in receipts)


def arm_trial(tag, supply, arm, entry, stage_start, before, reserve):
    name = f"{supply}-{tag}-{arm}"
    if before + cpu() - stage_start + ARM_CPU + reserve + 5 > CPU_LIMIT:
        return checkpoint(f"decision-{name}", status="GLOBAL_CPU_STOP", case=tag, arm=arm, supply=supply,
                          solver_cpu_seconds=0, domain_product=entry["arms"][arm]["product"])
    choice = entry["arms"][arm]
    packet_path, menus_path = checked(entry["packet"]), checked(choice["menu"])
    raw, timing, output = invoke("jl1906_solver.py", packet_path, menus_path, name, ARM_CPU)
    key = raw.pop("key", None)
    spec = pin(output) if output.exists() else None
    if key:
        case, menus = read(packet_path), read(menus_path)
        assert all(row in values for row, values in zip(key["T"], menus, strict=True))
        grade = key_grade(case, None, key)
        assert grade["status"] == "key found" and grade["replay"]["messages"] == 9
    else:
        assert raw["status"] != "LEGAL_KEY"
    decision = checkpoint(f"decision-{name}", status=raw["status"], case=tag, arm=arm, supply=supply,
                          domain_product=choice["product"], solver_cpu_seconds=timing["cpu_seconds"],
                          timing=timing, search=raw, output=spec)
    if tag == "shuffle":
        return decision | {"reads": False}

    # The decision was written before opening this evaluator. The runner only uses
    # the archived decision status to decide whether to invoke arm B.
    case = read(packet_path)
    truth = answers()[tag]["answer"]
    grade = key_grade(case, truth, key) if key else None
    oracle = membership(case, truth, read(menus_path), choice["flags"])
    if raw["status"] == "PROVED_KEYLESS":
        assert not oracle["exact_text_witness_constructed"]
    return checkpoint(f"grade-{name}", status=raw["status"], decision=pin(OUT / f"decision-{name}.json"),
                      reads=bool(grade and grade["status"] in READABLE), grade=grade, witness=oracle,
                      solver_cpu_seconds=timing["cpu_seconds"], domain_product=choice["product"])


def run_case(tag, supply, entry, stage_start, before):
    reserve = 0 if tag == "shuffle" else ARM_CPU
    first = arm_trial(tag, supply, "A", entry, stage_start, before, reserve)
    result = {"A": first}
    if first["status"] == "PROVED_KEYLESS" and tag != "shuffle":
        result["B"] = arm_trial(tag, supply, "B", entry, stage_start, before, reserve)
    return result


def pilot():
    begin("stage2")
    started, before = cpu(), previous_cpu()
    protocol = verified_freeze()
    trial = run_case("S2", 600, protocol["decks"]["S2"], started, before)
    a, b = trial["A"], trial.get("B") or {}
    recall = a["status"] == "PROVED_KEYLESS" and not a["witness"]["planted_key_in_arm"]
    stop = recall and b.get("status") == "PROVED_KEYLESS"
    checkpoint("stage2", status="RECALL_WALL" if recall else a["status"],
               outcomes={"S2": trial}, lower_ladder_closed_by_pilot=stop, cpu_seconds=round(cpu() - started, 6))


def panel():
    begin("stage3")
    started, before = cpu(), previous_cpu()
    protocol = verified_freeze()
    prior = read(OUT / "stage2.json")
    outcomes = prior["outcomes"].copy()
    for tag in MAIN:
        outcomes[tag] = run_case(tag, 600, protocol["decks"][tag], started, before)
    summary("stage3", outcomes, started, baseline=2,
            lower_ladder_closed_by_pilot=prior["lower_ladder_closed_by_pilot"])


def panel_at_480(entries, starting_cpu, prior_cpu):
    outcomes = {tag: run_case(tag, 480, entries[tag], starting_cpu, prior_cpu)
                for tag in ("S2", *MAIN)}
    summary("stage4", outcomes, starting_cpu)


def summary(label, outcomes, started, **fields):
    count = sum(any(arm.get("reads", False) for arm in outcomes[case].values()) for case in CASES[:-1])
    shuffle = outcomes["shuffle"]["A"]
    clean = shuffle["status"] == "PROVED_KEYLESS" or (
        shuffle["status"] == "CAPPED" and
        shuffle["search"].get("reason") in {"solver resource limit", "cpu watchdog"} and
        shuffle["solver_cpu_seconds"] >= ARM_CPU - 2
    )
    void = shuffle["status"] == "LEGAL_KEY"
    checkpoint(label, status="SHUFFLE_KEY_VOID" if void else "PASS" if count >= 3 and clean else "MISS",
               reads=count, out_of=4, shuffle_clean_at_allowance=clean, outcomes=outcomes,
               solver_cpu_seconds=sum(arm["solver_cpu_seconds"] for arm in
                                      chain.from_iterable(r.values() for r in outcomes.values())),
               cpu_seconds=round(cpu() - started, 6), **fields)


def diagnostic():
    begin("en0")
    started = cpu()
    verified_freeze()
    p = START_ARCHIVE
    old = ROOT / "results/jointlong_1889_20261127/jl1889_stage1_en0_reader.json"
    packet = read(p / "PILOT_INPUTS_600.json")["cases"]["en0"]
    manifest = p / "generated/solve/ml1870-pilot_600-starts.json"
    inputs = read(manifest)
    if not inputs:
        checkpoint("en0", status="MISSING_NAMED_ARCHIVE", cpu_seconds=round(cpu() - started, 6))
        return
    starts = read_starts(inputs["l1249-pilot-600-en0"].values())
    expected = read(p / "PILOT_600_PROPOSALS.json")["cases"]["l1249-pilot-600-en0"]
    assert starts[0]["proposal"] == expected["selected_menu"]
    case = load(packet["packet"])
    specs = read(old)["generated"]
    if all((ROOT / spec["path"]).is_file() for spec in specs):
        flags = read_rank(case, starts, *specs)
        diagnostic_inputs = specs
    else:
        from jl1906_lower import prefix_diagnostics
        from lw1780_layout import install
        from wt1694_solver import stock

        install()
        prepared = read(p / "PILOT_600_PREPARED.json")["inputs"]
        root = prepared["en0"]["domains"]
        diagnostic_inputs = [root]
        diagnostics = prefix_diagnostics(stock.load_case(checked(packet["packet"])), load(root), starts[0]["rows"])
        flags = frozen_rank(case, starts, diagnostics, [])
    entry = menu_specs("EN0", 600, packet["packet"], starts, flags)
    arm = entry["arms"]["A"]
    result = membership(case, load(packet["answer"]), load(arm["menu"]), arm["flags"])
    checkpoint("en0", status="WITNESS_ONLY", archive=pin(old), diagnostic_inputs=diagnostic_inputs,
               input=entry, witness=result,
               cpu_seconds=round(cpu() - started, 6))


if __name__ == "__main__":
    setup()
    action = sys.argv[1]
    if action == "lower":
        from jl1906_lower import lower

        lower()
    else:
        {"freeze": freeze, "pilot": pilot, "panel": panel, "en0": diagnostic}[action]()
