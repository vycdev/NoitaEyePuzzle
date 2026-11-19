"""Verify archived practice inputs and apply frozen C1 to puzzle certificate unions."""
from dataclasses import replace
from functools import cache
import math
from pathlib import Path
from random import Random
import subprocess
import sys

from bt1440_run import selector_notes
from cn1420_stages import validate_witness
from fg1438_runtime import PREFIXES
from lb1394_common import ROOT, awake, evaluate_witness, pin, utc, verify_pin
from lr1434_score import Model, select
from sc1409_replay_io import Case, parse, read, text_hash, write
from sl1450_audit import FRESH, LANE1, PRACTICE, candidate, gate_pools, practice_pools
from te1444_pins import best
from to1442_search import collect_span

OUT = Path("results/portfolio38_1451_20261119")
WORK = Path("generated/pf1451")
TAIL = Path("results/tailenc_1444_20261119")
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
OPENED = LANE3 / "generated/fg1438"
DEV = {"EN_a": "EN_a", "EN_c": "EN_c", "en1": "cr_en1", "fi0": "cr_fi0"}
TOTAL, MINIMUM, ROUNDING = 1027, 1007, 1e-10
SCRAMBLE_SEED = 1451


def check(condition, message):
    if not condition:
        raise ValueError(message)


def checkpoint(name, **fields):
    from shutil import disk_usage

    start = read(OUT / "START.json")["start_awake"]
    elapsed = awake() - start
    write(OUT / f"{name}.json", dict(utc=utc(), awake_seconds=elapsed,
          remaining_seconds=14400 - elapsed, free_bytes=disk_usage(WORK).free, **fields))
    print(name, fields.get("status", ""), f"{elapsed:.1f}s", flush=True)


def verified(spec, base=ROOT):
    path = base / spec["path"]
    verify_pin(spec, path)
    return path


def published_freeze():
    path = OUT / "FREEZE.json"
    commit = subprocess.check_output(["git", "show", f"origin/main:{path}"])
    check(commit == path.read_bytes(), "Push the portfolio freeze before scoring or searching")
    frozen = read(path)
    for spec in frozen["implementation"] + [frozen["stage0"], frozen["root_program"]]:
        verified(spec)
    return frozen


@cache
def config():
    return read(TAIL / "FREEZE.json")


def score_config():
    return config()["scoring"]


def framed(packet, language):
    crib = [[None if x == -1 else x for x in line] for line in packet["crib"]]
    implicit = [-1] * (29 * 28)
    explicit_structural = [-1] * 29 + list(range(29)) + [-1] * (29 * 26)
    check(packet["declarations"] in (implicit, explicit_structural), "Packet supplies an unknown key component")
    check(tuple(sum(x is not None for x in line) for line in crib) == PREFIXES, "Wrong prefix lengths")
    assets = Path("generated/cg1426/assets")
    return Case(29, 27, {}, {}, packet["ciphertext"], crib, str(assets / f"lm_{language}.bin"),
                str(assets / f"S_{language}.bin"))


def same_framing(left, right):
    moves = dict(left.moves)
    if moves.get(0) == list(range(left.n)):
        del moves[0]
    return replace(left, lm=right.lm, source_model=right.source_model, moves=moves) == right


def witness_record(witness):
    return dict(witness=witness, text_sha256=text_hash(witness["plaintext"]))


@cache
def archived_fresh():
    pools, published, _ = gate_pools(FRESH, OPENED / "launch_tree", PREFIXES)
    check(published["status"] == "FAIL" and set(pools) == {"en0", "en1", "fi0", "fi1", "null_en0"},
          "Opened gate identity differs")
    return pools


def fresh_specs():
    return {r["case"]: r for r in read(FRESH / "SEALED_INPUTS.json")["rows"]}


