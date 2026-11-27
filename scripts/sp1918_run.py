"""Opened W4 practice: place new supplied letters and replay the 1909 unions."""

from datetime import datetime, timezone
from math import log10, prod
from pathlib import Path
from resource import RUSAGE_CHILDREN, getrusage
from time import process_time
import sys

import jm1896_run as frozen
import wd1909_run as recall1909
from ft1578_runtime import ROOT, awake, environment, interruptible, pin, read, utc, verify, write
from lw1780_layout import physical
from se1731_panel import checked

WORK = ROOT / "generated/supplyshape_1918"
OUT = ROOT / "results/supplyshape_1918_20261127"
HIST = ROOT / "results/wide360_1909_20261127"
ARCHIVE = ROOT / "results/jointmenu_1896_20261127"
START_UTC = "2026-11-27T10:52:46+00:00"
START = OUT / "sp1918_START.json"
CPU_LIMIT = 6000
RESERVE = 75
DECKS = ("FA", "FB")


def load(spec):
    return read(checked(spec))


def save(label, **data):
    path = OUT / f"sp1918_{label}.json"
    write(path, dict(utc=utc(), awake_seconds=round(awake() - read(START)["start_awake"], 3),
                     **data))
    print(label, data.get("status"), flush=True)
    return path


def remaining():
    return read(START)["deadline_awake"] - awake()


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def begin(label, **data):
    if remaining() <= RESERVE:
        raise TimeoutError("Reached the awake time reserved for closeout")
    return save(f"{label}_START", status="RUNNING", awake_remaining=round(remaining(), 3), **data)


def initialized():
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "inputs").mkdir(exist_ok=True)
    environment(WORK / "tmp")
    interruptible()
    if not START.exists():
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        start_awake = awake() - elapsed
        allowance = 12600 if elapsed < 12600 else elapsed + 2700
        write(START, dict(utc=START_UTC, recorded_utc=utc(), start_awake=start_awake,
                          deadline_awake=start_awake + allowance, hard_awake_seconds=12600,
                          continuation_extension=allowance > 12600,
                          clock="CLOCK_UPTIME_RAW", cpu_limit=CPU_LIMIT,
                          workers_max=2, scope="Opened synthetic practice only"))


def baseline_data():
    return {tag: read(HIST / "wd1909_INTAKE.json")["decks"][f"{tag}-360"] for tag in DECKS}


def union_stats(packet, domains):
    import jm1896_solver as solver

    sizes = [len(row) for row in domains]
    legal = solver.filtered(packet, domains)
    result = dict(union_sizes=sizes, union_sum=sum(sizes), union_log10=log10(prod(sizes)),
                  legal_sizes=list(map(len, legal)))
    if all(legal):
        alive, slots, history = solver.propagate_prefix(packet, legal)
        result.update(prefix_passes=history, surviving_sizes=None if alive is None else list(map(len, alive)),
                      reset_slot_domain_sizes=None if slots is None else [x.bit_count() for x in slots],
                      reset_fixed=None if slots is None else sum(x.bit_count() == 1 for x in slots),
                      reset_choices=None if slots is None else sum(x.bit_count() for x in slots))
    return result


