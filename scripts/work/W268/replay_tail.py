"""Rebuild the max-null ranks with scalar joins and independent bank replay."""

import math
import random
import time

from experiment import RESULTS, read_json, utc, write_json
from replay import FILES, RecountedModel, book_parts, independent_shuffle
from replay_followups import AUDIT_CASES, direct_join_sum, make_weights


FORMS = ("trigram", "two_sided")
ROLES = ("natural", "single_null", "max_null")


def direct_banks(words, source, index, weights):
    out = [[], []]
    for bank in range(100):
        stream = random.Random(f"20261204268:tail:{source}:{index}:{bank}")
        all_scores = [[], []]
        for _ in range(32):
            tokens = [words[0], *independent_shuffle(words[1:-1], stream), words[-1]]
            for vals, wt in zip(all_scores, weights):
                vals.append(direct_join_sum(tokens, wt))
        for values, scores in zip(out, all_scores):
            values.append((scores[0], sorted(scores)[-1]))
    return out


def audit_one(text, row, source, index, weights):
    tokens = text.split()
    levels = direct_banks(tokens, source, index, weights)
    error = 0.0
    for form, entries, wt in zip(FORMS, levels, weights):
        natural = direct_join_sum(tokens, wt)
        stored = row[form]
        for value, key in zip((natural, *entries[-1]), ROLES):
            error = max(error, abs(stored[key] - value))
            left, right = zip(*entries[:-1])
            first = sum(value - x > 1e-12 for x in left)
            maximum = sum(value - x > 1e-12 for x in right)
            assert stored["ranks"][key] == {"single": 100 - first, "maximum": 100 - maximum}
        for key, data in zip(("single", "maximum"), zip(*entries[:-1])):
            error = max(error, abs(stored["cutoff"][key] - sorted(data)[94]))
    return error


def main():
    start = utc()
    timer = time.perf_counter()
    primary = read_json(RESULTS / "primary.json")
    boundary = read_json(RESULTS / "boundary.json")
    result = read_json(RESULTS / "tail.json")
    books = {source: book_parts(source, primary["sources"][source]) for source in FILES}
    models = {source: RecountedModel([text for _, _, text in books[source]["train"]])
              for source in ("epic_en", "epic_fi")}
    weights = make_weights(books, models, boundary["train_joins"])
    error = 0.0
    for source, parts in books.items():
        sections = {number: (origin, text) for number, origin, text in parts["eval"]}
        rows = result["scores"][source]
        for index in AUDIT_CASES:
            row = rows[index]
            assert row["position"] == boundary["scores"][source]["eval"][index]["position"]
            number, offset, width = row["position"]
            origin, section = sections[number]
            text = section[offset - origin:offset - origin + width]
            error = max(error, audit_one(text, row, source, index, weights[source]))
        for form in FORMS:
            for role in ROLES:
                for ref in ("single", "maximum"):
                    count = len([row for row in rows if row[form]["ranks"][role][ref] in (1, 2, 3, 4, 5)])
                    assert count == result["summary"][source][form][role][ref]
    assert error <= 1e-11
    mismatch = 1 - math.comb(126, 32) / math.comb(131, 32)
    assert abs(mismatch - result["continuous_mismatch_benchmark"]) <= 2e-15
    receipt = dict(start=start, end=utc(), wall_seconds=time.perf_counter() - timer,
                   inventories=9, complete_shuffle_scores=57600, decisive_rank_checks=108,
                   max_score_error=error, analytic_benchmark=mismatch)
    write_json(RESULTS / "replay_tail.json", receipt)
    print(receipt)


if __name__ == "__main__":
    main()
