"""Validate, freeze and run the joint Noita deck-puzzle feasibility study."""

import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from random import Random
import subprocess
import sys

from jr1807_data import (
    BANK_SIZE, CONTROLS, FRAME, HARD, HISTORY, LANGUAGES, MIN_POWER, N, NAMES, OUT,
    POWER, ROOT, SHORT, SOUND, WORK, begin, catalog, controls, deadline, deck_digest,
    elapsed, frame, git, physical, physical_emit, physical_replay, pin, plant,
    prefix_lengths, read, record, seed, tick, utc, verify, write,
)
from jr1807_solver import BINARY, SOURCE, build, check, legacy_index, native
from nj1775_model import bank, separated

TIERS = ("A", "B")
QUICK_RULES = ("back3", "hop2", "reverse5")
CODES = dict(INFEASIBLE="I", FEASIBLE="F", CAPPED="C")
STATUS_KEYS = ("INFEASIBLE", "FEASIBLE", "CAPPED")
EYE_PATH = ROOT / "data/derived/messages.json"
TRACKED_INPUTS = (FRAME, *((HISTORY / f"{s}.json") for s in
                          ("BASE_PATTERNS", "EXTRA_PATTERNS", "STAGE2", "STAGE4_PILOT", "SOURCES")))
SOUND_BUDGET = dict(general=0.045, advance=0.54)
QUICK_BUDGETS = (0.035, 0.10, 0.24)
CODE = (SOURCE, ROOT / "scripts/jr1807_data.py", ROOT / "scripts/jr1807_run.py",
        ROOT / "scripts/jr1807_solver.py")
DEPENDENCIES = tuple(ROOT / "scripts" / (s + ".py") for s in (
    "ft1578_runtime", "fm1577_common", "el1774_model", "el1774_run", "nj1775_model",
    "nj1775_run", "sa1800_model", "sa1800_sources", "fb1804_sources", "cz1759_sources",
    "cz1759_packets", "cz1760_packets", "cz1760_rule", "cz1760_runtime", "zr1750_data",
    "eg1279_generator", "ls1748_data", "cz1759_model", "jp1746_model", "cr1413_common",
    "lb1394_common", "rr1769_measure", "rn1770_audit", "rn1770_measure", "gl1799_profile",
))


def brute_force(cipher, rule, n, k, common):
    """Enumerate actual fixed banks and use independent physical updates."""
    shape = catalog()[0][rule]

    def body_search(body, t, deck, forward, reverse, bank_sites):
        if t == len(body):
            yield forward, reverse
            return
        glyph = body[t]
        for r in bank_sites:
            initial = deck[r]
            if glyph in forward and forward[glyph] != initial:
                continue
            if initial in reverse and reverse[initial] != glyph:
                continue
            known = glyph in forward
            if not known:
                forward[glyph] = initial
                reverse[initial] = glyph
            yield from body_search(body, t + 1, physical(deck, r, rule, shape),
                                   forward, reverse, bank_sites)
            if not known:
                del forward[glyph]
                del reverse[initial]

    def shared(i, naming, inverse, sites):
        if i == len(cipher):
            return True
        for forward, reverse in body_search(cipher[i], 0, list(range(n)), naming, inverse, sites):
            if shared(i + 1, forward, reverse, sites):
                return True
        return False

    for sites in combinations(range(n), k):
        if not separated(sites, n):
            continue
        if common:
            if shared(0, {}, {}, sites):
                return True
        elif all(next(body_search(body, 0, list(range(n)), {}, {}, sites), None) is not None
                 for body in cipher):
            return True
    return False


def equivalent_sites(actual, planted):
    fwd, rev = {}, {}
    for x, y in zip((x for b in actual for x in b), (y for b in planted for y in b), strict=True):
        if fwd.setdefault(x, y) != y or rev.setdefault(y, x) != x:
            return False
    return True


def verify_witness(cipher, rule, tier, info, k, n):
    sites = info.pop("sites")
    reset = info.pop("resets")
    used = {r for body in sites for r in body}
    assert all(sorted(deck) == list(range(n)) for deck in reset)
    assert len(used) <= k and separated(used, n)
    if tier == "B":
        assert all(row == reset[0] for row in reset)
    if n < 3 * k:
        assert any(used.issubset(bank) and separated(bank, n)
                   for bank in combinations(range(n), k))
    physical_replay(cipher, sites, reset, rule)
    return sites