def stage0():
    begin("STAGE0", ledger={
        "searched": ["notes/IDEAS.md", "data/research-map.json", "research-map.html"],
        "terms": ["supply placement", "crib position", "targeted supply", "exposure-ranked supply",
                  "Shortest-message-first clues", "Exposure-balanced W4"],
        "closest": "1900 shortest-message-first W4 reallocated all clues at fixed counts and lost the FB 480 read. "
                   "1890 is the closest exposure oracle. 1891 measured pair reach, 1892 released suspect move "
                   "rows, and 1912 changed the ranking. None measured fixed-count increments from the 1909 masks."})
    frozen.WORK = WORK
    cases = {}
    started = cpu()
    for tag, deck in baseline_data().items():
        t0 = cpu()
        packet, truth, mask = [load(deck[key]) for key in ("packet", "truth", "mask")]
        replay = physical(packet, truth, frozen_law=False)
        assert replay == dict(forward=True, reverse=True, decoded=True, messages=9, letters=1027)
        rows = []
        for spec in deck["starts"]:
            proposal = load(spec)
            index = int(Path(spec["path"]).stem.rsplit("start", 1)[1])
            rows.append(dict(index=index, hits=proposal["prefix_hits"], proposal=spec,
                             loss=proposal["stats"]["best_surrogate_loss"]))
        assert tuple(row["index"] for row in rows) == frozen.prior.runner.STARTS
        selected = frozen.prior.runner.choose(rows)
        assert selected["index"] == deck["selected_index"]
        menus = frozen.domains(f"{tag}-360", packet, mask["mask"], dict(selection=selected, rows=rows))
        for arm, spec in menus["arms"].items():
            verify(deck["menus"][arm], ROOT / spec["input"]["path"])
        assert menus["weakness"] == deck["weak_rule"]
        domains = load(menus["arms"]["B"]["input"])
        grades = recall1909.recall(packet, truth, mask["mask"], domains)
        reference = read(HIST / f"wd1909_RECALL_{tag}-360.json")
        assert grades == reference["rows"]
        missing = [r["letter"] for r in grades if not r["found"]]
        assert missing == reference["missing_rows"]
        observed = 27 - len(missing)
        assert observed == {"FA": 12, "FB": 14}[tag]
        cases[tag] = dict(replay=replay, recall=observed, missing=missing, menu_pins=menus["arms"],
                          **union_stats(packet, domains), cpu_seconds=round(cpu() - t0, 6))
    save("STAGE0", status="PASS", cases=cases, cpu_seconds=round(cpu() - started, 6),
         historical_input=pin(HIST / "wd1909_INTAKE.json"))


PROPOSAL_LIMIT = 1100
SOLVER_LIMIT = 1200
COUNTS = (48, 120)
SEEDS = {"FA": {"R1": 19180011, "R2": 19180012}, "FB": {"R1": 19180021, "R2": 19180022}}
SHUFFLE_SEED = 19180031


def cells(mask, category):
    return [(m, i) for m, row in enumerate(mask) for i, code in enumerate(row) if code in category]


def pair_starts(mask, cell):
    m, i = cell
    return [(m, j) for j in (i - 1, i) if 0 <= j < len(mask[m]) - 1]


def choose_cells(mask, label, k, seed=None, plaintext=None, missing=None):
    from collections import Counter
    from random import Random

    hidden = cells(mask, {0})
    if label.startswith("R"):
        return Random(seed).sample(hidden, k)
    assert label in ("G", "O")
    if label == "G":
        assert plaintext is missing is None

    known = set(cells(mask, {1, 2}))
    chosen, added_pairs = [], Counter()
    for _ in range(k):
        def sources(cell):
            return [(m, j) for m, j in pair_starts(mask, cell)
                    if ((m, j + 1) if cell == (m, j) else (m, j)) in known]

        def key(cell):
            pairs = sources(cell)
            if label == "G":
                return -len(pairs), cell
            rows = [plaintext[m][j] for m, j in pairs if plaintext[m][j] in missing]
            return (not rows, min((added_pairs[x] for x in rows), default=0),
                    -len(set(rows)), -len(pairs), cell)

        cell = min(hidden, key=key)
        if label == "O":
            added_pairs.update(plaintext[m][j] for m, j in sources(cell) if plaintext[m][j] in missing)
        hidden.remove(cell)
        known.add(cell)
        chosen.append(cell)
    return chosen