def dev_clause(tag, full=False):
    name = DEV[tag]
    case_spec = config()["cases"][name]
    case = parse(verified(case_spec["solver_input"]))
    truth = best.answer_key(case, name)
    base = read(verified(case_spec["pool"]))["certificates"]
    index = read(TAIL / "STAGE0.json")["cases"][name]["leader"]
    arm = read(TAIL / "STAGE3.json")["runs"][f"compact_{name}"]
    final = read(verified(arm["output"]))
    leader = witness_record(final["witness"])
    check(base[index]["witness"] == read(verified(case_spec["first_incumbent"]))["witness"],
          f"{tag} original leader differs")
    if full:
        tails = []
        for spec in arm["spans"]:
            timing = spec["timing"]
            tails.extend(collect_span(verified(spec["output"]), timing["cap_seconds"],
                                      timing["watchdog"])["candidates"])
        return case, truth, base + [leader] + tails
    pool = base.copy()
    pool[index] = leader
    seen = {entry["text_sha256"] for entry in pool}
    for entry in final["top20"]:
        if entry["text_sha256"] not in seen:
            pool.append(entry)
            seen.add(entry["text_sha256"])
    return case, truth, pool


def physical_truth(case, truth):
    if truth is None:
        return None
    validate_witness(case, witness_record(truth))
    return bytes(x for line in truth["plaintext"] for x in line)


def replay_archive(pool, case):
    check(case == framed(pool.packet, pool.language), f"{pool.tag}: engine inputs differ")
    records = []
    for meta in pool.metadata:
        ordinal = meta["rank"]
        witness = None
        if ordinal in pool.kept:
            candidate(pool, ordinal, dual=True)
            witness = pool.kept[ordinal]["witness"]
        records.append(dict(meta, witness=witness))
    return records


def native_top_coverage(pool):
    ranked = pool.ranked()
    top = ranked[:20]
    top_missing = [entry["rank"] for entry in top if entry["rank"] not in pool.kept]
    evicted = [entry for entry in ranked if entry["rank"] not in pool.kept]
    gap = top[-1]["S"] - evicted[0]["S"] if top and evicted else None
    check(not top_missing and (gap is None or gap > 2 * ROUNDING),
          f"{pool.tag}: evicted witnesses could enter C1: {top_missing}, boundary gap {gap}")
    return dict(certificate_rows=len(ranked), complete_witnesses=len(pool.kept), evicted=len(evicted),
                missing_required_ordinals=top_missing, last_top20=top[-1]["rank"] if top else None,
                best_evicted_ordinal=evicted[0]["rank"] if evicted else None,
                best_evicted_S=evicted[0]["S"] if evicted else None, score_gap_to_top20=gap)


def exact_checks(case, records):
    for row in records:
        validate_witness(case, row)
    return len(records)


def decide(case, truth, groups, *, scramble=False):
    """Use the original C1 implementation after certifying its exact decision window."""
    model = Model(case)
    reference = physical_truth(case, truth)
    unique, counts = {}, {}
    for name, records in groups:
        replayed = 0
        for row in records:
            digest = row["text_sha256"]
            witness = row["witness"]
            if witness is not None:
                validate_witness(case, row)
                replayed += 1
            if digest not in unique:
                unique[digest] = dict(witness=witness, text_sha256=digest, sources=[name], archived=row)
            else:
                entry = unique[digest]
                if name not in entry["sources"]:
                    entry["sources"].append(name)
                if entry["witness"] is None and witness is not None:
                    entry["witness"] = witness
        counts[name] = dict(records=len(records), complete_replayed=replayed, exact_message_checks=replayed * 9)

    complete = [row for row in unique.values() if row["witness"] is not None]
    missing = [row for row in unique.values() if row["witness"] is None]
    if scramble:
        rng = Random(SCRAMBLE_SEED)
        orders = []
        for length, prefix in zip(map(len, case.crib), PREFIXES, strict=True):
            indices = list(range(prefix, length))
            rng.shuffle(indices)
            orders.append([*range(prefix), *indices])
        scored = [dict(witness=dict(plaintext=[[line[i] for i in order]
                     for line, order in zip(row["witness"]["plaintext"], orders, strict=True)]))
                  for row in complete]
    else:
        scored = complete

    result, scores = select(model, scored, score_config()["thresholds"])
    available = sorted(range(len(scored)), key=lambda i: (-scores[i]["S"], i))
    if missing and not scramble:
        check(len(available) >= 20, "C1 requires absent witnesses")
        cap = scores[available[19]]["S"]
        best_evicted = max(missing, key=lambda r: r["archived"]["S"])
        check(cap > best_evicted["archived"]["S"] + ROUNDING,
              f"C1 requires an evicted witness at ordinal {best_evicted['archived']['rank']}")
    for row, score in zip(complete, scores, strict=True):
        archive = row["archived"]
        if not scramble and "S" in archive:
            check(math.isclose(archive["S"], score["S"], rel_tol=0, abs_tol=ROUNDING) and
                  math.isclose(archive["old4"], score["old4"], rel_tol=0, abs_tol=ROUNDING),
                  "Frozen archive score differs from text recomputation")
    checks = selector_notes(model, scored, scores, score_config())

    def grade(row):
        text = bytes(x for line in row["witness"]["plaintext"] for x in line)
        residuals = None if reference is None else [
            i for i, (a, b) in enumerate(zip(text, reference, strict=True)) if a != b]
        return dict(correct=None if residuals is None else TOTAL - len(residuals),
                    equivalent=reference is not None, residual_positions=residuals, exact_messages=9,
                    sources=row["sources"], text_sha256=row["text_sha256"])

    if scramble:
        selected = (None if result["C1"] is None else
                    dict(scoring_only=True, digest=scores[result["C1"]]["sha256"]))
        best_letters = qualified = None
        breakdown = {}
    else:
        grades = [grade(row) for row in complete] if reference is not None else []
        selected = None if result["C1"] is None else grade(complete[result["C1"]])
        best_letters = max((row["correct"] for row in grades), default=None)
        qualified = sum(row["correct"] >= MINIMUM for row in grades)
        breakdown = {name: max((row["correct"] for row in grades if name in row["sources"]), default=None)
                     for name in counts}
    return dict(records_by_source=counts, unique_digests=len(unique), unique_replayed=len(complete),
                metadata_only=len(missing), c1=selected, checks=checks, best_correct=best_letters,
                per_source_best_correct=breakdown, equivalent_at_98=qualified,
                top_digests=[scores[i]["sha256"] for i in available[:20]],
                missing_required_ordinals=[] if not scramble else None)


