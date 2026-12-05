"""Count ordinary-profile collisions over complete local no-double block domains."""

import time
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product

from adapters import ADAPTERS
from audit import OUTPUT, write_json
from finite_certificate import transfer


BASE = 83
PALETTE = 30
MODES = (("subtract", -111), ("add", 111), ("digitwise", -111))


def operation(place, sign, digitwise, incoming):
    return [transfer(digit, incoming, place, sign, digitwise) for digit in range(BASE)]


def state_census(length, changed, sign, digitwise):
    # State stores adjacent input digits just read, outgoing carries, and two score deltas.
    state = Counter({(-1, -1, 0, 0, 0, 0): 1})
    for place in range(length):
        next_state = Counter()
        tables = {incoming: operation(place, sign, digitwise, incoming)
                  for incoming in (-1, 0, 1)}
        for (prev_a, prev_b, carry_a, carry_b, net, flips), multiplicity in state.items():
            first, second = tables[carry_a], tables[carry_b]
            if place == changed:
                for a, (new_a, out_a) in enumerate(first):
                    if a == prev_a:
                        continue
                    good_a = out_a < PALETTE
                    for b, (new_b, out_b) in enumerate(second):
                        if b == prev_b or b == a:
                            continue
                        delta = (out_b < PALETTE) - good_a
                        next_state[a, b, new_a, new_b, net + delta, flips + abs(delta)] += multiplicity
            else:
                for value, ((new_a, out_a), (new_b, out_b)) in enumerate(zip(first, second)):
                    if value == prev_a or value == prev_b:
                        continue
                    delta = (out_b < PALETTE) - (out_a < PALETTE)
                    next_state[value, value, new_a, new_b, net + delta, flips + abs(delta)] += multiplicity
        state = next_state
    census = Counter()
    for (_, _, _, _, net, flips), count in state.items():
        census[net, flips] += count
    return census


@lru_cache(maxsize=None)
def potential(length):
    return tuple(tuple(digits) for digits in product(range(BASE), repeat=length)
                 if all(a != b for a, b in zip(digits, digits[1:])))


def local_pairs(length, changed):
    for before in potential(length):
        if changed is None:
            yield before, before
            continue
        exclusions = {before[changed], before[changed - 1] if changed > 0 else None,
                      before[changed + 1] if changed + 1 < length else None}
        for digit in range(BASE):
            if digit not in exclusions:
                yield before, before[:changed] + (digit,) + before[changed + 1:]


def positional_weight(digits):
    return sum(digit * BASE ** place for place, digit in enumerate(digits))


