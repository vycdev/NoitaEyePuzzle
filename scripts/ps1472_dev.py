"""Register and fit selectors on opened archives, then check the frozen choice on 1470."""
from pathlib import Path
import sys

from ps1472_runtime import OUT, ROOT, checked, checkpoint, committed, ensure, load, pin, remaining, setup, write

REGISTRATION = OUT / "CANDIDATES.json"
FREEZE = OUT / "C2_FREEZE.json"
ARCHIVES = OUT / "STAGE0.json"
DEVELOPMENT = OUT / "STAGE1.json"
OPENED = OUT / "STAGE2.json"
THRESHOLD = 1007


def register():
    from ps1472_selector import METHODS, GRID, MAX_CLAUSES, TOP, NEAREST

    checkpoint("STAGE1_START", status="REGISTERING_FOUR_CANDIDATES")
    ensure(load(ARCHIVES)["status"] == "PASS" and not REGISTRATION.exists(), "Archive gate or registration differs")
    implementation = [pin(ROOT / "scripts" / f"ps1472_{name}.py") for name in ("selector", "pool", "dev")]
    write(REGISTRATION, dict(
        names=METHODS,
        rankers=dict(
            mean="Highest weighted order-four suffix mean.",
            balance="Highest weighted order-four suffix mean plus .12 times the mean of its two weakest messages.",
            consensus="Nearest certificate to the column modes of the top twenty by weighted order-four mean.",
            neighbours="Highest top-twenty weighted order-four mean minus .002 per differing letter to its fourth nearest top-twenty neighbour, or furthest for a smaller set."
        ),
        agreement=dict(top_count=TOP, neighbour_count=NEAREST, distant_radius=20,
                       ties="First encounter for score ties, ranked-order mode tie and nearest-consensus tie."),
        acceptance=dict(
            max_clauses=MAX_CLAUSES,
            rule="A singleton and a larger pool use disjoint clauses. Each clause uses one or two monotone grid cuts and requires at least one absolute order-four summary. Singleton cuts are absolute only.",
            features="Weighted order-four mean, worst/second-worst/median message, minimum message regret to the pool’s per-message best, score gap to best other candidate, gap to strongest candidate more than 20 letters away, distance to top-20 consensus, fourth neighbour distance and top-20 maximum distance.",
            grid=GRID,
            fit="Keep only cuts accepting zero wrong labelled views. Greedily cover most full 7/16 positives, then most source lineages, then fewer cuts, then string order. Learn each of the four guards once from these views.",
        ),
        dev=dict(
            views="All named certified archive views plus a truth-removed version of every 7/16 view. Remove every certificate at 1007 or more before recomputing any features or C1. All picks on nulls and truth-removed views count wrong.",
            baseline="Unchanged C1, original and truth-removed.",
            acceptance="Zero wrong picks across every view and at least as many full 7/16 passes as C1.",
            choice="Most full 7/16 passes, then most lineages passed, then fewest clauses, then registered order. Freeze nothing if no candidate is eligible.",
            coverage="Repeated cutoffs and reused plants are reported as archive views. Source lineages are a tie-break only. Calibration and its stress views share source data.",
            stage1470="No 1470 pool read or fit until after the C2 commit. Labels used only offline for guard calibration and grading."
        ),
        implementation=implementation,
        archive_receipt=pin(ARCHIVES),
    ))


def archive_views():
    import numpy as np
    from ps1472_pool import Pool

    for row in load(ARCHIVES)["archives"]:
        with np.load(checked(row["file"]), allow_pickle=False) as data:
            records = [dict(text_sha256=str(digest)) for digest in data["digest"]]
            pool = Pool(dict(language=row["language"]), data["texts"], data["old4"], data["message4"],
                        data["s5"], records)
            correct = data["correct"]
        index, _ = pool.c1()
        ensure((None if index is None else records[index]["text_sha256"]) ==
               (row["C1"] and row["C1"]["text_sha256"]), f"Cached C1 differs on {row['label']}")
        yield row["label"], row["known"], row["lineage"], "full", pool, correct
        if row["known"] == "7/16":
            keep = correct < THRESHOLD
            yield row["label"], row["known"], row["lineage"], "truth-removed", pool.subset(keep), correct[keep]


def tally(outcomes):
    result = {}
    for val in outcomes:
        group = "removed" if val["view"] == "truth-removed" else val["known"]
        row = result.setdefault(group, dict(views=0, nonempty=0, correct=0, wrong=0, abstain=0))
        row["views"] += 1
        row["nonempty"] += int(val["count"] > 0)
        num = val["correct"]
        row["abstain" if num is None else "correct" if num >= THRESHOLD else "wrong"] += 1
    return result


