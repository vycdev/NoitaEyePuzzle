"""Compare disjoint return cribs with panel- and length-matched banks."""

from collections import Counter, defaultdict
import random
from statistics import median
from time import perf_counter

from panel_crib_supply import WIDTH, WORD_LENGTHS, disjoint_windows, key_draw, read_letters
from reader_returns import RESULTS, deck_reads, folded_graph, graph_endpoint, utc, windows, write
from replay import accepts, prefix_congruence, product


SETTINGS = {(11, 26): range(20261203087101, 20261203087133),
            (83, 4): range(20261203087301, 20261203087333)}
DRAWS = 128
TIME_LIMIT = 300


def collect(letters, key, index):
    start = 768 * (index % 12)
    training = {}
    separate = {}
    candidates = defaultdict(dict)
    test = {}
    for panel_index in range(9):
        left = start + panel_index * WIDTH
        panel = tuple(value % len(key) for value in letters[left:left + WIDTH])
        emits = deck_reads(panel, key)
        positives = []
        for begin, end, word in windows(panel, 0, len(panel), WORD_LENGTHS):
            is_return = emits[begin] == emits[end]
            if panel_index >= 6:
                test.setdefault(word, is_return)
            elif is_return:
                training.setdefault(word, (panel_index, begin, end))
                candidates[panel_index, len(word)].setdefault(word, (begin, end))
                positives.append((begin, end, word))
        if panel_index < 6:
            end_of_last = 0
            scheduled = []
            for begin, end, word in sorted(positives, key=lambda row: (row[1], row[0])):
                if begin >= end_of_last:
                    separate.setdefault(word, (panel_index, len(word)))
                    scheduled.append(word)
                    end_of_last = end
            assert scheduled == disjoint_windows(positives)
    holdout = dict((word, outcome) for word, outcome in test.items() if word not in training)
    holdout = dict(list(holdout.items())[:512])
    assert len(holdout) == 512
    assert {word for word in training if product(word, key)[0] == 0} == set(training)
    assert list(holdout.values()) == [product(word, key)[0] == 0 for word in holdout]
    return training, separate, candidates, holdout


def match(draw_generator, sample_bins):
    for attempt in range(1, 129):
        current = [word for bank, count in sample_bins for word in draw_generator.sample(bank, count)]
        if len(current) == len(set(current)):
            return current, attempt
    return None, 128


def count_returns(words, holdout, independent, control=False):
    graph = folded_graph(words)
    predicts = [graph_endpoint(graph, word) == 0 for word in holdout]
    if independent:
        check = prefix_congruence(words)
        assert [accepts(check, word) for word in holdout] == predicts
    correct = sum(predicted and value for predicted, value in zip(predicts, holdout.values()))
    false = sum(predicted and not value for predicted, value in zip(predicts, holdout.values()))
    if not control:
        assert false == 0
    return correct, false


def packet(letters, degree, actions, seed, index, stop):
    key = key_draw(degree, seed)[:actions]
    training, separate, candidates, holdout = collect(letters, key, index)
    sizes = Counter(separate.values())
    sample_bins = [(list(candidates[bin_key]), count) for bin_key, count in sorted(sizes.items())]
    earliest = list(training)[:len(separate)]
    rotation = [tuple((action + 1) % actions for action in word) for word in separate]
    row = {
        "seed": seed, "crib_count": len(separate), "holds": sum(holdout.values()),
        "matched_bins": len(sizes), "disjoint": count_returns(list(separate), holdout, True)[0],
        "earliest": count_returns(earliest, holdout, True)[0],
        "control": count_returns(rotation, holdout, True, control=True),
    }
    rng = random.Random(seed + 500_000)
    outcomes = []
    attempts = 0
    for i in range(DRAWS):
        if perf_counter() >= stop:
            row["clock_cap"] = True
            break
        chosen, searched = match(rng, sample_bins)
        attempts += searched
        if chosen is None:
            outcomes.append(None)
            continue
        outcomes.append(count_returns(chosen, holdout, i < 8)[0])
    row["matches"] = outcomes
    row["attempts"] = attempts
    return row


def summarize(rows, deadline_met):
    complete = len(rows) == 32 and all(len(row["matches"]) == DRAWS and None not in row["matches"]
                                       for row in rows) and deadline_met
    count = sum(row["disjoint"] for row in rows)
    result = {"complete": complete, "packets": len(rows),
              "disjoint": count, "earliest": sum(row["earliest"] for row in rows),
              "rotation_correct": sum(row["control"][0] for row in rows),
              "rotation_false": sum(row["control"][1] for row in rows),
              "valid_draws": sum(r is not None for row in rows for r in row["matches"]),
              "proposals": sum(row["attempts"] for row in rows)}
    if complete:
        totals = [sum(column) for column in zip(*(row["matches"] for row in rows))]
        result["null_totals"] = totals
        result["range"] = [min(totals), max(totals)]
        result["median"] = median(totals)
        result["matches_at_least_disjoint"] = sum(total >= count for total in totals)
        result["exceptional"] = max(totals) < count
    return result


def main():
    start = perf_counter()
    stop = start + TIME_LIMIT
    letters = read_letters()
    outcomes = {}
    for (degree, actions), seeds in SETTINGS.items():
        rows = []
        for i, seed in enumerate(seeds):
            if perf_counter() >= stop:
                break
            rows.append(packet(letters, degree, actions, seed, i, stop))
        summary = summarize(rows, perf_counter() < stop)
        outcomes[f"{degree}x{actions}"] = {"summary": summary, "rows": rows}
        print(degree, actions, {k: v for k, v in summary.items() if k != "null_totals"}, flush=True)
    receipt = {"written_utc": utc(), "seconds": perf_counter() - start, "cohorts": outcomes}
    write(RESULTS / "disjoint_controls.json", receipt)


if __name__ == "__main__":
    main()
