"""Opened controls and the published LANGOFF synthetic archive comparison."""
from collections import Counter
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from pb1507_run import (
    MINIMUM, OUT, PYTHON, ROOT, SCRIPTS, WORK, awake, checkpoint, child, clean,
    headroom, pin, read, remaining, verify, write,
)

from lo1505_archive import admission, finishers, opened, receipt, views
from lo1505_common import ASSETS, LANE1, LANE2, LanguageScore, agreement, eligible, language, locate, merge
from lo1505_plants import roundtrip
from lo1505_run import run_language, signature
from pf1474_archives import struct_archive
from cl1466_engine import load_case
from pb1507_select import Proofs, cert, orders, root_export
from pf1474_select import save_case

LANGOFF = ROOT / "results/langoff_1505_20261120"
PROOFSEL = ROOT / "results/proofsel_1474_20261119"
EAGER = ROOT / "results/eagersuffix30_1487_20261120"
KNOWN = ROOT / "results/known25_1493_20261120"
ENGINE = SCRIPTS / "es1487_engine.py"
SAMPLER = ROOT / "results/freshgate716c_1412_20261118/GENERATION_FREEZE.json"
RULES = ("P-C1", "P-A", "P-D")


def proof_root():
    return verify(read(PROOFSEL / "PINS.json")["root_export"])


def search_root():
    return verify(read(EAGER / "GATE_FREEZE.json")["root_export"])


def membership(label, packet, root, answer, reference=None):
    directory = WORK / "controls" / label
    worker = directory / "worker"
    directory.mkdir(parents=True, exist_ok=True)
    key, text, output = (directory / name for name in ("key.json", "reference.json", "result.json"))
    write(key, answer)
    args = []
    if reference is not None:
        write(text, reference)
        args.append(text)
    command = [PYTHON, "-B", SCRIPTS / "pb1507_worker.py", packet, root, key, output, *args]
    if (worker / "child.json").is_file():
        timing = read(worker / "child.json")
        assert timing["argv"] == list(map(str, command))
    else:
        timing = child(worker, 300, lambda _: command)
    clean(timing)
    return dict(result=read(output), child=timing, input=pin(packet), root=pin(root), key=pin(key))


def member_controls(label, packet, root, truth, records, known):
    case = load_case(packet)
    assert case.n == 29 and sum(x is not None for row in case.crib for x in row) == known
    target = bytes(x for body in truth["plaintext"] for x in body)
    far = next(row["witness"] for row in records
               if sum(x != y for x, y in zip(target,
                      (value for body in row["witness"]["plaintext"] for value in body), strict=True)) > 20)
    return dict(known=known, base=membership(label + "_base", packet, root, truth),
                far=membership(label + "_far", packet, root, far, truth["plaintext"]))