def geometry_check(decks):
    from itertools import chain

    bundle = ROOT / "results/chartcheck_1886_20261127/EYE_SUPPLY_R.json"
    recipe = bundle.with_name("RECIPE_R.json")
    if not bundle.exists() or not recipe.exists():
        return dict(eligible=False, reason="1886 geometry files unavailable")
    eyes = load(read(recipe)["repaired_bundle"])
    opening = eyes["header"]["opening_pairs"]
    eye_windows = [(w["i"], w["s"], w["j"], w["t"], w["n"]) for w in eyes["windows"]]

    def edges(windows):
        return {(m, i + t, n, j + t) for m, i, n, j, length in windows for t in range(length)}

    opening_cells = {(m, i) for a, b, length in opening for m in (a, b) for i in range(length)}
    cases = {}
    for tag, deck in decks.items():
        packet, mask, windows = [load(deck[k]) for k in ("packet", "mask", "windows")]
        glyphs, codes = packet["ciphertext"], mask["mask"]
        matches = []
        for a, b, n in opening:
            length = next((i for i, (x, y) in enumerate(zip(glyphs[a], glyphs[b])) if x != y),
                          min(len(glyphs[a]), len(glyphs[b])))
            matches.append(length == n)
        repeated = edges(eye_windows) & edges(windows["trimmed"])
        matched_cells = opening_cells | set(chain.from_iterable(
            ((a, i), (b, j)) for a, i, b, j in repeated))
        cases[tag] = dict(lengths_match=list(map(len, glyphs)) == eyes["header"]["lengths"],
                          opening_pairs_matched=sum(matches), opening_pairs_total=len(matches),
                          repeated_pairs_matching_practice_copy=len(repeated),
                          eye_repeat_pairs=len(edges(eye_windows)),
                          available_hidden=sum(codes[m][i] == 0 for m, i in matched_cells))
    return dict(eligible=False, reason="The repeated-window geometry is different and the exactly matched "
                "cells cannot supply 120 hidden positions on either deck.",
                geometry_pins=[pin(bundle), pin(recipe)], cases=cases)


def data(label):
    return read(OUT / f"sp1918_{label}.json")


def freeze():
    assert data("STAGE0")["status"] == "PASS"
    begin("STAGE1")
    historical = read(ARCHIVE / "jm1896_FREEZE.json")
    geometry = geometry_check(baseline_data())
    assert not geometry["eligible"]
    for spec in historical["code"]:
        verify(spec)
    save("STAGE1", status="FROZEN", geometries=geometry,
         historical_freeze=pin(ARCHIVE / "jm1896_FREEZE.json"),
         code=[pin(Path(__file__).resolve()), pin(ROOT / "scripts/wd1909_run.py")],
         synthetic_inputs=baseline_data(), counts=COUNTS, control_seeds=SEEDS,
         shuffle_seed=SHUFFLE_SEED, proposal_cpu_per_case=PROPOSAL_LIMIT,
         total_cpu=CPU_LIMIT, solver_cpu_per_case=SOLVER_LIMIT,
         solver_arms=historical["arms"], solver=historical["solver"],
         rules=dict(
             hidden="Only initial code 0 is eligible for added guesses. Preserve the original 360.",
             pairs="Initially include both supplied and already copied positions. During selection update "
                   "the known set for each newly chosen position; after selection recompute one-hop "
                   "copies from the resulting original supply. Matched arms use the same copy rule.",
             R="Uniform Random(seed).sample of lexicographic hidden positions, nested per draw over k.",
             G="Greedy most new within-message adjacent pairs, two-neighbor gaps then one-neighbor "
               "extensions, ties in message and position order. Selection takes only the public mask.",
             E="Drop on both rungs when the practice decks lack the recipe's matching window geometry.",
             O="Oracle only. Choose cells completing a pair starting with a baseline missing row, "
               "prioritize the smallest number of newly exposed pairs for any such row, then more "
               "distinct missing rows, then more new pairs, then message and position. Fill by G if no "
               "candidate exposes a missing row.",
             metric="Full planted-text single-row replay equivalence in the 19-start all-row union "
                    "(1909). Also log10 raw product, surviving sizes and reset-domain counts after "
                    "unchanged 1896 prefix propagation.",
             pilot="FA+48 O must beat both R draws by >=3. Otherwise run only +120 R1/R2/G on both decks.",
             success="G helps at a count only if it beats both R draws by >=3 on both decks.",
             selection="Use G if it helps on any tested rung, else select the better R draw by the "
                       "weakest deck, then sum, then R1. Use the lowest evaluated count where the chosen "
                       "rule reaches 24 on both decks, else use +120.",
             reader="The 1896 freeze admitted A alone. Use that arm with the new union and frozen "
                    "weakness rule for FA, FB and matched FA shuffle. The graded union for recall is B. "
                    "Run each admitted solve at 1200 CPU s; if resources expire preserve actual progress.",
             control="Preserve effective crib observations, sites, detected windows, each message's glyph "
                     "counts and no-adjacent-repeat rule using the 1876/1887 shuffler. Reuse starts only "
                     "on exact match of root, prefix and evidence digests.",
             grade="Use 1896 replay and 1887 Check A (1878 pinned schedule) at >=98% correctness, with "
                   "a physically legal all-message replay. A legal shuffle key fails the control."))


