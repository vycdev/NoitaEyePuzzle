"""Three training exposures evaluated on the same untouched last quarter."""

from replay import (audit_twin, independent_books, literal_weights, log_value, origins,
                    phase_counts, proof_nodes, rebuild, replay_matrices, symbolic)

from collections import defaultdict
from math import fsum, log
from statistics import mean, median
import sys
from time import perf_counter

from predictor import CPU_CAP, Capped, cpu, histograms, joint, matrices
from protocol import (BULK, LABELS, LENGTHS, OFFSET, PHASES, PREFIX, PRIMARY, PROPOSALS, RESULTS,
                      RUNES, Rune, english_runes, euler_twin, finnish_runes, propose, read,
                      sha, store, ticket, write_packets)

NAMESPACE = "W376|exposure"
PACKETS = 16
DOSES = (1, 2, 3)
TOTAL_CPU = 3000
RUNE_DELTA = 14


def training_sizes(dose):
    return [(n - PREFIX) * dose // 4 for n in LENGTHS]


def evaluator_books(book):
    result = list(book)
    for r in RUNES:
        result[r - 1] = book[r + RUNE_DELTA - 1]
    return result


def generate():
    began = perf_counter()
    training, holdout, cases = [], [], []
    for language, loader in (("EN", english_runes), ("FI", finnish_runes)):
        book = evaluator_books(loader())
        runes = {r: Rune(book[r - 1]) for r in RUNES}
        occupied = defaultdict(list)
        tag = f"exposure-{language}"
        for index in range(PACKETS):
            case = {"language": tag, "index": index, "attempts": []}
            cases.append(case)
            for attempt in range(1, PROPOSALS + 1):
                result, plant = propose(runes, occupied, tag, index, attempt)
                case["attempts"].append(result)
                if plant is not None:
                    break
            if plant is None:
                case["status"] = "proposal_cap"
                continue
            case.update(plant)
            for r, lo, hi, *_ in plant["windows"]:
                occupied[r].append((lo, hi))
            try:
                twin = euler_twin(plant["panels"], PRIMARY, tag, index)
            except RuntimeError as err:
                case.update(status="euler_cap", error=str(err))
                continue
            if twin == plant["panels"]:
                case["status"] = "euler_identity"
                continue
            case.update(status="complete", euler_panels=twin)
            case["tickets"] = {arm: ticket(PRIMARY, tag, index, arm) for arm in ("plant", "euler")}
            for arm, wire in (("plant", plant["panels"]), ("euler", twin)):
                token = case["tickets"][arm]
                limits = [PREFIX + length for length in training_sizes(3)]
                training.append({"id": token, "panels": [row[PREFIX:z] for row, z in zip(wire, limits)]})
                holdout.append({"id": token, "panels": [row[z:] for row, z in zip(wire, limits)]})
    write_packets(NAMESPACE, "exposure", training, holdout, cases, began)


def dose_panels(panels, dose):
    return [row[:length] for row, length in zip(panels, training_sizes(dose))]


def select():
    began, began_cpu = perf_counter(), cpu()
    path = BULK / "exposure_training.json"
    results = {}
    for packet in read(path):
        assert set(packet) == {"id", "panels"}
        assert list(map(len, packet["panels"])) == training_sizes(3)
        choices = {}
        for dose in DOSES:
            started = cpu()
            deadline = min(started + CPU_CAP, began_cpu + TOTAL_CPU)
            if deadline <= started:
                choices[str(dose)] = {"status": "aggregate_cap", "cpu_seconds": 0.0}
                continue
            try:
                training = dose_panels(packet["panels"], dose)
                weights, digest = matrices(training, PHASES, LABELS, PREFIX, OFFSET, deadline)
                pick = joint(weights, deadline)
                pick.update(status="complete", weights_sha256=digest)
            except Capped as error:
                pick = {"status": "cap", "reason": str(error)}
            pick["cpu_seconds"] = cpu() - started
            choices[str(dose)] = pick
        results[packet["id"]] = choices
    result_path = BULK / "exposure_selection.json"
    store(result_path, results)
    store(RESULTS / "exposure_selection_seal.json",
          {"train_sha256": sha(path), "selection_sha256": sha(result_path), "tickets": len(results),
           "aggregate_cpu": cpu() - began_cpu, "seconds": perf_counter() - began,
           "status_counts": dict(sum_status(results))})
    print(f"Sealed {len(results)} exposure choices at each dose")


def sum_status(results):
    counts = defaultdict(int)
    for widths in results.values():
        for outcome in widths.values():
            counts[outcome["status"]] += 1
    return counts


def bound_scores(train, test, phases, pairs):
    fitted = histograms(train, phases, [PREFIX] * len(phases))
    partner = {r: p for a, b in pairs for r, p in ((a, b), (b, a))}
    exposure = list(map(sum, fitted))
    separate, pooled = [], []
    for body, start, last in zip(test, phases, training_sizes(3)):
        for j, glyph in enumerate(body, PREFIX + last):
            r = (j - 1 + start) % PHASES
            p = partner[r]
            separate.append(log((fitted[r][glyph] + 1) / (exposure[r] + LABELS)))
            pooled.append(log((fitted[r][glyph] + fitted[p][glyph] + 1) / (exposure[r] + exposure[p] + LABELS)))
    return [fsum(separate), fsum(pooled)]


def score():
    began = perf_counter()
    train_path, test_path = (BULK / f"exposure_{side}.json" for side in ("training", "holdout"))
    pick_path = BULK / "exposure_selection.json"
    seal = read(RESULTS / "exposure_selection_seal.json")
    assert sha(pick_path) == seal["selection_sha256"] and sha(train_path) == seal["train_sha256"]
    training = {row["id"]: row["panels"] for row in read(train_path)}
    selections = read(pick_path)
    rows = {}
    for packet in read(test_path):
        token = packet["id"]
        rows[token] = {}
        for dose, pick in selections[token].items():
            state = {"status": pick["status"]}
            if pick["status"] == "complete":
                state["score"] = bound_scores(dose_panels(training[token], int(dose)), packet["panels"],
                                              origins(pick["start_mask"], OFFSET), pick["matching"])
            rows[token][dose] = state
    assert rows.keys() == training.keys() == selections.keys()
    result = RESULTS / "exposure_scores.json"
    store(result, rows)
    store(RESULTS / "exposure_score_seal.json",
          {"test_sha256": sha(test_path), "selection_sha256": sha(pick_path),
           "score_sha256": sha(result), "seconds": perf_counter() - began})
    print(f"Sealed {len(rows)} exposure scores at each dose")


def replay_scores(train, test, mask, pairs):
    phase = origins(mask, OFFSET)
    fitted = phase_counts(train, phase, [PREFIX] * len(phase), PHASES)
    heldout = phase_counts(test, phase, [PREFIX + n for n in training_sizes(3)], PHASES)
    assert sum(map(len, train)) == sum(sum(counts.values()) for counts in fitted)
    assert sum(map(len, test)) == sum(sum(counts.values()) for counts in heldout)
    return [log_value(symbolic(fitted, heldout, group, LABELS))
            for group in ([(r,) for r in range(PHASES)], pairs)]


def verify_inputs():
    generation = read(RESULTS / "exposure_generation.json")
    for path, digest in generation["sha256"].items():
        assert sha(BULK / path) == digest
    pick_seal = read(RESULTS / "exposure_selection_seal.json")
    score_seal = read(RESULTS / "exposure_score_seal.json")
    train_path, test_path, pick_path = (BULK / f"exposure_{name}.json"
                                       for name in ("training", "holdout", "selection"))
    score_path = RESULTS / "exposure_scores.json"
    assert sha(train_path) == pick_seal["train_sha256"]
    assert sha(test_path) == score_seal["test_sha256"]
    assert sha(pick_path) == pick_seal["selection_sha256"] == score_seal["selection_sha256"]
    assert sha(score_path) == score_seal["score_sha256"]
    return ({row["id"]: row["panels"] for row in read(train_path)},
            {row["id"]: row["panels"] for row in read(test_path)}, read(pick_path), read(score_path))


def audit_case(train, test, pick, score, case):
    assert pick["status"] == score["status"]
    r = {"status": pick["status"], "cpu_seconds": pick["cpu_seconds"]}
    if pick["status"] != "complete":
        return r
    weights, digest = replay_matrices(train, PHASES, LABELS, PREFIX, OFFSET)
    assert digest == pick["weights_sha256"]
    r["certificate_nodes"] = proof_nodes(weights, pick)
    mask, pairs = pick["start_mask"], pick["matching"]
    assert literal_weights(train, origins(mask, OFFSET), [PREFIX] * len(LENGTHS), PHASES, LABELS) == weights[mask]
    selected = replay_scores(train, test, mask, pairs)
    oracle = replay_scores(train, test, case["mask"], case["pairing"])
    max_error = max(abs(a - b) for a, b in zip(selected, score["score"]))
    assert max_error < 1e-10
    count = sum(map(len, test))
    r.update(mask=mask, starts_correct=8 - bin(mask ^ case["mask"]).count("1"),
             pairing=pairs, pairs_correct=len(set(map(tuple, pairs)) & set(map(tuple, case["pairing"]))),
             gain=(selected[1] - selected[0]) / count, oracle_gain=(oracle[1] - oracle[0]) / count,
             score_error=max_error)
    return r


def grade(cases):
    report = {}
    for language in ("EN", "FI"):
        cohort = [case for case in cases if case["language"] == language]
        assert len(cohort) == PACKETS
        grades = {}
        for dose in map(str, DOSES):
            arms = {}
            for arm in ("plant", "euler"):
                rows = [case[arm][dose] for case in cohort if arm in case and case[arm][dose]["status"] == "complete"]
                arms[arm] = {"complete": len(rows)}
                if rows:
                    arms[arm].update(mean_gain=mean(row["gain"] for row in rows),
                                     oracle_gain=mean(row["oracle_gain"] for row in rows),
                                     at_least_12=sum(row["pairs_correct"] >= 12 for row in rows),
                                     median_pairs=median(row["pairs_correct"] for row in rows),
                                     exact_starts=sum(row["starts_correct"] == 8 for row in rows),
                                     exact_pairs=sum(row["pairs_correct"] == 17 for row in rows))
            plant, null = arms["plant"], arms["euler"]
            arms["qualifies"] = (plant["complete"] == null["complete"] == PACKETS
                                 and plant["mean_gain"] >= .02 and plant["at_least_12"] >= 11 and null["mean_gain"] < .02)
            grades[dose] = arms
        linked = [case["plant"] for case in cohort if "plant" in case
                  and case["plant"]["2"]["status"] == case["plant"]["3"]["status"] == "complete"]
        grades["three_quarters_minus_half"] = {
            "paired_cases": len(linked), "pair_count_changes": [row["3"]["pairs_correct"] - row["2"]["pairs_correct"]
                                                                for row in linked],
            "border_crossings": [sum(row["2"]["pairs_correct"] < 12 <= row["3"]["pairs_correct"] for row in linked),
                                 sum(row["3"]["pairs_correct"] < 12 <= row["2"]["pairs_correct"] for row in linked)]}
        report[language] = grades
    return report


def audit():
    began = perf_counter()
    train, test, picks, scores = verify_inputs()
    books = {lang: evaluator_books(independent_books(lang)) for lang in ("EN", "FI")}
    occupied = {lang: defaultdict(list) for lang in books}
    cases, used = [], set()
    for case in read(BULK / "exposure_answers.json"):
        lang = case["language"].split("-", 1)[1]
        original = rebuild(case, books[lang], occupied[lang])
        case_result = {"language": lang, "index": case["index"], "status": case["status"],
                       "proposals": len(case["attempts"])}
        cases.append(case_result)
        if case["status"] != "complete":
            continue
        case_result["true_mask"] = case["mask"]
        case_result["true_pairs"] = case["pairing"]
        case_result["actual_rune_windows"] = [[r + RUNE_DELTA, lo, hi] for r, lo, hi, *_ in case["windows"]]
        twin = case["euler_panels"]
        case_result["euler_motion"] = audit_twin(original, twin)
        for arm, wire in (("plant", original), ("euler", twin)):
            token = case["tickets"][arm]
            assert token == ticket(PRIMARY, case["language"], case["index"], arm)
            used.add(token)
            for panel, fitting, scoring in zip(wire, train[token], test[token]):
                assert panel[PREFIX:] == fitting + scoring
                assert len(fitting) == 3 * (len(panel) - PREFIX) // 4
            case_result[arm] = {str(dose): audit_case(dose_panels(train[token], dose), test[token],
                                                      picks[token][str(dose)], scores[token][str(dose)], case)
                                for dose in DOSES}
    assert used == train.keys() == test.keys() == picks.keys() == scores.keys()
    summary = grade(cases)
    store(RESULTS / "exposure_audit.json",
          {"summary": summary, "cases": cases, "seconds": perf_counter() - began})
    print(summary)


if __name__ == "__main__":
    {"generate": generate, "select": select, "score": score, "audit": audit}[sys.argv[1]]()