def stage0():
    headroom(300)
    checkpoint("STAGE0_START", status="RUNNING")
    codes = [*read(PROOFSEL / "FREEZE.json")["implementation"], *read(LANGOFF / "FREEZE.json")["code"]]
    engine_freeze = read(EAGER / "GATE_FREEZE.json")
    known_freeze = read(KNOWN / "FREEZE.json")
    codes += engine_freeze["solver_stack"]
    codes += [item["copy"] for item in known_freeze["copies"]]
    code_pins = {}
    for spec in codes:
        verify(spec)
        code_pins[spec["path"]] = spec
    eager = next(item["copy"] for item in known_freeze["copies"] if item["path"].endswith("ep1490_engine.py"))
    assert verify(eager).read_bytes() == ENGINE.read_bytes()
    prior = read(LANGOFF / "STAGE0.json")
    assets = [pin(ASSETS / name) for name in prior["assets"]]
    for spec in assets:
        record = prior["assets"][Path(spec["path"]).name]
        assert spec["sha256"] == record["pin"]["sha256"], record.keys()
    verify(read(PROOFSEL / "PINS.json")["root_source"])
    roundtrips = roundtrip()
    for spec in read(SAMPLER)["source_model_pins"]:
        verify(spec)

    packet, raw, root, truth, cap = struct_archive("en0")
    controls = {"7/16": member_controls("716", packet, root, truth, eligible(read(raw), cap), 449)}
    control = read(KNOWN / "CONTROL_INPUTS.json")
    tag = "opened_fi1"
    spec = control["cases"][tag]
    packet, root = (locate(spec[name], LANE2) for name in ("packet", "root"))
    truth = opened(control["answers"][tag]["answer"], LANE2)
    seal = read(KNOWN / "DEV_SEAL.json")["cases"][tag]["eager"]
    records = eligible(read(locate(seal["output"], LANE2)), seal["timing"]["budget_seconds"])
    controls["2/5"] = member_controls("25", packet, root, truth, records, 410)

    # The native root exporter loads both arrays while parsing its input.
    # Its root branch stops before text search. Check the roots cell by cell.
    case = load_case(packet)
    root_checks = {}
    for label, binary in (("search", search_root()), ("proof", proof_root())):
        roots, timings = [], []
        for neutral in (False, True):
            directory = WORK / "controls" / f"{label}_root_{int(neutral)}"
            path, timing = root_export(case, directory, binary, awake()+61, neutral=neutral,
                                       supplied_layout=label == "proof", reuse=True)
            assert path is not None
            roots.append(read(path)["root_domains"])
            timings.append(timing)
        assert roots[0] == roots[1] == read(root)["root_domains"]
        root_checks[label] = dict(equal_domain_masks=len(roots[0]), timings=timings)

    view = next(v for v in finishers() if v.label == "1495/portfolio/pilot_en1")
    reduced = {arm: [row for row in rows if agreement(row, view.truth) < MINIMUM]
               for arm, rows in view.arms.items()}
    choice, rule = run_language(view, reduced, {lang: LanguageScore(view.case, lang)
                                               for lang in ("en", "fi")})[1]["en"]
    historical = read(LANGOFF / "STAGE1.json")["cases"][view.label]["truth_removed"]["supplied"]
    assert historical["text_sha256"] == choice["text_sha256"] and agreement(choice, view.truth) == 1006
    item = receipt("epfin30_1495", "PINS")["cases"]["pilot_en1"]
    # The planted truth was removed from the selector pool. It is supplied only
    # as units in this opened satisfiability check of the actual distance query.
    opened_false = membership("pilot_en1_false", view.packet, locate(item["root"], ROOT),
                              view.answer, choice["witness"]["plaintext"])
    assert opened_false["result"]["distance"] == 21
    false = dict(n=view.case.n, correct=1006, choice_sha256=choice["text_sha256"], c1_rule=rule,
                 query=opened_false)

    entry = receipt("eagersuffix30_1487", "DECK31_INPUTS")["cases"]["fi0"]
    packet, root = (locate(entry[name], ROOT) for name in ("clause", "root"))
    truth = opened(entry["answer"], ROOT)
    case = load_case(packet)
    assert case.n == 31
    reference = [[letter if given is not None else (letter+1) % case.a
                  for given, letter in zip(crib, body, strict=True)]
                 for crib, body in zip(case.crib, truth["plaintext"], strict=True)]
    thirty_one = membership("31_dimension", packet, root, truth, reference)

    # Confirm the exact E+P executable path can build and enter the search
    # without either asset file; source inspection shows only structural phases.
    blind = WORK / "controls" / "asset_free"
    blind.mkdir(exist_ok=True)
    packet, output = blind / "packet.json", blind / "result.json"
    save_case(replace(case, lm=str(blind / "nonexistent_lm"),
                      source_model=str(blind / "nonexistent_source")), packet)
    if (blind / "child/child.json").is_file():
        timing = read(blind / "child/child.json")
    else:
        timing = child(blind / "child", 60, lambda start: [
            PYTHON, "-B", ENGINE, packet, root, output, start+58, 1, start, "E+P"])
    assert timing["watchdog"] in {None, "time"} and timing["reaped"]
    if not timing["watchdog"]:
        clean(timing)
    search = read(output)
    assert search["status"] in {"TEXT_LIMIT", "CAPPED", "EXHAUSTED", "UNSAT"}
    assert search["initial_cnf"]["clauses"] > 0 and search["sat"]["decisions"] > 0
    checkpoint("STAGE0", status="PASS", controls=controls, false_nominee=false, thirty_one=thirty_one,
               tested_card_counts=[29, 30, 31], roundtrip=roundtrips, root_asset_checks=root_checks,
               search_reads_language_assets=False, asset_free_search=dict(timing=timing,
                   clauses=search["initial_cnf"]["clauses"], decisions=search["sat"]["decisions"],
                   status=search["status"]), code=list(code_pins.values()), assets=assets,
               proof_root=pin(proof_root()), search_root=pin(search_root()), toys=pin(OUT / "TOYS.json"))


def identity(view, truth):
    # A different crib is a different test on the same original plant.
    return sha256(truth + bytes(x for row in view.case.ciphertext for x in row)).hexdigest()