def identity(tag, k, arm):
    return f"{tag}-{360 + k}-{arm}"


def materialize(tag, k, arm):
    from ctw1873_practice import copy_letters

    deck = baseline_data()[tag]
    packet, truth, mask, windows = [load(deck[key]) for key in ("packet", "truth", "mask", "windows")]
    codes = mask["mask"]
    oracle = (truth["plaintext"], data("STAGE0")["cases"][tag]["missing"]) if arm == "O" else (None, None)
    added = choose_cells(codes, arm, k, SEEDS[tag].get(arm), *oracle)
    original = [[x if mark == 1 else None for x, mark in zip(row, mask_row, strict=True)]
                for row, mask_row in zip(packet["crib"], codes, strict=True)]
    for m, i in added:
        original[m][i] = truth["plaintext"][m][i]
    crib, copies, contested, conflict = copy_letters(original, windows["trimmed"])
    assert not contested and not conflict
    assert all(x == truth["plaintext"][m][i] for m, i, x in copies)
    assert all(known is None or crib[m][i] == known
               for m, row in enumerate(packet["crib"]) for i, known in enumerate(row))
    new_codes = [[1 if x is not None else 2 if y is not None else 0
                  for x, y in zip(row, expanded, strict=True)]
                 for row, expanded in zip(original, crib, strict=True)]
    assert len(cells(new_codes, {1})) == 360 + k
    name = identity(tag, k, arm)
    path = frozen.local(name, "packet")
    write(path, packet | {"crib": crib})
    return dict(packet=pin(path), mask=new_codes, additions=added,
                original=360 + k, copied=len(copies), effective=len(cells(new_codes, {1, 2})),
                contiguous=sum(frozen.ties.cuts(crib)),
                originally_adjacent=sum(a == b == 1 for row in new_codes for a, b in zip(row, row[1:])),
                effectively_adjacent=sum(bool(a and b) for row in new_codes for a, b in zip(row, row[1:])))


def configure():
    from shutil import copy2

    frozen.WORK, frozen.OUT, frozen.SCRIPT = WORK, OUT, Path(__file__).resolve()
    frozen.remaining, frozen.RESERVE, frozen.ARM_CPU = remaining, RESERVE, SOLVER_LIMIT
    records = read(HIST / "wd1909_INTAKE.json")
    assets = WORK / "assets"
    assets.mkdir(exist_ok=True)
    for name, spec in records["assets"].items():
        dest = assets / name
        if not dest.exists():
            copy2(checked(spec), dest)
        verify(spec, dest)
    frozen.configure()


def total_cpu():
    # Completed cases are chargeable across separate invocations. The active invocation is
    # charged separately through wait4 and process_time.
    marks = [data("STAGE0"), data("STAGE1")]
    marks += [read(path) for path in sorted(OUT.glob("sp1918_CASE_*.json"))]
    marks += [read(path) for path in sorted(OUT.glob("sp1918_READ_*.json")) if "_START" not in path.stem]
    return sum(mark.get("cpu_seconds", 0) for mark in marks if mark)


