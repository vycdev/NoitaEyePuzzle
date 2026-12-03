"""Count separately located return cribs in short synthetic Rune II panels."""

from bisect import bisect_right
from collections import Counter
from hashlib import sha256
import random
import re
from time import perf_counter

from orbit_coverage import graph_image, shortest
from reader_returns import (
    BOOK, BOOK_HASH, RESULTS, deck_reads, folded_graph, graph_endpoint, project_rune, utc, windows, write,
)
from replay import accepts, prefix_congruence, product


COHORTS = {11: range(20261203086101, 20261203086133),
           83: range(20261203086301, 20261203086333)}
WIDTH = 114
WORD_LENGTHS = range(3, 13)


def read_letters():
    raw = BOOK.read_bytes()
    assert sha256(raw).hexdigest() == BOOK_HASH
    verse = raw.decode("utf-8").split("WAINAMOINEN’S SOWING.\r\n", 1)[1].split("\r\nRUNE III.\r\n", 1)[0]
    letters = tuple(ord(letter) - ord("A") for letter in re.findall("[A-Z]", verse.upper()))
    assert tuple(letter % 4 for letter in letters) == project_rune()
    return letters


def key_draw(degree, seed):
    rng = random.Random(seed)
    actions = []
    for _ in range(26):
        places = list(range(degree))
        rng.shuffle(places)
        actions.append(tuple(places))
    return tuple(actions)


def disjoint_windows(positives):
    ordered = sorted(positives, key=lambda row: (row[1], row[0]))
    result = []
    end = 0
    for left, right, word in ordered:
        if left >= end:
            result.append(word)
            end = right

    # Interval DP independently checks the cardinality of the greedy schedule.
    ends = [right for _, right, _ in ordered]
    optimum = [0]
    for i, (left, _, _) in enumerate(ordered):
        compatible = bisect_right(ends, left, hi=i)
        optimum.append(max(optimum[-1], optimum[compatible] + 1))
    assert len(result) == optimum[-1]
    return result


def score(graph, replayed, holdout):
    outputs = [graph_endpoint(graph, word) == 0 for word in holdout]
    assert outputs == [accepts(replayed, word) for word in holdout]
    correct = sum(predicted and value for predicted, value in zip(outputs, holdout.values()))
    false = sum(predicted and not value for predicted, value in zip(outputs, holdout.values()))
    return {"correct": correct, "false": false,
            "qualifies": len(holdout) == 512 and correct >= 2 and false == 0}


def run_packet(letters, key, index, seed):
    alphabet = len(key)
    start = 768 * (index % 12)
    training = []
    disjoint = []
    holdout = {}
    scans = [0, 0]
    for panel_index in range(9):
        left = start + panel_index * WIDTH
        panel = tuple(value % alphabet for value in letters[left:left + WIDTH])
        assert len(panel) == WIDTH
        emitted = deck_reads(panel, key)
        bank = []
        for begin, end, word in windows(panel, 0, len(panel), WORD_LENGTHS):
            is_return = emitted[begin] == emitted[end]
            if panel_index < 6:
                scans[0] += 1
                if is_return:
                    bank.append((begin, end, word))
            else:
                scans[1] += 1
                holdout.setdefault(word, is_return)
        if panel_index < 6:
            assert all(product(word, key)[0] == 0 for _, _, word in bank)
            training.extend(word for _, _, word in bank)
            disjoint.extend(disjoint_windows(bank))
    dense = list(dict.fromkeys(training))
    separate = list(dict.fromkeys(disjoint))
    dense_set = set(dense)
    holdout = dict((word, outcome) for word, outcome in holdout.items() if word not in dense_set)
    holdout = dict(list(holdout.items())[:512])
    assert [product(word, key)[0] == 0 for word in holdout] == list(holdout.values())
    orbit = len(shortest(key, 0))
    menus = {"dense": dense, "disjoint": separate, "dense_matched": dense[:len(separate)]}
    arms = {}
    for name, words in menus.items():
        graph = folded_graph(words)
        independent = prefix_congruence(words)
        rotated_words = [tuple((letter + 1) % alphabet for letter in word) for word in words]
        rotated = folded_graph(rotated_words)
        second_rotation = prefix_congruence(rotated_words)
        true = score(graph, independent, holdout)
        assert not true["false"]
        arms[name] = {"true": true, "rotated": score(rotated, second_rotation, holdout), "cribs": len(words),
                      "image": graph_image(graph, key)}
    return {"seed": seed, "start": start, "scans": scans, "orbit": orbit,
            "required_basis_rank": (alphabet - 1) * orbit + 1, "raw_training_hits": len(training),
            "max_disjoint_before_dedup": len(disjoint), "heldout_words": len(holdout),
            "heldout_true": sum(holdout.values()), "arms": arms}


def main():
    start = perf_counter()
    letters = read_letters()
    cohorts = {}
    for degree, seeds in COHORTS.items():
        packets = {4: [], 26: []}
        for i, seed in enumerate(seeds):
            full = key_draw(degree, seed)
            packets[4].append(run_packet(letters, full[:4], i, seed))
            packets[26].append(run_packet(letters, full, i, seed))
        summary = {}
        for alphabet, rows in packets.items():
            aggregated = {}
            for name in rows[0]["arms"]:
                methods = {}
                for method in ("true", "rotated"):
                    counts = Counter()
                    for packet in rows:
                        counts.update(packet["arms"][name][method])
                    methods[method] = dict(counts)
                aggregated[name] = methods
            qualified = (aggregated["dense"]["true"]["qualifies"] >= 24
                         and aggregated["dense"]["rotated"]["qualifies"] <= 4)
            summary[alphabet] = {"qualified": qualified, "aggregate": aggregated, "packets": rows}
        cohorts[degree] = summary
        print(degree, {alphabet: data["aggregate"] for alphabet, data in summary.items()}, flush=True)
    receipt = {"written_utc": utc(), "seconds": perf_counter() - start, "cohorts": cohorts}
    write(RESULTS / "panel_crib_supply.json", receipt)


if __name__ == "__main__":
    main()
