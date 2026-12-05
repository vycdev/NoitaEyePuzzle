"""Fit on six panels, register the other three, and predict their untouched halves."""

from replay import (audit_twin, independent_books, literal_weights, log_value, origins,
                    phase_counts, proof_nodes, rebuild, replay_matrices, symbolic)

from collections import defaultdict
from fractions import Fraction
from math import fsum, log, prod
from statistics import mean
import sys
from time import perf_counter

from predictor import CPU_CAP, Capped, cpu, histograms, joint, matrices
from protocol import (BULK, LABELS, LENGTHS, OFFSET, PHASES, PREFIX, PRIMARY, PROPOSALS, RESULTS, RUNES,
                      Rune, cut, english_runes, euler_twin, finnish_runes, propose, read, seeded,
                      sha, store, ticket, write_packets)

NAMESPACE = "W376|transfer"
RUNE_DELTA = 21
PACKETS = 16
FITTING = 6
WIDTHS = ("0", "8", "24", "half")


def remap(book):
    source = list(book)
    for r in RUNES:
        source[r - 1] = book[r + RUNE_DELTA - 1]
    return source


def generate():
    began = perf_counter()
    training, registration, holdout, cases = [], [], [], []
    for language, loader in (("EN", english_runes), ("FI", finnish_runes)):
        books = remap(loader())
        runes = {r: Rune(books[r - 1]) for r in RUNES}
        occupied = defaultdict(list)
        tag = f"transfer-{language}"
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
                training.append({"id": token, "panels": [row[PREFIX:] for row in wire[:FITTING]]})
                registration.append({"id": token, "panels": [row[PREFIX:cut(len(row))] for row in wire[FITTING:]]})
                holdout.append({"id": token, "panels": [row[cut(len(row)):] for row in wire[FITTING:]]})
    write_packets(NAMESPACE, "transfer", training, holdout, cases, began)
    seeded(NAMESPACE, "registration-order").shuffle(registration)
    path = BULK / "transfer_registration.json"
    store(path, registration)
    store(RESULTS / "transfer_registration_input.json", {"sha256": sha(path), "tickets": len(registration)})


def select():
    began = perf_counter()
    path = BULK / "transfer_training.json"
    results = {}
    for packet in read(path):
        assert set(packet) == {"id", "panels"}
        assert list(map(len, packet["panels"])) == [n - PREFIX for n in LENGTHS[:FITTING]]
        started = cpu()
        try:
            weights, digest = matrices(packet["panels"] + [[], [], []], PHASES, LABELS, PREFIX, OFFSET,
                                        started + CPU_CAP)
            # The three empty panels remove all dependence on the three low bits.
            pick = joint(weights[::8], started + CPU_CAP)
            pick.update(status="complete", weights_sha256=digest)
        except Capped as error:
            pick = {"status": "cap", "reason": str(error)}
        pick["cpu_seconds"] = cpu() - started
        results[packet["id"]] = pick
    result = BULK / "transfer_selection.json"
    store(result, results)
    store(RESULTS / "transfer_selection_seal.json",
          {"train_sha256": sha(path), "selection_sha256": sha(result), "tickets": len(results),
           "complete": sum(row["status"] == "complete" for row in results.values()),
           "aggregate_cpu": sum(row["cpu_seconds"] for row in results.values()),
           "seconds": perf_counter() - began})


def models(train, mask, pairs):
    phases = origins(mask << 3, OFFSET)[:FITTING]
    counts = histograms(train, phases, [PREFIX] * FITTING)
    partner = {r: p for a, b in pairs for r, p in ((a, b), (b, a))}
    separate, pooled = [], []
    for r, counts_r in enumerate(counts):
        counts_p = counts[partner[r]]
        n, m = sum(counts_r), sum(counts_p)
        separate.append([(v + 1, n + LABELS) for v in counts_r])
        pooled.append([(v + w + 1, n + m + LABELS) for v, w in zip(counts_r, counts_p)])
    return {"separate": separate, "pooled": pooled}


def panel_factors(model, panel, start, first):
    return [model[(first - 1 + j + start) % PHASES][glyph] for j, glyph in enumerate(panel)]