def run_case(tag, k, arm, baseline):
    name = identity(tag, k, arm)
    label = f"CASE_{name}"
    old = data(label)
    if old:
        return old
    started = cpu()
    wire = materialize(tag, k, arm)
    entry = frozen.prepare(name, wire)
    frozen.prior.paired.PROPOSAL = min(PROPOSAL_LIMIT, CPU_LIMIT - baseline - cpu() - 15)
    if frozen.prior.paired.PROPOSAL <= 0:
        raise TimeoutError("Total CPU budget exhausted before the next proposal")
    menu = frozen.prior.paired.proposals({f"jm1896_{name}": entry}, f"jm1896_{name}")[f"jm1896_{name}"]
    summary = dict(arm=arm, tag=tag, added=k, proposal_cpu_seconds=menu["cpu_seconds"],
                   starts_completed=menu["completed"], inputs=wire, proposer_input=entry)
    if menu["status"] == "COMPLETE":
        packet = load(wire["packet"])
        domains = frozen.domains(name, packet, wire["mask"], menu)
        choices = load(domains["arms"]["B"]["input"])
        truth = load(baseline_data()[tag]["truth"])
        grades = recall1909.recall(packet, truth, wire["mask"], choices)
        missing = [grade["letter"] for grade in grades if not grade["found"]]
        summary.update(recall=27 - len(missing), missing=missing, domains=domains,
                       equivalent_ranks=[grade["first_equivalent_rank"] for grade in grades],
                       starts=[row["proposal"] for row in menu["rows"]],
                       selected_start=menu["selection"]["index"], **union_stats(packet, choices))
    save(label, status=menu["status"], cpu_seconds=round(cpu() - started, 6), **summary)
    return data(label)


def experiment():
    from se1731_panel import confirm_pushed

    rev = confirm_pushed(OUT / "sp1918_STAGE1.json")
    plan = data("STAGE1")
    for spec in plan["code"]:
        verify(spec)
    assert rev == data("FREEZE_PUSHED")["revision"]
    baseline = total_cpu()
    configure()
    if not data("PILOT"):
        begin("STAGE2", freeze_revision=rev)
        pilot = {arm: run_case("FA", 48, arm, baseline) for arm in ("O", "R1", "R2")}
        complete = all("recall" in case for case in pilot.values())
        advance = complete and all(pilot["O"]["recall"] >= pilot[r]["recall"] + 3 for r in ("R1", "R2"))
        save("PILOT", status="PASS" if advance else "NO_POWER" if complete else "INCOMPLETE",
             recalls={arm: case.get("recall") for arm, case in pilot.items()})

    verdict = data("PILOT")["status"]
    if verdict == "INCOMPLETE":
        save("STAGE2", status="INCOMPLETE", reason="Pilot lacks a complete 19-start union.")
        return

    begin("MAIN", pilot=verdict)
    arms = ("R1", "R2", "G", "O") if verdict == "PASS" else ("R1", "R2", "G")
    schedule = [(tag, k, arm) for k in (COUNTS if verdict == "PASS" else (120,))
                for arm in arms for tag in DECKS]
    incomplete = []
    for tag, k, arm in schedule:
        if remaining() <= RESERVE or CPU_LIMIT - baseline - cpu() <= 18:
            incomplete.append(identity(tag, k, arm))
            continue
        result = run_case(tag, k, arm, baseline)
        if "recall" not in result:
            incomplete.append(identity(tag, k, arm))
    save("STAGE2", status="INCOMPLETE" if incomplete else "COMPLETE",
         incomplete=incomplete, pilot=verdict, schedule=[identity(*case) for case in schedule])


def select_reader():
    def recall(tag, k, arm):
        return (data(f"CASE_{identity(tag, k, arm)}") or {}).get("recall")

    comparisons = {}
    for k in COUNTS:
        if all(recall(tag, k, arm) is not None for tag in DECKS for arm in ("R1", "R2", "G")):
            comparisons[k] = all(recall(tag, k, "G") >= max(recall(tag, k, "R1"),
                                                            recall(tag, k, "R2")) + 3 for tag in DECKS)
    if not comparisons or (120 not in comparisons and not any(comparisons.values())):
        return None, None, comparisons

    arms = ("G",) if any(comparisons.values()) else ("R1", "R2")
    for k in (*COUNTS, 120):
        scores = {arm: tuple(recall(tag, k, arm) for tag in DECKS) for arm in arms}
        scores = {arm: values for arm, values in scores.items() if all(v is not None for v in values)}
        if scores:
            arm = max(scores, key=lambda key: (min(scores[key]), sum(scores[key])))
            if min(scores[arm]) >= 24 or k == 120:
                return k, arm, comparisons
    return None, None, comparisons