def tiny(limit):
    totals = Counter()
    must_conflict = []
    used_sizes = set()
    examples = []
    for model, (rule, _) in enumerate(catalog()[3].items()):
        n, k = ((7, 3) if model % 2 else (11, 3))
        rng = Random(seed("oracle", rule, n))
        legal = bank("no-adjacent", seed("oracle-bank", rule, n), n, k)
        text = [[rng.choice(legal) for _ in range(5)] for _ in range(3)]
        text[1][:2] = text[0][:2]
        common = rng.sample(range(n), n)
        unshared = [common, rng.sample(range(n), n), rng.sample(range(n), n)]
        packets = [
            ("shared plant", physical_emit(text, [common] * 3, rule), n, k),
            ("separate plants", physical_emit(text, unshared, rule), n, k),
            ("repeated glyphs", [[0, 0, 0], [0, 1, 0], [0, 1, 2]], n, k),
            ("scramble", [[rng.randrange(n) for _ in range(4)] for _ in range(3)], n, k),
        ]
        if rule in ("advance", "hop2", "back3", "reverse5", "reflect"):
            n = {"advance": 17, "hop2": 17, "back3": 23, "reverse5": 29, "reflect": 29}[rule]
            k = n // 3
            legal = bank("no-adjacent", seed("oracle-wide", rule), n, k)
            sites = [[legal[0], legal[1], legal[2]], [legal[0], legal[2], legal[1]]]
            packets.append(("larger common plant", physical_emit(sites, [list(range(n))] * 2, rule), n, k))
        if rule == "advance":
            packets.append(("a common bank is required", [[0, 1, 0], [0, 1, 2, 0]], 17, 2))
            packets.append(("a common reset adds a new condition", [[0, 1, 2], [3, 0, 4]], 17, 5))
        for label, cipher, n, k in packets:
            tick(limit)
            used_sizes.add(n)
            counts = {}
            for tier in TIERS:
                expected = brute_force(cipher, rule, n, k, tier == "B")
                actual, detail = check(cipher, rule, tier, .75, n=n, k=k, witness=True)
                assert actual == ("FEASIBLE" if expected else "INFEASIBLE"), (rule, tier, label, actual, expected)
                if expected:
                    verify_witness(cipher, rule, tier, detail, k, n)
                totals[f"{tier}_{actual}"] += 1
                counts[tier] = actual
                if rule == "advance":
                    # A second exact implementation verifies the pure-advance SAT model.
                    native_actual, _ = check(cipher, rule, tier, .75, n=n, k=k, use_advance=False)
                    assert actual == native_actual
                    totals["independent_pure_engine_checks"] += 1
            if counts["A"] == "FEASIBLE" and counts["B"] == "INFEASIBLE":
                must_conflict.append(rule)
            if label == "a common bank is required":
                assert all(brute_force([body], rule, n, k, False) for body in cipher)
                assert counts == dict.fromkeys(TIERS, "INFEASIBLE")
                examples.append(dict(example=label, cards=n, bank=k, result=counts))
            if label == "a common reset adds a new condition":
                assert counts == dict(A="FEASIBLE", B="INFEASIBLE")
                examples.append(dict(example=label, cards=n, bank=k, result=counts))
    assert must_conflict and totals["A_INFEASIBLE"] and totals["B_INFEASIBLE"]
    return dict(counts=totals, deck_sizes=sorted(used_sizes),
                A_feasible_B_infeasible_cases=len(must_conflict), examples=examples)