def panel_log(model, panel, start, first):
    return fsum(log(n / d) for n, d in panel_factors(model, panel, start, first))


def registration_scores(panel, model, width):
    prefix = panel if width == "half" else panel[:int(width)]
    factors = [panel_factors(model, prefix, start, PREFIX) for start in (0, OFFSET)]
    scores = [fsum(log(n / d) for n, d in terms) for terms in factors]
    margin = scores[1] - scores[0]
    if abs(margin) < 1e-10:
        num0, num1 = [prod(n for n, _ in terms) for terms in factors]
        den0, den1 = [prod(d for _, d in terms) for terms in factors]
        choose_offset = num1 * den0 > num0 * den1
    else:
        choose_offset = margin > 0
    return scores, OFFSET if choose_offset else 0


def read_grouping():
    seal = read(RESULTS / "transfer_selection_seal.json")
    training = BULK / "transfer_training.json"
    selection = BULK / "transfer_selection.json"
    assert sha(training) == seal["train_sha256"] and sha(selection) == seal["selection_sha256"]
    return {row["id"]: row["panels"] for row in read(training)}, read(selection)


def register():
    began = perf_counter()
    training, picks = read_grouping()
    source = BULK / "transfer_registration.json"
    assert sha(source) == read(RESULTS / "transfer_registration_input.json")["sha256"]
    outcomes = {}
    for row in read(source):
        token, prefixes = row["id"], row["panels"]
        pick = picks[token]
        result = {"status": pick["status"]}
        if pick["status"] == "complete":
            model = models(training[token], pick["start_mask"], pick["matching"])
            result["widths"] = {}
            for width in WIDTHS:
                result["widths"][width] = {}
                for kind, distribution in model.items():
                    scores = [registration_scores(panel, distribution, width) for panel in prefixes]
                    result["widths"][width][kind] = {"trials": [trial for trial, _ in scores],
                        "starts": [start for _, start in scores]}
        outcomes[token] = result
    destination = BULK / "transfer_registered.json"
    store(destination, outcomes)
    store(RESULTS / "transfer_registration_seal.json", {"sha256": sha(destination),
          "input_sha256": sha(source), "selection_sha256": sha(BULK / "transfer_selection.json"),
          "seconds": perf_counter() - began})


def score():
    began = perf_counter()
    training, picks = read_grouping()
    seal = read(RESULTS / "transfer_registration_seal.json")
    assert sha(BULK / "transfer_selection.json") == seal["selection_sha256"]
    registered = BULK / "transfer_registered.json"
    assert sha(registered) == seal["sha256"]
    registrations = read(registered)
    heldout = BULK / "transfer_holdout.json"
    scored = {}
    for row in read(heldout):
        token = row["id"]
        pick = picks[token]
        result = {"status": pick["status"]}
        if pick["status"] == "complete":
            model = models(training[token], pick["start_mask"], pick["matching"])
            starts = registrations[token]["widths"]
            result["widths"] = {}
            for width in WIDTHS:
                menu = (("pooled", "pooled"), ("separate", "pooled"), ("separate", "separate"))
                views = []
                for predictor, coordinates in menu:
                    views.append(fsum(panel_log(model[predictor], panel, start, cut(length))
                                      for panel, start, length in zip(row["panels"],
                                          starts[width][coordinates]["starts"], LENGTHS[FITTING:])))
                result["widths"][width] = views
        scored[token] = result
    path = RESULTS / "transfer_scores.json"
    store(path, scored)
    store(RESULTS / "transfer_score_seal.json", {"sha256": sha(path), "heldout_sha256": sha(heldout),
          "registrations_sha256": sha(registered), "seconds": perf_counter() - began})


def symbolic_factors(counts, panel, start, first, groups):
    other = phase_counts([panel], [start], [first], PHASES)
    return symbolic(counts, other, groups, LABELS)


def symbolic_panel(counts, panel, start, first, groups):
    return log_value(symbolic_factors(counts, panel, start, first, groups))


def symbolic_register(counts, panel, groups):
    factors = [symbolic_factors(counts, panel, start, PREFIX, groups) for start in (0, OFFSET)]
    scores = list(map(log_value, factors))
    margin = scores[1] - scores[0]
    if abs(margin) < 1e-10:
        rates = [prod(Fraction(n) ** power for n, power in row.items()) for row in factors]
        choose_offset = rates[1] > rates[0]
    else:
        choose_offset = margin > 0
    return scores, OFFSET if choose_offset else 0