def stage0():
    from pt1436_gate import physical

    clause = read(Path("results/clauseguide_1426_20261118/FREEZE.json"))
    pt = read(PRACTICE / "PROTOCOL.json")["selector"]
    models = [*score_config()["assets"], score_config()["r2"], score_config()["guard"]]
    code = [*config()["sources"], *clause["sources"]]
    for spec in models + code + [config()["root"]]:
        verified(spec)
    fresh_freeze = read(FRESH / "RUN_FREEZE.json")
    prior_freeze = read(Path("results/freshgate716c_1412_20261118/RUN_FREEZE.json"))
    check(fresh_freeze["code"] == prior_freeze["code"] and fresh_freeze["assets"] == prior_freeze["assets"],
          "fg1412 engine or asset lineage differs")
    for spec in fresh_freeze["code"] + fresh_freeze["assets"]:
        verified(spec, OPENED / "launch_tree")
    check((pt["floor"], pt["r0_margin"], pt["k"], pt["agreement"], pt["worst_message"],
           pt["r2"], pt["guard"]) ==
          (-2.46, score_config()["r0_margin"], 20, .98, score_config()["thresholds"],
           score_config()["r2"], score_config()["guard"]), "C1 freeze differs")

    clause_results = {}
    published = read(TAIL / "STAGE4.json")["panel"]
    for tag in DEV:
        case, truth, rows = dev_clause(tag)
        report = decide(case, truth, [("clause", rows)])
        got = report["c1"]["correct"] if report["c1"] else None
        prior = published[DEV[tag]]["C1"]
        check(got == (prior["correct"] if prior else None), f"{tag}: 1444 C1 changed")
        clause_results[tag] = dict(c1_correct=got, replayed=report["unique_replayed"])

    pt_results = {}
    for name, pool, published in practice_pools():
        coverage = native_top_coverage(pool)
        case = framed(pool.packet, pool.language)
        rows = replay_archive(pool, case)
        report = decide(case, read(pool.answer) if pool.answer else None, [("fg1412", rows)])
        prior = published["C1"]
        selected = report["c1"]
        check((selected is None and prior is None) or
              (selected and prior and selected["correct"] == prior["correct"] and
               selected["text_sha256"] == prior["text_sha256"]), f"{name}: 1436 C1 changed")
        pt_results[name] = coverage | dict(c1_correct=selected["correct"] if selected else None)

    fresh_results = {}
    audit = read(Path("results/select38_1450_20261119/STAGE1.json"))["pools"]["1438"]
    cases = fresh_specs()
    for tag, pool in archived_fresh().items():
        spec = cases[tag]
        packet = verified(spec["input"], OPENED / "launch_tree")
        coverage = native_top_coverage(pool)
        case = framed(pool.packet, pool.language)
        answer = verified(spec["answer"], OPENED) if "answer" in spec else None
        key = read(answer) if answer else None
        if key:
            check(physical(key, pool.packet) == evaluate_witness(key, pool.packet),
                  f"{tag} planted pull/push replay differs")
        rows = replay_archive(pool, case)
        report = decide(case, key, [("fg1412", rows)])
        got = report["c1"]["correct"] if report["c1"] else None
        expected = audit[tag]["decisions"]["14400"]["c1"]
        check(got == (expected["correct"] if expected else None), f"{tag}: 1450 C1 changed")
        if expected:
            check(report["c1"]["text_sha256"] == expected["text_sha256"], f"{tag}: 1450 digest changed")
        fresh_results[tag] = coverage | dict(c1_correct=got, best_retained_correct=report["best_correct"],
                                            input=pin(packet), answer=pin(answer) if answer else None,
                                            planted_messages_replayed=9 if key else 0)

    saved = read(verified(config()["null_pool"]))
    check(saved["status"] == "UNSAT" and not saved["certificates"], "Saved 1400 null differs")
    checkpoint("STAGE0", status="PASS", clause=clause_results, practice=pt_results, fresh=fresh_results,
               archived_evictions="Every engine's own top 20 is complete; any lower distinct digest "
               "still has 20 distinct ahead after cross-engine deduplication. Verify boundary again on each union.",
               preflight_correction="The opened packets explicitly encode the mandatory identity row; "
               "the older practice packets leave the same structural row implicit.",
               saved_null=pin(verified(config()["null_pool"])), readers=case.readers,
               prefix_lengths=PREFIXES, scoring_pins=models)


