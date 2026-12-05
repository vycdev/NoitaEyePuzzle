"""Use a fresh cohort to check a cross-panel histogram discrepancy."""

from distinct import ARMS as TRIPLE_ARMS, NAMESPACE as DRAW_NAMESPACE, propose, replay_case
from replay import (audit_selection, audit_twin, graded_rows, independent_books, origins)

from collections import defaultdict
from fractions import Fraction
from statistics import median
import sys
from time import perf_counter

from predictor import histograms
from protocol import (BULK, LABELS, LENGTHS, OFFSET, PACKETS, PHASES, PREFIX, PROPOSALS, RESULTS, Rune, cut,
                      distribute, english_runes, euler_twin, finnish_runes, read, sha, store, ticket,
                      write_packets)

ARMS = (*TRIPLE_ARMS, "euler")
NAMESPACE = "W376|congruence"
RUNES = range(17, 24)
RUNE_DELTA = 27


def fraction_data(value):
    return [value.numerator, value.denominator]


def difference_score(scoring, mask, pairs):
    phases = origins(mask, OFFSET)
    segments = list(zip(scoring, phases, map(cut, LENGTHS)))
    left = histograms(*zip(*segments[::2]))
    right = histograms(*zip(*segments[1::2]))
    n_left, n_right = list(map(sum, left)), list(map(sum, right))
    assert all(n_left) and all(n_right)
    total = Fraction()
    for r, s in pairs:
        num = sum((left[r][g] * n_left[s] - left[s][g] * n_left[r]) *
                  (right[r][g] * n_right[s] - right[s][g] * n_right[r]) for g in range(LABELS))
        total += Fraction(num, n_left[r] * n_left[s] * n_right[r] * n_right[s])
    return total / len(pairs)


def literal_score(holdout, mask, pairs):
    even = [[] for _ in range(PHASES)]
    odd = [[] for _ in range(PHASES)]
    for i, (panel, phase, length) in enumerate(zip(holdout, origins(mask, OFFSET), LENGTHS)):
        bank = odd if i % 2 else even
        for j, glyph in enumerate(panel, cut(length) - 1 + phase):
            bank[j % PHASES].append(glyph)
    assert all(even) and all(odd)

    def agreement(a, b):
        return Fraction(sum(x == y for x in even[a] for y in odd[b]), len(even[a]) * len(odd[b]))

    return sum(agreement(r, r) + agreement(s, s) - agreement(r, s) - agreement(s, r)
               for r, s in pairs) / len(pairs)


def calibrate():
    began = perf_counter()
    _, scoring, selected, measured = graded_rows("distinct", OFFSET)
    cases = read(BULK / "distinct_answers.json")
    cutoff, curve = {}, {}
    for lang in ("EN", "FI"):
        arms = {arm: [] for arm in TRIPLE_ARMS}
        for case in cases:
            if case["language"] != lang:
                continue
            assert case["status"] == "complete"
            for arm, token in case["tickets"].items():
                decision = selected[token]
                assert decision["status"] == measured[token]["status"] == "complete"
                args = scoring[token], decision["start_mask"], decision["matching"]
                loss = difference_score(*args)
                assert loss == literal_score(*args)
                gain = (measured[token]["log_probabilities"][1] - measured[token]["log_probabilities"][0]) / measured[token]["heldout"]
                arms[arm].append((loss, gain))
        stable = min(sorted(row[0] for row in arms[arm])[2] for arm in ("neighbor", "distinct"))
        cutoff[lang] = fraction_data(stable)
        curve[lang] = {arm: report(rows, stable) for arm, rows in arms.items()}
    store(RESULTS / "congruence_cutoffs.json", {"cutoffs": cutoff, "calibration": curve,
        "distinct_scores_sha256": sha(RESULTS / "distinct_scores.json"), "seconds": perf_counter() - began})
    print({"cutoffs": cutoff, "calibration": curve})


def mapped(book):
    source = list(book)
    for n in RUNES:
        source[n - 1] = book[n + RUNE_DELTA - 1]
    return source


def generate():
    began = perf_counter()
    boundary = read(RESULTS / "congruence_cutoffs.json")
    assert boundary["distinct_scores_sha256"] == sha(RESULTS / "distinct_scores.json")
    training, holdout, cases = [], [], []
    for language, loader in (("EN", english_runes), ("FI", finnish_runes)):
        tag = f"congruence-{language}"
        book = mapped(loader())
        runes = {r: Rune(book[r - 1]) for r in RUNES}
        occupied = defaultdict(list)
        for index in range(PACKETS):
            case = {"language": tag, "index": index, "attempts": []}
            cases.append(case)
            for attempt in range(1, PROPOSALS + 1):
                result, frame = propose(runes, occupied, tag, index, attempt)
                case["attempts"].append(result)
                if frame is not None:
                    break
            if frame is None:
                case["status"] = "proposal_cap"
                continue
            case.update(frame)
            for r, lo, hi, *_ in frame["windows"]:
                occupied[r].append((lo, hi))
            root = frame["wires"]["paired"]
            try:
                twin = euler_twin(root, DRAW_NAMESPACE, tag, index)
            except RuntimeError as err:
                case.update(status="euler_cap", error=str(err))
                continue
            if twin == root:
                case["status"] = "euler_identity"
                continue
            case.update(status="complete", euler_panels=twin)
            case["tickets"] = {arm: ticket(DRAW_NAMESPACE, tag, index, arm) for arm in ARMS}
            distribute(training, holdout, case["tickets"], dict(frame["wires"], euler=twin))
    write_packets(NAMESPACE, "congruence", training, holdout, cases, began)