def verify_ticket(train, guides, test, chosen, registered, scored, case):
    assert chosen["status"] == registered["status"] == scored["status"]
    result = {"status": chosen["status"], "cpu_seconds": chosen["cpu_seconds"]}
    if chosen["status"] != "complete":
        return result
    padded = train + [[], [], []]
    weights, digest = replay_matrices(padded, PHASES, LABELS, PREFIX, OFFSET)
    assert digest == chosen["weights_sha256"]
    assert all(matrix == weights[i & ~7] for i, matrix in enumerate(weights))
    mask, pairs = chosen["start_mask"] << 3, chosen["matching"]
    translated = dict(chosen, start_mask=mask, roots=[proof for proof in chosen["roots"] for _ in range(8)])
    nodes = proof_nodes(weights, translated)
    learned = origins(mask, OFFSET)[:FITTING]
    assert literal_weights(train, learned, [PREFIX] * FITTING, PHASES, LABELS) == weights[mask]
    truth = origins(case["mask"], OFFSET)
    counts = phase_counts(train, learned, [PREFIX] * FITTING, PHASES)
    oracle = phase_counts(train, truth[:FITTING], [PREFIX] * FITTING, PHASES)
    groups = {"pooled": pairs, "separate": [(r,) for r in range(PHASES)]}
    amount = sum(map(len, test))
    predicted = {}
    max_error = 0.0
    for width in WIDTHS:
        picks = {}
        for kind, groups_for_kind in groups.items():
            saved = registered["widths"][width][kind]
            replayed = [symbolic_register(counts, panel if width == "half" else panel[:int(width)],
                                          groups_for_kind) for panel in guides]
            picks[kind] = [start for _, start in replayed]
            assert picks[kind] == saved["starts"]
            max_error = max(max_error, *(abs(x - y) for (a, _), b in zip(replayed, saved["trials"]) for x, y in zip(a, b)))
        views = []
        for kind, decision in (("pooled", "pooled"), ("separate", "pooled"), ("separate", "separate")):
            views.append(fsum(symbolic_panel(counts, row, start, cut(length), groups[kind])
                              for row, start, length in zip(test, picks[decision], LENGTHS[FITTING:])))
        max_error = max(max_error, *(abs(x - y) for x, y in zip(views, scored["widths"][width])))
        predicted[width] = {"gain": (views[0] - views[1]) / amount,
                            "pooled_nats": views[0] / amount, "separately_registered_nats": views[2] / amount,
                            "pooled_starts": picks["pooled"], "separate_starts": picks["separate"]}

    oracle_models = ([(r,) for r in range(PHASES)], case["pairing"])
    oracle_score = [fsum(symbolic_panel(oracle, row, initial, cut(length), view)
                         for row, initial, length in zip(test, truth[FITTING:], LENGTHS[FITTING:])) / amount
                    for view in oracle_models]
    assert max_error < 1e-10
    result.update(widths=predicted, nodes=nodes, max_error=max_error, heldout=amount,
                  oracle_scores=oracle_score, correct_pairs=len(set(map(tuple, case["pairing"])) & set(map(tuple, pairs))),
                  fitting_starts_correct=sum(a == b for a, b in zip(learned[1:], truth[1:FITTING])),
                  inferred_fit_mask=mask >> 3, pairing=pairs)
    return result


