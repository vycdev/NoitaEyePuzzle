"""Step 1810 stage runner. Raw puzzle input is authorized only in stage 4."""

from collections import Counter
from ctypes import CDLL, POINTER, c_double, c_int, c_ubyte, c_uint64, c_void_p
from hashlib import sha256
from itertools import chain, combinations, product
from random import Random
import json
import subprocess
import sys

from dr1810_data import (
    BANK_SIZE, FRAME, HISTORY, LANGUAGES, MIN_POWER, N, NAMES, OUT, POWER, ROOT, WORK, begin, catalog,
    controls, deck_digest, frame, git, physical, physical_emit, physical_replay, pin,
    plant, prefix_lengths, pulls, read, record, row, tick, utc, verify, write,
)
from dr1810_sat import advance_check
from fm1577_common import decrypt, encrypt
from nj1775_model import bank, separated

TIERS = ("A", "B")
PRIOR = ROOT / "results/jointrule_1807_20261126"
ADJ_CAP = 1.0


def old_seed(*parts):
    label = "/".join(map(str, ("JOINTRULE1807", *parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "big")


def banks(n, k, adjacent):
    return (sites for sites in combinations(range(n), k) if adjacent or separated(sites, n))


def physical_oracle(cipher, rule, tier, n, k, adjacent=False):
    """Enumerate fixed banks, physical reader paths and consistent glyph naming."""
    shape = catalog()[0][rule]

    def body_search(body, clock, deck, images, sites):
        if clock == len(body):
            yield images
            return
        glyph = body[clock]
        for reader in sites:
            card = deck[reader]
            if glyph in images:
                if images[glyph] != card:
                    continue
                naming = images
            else:
                if card in images.values():
                    continue
                naming = images | {glyph: card}
            yield from body_search(body, clock + 1, physical(deck, reader, rule, shape), naming, sites)

    def shared(i, naming, sites):
        if i == len(cipher):
            return True
        return any(shared(i + 1, images, sites)
                   for images in body_search(cipher[i], 0, list(range(n)), naming, sites))

    for sites in banks(n, k, adjacent):
        if tier == "B" and shared(0, {}, sites):
            return True
        if tier == "A" and all(next(body_search(body, 0, list(range(n)), {}, sites), None) is not None
                               for body in cipher):
            return True
    return False


def replay_tiny(limit):
    source = ROOT / "scripts/jr1807_joint.cpp"
    path = WORK / "jr1807_replay.dylib"
    subprocess.run(["clang++", "-std=c++20", "-O3", "-dynamiclib", str(source), "-o", str(path)],
                   check=True, timeout=60)
    lib = CDLL(str(path))
    lib.jr_rule.argtypes = [c_int, POINTER(c_ubyte)]
    lib.jr_rule.restype = c_void_p
    lib.jr_free.argtypes = [c_void_p]
    lib.jr_check.argtypes = [c_void_p, c_int, c_int, POINTER(c_int), POINTER(c_ubyte), c_int,
                             c_double, POINTER(c_int), POINTER(c_uint64), POINTER(c_int), POINTER(c_int)]
    lib.jr_check.restype = c_int
    totals = Counter()
    sample = {"advance", "hop2", "insert2", "reverse5", "back3", "reflect"}
    others = [rule for rule, shape in catalog()[3].items() if shape is not None]
    sample.update(others[::12])
    for model, rule in enumerate(catalog()[3]):
        if rule not in sample:
            continue
        tick(limit)
        n, k = (7, 3) if model % 2 else (11, 3)
        rng = Random(old_seed("oracle", rule, n))
        legal = bank("no-adjacent", old_seed("oracle-bank", rule, n), n, k)
        sites = [[rng.choice(legal) for _ in range(5)] for _ in range(3)]
        sites[1][:2] = sites[0][:2]
        start = rng.sample(range(n), n)
        resets = [start, rng.sample(range(n), n), rng.sample(range(n), n)]
        packets = [
            physical_emit(sites, [start] * 3, rule),
            physical_emit(sites, resets, rule),
            [[0, 0, 0], [0, 1, 0], [0, 1, 2]],
            [[rng.randrange(n) for _ in range(4)] for _ in range(3)],
        ]
        table = (c_ubyte * (n * n))(*chain.from_iterable(pulls(rule, n)))
        state = lib.jr_rule(n, table)
        assert state
        try:
            for cipher, tier in product(packets, TIERS):
                flat = bytes(chain.from_iterable(cipher))
                actual = lib.jr_check(state, k, len(cipher), (c_int * len(cipher))(*map(len, cipher)),
                                      (c_ubyte * len(flat))(*flat), tier == "B", 0.75,
                                      (c_int * 6)(), (c_uint64 * 3)(), None, None)
                expect = physical_oracle(cipher, rule, tier, n, k)
                assert actual == int(expect), (rule, tier, actual, expect)
                totals[f"{tier}/{'F' if expect else 'I'}"] += 1
        finally:
            lib.jr_free(state)
    path.unlink()
    return dict(rules=sorted(sample), decisions=dict(totals), source=pin(source),
                prior_tiny=pin(PRIOR / "TINY.json"))


def stage0():
    limit = begin("STAGE0", min(1200, 1200 - tick()))
    old = read(PRIOR / "STAGE3.json")
    assert old["raw_eye_reads"] == 1 and not old["witness_export"]
    proofs = {}
    expected = {"A": ("E3", 20, "E3", 102), "B": ("E1", 66, "W1", 67)}
    for tier, (first, t, last, u) in expected.items():
        result = old["rows"][f"advance/{tier}"]
        proof = result["core"]
        assert result["verdict"] == "INFEASIBLE"
        assert proof["kind"] == "pure-advance adjacent reader sites"
        assert proof["first"] == dict(message=first, position=t)
        assert proof["last"] == dict(message=last, position=u)
        assert first == last or tier == "B"
        assert (u - t) % N == proof["clock_difference_mod_n"] in (1, N - 1)
        proofs[tier] = proof

    legacy = replay_tiny(limit)
    _, _, excluded, active = catalog()
    rules = [rule for rule in active if rule != "advance"]
    for rule in rules:
        tick(limit)
        cipher, sites, readers, reset, _ = plant(rule, "en", 0)
        moves = [row(rule, r, active[rule], N) for r in readers]
        text = [[readers.index(r) for r in body] for body in sites]
        assert decrypt(cipher, reset, moves, readers) == text
        assert encrypt(text, reset, moves, readers) == cipher
        assert physical_replay(cipher, sites, [reset] * len(cipher), rule) == 1027

    results = {tier: {} for tier in TIERS}
    inputs = {}
    for lang, index in product(LANGUAGES, range(POWER)):
        tick(limit)
        samples, meta = controls("adjacency", lang, index)
        inputs[f"{lang}/{index}"] = meta
        for group, cipher in samples.items():
            for tier in TIERS:
                tick(limit)
                verdict, cpu, core = advance_check(cipher, tier, ADJ_CAP)
                assert group != "advance" or verdict != "I", (lang, index, verdict, core)
                results[tier].setdefault(f"{group}/{lang}", []).append([verdict, cpu])
    powered = [tier for tier in TIERS
               if all(sum(v == "I" for v, _ in results[tier][f"W4/{lang}"]) >= 8
                      for lang in LANGUAGES)]
    record("STAGE0", "PASS", archive=pin(PRIOR / "STAGE3.json"),
           pure_proofs=proofs, tiny_replay=legacy, open_rules=rules, excluded_rules=excluded,
           roundtrips=len(rules), roundtrip_characters=1027 * len(rules),
           adjacency=dict(results=results, inputs=inputs, powered=powered, cap=ADJ_CAP,
                          premise="Allowed adjacent reader sites in the checker. Retained step 1807 practice-bank, W4 zero-double and matched pure-advance generator."),
           raw_eye_reads=0)


def spans():
    return max(frame()["lengths"])


def stage1():
    from dr1810_audit import exhaustive_drift, exhaustive_pair_tables, full_plant
    from dr1810_drift import build, drift_table, increments, tables

    limit = begin("STAGE1", 3000)
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    build()
    rules = {}
    for rule in read(OUT / "STAGE0.json")["open_rules"]:
        tick(limit)
        table = tables(rule, N, spans())
        tiny = {n: exhaustive_drift(rule, n) for n in (7, 9, 11)}
        pairs = sum(exhaustive_pair_tables(rule, n, span) for n, span in ((7, 5), (9, 4)))
        profile = {}
        for unread in (False, True):
            predicted = drift_table(rule, N, spans(), unread)
            fixed = next((i for i in range(len(predicted) - 1) if predicted[i] == predicted[i + 1]), None)
            assert fixed is not None
            profile["unread" if unread else "all"] = dict(
                increments=increments(rule, N, unread), stable_clock=fixed,
                stable_sites=predicted[fixed].bit_count(),
                sizes=[p.bit_count() for p in predicted[:fixed + 1]],
            )
        # Reflect is global: even one unread update spans 82 of 83
        # signed drift residues, and two updates span all 83.
        drop = rule == "reflect"
        assert not drop or profile["unread"]["sizes"] == [1, 82, 83]
        totals = Counter()
        natural = Counter()
        for lang, index in product(LANGUAGES, range(15)):
            tick(limit)
            cipher, seq, readers, reset, _ = plant(rule, lang, index)
            assert list(map(len, cipher)) == frame()["lengths"]
            assert prefix_lengths(cipher) == list(map(tuple, frame()["opening_pairs"]))
            assert len(readers) == BANK_SIZE and separated(readers, N)
            totals.update(full_plant(cipher, seq, reset, rule, table))
            natural[lang] += not any(a == b for body in cipher for a, b in zip(body, body[1:]))
        rules[rule] = dict(bounds=profile, tiny=tiny, literal_pair_table_checks=pairs,
                           practice_counts=totals, practice_decks=30, zero_double=natural, dropped=drop)
        if len(rules) % 10 == 0 or len(rules) == 82:
            print("STAGE1 rules", len(rules), flush=True)
    record("STAGE1", "PASS", rules=rules, decks_per_rule=30, dropped=["reflect"],
           formula="p(g)=p(0)-g+sum(delta) mod n. Translation invariance gives the exact unconstrained sumset for all-reader or no-hit paths. Joint bank eligibility narrows these for interval and fork checks.",
           raw_eye_reads=0)


def quick_pilot(limit):
    from dr1810_drift import check, tables

    caps = (.16, .30, .55)
    quick_rules = ("hop2", "back3", "reverse5")
    results = {}
    for rule in quick_rules:
        table = tables(rule, N, spans())
        rows = {}
        for lang, index in product(LANGUAGES, range(2)):
            sample, _ = controls("quick", lang, index)
            for group, cipher in sample.items():
                for tier, cap in product(TIERS, caps):
                    tick(limit)
                    v, cpu, m, _ = check(cipher, tier, table, cap)
                    rows.setdefault(f"{cap}/{tier}/{group}/{lang}", []).append([v, cpu, m])
        results[rule] = rows
    # Pick the fastest cap with the largest number of certified rejections.
    # If a later cap only resolves additional satisfiable projections, keep
    # the earlier cap, since rejection power authorizes the input check.
    hits = {cap: sum(row[0] == "I" for rows in results.values() for key, ds in rows.items()
                     if key.startswith(f"{cap}/") for row in ds) for cap in caps}
    chosen = max(caps, key=lambda cap: (hits[cap], -cap))
    record("QUICK", "COMPLETE", caps=caps, chosen=chosen,
           rejection_counts=hits, rules=results, cases_per_language=2, raw_eye_reads=0)
    return chosen


def stage2():
    from dr1810_audit import projected_oracle, tiny_packets
    from dr1810_drift import TOY_DECISION, arcs_for, check, tables

    limit = begin("STAGE2", 3300)
    bounds = read(OUT / "STAGE1.json")
    assert bounds["status"] == "PASS"
    cap = quick_pilot(limit)
    rules = [name for name, meta in bounds["rules"].items() if not meta["dropped"]]
    tiny_counts = Counter()
    results = {}
    for index, rule in enumerate(rules):
        tick(limit)
        n, k = (7, 2) if index % 2 == 0 else (9, 3)
        tiny = tables(rule, n, 5)
        for cipher, tier in product(tiny_packets(rule, n, k), TIERS):
            tick(limit)
            arcs, _ = arcs_for(cipher, tier, tiny)
            projected = projected_oracle(arcs, n, k)
            ground = physical_oracle(cipher, rule, tier, n, k)
            verdict, _, _, _ = check(cipher, tier, tiny, TOY_DECISION, k=k, projection_only=True)
            assert verdict == ("F" if projected else "I"), (rule, tier, verdict, projected)
            assert projected or not ground
            exact, _, _, _ = check(cipher, tier, tiny, TOY_DECISION, k=k)
            assert exact == ("F" if ground else "I"), (rule, tier, ground, exact)
            tiny_counts[f"{tier}/projected_{'F' if projected else 'I'}"] += 1
            tiny_counts[f"{tier}/physical_{'F' if ground else 'I'}"] += 1
            tiny_counts[f"{tier}/projection_only"] += projected and not ground

        table = tables(rule, N, spans())
        rows = {}
        for lang, draw in product(LANGUAGES, range(30, 40)):
            tick(limit)
            cipher, seq, readers, reset, _ = plant(rule, lang, draw)
            assert physical_replay(cipher, seq, [reset] * len(cipher), rule) == 1027
            assert list(map(len, cipher)) == frame()["lengths"]
            assert prefix_lengths(cipher) == list(map(tuple, frame()["opening_pairs"]))
            for tier in TIERS:
                verdict, cpu, arcs, core = check(cipher, tier, table, cap)
                assert verdict != "I", (rule, tier, lang, draw, core)
                rows.setdefault(f"{tier}/{lang}", []).append([verdict, cpu, arcs])
        results[rule] = rows
        if len(results) % 10 == 0 or len(results) == len(rules):
            print("STAGE2 rules", len(results), flush=True)
    record("STAGE2", "PASS", fixed_cpu_cap=cap, tiny=tiny_counts, rules=results,
           soundness_decks_per_rule_per_tier=20,
           tiny_oracles="Projection SAT vs fixed-bank coordinate enumeration, independent physical SAT vs physical brute force.",
           raw_eye_reads=0)


SCRIPTS = ("advance_core.py", "audit.py", "data.py", "drift.py", "paths.cpp",
           "run.py", "sat.py", "sources.py")
EYE_FILE = ROOT / "data/derived/messages.json"
EYE_CORE_CAP = 25.0
ADJ_CORE_CAP = 75.0
VERDICTS = {"I": "INFEASIBLE", "F": "FEASIBLE", "C": "CAPPED"}


def verify_origin(paths):
    revision = git("ls-remote", "origin", "refs/heads/main").split()[0]
    git("fetch", "--no-tags", "origin", "main")
    for path in paths:
        rel = path.relative_to(ROOT)
        actual = subprocess.check_output(["git", "show", f"{revision}:{rel}"],
                                         cwd=ROOT, timeout=30)
        if actual != path.read_bytes():
            raise ValueError(f"Frozen path differs at origin/main: {rel}")
    return revision


def freeze():
    import numpy
    import pysat

    tick()
    stages = {name: read(OUT / f"{name}.json") for name in ("STAGE0", "STAGE1", "STAGE2")}
    assert all(x["status"] == "PASS" and x["raw_eye_reads"] == 0 for x in stages.values())
    rules = list(stages["STAGE2"]["rules"])
    assert len(rules) == 81
    sources = read(OUT / "SOURCES_FINAL.json")
    assert sources["status"] == "AUDITED_BEFORE_DRAW"
    pinned = [ROOT / f"scripts/dr1810_{name}" for name in SCRIPTS]
    inherited = read(PRIOR / "FREEZE.json")["pins"]
    pinned.extend(ROOT / p["path"] for p in inherited
                  if p["path"].startswith("scripts/") or p["path"].startswith("results/forbid_1804"))
    pinned.extend((FRAME, PRIOR / "STAGE3.json", PRIOR / "FREEZE.json"))
    pinned.extend(OUT / f"{name}.json" for name in
                  ("STAGE0", "STAGE1", "STAGE2", "QUICK", "SOURCES", "SOURCES_FINAL", "ADJ_CORE_TINY"))
    record("FREEZE", "FROZEN_BEFORE_POWER_AND_EYE", rule_order=rules, tiers=TIERS,
           pins=[pin(p) for p in pinned], raw_eye_reads=0,
           setup=dict(python=sys.version, pysat=pysat.__version__, numpy=numpy.__version__,
                      compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
                      decision_workers=1, sat="CaDiCaL 1.9.5 with 100-conflict slices",
                      caps_cpu_seconds=dict(drift=stages["STAGE2"]["fixed_cpu_cap"],
                                            adjacency=ADJ_CAP, drift_proof=EYE_CORE_CAP,
                                            adjacency_proof=ADJ_CORE_CAP)),
           bank=dict(cards=83, sites=27, compact="cyclically non-adjacent",
                     adjacency="any 27 distinct sites",
                     A="independent starting decks and naming, shared bank",
                     B="one starting deck and naming, shared bank"),
           practice=dict(inputs=["W4", "advance", "true"],
                         seed_namespace="DRIFTRULE1810/power",
                         source_revision=sources["audited_revision"], word_third=3,
                         word_range="middle half of the first fifth", cases_per_language=POWER,
                         wobble="Same generator, framing and W4 zero-double screening as 1807.",
                         true_cases="Fresh per-book seed and shared text across rules. True decks share keys across rules. Both tiers share the input.",
                         comparator="W4 and advance share practice text, bank and start.",
                         threshold=f"At least {MIN_POWER}/{POWER} exact rejections in each comparator and language, zero true rejections.",
                         capped="Unresolved and count against rejection power."),
           adjacency=dict(stage0_pin=pin(OUT / "STAGE0.json"), qualified_tiers=stages["STAGE0"]["adjacency"]["powered"],
                          criterion=f"At least {MIN_POWER}/{POWER} exact W4 rejections in each language and no true rejections."),
           eye=dict(input=str(EYE_FILE.relative_to(ROOT)), expected_sha256=read(FRAME)["eye"]["sha256"],
                    framing="Nine message arrays in prior order. Strip the first glyph in each.",
                    one_read_per_powered_rule_and_tier=True,
                    witness_export=False, key_fit=False,
                    prior_knowledge="Published facts 79 and 90–95, lengths, opening tree, zero doubles, 1804 forbidden windows and 1807 stored adjacency cores.",
                    prediction="Unexamined under this screen: joint bank or widened pure-advance feasibility under each qualified reset tier."))


def validate_frozen():
    path = OUT / "FREEZE.json"
    frozen = read(path)
    assert frozen["status"] == "FROZEN_BEFORE_POWER_AND_EYE" and frozen["raw_eye_reads"] == 0
    for spec in frozen["pins"]:
        verify(spec)
    return frozen, verify_origin([path, *(ROOT / p["path"] for p in frozen["pins"])])


def stage3():
    from dr1810_drift import check, tables

    limit = begin("STAGE3", 10800 - tick() - 420)
    frozen, revision = validate_frozen()
    if not (WORK / "paths.dylib").exists():
        raise AssertionError("Run the frozen native build before starting stage 3")
    cap = frozen["setup"]["caps_cpu_seconds"]["drift"]
    cohort = {}
    inputs = {}
    for lang, index in product(LANGUAGES, range(POWER)):
        tick(limit)
        cohort[lang, index], inputs[f"{lang}/{index}"] = controls("power", lang, index)
    powered = []
    results = {}
    for rule in frozen["rule_order"]:
        tick(limit)
        table = tables(rule, N, spans())
        verdicts = {tier: {} for tier in TIERS}
        true_fingerprints = {}
        for lang, index in product(LANGUAGES, range(POWER)):
            tick(limit)
            true_cipher, seq, readers, reset, meta = plant(rule, lang, index, "power")
            assert meta["book"] == inputs[f"{lang}/{index}"]["book"]
            assert physical_replay(true_cipher, seq, [reset] * len(seq), rule) == 1027
            assert prefix_lengths(true_cipher) == list(map(tuple, frame()["opening_pairs"]))
            true_fingerprints[f"{lang}/{index}"] = deck_digest(true_cipher)
            packets = {**cohort[lang, index], "true": true_cipher}
            for tier, (group, cipher) in product(TIERS, packets.items()):
                tick(limit)
                v, cpu, arcs, core = check(cipher, tier, table, cap)
                if group == "true":
                    assert v != "I", (rule, tier, lang, index, core)
                verdicts[tier].setdefault(f"{group}/{lang}", []).append((v, cpu, arcs))
        per_tier = {}
        for tier, data in verdicts.items():
            cells = {}
            for key, values in data.items():
                codes = "".join(row[0] for row in values)
                cells[key] = dict(verdicts=codes, infeasible=codes.count("I"),
                                  caps=codes.count("C"), feasible=codes.count("F"),
                                  cpu_seconds=round(sum(row[1] for row in values), 6),
                                  max_cpu_seconds=max(row[1] for row in values))
            passes = all(cell["infeasible"] >= MIN_POWER
                         for name, cell in cells.items() if not name.startswith("true/"))
            per_tier[tier] = dict(cells=cells, powered=passes)
            if passes:
                powered.append([rule, tier])
        results[rule] = dict(tiers=per_tier, true_decks=true_fingerprints)
        if len(results) % 10 == 0 or len(results) == len(frozen["rule_order"]):
            print("STAGE3 rules", len(results), "powered", powered, flush=True)
            write(WORK / "stage3_progress.json", dict(rules=results, powered=powered))
    record("STAGE3", "COMPLETE", frozen_origin=revision, rules=results, inputs=inputs,
           powered=powered, raw_eye_reads=0)


def stage4():
    from dr1810_advance_core import certificate
    from dr1810_drift import check, tables

    limit = begin("STAGE4", 10800 - tick() - 150)
    frozen, freeze_origin = validate_frozen()
    stage3_path = OUT / "STAGE3.json"
    power = read(stage3_path)
    assert power["status"] == "COMPLETE" and power["raw_eye_reads"] == 0
    sealed = verify_origin([stage3_path, OUT / "FREEZE.json"])
    compact = [(r, t) for r, t in power["powered"]]
    for rule, tier in compact:
        cells = power["rules"][rule]["tiers"][tier]["cells"]
        for name, cell in cells.items():
            assert cell["infeasible"] == 0 if name.startswith("true/") else cell["infeasible"] >= MIN_POWER
    pairs = [("advance", t) for t in frozen["adjacency"]["qualified_tiers"]] + compact
    assert len(pairs) == len(set(pairs))
    outcomes = {}
    caps = frozen["setup"]["caps_cpu_seconds"]
    for rule, tier in pairs:
        tick(limit)
        table = tables(rule, N, spans()) if rule != "advance" else None
        with (WORK / f"eye_{rule}_{tier}.lock").open("x") as guard:
            guard.write(utc() + "\n")
        # Exactly one file read for this qualified rule and tier.
        raw = EYE_FILE.read_bytes()
        assert sha256(raw).hexdigest() == frozen["eye"]["expected_sha256"]
        messages = json.loads(raw)["messages"]
        cipher = [messages[name]["values"][1:] for name in NAMES]
        del messages, raw
        assert list(map(len, cipher)) == frame()["lengths"]
        assert prefix_lengths(cipher) == list(map(tuple, frame()["opening_pairs"]))
        if rule == "advance":
            v, cpu, core = advance_check(cipher, tier, caps["adjacency"])
            if v == "I":
                core = certificate(cipher, tier, N, BANK_SIZE, caps["adjacency_proof"])
            scope = "exact widened pure-advance bank"
        else:
            v, cpu, _, core = check(cipher, tier, table, caps["drift"],
                                    core_cap=caps["drift_proof"])
            scope = "drift-pair necessary conditions"
        del cipher
        result = dict(verdict=VERDICTS[v], model=scope, decision_cpu_seconds=cpu)
        if core:
            result["core"] = core
        outcomes[f"{rule}/{tier}"] = result
        print(f"{rule}/{tier} {VERDICTS[v]}", flush=True)
        write(WORK / "stage4_progress.json", outcomes)
    record("STAGE4", "COMPLETE" if pairs else "SKIPPED_NO_POWER", frozen_origin=freeze_origin,
           sealed_power_origin=sealed, rows=outcomes, raw_eye_reads=len(pairs),
           witness_export=False, key_fit=False, readable_text=False)


def core_audit():
    from dr1810_audit import auxiliary_core_audit

    tick()
    record("ADJ_CORE_TINY", "PASS", counts=auxiliary_core_audit(),
           proof="Brute-force every smaller position subset and enumerate legal banks and starts.",
           raw_eye_reads=0)


if __name__ == "__main__":
    {"core-audit": core_audit, "0": stage0, "1": stage1, "2": stage2, "freeze": freeze, "3": stage3, "4": stage4}[sys.argv[1]]()