def soundness():
    limit = deadline("STAGE1")
    tick(limit)
    if not BINARY.exists():
        build()
    tiny_audit = tiny(limit)
    record("TINY", "PASS", **tiny_audit, raw_eye_reads=0)
    outcomes = {}
    fingerprints = {}
    for rule in catalog()[3]:
        if rule != "advance":
            native(rule, N)  # reusable, input-independent permutation tables
        results = {tier: {} for tier in TIERS}
        natural = Counter()
        planted_counts = Counter()
        for lang in LANGUAGES:
            counts = {tier: Counter() for tier in TIERS}
            for index in range(SOUND):
                tick(limit)
                cipher, seq, readers, reset, meta = plant(rule, lang, index)
                assert list(map(len, cipher)) == frame()["lengths"]
                assert prefix_lengths(cipher) == list(map(tuple, frame()["opening_pairs"]))
                assert len(readers) == BANK_SIZE and separated(readers, N)
                glyphs = physical_replay(cipher, seq, [reset] * len(cipher), rule)
                assert glyphs == 1027
                planted_counts[lang] += glyphs
                natural[lang] += not any(a == b for body in cipher for a, b in zip(body, body[1:]))
                if rule == "advance":
                    fingerprints[f"{lang}/{index}"] = dict(**meta, pure_sha256=deck_digest(cipher))
                for tier in TIERS:
                    budget = SOUND_BUDGET["advance"] if rule == "advance" else SOUND_BUDGET["general"]
                    status, detail = check(cipher, rule, tier, budget, witness=True)
                    counts[tier][status] += 1
                    assert status != "INFEASIBLE", (rule, lang, index, tier, detail)
                    if status == "FEASIBLE":
                        actual = verify_witness(cipher, rule, tier, detail, BANK_SIZE, N)
                        counts[tier]["matches_up_to_bank_relabelling"] += equivalent_sites(actual, seq)
            for tier in TIERS:
                results[tier][lang] = {s: counts[tier][s] for s in
                                       (*STATUS_KEYS, "matches_up_to_bank_relabelling")}
        outcomes[rule] = dict(tiers=results, naturally_zero_double=natural,
                              independently_replayed_characters=planted_counts)
        # A read-only run may time out later. Retain each complete rule row.
        write(WORK / "sound_progress.json", outcomes)
        if len(outcomes) % 10 == 0 or len(outcomes) == len(catalog()[3]):
            print(f"Soundness completed {len(outcomes)}/{len(catalog()[3])} rules", flush=True)
    record("STAGE1", "PASS", rules=outcomes, budget_cpu_seconds=SOUND_BUDGET,
           decks_per_language_per_rule=SOUND, tiny_pin=pin(OUT / "TINY.json"),
           source_metadata_and_pure_digests=fingerprints, raw_eye_reads=0)


def verify_origin(paths):
    target = git("ls-remote", "origin", "refs/heads/main").split()[0]
    try:
        git("cat-file", "-e", target + "^{commit}")
    except subprocess.CalledProcessError:
        git("fetch", "--no-tags", "origin", "main")
    # Use subprocess with binary stdout, so a formatting change is caught too.
    for file in paths:
        name = file.relative_to(ROOT)
        data = subprocess.check_output(["git", "show", f"{target}:{name}"], cwd=ROOT, timeout=40)
        if data != file.read_bytes():
            raise ValueError(f"Frozen path differs at origin/main: {name}")
    return target


def freeze_specs():
    return [pin(p) for p in (*CODE, *DEPENDENCIES, *TRACKED_INPUTS, OUT / "STAGE0.json")]


def validate_freeze(label):
    path = OUT / f"{label}.json"
    data = read(path)
    assert data["raw_eye_reads"] == 0
    for spec in data["pins"]:
        verify(spec)
    return data, verify_origin([path, *(ROOT / s["path"] for s in data["pins"])])


def freeze_quick():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    tick()
    import pysat
    record("QUICK_FREEZE", "FROZEN_BEFORE_QUICK_PILOT", pins=freeze_specs(),
           rules=QUICK_RULES, cpu_budgets=QUICK_BUDGETS, cases_per_language=2,
           pysat=pysat.__version__, source_block=2, seed_namespace="JOINTRULE1807/quick",
           stage1_pin=pin(OUT / "STAGE1.json"), raw_eye_reads=0)


def quick():
    frozen, origin = validate_freeze("QUICK_FREEZE")
    limit = begin("QUICK", 600)
    result = {}
    sample = {}
    for lang, index in product(LANGUAGES, range(frozen["cases_per_language"])):
        pair, meta = controls("quick", lang, index)
        sample[f"{lang}/{index}"] = meta
        for control, cipher in pair.items():
            for rule, budget, tier in product(frozen["rules"], frozen["cpu_budgets"], TIERS):
                tick(limit)
                native(rule, N)
                status, row = check(cipher, rule, tier, budget)
                key = f"{rule}/{budget:g}/{tier}"
                result.setdefault(key, {}).setdefault(control, {}).setdefault(lang, []).append(
                    [status, round(row["cpu_seconds"], 6), row.get("core", {}).get("kind")])
    record("QUICK", "COMPLETE", origin_main=origin, rows=result, inputs=sample, raw_eye_reads=0)