def separate():
    began = perf_counter()
    _, test, picks, scores = graded_rows("congruence", OFFSET)
    sealed = {token: fraction_data(difference_score(test[token], choice["start_mask"], choice["matching"]))
              for token, choice in picks.items() if choice["status"] == scores[token]["status"] == "complete"}
    destination = RESULTS / "congruence_discrepancies.json"
    store(destination, sealed)
    store(RESULTS / "congruence_discrepancy_seal.json",
          {"discrepancy_sha256": sha(destination), "score_sha256": sha(RESULTS / "congruence_scores.json"),
           "cutoff_sha256": sha(RESULTS / "congruence_cutoffs.json"), "seconds": perf_counter() - began})


def report(rows, cutoff):
    out = {"complete": len(rows)}
    if rows:
        losses = [float(loss) for loss, _ in rows]
        out.update(range=[min(losses), max(losses)], median=median(losses),
                   calls=sum(loss < cutoff and gain >= .02 for loss, gain in rows),
                   fails_gain=sum(gain < .02 for _, gain in rows),
                   fails_discrepancy=sum(loss >= cutoff for loss, _ in rows))
    return out


def audit():
    began = perf_counter()
    train, test, picks, scores = graded_rows("congruence", OFFSET)
    seal = read(RESULTS / "congruence_discrepancy_seal.json")
    receipt = RESULTS / "congruence_discrepancies.json"
    cut_path = RESULTS / "congruence_cutoffs.json"
    assert sha(receipt) == seal["discrepancy_sha256"]
    assert sha(cut_path) == seal["cutoff_sha256"]
    assert sha(RESULTS / "congruence_scores.json") == seal["score_sha256"]
    thresholds = {lang: Fraction(*coords) for lang, coords in read(cut_path)["cutoffs"].items()}
    before_opening = read(receipt)
    books = {lang: mapped(independent_books(lang)) for lang in ("EN", "FI")}
    occupied = {lang: defaultdict(list) for lang in books}
    cases, used = [], set()
    for case in read(BULK / "congruence_answers.json"):
        lang, index = case["language"].split("-", 1)[1], case["index"]
        wire = replay_case(books[lang], occupied[lang], case)
        row = {"language": lang, "index": index, "status": case["status"], "proposals": len(case["attempts"])}
        cases.append(row)
        if case["status"] != "complete":
            continue
        twin = case["euler_panels"]
        row["euler_motion"] = audit_twin(wire["paired"], twin)
        for arm, panel_set in dict(wire, euler=twin).items():
            token = case["tickets"][arm]
            assert token == ticket(DRAW_NAMESPACE, case["language"], index, arm)
            used.add(token)
            row[arm] = audit_selection(train[token], test[token], picks[token], scores[token], OFFSET)
            for body, n, left, right in zip(panel_set, LENGTHS, train[token], test[token]):
                assert body[PREFIX:cut(n)] == left and body[cut(n):] == right
            if row[arm]["status"] == "complete":
                decision = picks[token]
                discrepancy = literal_score(test[token], decision["start_mask"], decision["matching"])
                assert Fraction(*before_opening[token]) == discrepancy
                row[arm]["discrepancy"] = fraction_data(discrepancy)
                row[arm]["call"] = discrepancy < thresholds[lang] and row[arm]["gain"] >= .02
    assert used == train.keys() and len(cases) == 2 * PACKETS
    summary = {}
    for lang in books:
        arms = {}
        for arm in ARMS:
            rows = [(Fraction(*r[arm]["discrepancy"]), r[arm]["gain"]) for r in cases
                    if r["language"] == lang and r.get(arm, {}).get("status") == "complete"]
            arms[arm] = report(rows, thresholds[lang])
        summary[lang] = arms
        arms["qualifies"] = (all(arms[arm]["complete"] == PACKETS for arm in ARMS)
                            and arms["paired"]["calls"] >= 8 and
                            all(arms[arm]["calls"] <= 2 for arm in ARMS if arm != "paired"))
    store(RESULTS / "congruence_audit.json",
          {"summary": summary, "cases": cases, "seconds": perf_counter() - began})
    print(summary)


if __name__ == "__main__":
    {"calibrate": calibrate, "generate": generate, "separate": separate, "audit": audit}[sys.argv[1]]()