def summary(rows):
    report = {}
    for lang in ("EN", "FI"):
        arms = {}
        for arm in ("plant", "euler"):
            cohort = [(case[arm], case["true_starts"]) for case in rows
                      if case["language"] == lang and case.get(arm, {}).get("status") == "complete"]
            summary_by_width = {}
            for width in WIDTHS:
                phase_counts_by_method = {kind: {str(start): [0, 0] for start in (0, OFFSET)}
                                          for kind in ("pooled_starts", "separate_starts")}
                for row, truth in cohort:
                    for kind, counts in phase_counts_by_method.items():
                        for pred, actual in zip(row["widths"][width][kind], truth):
                            counts[str(actual)][0] += pred == actual
                            counts[str(actual)][1] += 1
                qualifier = {"start_hits": phase_counts_by_method}
                if cohort:
                    qualifier.update({name: mean(row["widths"][width][name] for row, _ in cohort)
                                      for name in ("gain", "pooled_nats", "separately_registered_nats")})
                summary_by_width[width] = qualifier
            arms[arm] = {"complete": len(cohort), "widths": summary_by_width,
                         "at_least_12": sum(row["correct_pairs"] >= 12 for row, _ in cohort),
                         "exact_pairs": sum(row["correct_pairs"] == 17 for row, _ in cohort),
                         "fitting_exact": sum(row["fitting_starts_correct"] == 5 for row, _ in cohort),
                         "oracle_pooled": mean(row["oracle_scores"][1] for row, _ in cohort) if cohort else None}
        plant, null = arms["plant"], arms["euler"]
        p, e = plant["widths"]["24"], null["widths"]["24"]
        arms["qualifies"] = (plant["complete"] == null["complete"] == PACKETS and plant["at_least_12"] >= 11
                             and sum(row[0] for row in p["start_hits"]["pooled_starts"].values()) >= 32
                             and p["gain"] >= .02 and e["gain"] < .02)
        report[lang] = arms
    return report


def audit():
    began = perf_counter()
    generation = read(RESULTS / "transfer_generation.json")
    for file, digest in generation["sha256"].items():
        assert sha(BULK / file) == digest
    train, picks = read_grouping()
    registration_seal = read(RESULTS / "transfer_registration_seal.json")
    scores_seal = read(RESULTS / "transfer_score_seal.json")
    assert sha(BULK / "transfer_selection.json") == registration_seal["selection_sha256"]
    assert sha(BULK / "transfer_registration.json") == registration_seal["input_sha256"]
    assert sha(BULK / "transfer_registered.json") == registration_seal["sha256"] == scores_seal["registrations_sha256"]
    assert sha(BULK / "transfer_holdout.json") == scores_seal["heldout_sha256"]
    assert sha(RESULTS / "transfer_scores.json") == scores_seal["sha256"]
    guides, test = [{row["id"]: row["panels"] for row in read(BULK / f"transfer_{name}.json")}
                    for name in ("registration", "holdout")]
    registered = read(BULK / "transfer_registered.json")
    scored = read(RESULTS / "transfer_scores.json")
    assert guides.keys() == test.keys() == train.keys() == picks.keys() == registered.keys() == scored.keys()
    books = {lang: remap(independent_books(lang)) for lang in ("EN", "FI")}
    occupied = {lang: defaultdict(list) for lang in books}
    cases, used = [], set()
    for case in read(BULK / "transfer_answers.json"):
        language = case["language"].split("-", 1)[1]
        original = rebuild(case, books[language], occupied[language])
        row = {"language": language, "index": case["index"], "status": case["status"],
               "proposals": len(case["attempts"])}
        cases.append(row)
        if case["status"] != "complete":
            continue
        phases = origins(case["mask"], OFFSET)
        row["true_starts"] = phases[FITTING:]
        row["euler_motion"] = audit_twin(original, case["euler_panels"])
        for arm, wire in (("plant", original), ("euler", case["euler_panels"])):
            token = case["tickets"][arm]
            assert token == ticket(PRIMARY, case["language"], case["index"], arm)
            used.add(token)
            assert train[token] == [panel[PREFIX:] for panel in wire[:FITTING]]
            assert guides[token] == [panel[PREFIX:cut(len(panel))] for panel in wire[FITTING:]]
            assert test[token] == [panel[cut(len(panel)):] for panel in wire[FITTING:]]
            row[arm] = verify_ticket(train[token], guides[token], test[token], picks[token], registered[token],
                                     scored[token], case)
    assert used == train.keys() and len(cases) == 2 * PACKETS
    report = summary(cases)
    store(RESULTS / "transfer_audit.json", {"summary": report, "cases": cases, "seconds": perf_counter() - began})
    print(report)


if __name__ == "__main__":
    {"generate": generate, "select": select, "register": register, "score": score, "audit": audit}[sys.argv[1]]()