def dev():
    published_freeze()
    checkpoint("STAGE2_START", status="RUNNING")
    archived = {name: pool for name, pool, _ in practice_pools()}
    null_fg = archived["S1_gate_null"]
    null_case = framed(null_fg.packet, null_fg.language)
    null_spec = read(Path("results/clauseguide_1426_20261118/FREEZE.json"))["cases"]["gate_null"]
    null_clause = parse(verified(null_spec["solver_input"]))
    check(same_framing(null_clause, null_case),
          "Saved null framing differs between engines")
    saved = read(verified(config()["null_pool"]))["certificates"]
    fg_null = replay_archive(null_fg, null_case) + replay_archive(archived["S2_gate_null"], null_case)
    null = decide(null_case, None, [("clause/TAILENC", saved), ("fg1412", fg_null)])
    check(null["c1"] is None, "Saved 1400 null returned")
    reports, controls = {}, {}
    for tag in DEV:
        case, truth, clause = dev_clause(tag, full=True)
        # Clause packet model paths are identical to the canonical frozen assets.
        baseline = archived[f"S1_{tag}"]
        frozen_case = framed(baseline.packet, baseline.language)
        check(same_framing(case, frozen_case),
              f"{tag}: clause and fg input framing differs")
        fg = replay_archive(baseline, frozen_case)
        if f"S2_{tag}" in archived:
            fg += replay_archive(archived[f"S2_{tag}"], frozen_case)
        groups = [("clause/TAILENC", clause), ("fg1412", fg)]
        reports[tag] = decide(frozen_case, truth, groups)
        selected = reports[tag]["c1"]
        if selected and selected["correct"] < MINIMUM:
            checkpoint("STAGE2", status="STOP_WRONG_RETURN", cases=reports, failing_case=tag,
                       scrambled=controls, saved_1400_null=null)
            return
        controls[tag] = decide(frozen_case, truth, groups, scramble=True)
        if controls[tag]["c1"] is not None:
            checkpoint("STAGE2", status="STOP_SCRAMBLED_RETURN", cases=reports, scrambled=controls,
                       saved_1400_null=null)
            return
    passing = sum(r["c1"] is not None for r in reports.values())
    checkpoint("STAGE2", status="PASS" if passing >= 3 else "BELOW_3", passing=passing, cases=reports,
               scrambled=controls, saved_1400_null=null)


if __name__ == "__main__":
    from cn1420_stages import load_numpy

    load_numpy()
    {"stage0": stage0, "dev": dev}[sys.argv[1]]()