def evaluate():
    from ps1472_selector import METHODS, accepts, features, fit

    ensure(not DEVELOPMENT.exists() and not FREEZE.exists(), "Preserve completed development run")
    registration = load(REGISTRATION)
    commit = committed(REGISTRATION)
    for item in registration["implementation"]:
        committed(checked(item), commit)
    checkpoint("STAGE1_FIT_START", status="SCORING_REGISTERED_METHODS", registration_commit=commit)

    trials = {name: [] for name in METHODS}
    outcomes = []
    for label, known, lineage, view, pool, correct in archive_views():
        common = dict(label=f"{label}/{view}", known=known, lineage=lineage, view=view, count=len(correct))
        selection = features(pool.texts, pool.old4, pool.message4)
        index, _ = pool.c1()
        outcomes.append(dict(common, correct=None if index is None else int(correct[index]),
                             text_sha256=None if index is None else pool.records[index]["text_sha256"]))
        for name in METHODS:
            index, vector = selection.get(name, (None, None))
            accuracy = None if index is None else int(correct[index])
            eligible = accuracy is not None and accuracy >= THRESHOLD
            trials[name].append(dict(common, size=len(correct), features=vector,
                ranked_correct=accuracy, ranked_hash=None if index is None else pool.records[index]["text_sha256"],
                right=eligible, want=eligible and known == "7/16" and view == "full"))
    baseline = tally(outcomes)
    passes = baseline["7/16"]["correct"]
    candidates = {}
    ranking = []
    for name, rows in trials.items():
        clauses = fit([row for row in rows if row["count"]])
        scored = [dict(row,
                       correct=row["ranked_correct"] if row["features"] is not None
                       and accepts(row["features"], row["size"], clauses) else None)
                  for row in rows]
        totals = tally(scored)
        wrong = sum(group["wrong"] for group in totals.values())
        passed = totals["7/16"]["correct"]
        sources = len({row["lineage"] for row in scored if row["view"] == "full" and row["known"] == "7/16"
                       and (row["correct"] or 0) >= THRESHOLD})
        eligible = wrong == 0 and passed >= passes
        candidates[name] = dict(
            clauses=clauses, totals=totals, eligible=eligible, lineages_passed=sources,
            ranker_could_pass_716=sum(row["want"] for row in rows),
            ranker_could_pass_but_abstained=sum(row["want"] and row["correct"] is None for row in scored),
            failed_full_716=[row["label"] for row, old in zip(scored, outcomes, strict=True)
                             if old["known"] == "7/16" and old["view"] == "full"
                             and (old["correct"] or 0) >= THRESHOLD and (row["correct"] or 0) < THRESHOLD],
        )
        if eligible:
            ranking.append((-passed, -sources, len(clauses), METHODS.index(name)))
        write(OUT.parent.parent / "generated" / "ps1472" / "archive" / f"fit_{name}.details", scored)
    chosen = METHODS[min(ranking)[-1]] if ranking else None
    checkpoint("STAGE1", status="C2_ELIGIBLE" if chosen else "NO_C2", baseline=baseline,
               candidates=candidates, selected=chosen, fit_scope="Every archived view and every 7/16 removal view.",
               baseline_choice_hashes=[dict(label=row["label"], correct=row["correct"], text_sha256=row["text_sha256"])
                                       for row in outcomes])
    if chosen:
        write(FREEZE, dict(method=chosen, clauses=candidates[chosen]["clauses"], registration_commit=commit,
                           registration=pin(REGISTRATION), development=pin(DEVELOPMENT),
                           implementation=registration["implementation"], threshold=THRESHOLD))


def frozen():
    freeze = load(FREEZE)
    revision = committed(FREEZE)
    for item in freeze["implementation"]:
        committed(checked(item), revision)
    return freeze, revision


def opened():
    from ps1472_pool import build_pool, counts_by_accuracy, packet_from
    from ps1472_selector import decide
    from sg1470_gate import selectable
    from sg1470_packets import materialize, normalized_hash, scope

    config, revision = frozen()
    checkpoint("STAGE2_START", status="FROZEN_C2_OPENED_1470_CHECK", c2_commit=revision)
    ensure(not OPENED.exists(), "Preserve the opened check")
    area = ROOT / "results/structgate716_1470_20261119"
    proto, inputs, outputs, original = [
        load(area / f"{file}.json") for file in ("PROTOCOL", "SEALED_INPUTS", "OUTPUT_SEAL", "STAGE2")]
    parameters = {row["case"]: row for row in proto["cases"]}
    books = {row["case"]: row for row in load(checked(proto["sources"]))["books"]}
    model, _ = scope()
    result = {}
    for case in ("en0", "fi0", "fi1"):
        info, raw = inputs["cases"][case], outputs["cases"][case]
        path = checked(info["input"])
        status, records = selectable(checked(raw["output"]), raw["timing"])
        packet, solver, truth, _, _, _ = materialize(parameters[case], books[case], model)
        ensure(packet == packet_from(path) and solver == load(path) and normalized_hash(truth) == info["answer_sha256"],
               f"Opened 1470 regenerated packet differs: {case}")
        pool, truth, count = build_pool(packet, records, truth)
        baseline, route = pool.c1()
        c1 = pool.grade(baseline, truth)
        selected = pool.grade(decide(pool.texts, pool.old4, pool.message4, config), truth)
        expected = original["cases"][case]
        best = int(counts_by_accuracy(pool, truth).max())
        ensure(best == expected["best_correct"] and count == expected["certificates"]
               and (c1 and c1["text_sha256"]) == (expected["C1"] and expected["C1"]["text_sha256"]),
               f"Opened 1470 grade differs: {case}")
        result[case] = dict(C2=selected, C1=c1, C1_route=route, best_correct=best,
                            certificates=count, layout=info["layout"], native=status["status"])
    accuracy = [row["C2"]["correct"] for row in result.values() if row["C2"]]
    good, wrong = sum(x >= THRESHOLD for x in accuracy), sum(x < THRESHOLD for x in accuracy)
    checkpoint("STAGE2", status="GO" if good >= 2 and wrong == 0 and remaining() >= 6000 else "STOP",
               label="opened, seen when designing; not a gate", c2_commit=revision, cases=result,
               passes=good, wrong=wrong, enough_awake_time=remaining() >= 6000)


if __name__ == "__main__":
    setup()
    {"register": register, "evaluate": evaluate, "opened": opened}[sys.argv[1]]()
