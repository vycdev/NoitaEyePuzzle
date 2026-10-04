"""Count-balanced known-answer plants; no optimizer or source-text selection.

The public API fixes 83 labels and eight bodies (first six fit, last two heldout).
Pool allocation uses fit plaintext counts, so this is a conditional capability
control, not a natural homophone-allocation model or an inferential language test.
Run synthetic checks only with --self-test; importing this file performs no work.
"""
import argparse
import itertools
import json
import random


def plant(plain, alphabet, mode, seed):
    """Return ciphertext, true_key, true_opcode, pools and disclosed counts."""
    return _plant(plain, alphabet, mode, seed, 83)


def _plant(plain, alphabet, mode, seed, label_count):
    if not isinstance(alphabet, str) or not alphabet or len(set(alphabet)) != len(alphabet):
        raise ValueError("alphabet must contain distinct characters")
    if not isinstance(plain, (list, tuple)) or len(plain) != 8:
        raise ValueError("plain must contain exactly eight bodies")
    if any(not isinstance(body, str) or not body for body in plain):
        raise ValueError("bodies must be nonempty strings")
    if mode not in ("copy", "no_copy"):
        raise ValueError("mode must be copy or no_copy")
    if type(seed) is not int or type(label_count) is not int or label_count < 2:
        raise ValueError("seed and label_count must be integers; label_count >= 2")
    index = {char: i for i, char in enumerate(alphabet)}
    if any(char not in index for body in plain for char in body):
        raise ValueError("plaintext contains a character outside alphabet")

    # COPY positions depend only on plaintext and previous emission type.
    masks = []
    for body in plain:
        mask = []
        previous_copy = False
        for i, char in enumerate(body):
            use_copy = mode == "copy" and i > 0 and char == body[i - 1] and not previous_copy
            mask.append(use_copy)
            previous_copy = use_copy
        masks.append(mask)
    counts = [0] * len(alphabet)
    minimum = [0] * len(alphabet)
    for body, mask in zip(plain[:6], masks[:6]):
        for char, is_copy in zip(body, mask):
            if not is_copy:
                counts[index[char]] += 1
    for i, count in enumerate(counts):
        if count:
            minimum[i] = 1
    if any(counts[index[char]] == 0 for body in plain[6:] for char in body):
        raise ValueError("infeasible: heldout character has no ordinary fit support")
    if mode == "no_copy":
        for body in plain:
            for left, right in zip(body, body[1:]):
                if left == right:
                    minimum[index[left]] = 2
    if any(low > count for low, count in zip(minimum, counts)):
        raise ValueError("infeasible: required pool exceeds ordinary fit count")
    ordinary_budget = label_count - (mode == "copy")
    if sum(minimum) > ordinary_budget:
        raise ValueError("infeasible: too few ordinary labels for minimum pools")
    if sum(counts) < ordinary_budget:
        raise ValueError("infeasible: too few ordinary fit positions for label coverage")

    # This B is the minimum possible maximum label count under these minima.
    # Each pool of size k needs k >= ceil(n/B); balanced bags attain that bound.
    for bound in range(1, max(counts) + 1):
        sizes = [max(low, (count + bound - 1) // bound)
                 for low, count in zip(minimum, counts)]
        if sum(sizes) <= ordinary_budget:
            break
    else:
        raise ValueError("infeasible: no bounded pool allocation")
    while sum(sizes) < ordinary_budget:
        eligible = [i for i, count in enumerate(counts) if sizes[i] < count]
        if not eligible:
            raise ValueError("infeasible: ordinary pool capacities exhausted")
        best = eligible[0]
        for i in eligible[1:]:
            # Exact rational comparison, with alphabet order resolving ties.
            if counts[i] * sizes[best] > counts[best] * sizes[i]:
                best = i
        sizes[best] += 1

    rng = random.Random(seed)
    cards = list(range(label_count))
    rng.shuffle(cards)
    opcode = cards[0] if mode == "copy" else None
    offset = 1 if mode == "copy" else 0
    pools = []
    key = [0] * label_count  # The opcode's key slot is unused.
    for i, size in enumerate(sizes):
        pool = cards[offset:offset + size]
        pools.append(pool)
        for label in pool:
            key[label] = i
        offset += size
    bags = [[] for _ in alphabet]
    cursors = [0] * len(alphabet)
    ciphertext = []
    for b, (body, mask) in enumerate(zip(plain, masks)):
        if b == 6:
            # Fresh holdout bags; the pool/key and the RNG stream stay fixed.
            bags = [[] for _ in alphabet]
            cursors = [0] * len(alphabet)
        encoded = []
        previous_label = None
        for char, is_copy in zip(body, mask):
            if is_copy:
                label = opcode
            else:
                i = index[char]
                if cursors[i] == len(bags[i]):
                    bags[i] = list(pools[i])
                    rng.shuffle(bags[i])
                    cursors[i] = 0
                    if bags[i][0] == previous_label:
                        if len(bags[i]) == 1:
                            raise RuntimeError("minimum-pool invariant violated")
                        j = rng.randrange(1, len(bags[i]))
                        bags[i][0], bags[i][j] = bags[i][j], bags[i][0]
                label = bags[i][cursors[i]]
                cursors[i] += 1
            if label == previous_label:
                raise RuntimeError("no-adjacent-repeat invariant violated")
            encoded.append(label)
            previous_label = label
        ciphertext.append(encoded)

    histogram = [0] * label_count
    copied_chars = [0] * len(alphabet)
    for body in ciphertext[:6]:
        for label in body:
            histogram[label] += 1
    for body, mask in zip(plain[:6], masks[:6]):
        for char, is_copy in zip(body, mask):
            if is_copy:
                copied_chars[index[char]] += 1
    ordinary = [label for label in range(label_count) if label != opcode]
    if any(histogram[label] == 0 or histogram[label] > bound for label in ordinary):
        raise RuntimeError("balanced fit-coverage invariant violated")
    fit_copy_count = sum(copied_chars)
    return {
        "ciphertext": ciphertext,
        "true_key": key,
        "true_opcode": opcode,
        "pool_sizes": sizes,
        "generator_metadata": {
            "mode": mode, "seed": seed, "label_count": label_count,
            "allocation": "minimum_max_fit_count_then_highest_mean_alphabet_ties",
            "minimum_pool_sizes": minimum, "ordinary_fit_character_counts": counts,
            "fit_plaintext_positions": sum(map(len, plain[:6])),
            "fit_ordinary_positions": sum(counts), "ordinary_label_budget": ordinary_budget,
            "minimum_max_ordinary_fit_count": bound, "fit_label_counts": histogram,
            "ordinary_fit_labels_observed": sum(histogram[label] > 0 for label in ordinary),
            "expected_fit_labels_observed": ordinary_budget + int(fit_copy_count > 0),
            "fit_labels_observed": sum(count > 0 for count in histogram),
            "heldout_only_characters": [], "copy_mask": masks,
            "copy_positions_per_body": [sum(mask) for mask in masks],
            "fit_copied_character_counts": copied_chars,
            "fit_copy_output_diversity": sum(count > 0 for count in copied_chars),
            "heldout_bags_reset": True, "plaintext_or_window_changed": False,
            "optimizer_or_score_feedback_used": False,
        },
    }


def _check_result(plain, alphabet, result):
    key, opcode = result["true_key"], result["true_opcode"]
    for original, labels in zip(plain, result["ciphertext"]):
        decoded = []
        assert len(original) == len(labels)
        assert all(left != right for left, right in zip(labels, labels[1:]))
        for label in labels:
            if label == opcode:
                assert decoded  # No body-first COPY or external seed.
                decoded.append(decoded[-1])
            else:
                decoded.append(alphabet[key[label]])
        assert "".join(decoded) == original
    meta = result["generator_metadata"]
    ordinary = [i for i in range(meta["label_count"]) if i != opcode]
    assert all(0 < meta["fit_label_counts"][i] <= meta["minimum_max_ordinary_fit_count"]
               for i in ordinary)
    assert meta["fit_labels_observed"] == meta["expected_fit_labels_observed"]
    assert sum(result["pool_sizes"]) == meta["ordinary_label_budget"]


def self_test():
    checks = 0
    for mode, expected_bound in (("no_copy", 8), ("copy", 6)):
        plain = ["AABBBB"] * 8
        result = _plant(plain, "AB", mode, 3, 5)
        _check_result(plain, "AB", result)
        assert result["generator_metadata"]["minimum_max_ordinary_fit_count"] == expected_bound
        assert result == _plant(plain, "AB", mode, 3, 5)
        checks += 1
    for length in range(1, 5):
        for chars in itertools.product("AB", repeat=length):
            body = "".join(chars)
            plain = [body] * 8
            minima = sum(2 if char * 2 in body else 1 for char in set(body))
            for seed in range(3):
                for mode in ("no_copy", "copy"):
                    try:
                        result = _plant(plain, "AB", mode, seed, 3)
                    except ValueError:
                        assert mode == "no_copy" and minima > 3
                    else:
                        _check_result(plain, "AB", result)
                    checks += 1
    absent_copy = _plant(["ABCABC"] * 8, "ABC", "copy", 9, 7)
    _check_result(["ABCABC"] * 8, "ABC", absent_copy)
    assert absent_copy["generator_metadata"]["expected_fit_labels_observed"] == 6
    checks += 1
    failures = [
        (["ABAB"] * 6 + ["C", "AB"], "ABC", "no_copy", 5, "heldout character"),
        (["AAABBB"] * 8, "AB", "no_copy", 3, "minimum pools"),
        (["A"] + ["B"] * 5 + ["AA", "B"], "AB", "no_copy", 3, "exceeds ordinary fit"),
        (["AB"] * 8, "AB", "no_copy", 13, "fit positions"),
    ]
    for plain, alphabet, mode, labels, expected in failures:
        try:
            _plant(plain, alphabet, mode, 0, labels)
        except ValueError as error:
            assert expected in str(error)
        else:
            raise AssertionError("expected infeasible generator input")
        checks += 1
    return {"status": "SYNTHETIC_CHECKS_PASSED", "checks": checks}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", required=True)
    parser.parse_args()
    print(json.dumps(self_test(), sort_keys=True))