def packet_id(case):
    payload = (case.packet(), sorted(case.names.items()), sorted(case.moves.items()))
    return sha256(json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def level_for(case):
    known = sum(x is not None for row in case.crib for x in row)
    if known == 449:
        return "7/16"
    if known == 410:
        return "2/5"
    return f"{known} known"


def grade_decision(pick, attempts, truth, *, null=False):
    if pick is None:
        return dict(outcome="abstained", correct=None, attempts=attempts)
    correct = agreement(pick, truth)
    outcome = "proved" if not null and correct is not None and correct >= MINIMUM else "wrong"
    return dict(outcome=outcome, correct=correct, text_sha256=pick["text_sha256"],
                exact_messages=9, attempts=attempts)


def summary(results, baseline):
    total = {rule: {} for rule in RULES}
    for rule in RULES:
        for mode in ("full", "truth_removed", "shuffle"):
            levels = {level: Counter() for level in baseline}
            levels["all"] = Counter()
            for row in results.values():
                if mode not in row:
                    continue
                result = row[mode][rule]
                for count in (levels["all"], levels[row["level"]]):
                    count[result["outcome"]] += 1
                    count["timeouts"] += sum(a["status"] == "TIMEOUT" for a in result["attempts"])
                    count["budget_skips"] += sum(a["status"] == "BUDGET" for a in result["attempts"])
                    if mode == "full" and row["baseline_qualified"]:
                        count["retained"] += result["outcome"] == "proved"
            total[rule][mode] = {
                level: {k: count[k] for k in ("proved", "wrong", "abstained", "timeouts", "budget_skips", "retained")}
                for level, count in levels.items()}
    return total


def stage1():
    began = awake()
    stage_deadline = began + min(4500, remaining() - 120)
    headroom(120)
    frozen = read(OUT / "FREEZE.json")
    assert frozen["status"] == "FROZEN"
    for spec in frozen["protocol_code"] + frozen["inputs"]:
        verify(spec)
    checkpoint("STAGE1_START", status="RUNNING")
    historical = read(LANGOFF / "STAGE1.json")
    available = {label: item for label, item in historical["cases"].items() if item["counted_as"] == label}
    archive, ordered, later, controls, seen = [], [], [], [], set()
    for view in views():
        if view.label not in available:
            continue
        previous = available[view.label]
        truth = view.truth
        archive.append(view.label)
        item = (view, truth, previous)
        if truth is None:
            controls.append(item)
        else:
            ident = identity(view, truth)
            (later if ident in seen else ordered).append(item)
            seen.add(ident)
    assert set(available) == set(archive) and len(archive) == 70 and len(controls) == 7
    baseline = Counter()
    for view, truth, previous in ordered + later + controls:
        level = level_for(view.case)
        baseline[level] += (truth is not None and (previous["full"]["supplied"]["correct"] or 0) >= MINIMUM)
    assert sum(baseline.values()) == 28
    account = dict(seconds=0, limit=3600, calls=0)
    proofs, results = {}, {}

    # Controls come after a first look at every independent original plant.
    for view, truth, previous in ordered + controls + later:
        if awake() >= stage_deadline - 2:
            break
        start = awake()
        deadline = min(stage_deadline - .3, start + 900)
        case = view.case
        ident = packet_id(case)
        null = truth is None
        all_rows = merge(view.arms)
        phase_rows = (("shuffle", all_rows),) if null else (
            ("full", all_rows), ("truth_removed", [r for r in all_rows if agreement(r, truth) < MINIMUM]))
        c1_language = language(case)
        old = previous["shuffle" if null else "full"]["supplied"]
        row = dict(n=case.n, level=level_for(case), plant=identity(view, truth) if truth is not None else None,
                   signature=signature(view), packet=pin(view.packet),
                   baseline_qualified=(old["correct"] or 0) >= MINIMUM)
        before = account["seconds"]
        if ident not in proofs:
            proofs[ident] = Proofs(case, WORK / "archive" / ident, proof_root(), account)
        prover = proofs[ident]
        cache, modes = {}, {}
        for mode, pool in phase_rows:
            prior = previous[mode]["supplied"]
            admitted = {arm: rows if mode != "truth_removed" else
                        [r for r in rows if agreement(r, truth) < MINIMUM] for arm, rows in view.arms.items()}
            if c1_language not in cache:
                cache[c1_language] = LanguageScore(case, c1_language)
            scorer = cache[c1_language]
            choice, rule = scorer.c1(scorer.scores(merge(admission(view, scorer, admitted))))
            assert rule == prior["rule"] and (choice["text_sha256"] if choice else None) == prior.get("text_sha256")
            priority = next((r for r in pool if choice and r["flat"] == choice["flat"]), None)
            choices = orders(case, pool, c1_language, priority, cache)
            modes[mode] = dict(pool=pool, choices=choices, memo={})
            row[mode] = {}
            row[mode+"_certificates"] = len(pool)
        for rule in RULES:
            for mode, data in modes.items():
                pick, attempts = prover.decide(data["choices"][rule], data["pool"], deadline, data["memo"])
                row[mode][rule] = grade_decision(pick, attempts, truth, null=null)
        results[view.label] = dict(row, awake_seconds=round(awake()-start, 3),
                                   sat_seconds=round(account["seconds"]-before, 3))
        write(WORK / "archive_progress.json", results)
        print(f'{view.label} {row.get("full", row.get("shuffle"))["P-C1"]["outcome"]} '
              f'{awake()-start:.1f}s; SAT {account["seconds"]:.1f}/3600', flush=True)
    totals = summary(results, baseline)
    wrong = sum(totals[r][m]["all"]["wrong"] for r in RULES for m in ("full","truth_removed","shuffle"))
    retained = {r: totals[r]["full"].get("7/16", {}).get("retained", 0) for r in RULES}
    checkpoint("STAGE1", status="GO" if not wrong and any(retained.values()) else "STOP",
               cause="wrong acceptance" if wrong else None if any(retained.values()) else "zero 7/16 retention",
               counts=dict(independent_plants=len(ordered), duplicate_plant_views=len(later), shuffle_views=len(controls)),
               baseline_C1=dict(baseline), counts_by_rule=totals, cases=results, sat=account,
               unvisited=[label for label in archive if label not in results],
               stage_awake_seconds=round(awake()-began, 3))