def make_control(case):
    from collections import Counter
    from unittest.mock import patch
    import cr1413_prepare
    import ctw1873_practice as geometry
    import fl1887_intake as ladder

    wire = case["inputs"]
    packet = load(wire["packet"])
    windows = load(baseline_data()["FA"]["windows"])
    detector = checked(read(HIST / "wd1909_INTAKE.json")["detector"])
    with patch.object(geometry, "DETECTOR", detector), patch.object(
            cr1413_prepare, "matched_null", ladder.shuffle_with_fixed_messages):
        shuffled, audit = frozen.ties.shuffle(packet, windows, SHUFFLE_SEED)
    assert all(shuffled[k] == packet[k] for k in packet if k != "ciphertext")
    for orig, changed, crib in zip(packet["ciphertext"], shuffled["ciphertext"], packet["crib"], strict=True):
        assert Counter(orig) == Counter(changed)
        assert all(x != y for x, y in zip(changed, changed[1:]))
        assert all(x is None or before == after for x, before, after in zip(crib, orig, changed, strict=True))
    path = frozen.local("shuffle", "packet")
    write(path, shuffled)
    spec = pin(path)
    prepared = frozen.prepare("shuffle", {"packet": spec})
    assert frozen.ties.has_equal_menus(case["proposer_input"], prepared)
    return spec, audit, prepared


def read_attempts():
    k, arm, comparisons = select_reader()
    begin("STAGE3", added=k, arm=arm, comparisons=comparisons)
    if arm is None:
        save("STAGE3", status="INCOMPLETE", reason="No complete matched recall comparison for selection.")
        return
    baseline = total_cpu()
    configure()
    search_arm, = data("STAGE1")["solver_arms"]
    outcomes = {}
    for tag in (*DECKS, "shuffle"):
        label = f"READ_{tag}"
        result = data(label)
        if result:
            outcomes[tag] = result["status"]
            continue
        if remaining() <= RESERVE or CPU_LIMIT - baseline - cpu() < 15:
            outcomes[tag] = "NOT_RUN_BUDGET"
            continue
        started = cpu()
        case = data(f"CASE_{identity(tag if tag in DECKS else 'FA', k, arm)}")
        packet, audit, prep = case["inputs"]["packet"], None, None
        if tag == "shuffle":
            packet, audit, prep = make_control(case)
        menu = case["domains"]["arms"][search_arm]["input"]
        begin(label, synthetic_packet=packet, menu=menu, solver_cpu_allowance=SOLVER_LIMIT)
        # The predeclared CPU allowance is the 1896 solver cap. Stop earlier only if
        # the entire run's CPU budget is consumed.
        frozen.ARM_CPU = min(SOLVER_LIMIT, CPU_LIMIT - baseline - cpu() - 5)
        raw, timing = frozen.invoke_solver(packet, menu, tag, search_arm)
        status, key = raw["status"], raw.pop("key", None)
        grade = witness = None
        if key:
            choices = load(menu)
            assert all(row in options for row, options in zip(key["T"], choices, strict=True))
            path = frozen.local(f"{tag}-read", "witness")
            write(path, key)
            witness = pin(path)
            grade = frozen.grade(baseline_data().get(tag), load(packet), key)
            if tag in DECKS:
                status = "READ" if grade["read"] else "LEGAL_KEY_BELOW_98"
        save(label, status=status, timing=timing, cpu_seconds=round(cpu() - started, 6),
             solver_cpu_allowed=frozen.ARM_CPU, full_allowance=frozen.ARM_CPU == SOLVER_LIMIT,
             search=raw, witness=witness, grade=grade, shuffle=audit, shuffle_proposer=prep)
        outcomes[tag] = status
    save("STAGE3", status="COMPLETE" if len(outcomes) == 3 and "NOT_RUN_BUDGET" not in outcomes.values()
         else "INCOMPLETE", added=k, arm=arm, comparisons=comparisons, outcomes=outcomes)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "worker":
        frozen.ties.WORK = WORK
        frozen.ties.worker(*args)
    else:
        initialized()
        {"baseline": stage0, "freeze": freeze, "test": experiment, "read": read_attempts}[action]()