@lru_cache(maxsize=None)
def packed_membership(length, offset, delta, digitwise, incoming, codec=None):
    """Emit a small packed-integer truth table for one half, indexed by input digits."""
    if codec is not None:
        trial = ADAPTERS["W279"].trial
        return {digits: (0, sum((value < PALETTE) << pos for pos, value in enumerate(
            trial.transform(digits, "little", codec, 1 if delta > 0 else -1))))
                for digits in potential(length)}
    direction = 1 if delta > 0 else -1
    operand = 111 // BASE ** offset % BASE ** length
    values = {}
    for digits in potential(length):
        if digitwise:
            members = sum(
                ((digit + direction * (operand // BASE ** pos % BASE)) % BASE < PALETTE) << pos
                for pos, digit in enumerate(digits))
            values[digits] = (0, members)
        else:
            carry, number = divmod(positional_weight(digits) + direction * operand + incoming, BASE ** length)
            members = sum((number // BASE ** pos % BASE < PALETTE) << pos for pos in range(length))
            values[digits] = (carry, members)
    return values


def ones(value):
    return bin(value).count("1")


def profile(first, second):
    return ones(second) - ones(first), ones(first ^ second)


def split_census(length, changed, delta, digitwise):
    if length <= 2:
        codec = "digitwise" if digitwise else "add" if delta > 0 else "subtract"
        members = packed_membership(length, 0, delta, digitwise, 0, codec)
        return Counter(profile(members[before][1], members[after][1])
                       for before, after in local_pairs(length, changed))
    lower = length // 2
    upper = length - lower
    lower_change = changed if changed < lower else None
    upper_change = changed - lower if changed >= lower else None
    lower_table = packed_membership(lower, 0, delta, digitwise, 0)
    by_carries = defaultdict(Counter)
    for before, after in local_pairs(lower, lower_change):
        carry_a, member_a = lower_table[before]
        carry_b, member_b = lower_table[after]
        net, flips = profile(member_a, member_b)
        by_carries[carry_a, carry_b][before[-1], after[-1], net, flips] += 1
    out = Counter()
    for (carry_a, carry_b), lower_list in by_carries.items():
        first = packed_membership(upper, lower, delta, digitwise, carry_a)
        second = packed_membership(upper, lower, delta, digitwise, carry_b)
        total = Counter()
        leading_a, leading_b, leading_pair = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
        for before, after in local_pairs(upper, upper_change):
            score = profile(first[before][1], second[after][1])
            left, right = before[0], after[0]
            total[score] += 1
            leading_a[left][score] += 1
            leading_b[right][score] += 1
            leading_pair[left, right][score] += 1
        for (left, right, prior_delta, prior_sites), multiplicity in lower_list.items():
            for (net, sites), count in total.items():
                key = net, sites
                allowed = (count - leading_a[left][key] - leading_b[right][key]
                           + leading_pair[left, right][key])
                assert allowed >= 0
                if allowed:
                    out[prior_delta + net, prior_sites + sites] += allowed * multiplicity
    return out


def legal_count(length, origin):
    word_count = BASE * (BASE - 1) ** (length - 1)
    if length == 1:
        return word_count * (BASE - 1)
    if origin in (0, length - 1):
        return word_count * (BASE - 2)
    same_neighbors = BASE * (BASE - 1) ** (length - 2)
    return word_count * (BASE - 3) + same_neighbors


def scalar_census(palette):
    table = Counter((b < palette) - (a < palette)
                    for a, b in product(range(BASE), repeat=2) if a != b)
    assert sum(table.values()) == BASE * (BASE - 1)
    assert table[-1] == table[1] == palette * (BASE - palette)
    assert table[0] == palette * (palette - 1) + (BASE - palette) * (BASE - palette - 1)
    return dict(sorted(table.items()))


def main():
    start = time.monotonic()
    report = []
    for mode, delta in MODES:
        for length in range(1, 5):
            for position in range(length):
                state = state_census(length, position, delta, mode == "digitwise")
                split = split_census(length, position, delta, mode == "digitwise")
                assert state == split, (mode, length, position, state, split)
                assert sum(state.values()) == legal_count(length, position)
                assert all(abs(n) <= k and (n - k) % 2 == 0 for n, k in state)
                assert all(state[n, k] == state[-n, k] for n, k in state)
                data = {"mode": mode, "actual_length": length, "significance": position,
                        "total_legal_pairs": sum(state.values()),
                        "ordinary_score_ties": sum(count for (net, _), count in state.items() if not net),
                        "compensated_membership_ties": sum(count for (net, places), count in state.items()
                                                          if not net and places),
                        "histogram": [[net, places, count] for (net, places), count in sorted(state.items())]}
                report.append(data)
        print(mode, "all ten length/place roles agree", flush=True)
    scalar = {"W004_palette_diagnostic": scalar_census(30), "W170_ordinary_letters": scalar_census(29),
              "W222_ordinary": scalar_census(30)}
    result = {"scalar": scalar, "W279": report, "runtime_seconds": time.monotonic() - start}
    print(write_json(OUTPUT / "score_certificate.json", result), result["runtime_seconds"], flush=True)


if __name__ == "__main__":
    main()
