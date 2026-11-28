"""Grade sealed practice outputs using one shared renaming and exact replay."""
from collections import Counter
from itertools import chain
from pathlib import Path

from scipy.optimize import linear_sum_assignment

from cd1917_intake import encode
from ft1578_runtime import ROOT, read, verify, write
from jl1966_cases import pattern


def grade(results, answers, *, save_directory=None):
    scored = {}
    for label, row in results.items():
        tag = label.split("/", 1)[1]
        if tag not in answers:
            continue
        packet = read(ROOT / verify(row["input"])["path"])
        truth = answers[tag]["plaintext"]
        k = len(packet["pattern"][0])
        space = packet["reader_count"] - 1
        crib, fixed = pattern([line[:k] for line in truth], space)
        assert crib == packet["pattern"]
        total = sum(map(len, truth))
        score = dict(read=False, correct_characters=None, total_characters=total)
        if row["witness_count"]:
            assert row["reencrypted_messages"] == len(truth) == 9
            found = read(ROOT / verify(row["witnesses"])["path"])[0]
            confusion = Counter(zip(chain.from_iterable(found["plaintext"]),
                                    chain.from_iterable(truth), strict=True))
            mapping = {token: letter for letter, token in fixed.items()}
            unknown_letters = sorted(set(range(space)) - fixed.keys())
            unknown_tokens = sorted(set(range(space)) - mapping.keys())
            if unknown_letters:
                weights = [[confusion[token, letter] for letter in unknown_letters]
                           for token in unknown_tokens]
                left, right = linear_sum_assignment(weights, maximize=True)
                mapping.update({unknown_tokens[i]: unknown_letters[j]
                                for i, j in zip(left, right, strict=True)})
            mapped = [[mapping[a] for a in line] for line in found["plaintext"]]
            sites = [0] * (space + 1)
            for token, letter in mapping.items():
                sites[letter] = found["sites"][token]
            rows = [list(range(packet["n"]))] * space + [found["separator_row"]]
            assert encode(sites, found["q"], rows, mapped) == packet["ciphertext"]
            correct = sum(confusion[token, letter] for token, letter in mapping.items())
            score.update(read=row["status"] == "KEY" and 100 * correct >= 98 * total,
                         correct_characters=correct, certified_differences=total - correct)
        scored[label] = score
    if save_directory is not None:
        save_directory = Path(save_directory)
        save_directory.mkdir(parents=True, exist_ok=True)
        for tag, answer in answers.items():
            write(save_directory / f"{tag}-answer.json", answer)
    return scored
