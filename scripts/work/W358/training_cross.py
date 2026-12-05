"""Follow-up 3: fit a matched-size Kivi table on the sealed anchor menus."""

import argparse
from collections import Counter
import time

from design import (
    BULK, CASE_CPU, DOMAINS, KIVI, NOTE, RESULTS, ROOT, TOL, checked, cpu, dump, load,
    novel, pin, sha, sources, utc,
)
from anchor import remaining
from ranking import ARMS, CONTROLS, audit_case, grade, score_case, training
from replay import naming_menu, sign_test
from run import emit, frozen, load_stage, read_case, save_case

TETRAGRAMS = 153_436
TABLES = ("kalevala", "kivi")


def kivi_training(independent=False):
    sources(independent=independent)  # Verify the pinned sources and configure W305's parser.
    chapters = novel.independent_source() if independent else novel.source_chunks()
    limit = sum(map(len, chapters)) // 3
    first_third, used = limit, 0
    pieces = []
    for chapter in chapters:
        piece = chapter[:limit]
        limit -= len(piece)
        n = min(max(0, len(piece) - 3), TETRAGRAMS - used)
        if n:
            pieces.append(piece[:n + 3])
            used += n
        if used == TETRAGRAMS or not limit:
            break
    assert used == TETRAGRAMS
    return pieces, dict(first_third=first_third, per_chapter=[len(p) - 3 for p in pieces],
                        source=pin(KIVI), normalized_training_sha256=sha("\n".join(pieces).encode("utf-8")))


def budget():
    primary = load(RESULTS / "primary.json")
    anchor = load(RESULTS / "anchor.json")
    coverage = load(RESULTS / "coverage.json")
    spend = sum(anchor["costs"][phase] for phase in ("prepare", "score", "replay")) + coverage["budget"]["cpu"]
    previous = {r["case"]: r["spent"] for r in anchor["rows"] if "grades" in r}
    for row in coverage["rows"]:
        if row["case"] in previous:
            previous[row["case"]] = row["aggregate_cpu"]
    return remaining(primary, spend), previous


def score():
    started, wall = cpu(), time.monotonic()
    anchor_manifest = BULK / "anchor_score.json"
    anchor_seal = load(anchor_manifest)
    intake = checked(BULK / "anchor_disclosures.json", anchor_seal["disclosure"])
    available, prior_case = budget()
    texts, training_pin = kivi_training()
    frozen()
    protocol = BULK / "cross_protocol.md"
    protocol.write_bytes(NOTE.read_bytes())
    freeze = emit("cross_freeze", dict(protocol=pin(protocol), script=pin(ROOT / "scripts/work/W358/training_cross.py"),
                                       anchor_score=pin(anchor_manifest), training=training_pin,
                                       coverage=pin(RESULTS / "coverage.json")))
    model, projector = training(texts)
    forecasts, costs = {}, {}
    for case in prior_case:
        base = cpu()
        stop = min(started + available, base + CASE_CPU - prior_case[case])
        if base < stop:
            packet = read_case(case, "anchor-input", intake["inputs"][case])
            outcome = score_case(packet, model, projector)
            if cpu() < stop:
                forecasts[case] = save_case(case, "cross-score", outcome)
        costs[case] = cpu() - base
    emit("cross_score", dict(freeze=freeze, forecasts=forecasts, cases=costs,
                            cpu=cpu() - started, wall=time.monotonic() - wall))


def sole(values, at):
    high = max(values)
    return int(high - values[at] <= TOL and sum(high - score <= TOL for score in values) == 1)


def oracles(packet, evaluator, forecast):
    _, tables = naming_menu(packet)
    named = evaluator["ring"]["lambda_"]
    name, = (i for i, table in enumerate(tables) if all(named[s] == table[s] for s in packet["sites"]))
    vector = evaluator["truth_slot"]
    return {arm: dict(vector_given_names=sole([row[name] for row in forecast["main"][arm]["grid"]], vector),
                      naming_given_vector=sole(forecast["main"][arm]["grid"][vector], name)) for arm in ARMS}