def freeze_power(general_budget, advance_budget):
    quick_path = OUT / "QUICK.json"
    size = read(quick_path)
    assert size["status"] == "COMPLETE" and general_budget in QUICK_BUDGETS
    import numpy
    import pysat
    record("FREEZE", "FROZEN_BEFORE_POWER_AND_EYE",
           pins=[*freeze_specs(), *(pin(OUT / f"{s}.json") for s in
                                    ("STAGE1", "QUICK_FREEZE", "QUICK"))],
           rules=list(catalog()[3]), tiers=TIERS, caps_cpu_seconds=dict(general=general_budget,
                                                                     advance=advance_budget),
           engine=dict(pysat=pysat.__version__, numpy=numpy.__version__, python=sys.version,
                       salt="JOINTRULE1807",
                       compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
                       native_table_precomputation="Input-independent and outside each check.",
                       SAT="Glucose4 incremental conflict slices with timer and CPU accounting.",
                       generic_order="Pinned physical DFS and shared-prefix fork tests."),
           comparator=dict(cases_per_language=POWER, bilingual_min_infeasible=MIN_POWER,
                           inputs=CONTROLS, pure_advance_rule_uses=["W4"],
                           seed_namespace="JOINTRULE1807/power", book_block=4,
                           w4="First naturally zero-double draw out of 64, matched reset/bank/text to advance.",
                           decision="At least 8 INFEASIBLE in each applicable language/comparator cell per rule/tier.",
                           capped="Counts against power, remains unresolved."),
           eye=dict(path=str(EYE_PATH.relative_to(ROOT)),
                    expected_sha256=read(FRAME)["eye"]["sha256"], one_file_read=True,
                    framing="Top-level messages in pinned order, skip the first glyph in each.",
                    prediction="Joint compatibility with the rule and tier; full 83-card deck, 27 cyclically non-adjacent shared sites.",
                    prior="Published lengths, shared openings, all-return marginals, absence of doubles, earlier partial gap and window tests.",
                    output="Verdict and position-only certified core if available. Witness export disabled."),
           raw_eye_reads=0)


def power():
    frozen, origin = validate_freeze("FREEZE")
    limit = begin("STAGE2", HARD - elapsed() - 440)
    contacts = {}
    cohort = {}
    for lang, index in product(LANGUAGES, range(frozen["comparator"]["cases_per_language"])):
        tick(limit)
        samples, metadata = controls("power", lang, index)
        cohort[lang, index] = samples
        contacts[f"{lang}/{index}"] = metadata

    results = {}
    powered = []
    for rule in frozen["rules"]:
        tick(limit)
        if rule != "advance":
            native(rule, N)
        options = ("W4",) if rule == "advance" else CONTROLS
        budget = frozen["caps_cpu_seconds"]["advance" if rule == "advance" else "general"]
        tiers = {}
        for tier in frozen["tiers"]:
            cells = {}
            for reference, lang in product(options, LANGUAGES):
                codes = []
                core_types = Counter()
                measured = 0
                high = 0
                for index in range(frozen["comparator"]["cases_per_language"]):
                    tick(limit)
                    outcome, detail = check(cohort[lang, index][reference], rule, tier, budget)
                    codes.append(CODES[outcome])
                    measured += detail["cpu_seconds"]
                    high = max(high, detail["cpu_seconds"])
                    if outcome == "INFEASIBLE":
                        core_types[detail["core"]["kind"]] += 1
                cells[f"{reference}/{lang}"] = dict(verdicts="".join(codes),
                                                     infeasible=codes.count("I"), capped=codes.count("C"),
                                                     feasible=codes.count("F"), cores=core_types,
                                                     cpu=round(measured, 6), max_cpu=round(high, 6))
            passed = all(v["infeasible"] >= frozen["comparator"]["bilingual_min_infeasible"]
                         for v in cells.values())
            tiers[tier] = dict(cells=cells, powered=passed)
            if passed:
                powered.append([rule, tier])
        results[rule] = tiers
        write(WORK / "power_progress.json", dict(results=results, powered=powered))
        if len(results) % 10 == 0 or len(results) == len(frozen["rules"]):
            print(f"Power completed {len(results)}/{len(frozen['rules'])} rules: {powered}", flush=True)
    record("STAGE2", "COMPLETE", frozen_origin=origin, rules=results, power=powered, inputs=contacts,
           raw_eye_reads=0)