def reveal(digest):
    started, wall = cpu(), time.monotonic()
    seal = load_stage("cross_score", digest)
    freeze = checked(BULK / "cross_freeze.json", seal["freeze"])
    assert pin(ROOT / freeze["script"]["path"]) == freeze["script"]
    assert pin(RESULTS / "coverage.json") == freeze["coverage"]
    old = checked(BULK / "anchor_score.json", freeze["anchor_score"])
    intake = checked(BULK / "anchor_disclosures.json", old["disclosure"])
    prepared = load_stage("anchor_prepare")
    assert old["disclosure"] == prepared["input"]
    texts, train_pin = kivi_training(independent=True)
    assert train_pin == freeze["training"]
    literal, basis, certificate = training(texts, independent=True)
    available, prior_case = budget()
    global_end = started + available - seal["cpu"]
    audits = {}
    for case, report in seal["forecasts"].items():
        base = cpu()
        end = min(global_end, base + CASE_CPU - prior_case[case] - seal["cases"][case])
        if base < end:
            packet = read_case(case, "anchor-input", intake["inputs"][case])
            prediction = read_case(case, "cross-score", report)
            audit = audit_case(packet, prediction, literal, basis)
            if cpu() < end:
                audits[case] = dict(audit, cpu=cpu() - base)
    audit_pin = emit("cross_audit", dict(cases=audits, certificate=certificate, seal=pin(BULK / "cross_score.json")))
    answers = read_case("cohort", "anchor-evaluator", prepared["evaluator"])
    results = []
    for case, audit in audits.items():
        base = cpu()
        end = min(global_end, base + CASE_CPU - prior_case[case] - seal["cases"][case] - audit["cpu"])
        if base >= end:
            continue
        evaluator = answers[case]
        truth = bytes.fromhex(evaluator["truth"])
        packet = read_case(case, "anchor-input", intake["inputs"][case])
        forecasts = dict(kalevala=read_case(case, "anchor-score", old["forecasts"][case]),
                         kivi=read_case(case, "cross-score", seal["forecasts"][case]))
        scores = {table: grade(packet, evaluator, prediction, evaluator["ring"], truth)
                  for table, prediction in forecasts.items()}
        oracles_by_source = {table: oracles(packet, evaluator, prediction) for table, prediction in forecasts.items()}
        if cpu() < end:
            results.append(dict(case=case, scores=scores, oracles=oracles_by_source, audit=audit,
                                spend=prior_case[case] + seal["cases"][case] + audit["cpu"] + cpu() - base))
    groups = {}
    for genre in DOMAINS:
        chosen = [r for r in results if r["case"].startswith(genre + "-")]
        matched = "kivi" if genre == "prose" else "kalevala"
        mismatched, = (t for t in TABLES if t != matched)
        arms = {}
        for table in TABLES:
            order_tails, totals = {}, {}
            for control in CONTROLS:
                for arm in ARMS:
                    total = Counter()
                    for row in chosen:
                        total.update({k: v for k, v in row["scores"][table][control][arm].items() if k != "truth_margin"})
                        if control == "main":
                            total.update(row["oracles"][table][arm])
                    totals.setdefault(control, {})[arm] = total
                order_tails[control] = sign_test([r["scores"][table][control]["pairwise"]["exact"] -
                                                   r["scores"][table][control]["full"]["exact"] for r in chosen])
            arms[table] = dict(totals=totals, tails=order_tails)
        tails = {arm: sign_test([r["scores"][matched]["main"][arm]["exact"] - r["scores"][mismatched]["main"][arm]["exact"]
                                 for r in chosen]) for arm in ARMS}
        exact_gain = arms[matched]["totals"]["main"]["full"]["exact"] - arms[mismatched]["totals"]["main"]["full"]["exact"]
        micro_gain = arms[matched]["totals"]["main"]["full"]["correct"] - arms[mismatched]["totals"]["main"]["full"]["correct"]
        groups[genre] = dict(complete=len(chosen), arms=arms, matched_tails=tails, exact_gain=exact_gain, micro_gain=micro_gain)
    met = (groups["prose"]["exact_gain"] >= 3 and groups["verse"]["exact_gain"] >= 1
           and all(groups[g]["micro_gain"] >= 0 for g in DOMAINS))
    costs = dict(score=seal["cpu"], replay=cpu() - started, wall=[seal["wall"], time.monotonic() - wall])
    dump(RESULTS / "cross.json", dict(utc=utc(), groups=groups, meets_cut=met, rows=results, costs=costs,
                                      freeze=seal["freeze"], audit=audit_pin))
    print(groups, met, costs, flush=True)


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("stage", choices=("score", "reveal"))
    args.add_argument("digest", nargs="?")
    parsed = args.parse_args()
    if parsed.stage == "score":
        score()
    elif parsed.digest:
        reveal(parsed.digest)
    else:
        args.error("reveal requires the score seal digest")