def certify_simple_core(cipher, rule, tier, core):
    """Replay inexpensive certificates in the same in-memory Eye check."""
    if "first" not in core or "last" not in core:
        return
    i, j = (SHORT.index(core[side]["message"]) for side in ("first", "last"))
    t, u = (core[side]["position"] - 1 for side in ("first", "last"))
    if core["kind"] == "pure-advance adjacent reader sites":
        assert rule == "advance" and (i == j or tier == "B")
        assert cipher[i][t] == cipher[j][u] and (u - t) % N in (1, N - 1)
    elif core["kind"] == "step 1804 forbidden subwindow":
        assert i == j and t <= u
        labels = {}
        signature = "".join(format(labels.setdefault(g, len(labels)), "x")
                            for g in cipher[i][t:u + 1])
        assert int(signature, 16) in legacy_index(rule)[u - t + 1]
    elif core["kind"] == "consecutive glyph return":
        assert i == j and t < u
        assert cipher[i][t] == cipher[i][u] and cipher[i][t] not in cipher[i][t + 1:u]
        allowed = set(range(N)) - {1, N - 1}
        identity = list(range(N))
        shape = catalog()[0][rule]
        positions = {physical(identity, 0, rule, shape).index(0)}
        actions = {r: physical(identity, r, rule, shape) for r in allowed}
        for _ in range(t + 1, u):
            positions = {deck.index(p) for p in positions for r, deck in actions.items() if p != r}
        assert not (positions & allowed)


def eye():
    frozen, origin = validate_freeze("FREEZE")
    decide = OUT / "STAGE2.json"
    grade = read(decide)
    assert grade["status"] == "COMPLETE"
    limit = begin("STAGE3", min(180, HARD - elapsed() - 160))
    if not grade["power"]:
        record("STAGE3", "SKIPPED_NO_POWER", raw_eye_reads=0)
        return
    powered_origin = verify_origin((decide, OUT / "FREEZE.json"))
    nodes = [(rule, tier) for rule, tier in grade["power"]]
    assert len(set(nodes)) == len(nodes)
    for rule, tier in nodes:
        options = grade["rules"][rule][tier]
        assert options["powered"] and all(c["infeasible"] >= MIN_POWER for c in options["cells"].values())
        if rule != "advance":
            native(rule, N)
    tick(limit)
    with (WORK / "eye_read_started").open("x") as lock:
        lock.write(utc() + "\n")
    raw = EYE_PATH.read_bytes()
    assert sha256(raw).hexdigest() == frozen["eye"]["expected_sha256"]
    import json
    messages = json.loads(raw)["messages"]
    cipher = [messages[name]["values"][1:] for name in NAMES]
    assert list(map(len, cipher)) == frame()["lengths"]
    assert prefix_lengths(cipher) == list(map(tuple, frame()["opening_pairs"]))
    verdicts = {}
    for rule, tier in nodes:
        tick(limit)
        budget = frozen["caps_cpu_seconds"]["advance" if rule == "advance" else "general"]
        status, detail = check(cipher, rule, tier, budget, witness=False)
        verdict = dict(verdict=status, cpu_seconds=round(detail["cpu_seconds"], 6))
        if status == "INFEASIBLE":
            certify_simple_core(cipher, rule, tier, detail["core"])
            verdict["core"] = detail["core"]
        verdicts[f"{rule}/{tier}"] = verdict
        write(WORK / "eye_verdict_progress.json", verdicts)
    record("STAGE3", "COMPLETE", raw_eye_reads=1, frozen_origin=origin,
           powered_origin=powered_origin, witness_export=False, rows=verdicts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("build", "tiny", "sound", "quick-freeze", "quick",
                                           "freeze", "power", "eye"))
    parser.add_argument("--general-budget", type=float, default=.10)
    parser.add_argument("--advance-budget", type=float, default=.54)
    args = parser.parse_args()
    if args.stage == "freeze":
        freeze_power(args.general_budget, args.advance_budget)
    elif args.stage == "tiny":
        print(tiny(deadline("STAGE1")))
    else:
        {"build": build, "sound": soundness, "quick-freeze": freeze_quick, "quick": quick,
         "power": power, "eye": eye}[args.stage]()


if __name__ == "__main__":
    main()
