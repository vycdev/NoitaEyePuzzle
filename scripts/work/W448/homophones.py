"""Follow-up 3: arbitrary static homophones with anchored, bounded erasures."""

import json
import random
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, product

from free_starts import glyph_sequences
from screen import ADDRESS, WARNING, ROOT, RANK_COUNT, csv_panels, fill, partition, read_eyes, short_name
from screen import chartless_row_render, physical_visits

SEED = 20261211451
CROSSED_SEED = 20261211453
CAP = 4
TOKENS = tuple(sorted(set(ADDRESS + WARNING)))
TYPE_ID = {token: i for i, token in enumerate(TOKENS)}
A_TYPES = tuple(TYPE_ID[t] for t in ADDRESS)
W_TYPES = tuple(TYPE_ID[t] for t in WARNING)
D = A_TYPES[0]


@dataclass
class Profile:
    address: int
    warning: int
    anchor: int
    observations: tuple
    groups: dict
    positional_groups: dict
    cost: int


def counts(spans):
    result = defaultdict(Counter)
    for rank, token, clause in spans:
        result[rank][token, clause] += 1
    return dict(result)


def type_counts(group):
    result = Counter()
    for (token, _), n in group.items():
        result[token] += n
    return result


def group_loss(groups, anchor=D):
    loss = 0
    for rank, group in groups.items():
        totals = type_counts(group)
        kept = totals[anchor] if rank == 0 else max(totals.values())
        loss += sum(totals.values()) - kept
    return loss


def positional_groups(obs):
    groups = defaultdict(list)
    for rank, token, clause in obs:
        groups[rank].append((token, clause))
    return dict(groups)


def positional_minimum(groups):
    removed = 0
    for rank, group in groups.items():
        tokens = [token for token, _ in group]
        if rank == 0:
            kept = tokens.count(D)
        else:
            kept = max(tokens.count(token) for token in set(tokens))
        removed += len(tokens) - kept
    return removed


def make_profile(a, w, left, right, replay, vocab=RANK_COUNT, cap=CAP):
    anchor = left[0]
    obs = tuple(((value - anchor) % vocab, token, clause)
                for clause, span, types in ((0, left, A_TYPES), (1, right, W_TYPES))
                for value, token in zip(span, types))
    groups = counts(obs)
    loss = group_loss(groups)
    other_left, other_right = replay
    assert (tuple(other_left), tuple(other_right)) == (left, right)
    audit = tuple(((value - other_left[0]) % vocab, token, clause)
                  for clause, span, types in ((0, other_left, A_TYPES), (1, other_right, W_TYPES))
                  for token, value in zip(types, span))
    pos = positional_groups(audit)
    assert loss == positional_minimum(pos)
    if loss > cap:
        return None
    return Profile(a, w, anchor, audit, groups, pos, loss)


def profiles(values, physical):
    a, w = len(ADDRESS), len(WARNING)
    def single_losses(length, types):
        losses = {}
        for offset in range(2, len(values) - length + 1):
            seq = tuple(values[offset:offset + length])
            other = tuple(physical[offset:offset + length])
            # Shift all ranks up one so positional_minimum has no anchor to fix.
            groups = positional_groups((r + 1, t, 0) for r, t in zip(other, types))
            tally = Counter(zip(seq, types))
            achievable = defaultdict(int)
            for (r, _), n in tally.items():
                achievable[r] = max(achievable[r], n)
            losses[offset] = length - sum(achievable.values())
            assert losses[offset] == positional_minimum(groups)
        return losses

    left_losses, right_losses = single_losses(a, A_TYPES), single_losses(w, W_TYPES)
    result = []
    combinations_seen = 0
    for i in range(2, len(values) - a - w + 1):
        for j in range(i + a, len(values) - w + 1):
            combinations_seen += 1
            if left_losses[i] + right_losses[j] > CAP:
                continue
            candidate = make_profile(
                i, j, values[i:i + a], values[j:j + w], (physical[i:i + a], physical[j:j + w])
            )
            if candidate is not None:
                result.append(candidate)
    return result, combinations_seen


def rank_options(left, right, rank):
    a, b = type_counts(left), type_counts(right)
    size_a, size_b = sum(a.values()), sum(b.values())
    options = (D,) if rank == 0 else sorted(a.keys() | b.keys())
    result = []
    for token in options:
        forward = right[token, 1] if left[token, 0] else 0
        reverse = left[token, 1] if right[token, 0] else 0
        result.append((size_a - a[token], size_b - b[token], forward, reverse,
                       (1 << token) if forward else 0, (1 << token) if reverse else 0))
    return result


def solve_options(choices, cap, target, type_target):
    fixed = [options[0] for options in choices if len(options) == 1]
    variable = [options for options in choices if len(options) > 1]
    ac, bc, af, bf = (sum(row[i] for row in fixed) for i in range(4))
    am, bm = 0, 0
    for row in fixed:
        am |= row[4]
        bm |= row[5]
    states = {(ac, bc, af, bf, am, bm)} if max(ac, bc) <= cap else set()
    for options in variable:
        states = {
            (a + ac, b + bc, min(target, f + af), min(target, g + bf), m | am, n | bm)
            for a, b, f, g, m, n in states for ac, bc, af, bf, am, bm in options
            if a + ac <= cap and b + bc <= cap
        }
        if not states:
            break
    return any((f >= target and bin(m).count("1") >= type_target) or
               (g >= target and bin(n).count("1") >= type_target) for _, _, f, g, m, n in states)


def grade_subset(left, right, chart, cap, target, type_target):
    observations = [[(r, t, c) for r, t, c in side if chart[r] == t] for side in (left, right)]
    losses = [len(side) - len(kept) for side, kept in zip((left, right), observations)]
    if max(losses) > cap:
        return False
    for a, b in (observations, observations[::-1]):
        trained = {rank for rank, _, clause in a if clause == 0}
        forecasts = [token for rank, token, clause in b if clause == 1 and rank in trained]
        if len(forecasts) >= target and len(set(forecasts)) >= type_target:
            return True
    return False


def independent_pair(left, right, left_pos, right_pos, caps, forecast, type_target):
    merged = {rank: left_pos.get(rank, []) + right_pos.get(rank, [])
              for rank in left_pos.keys() | right_pos.keys()}
    minimum = positional_minimum(merged)
    if minimum > 2 * max(caps):
        return minimum, set()
    fixed, ambiguous = {}, {}
    for rank, group in merged.items():
        options = {token for token, _ in group} if rank else {D}
        if len(options) == 1:
            fixed[rank] = options.pop()
        else:
            ambiguous[rank] = sorted(options)
    passed = set()
    for assignment in product(*ambiguous.values()):
        chart = {**fixed, **dict(zip(ambiguous, assignment))}
        for cap in caps:
            if cap not in passed and grade_subset(left, right, chart, cap, forecast, type_target):
                passed.add(cap)
        if len(passed) == len(caps):
            break
    return minimum, passed


def merged_test(left, right, groups_l, groups_r, pos_l, pos_r, caps=(0, 4), forecast=8, type_target=4):
    empty = Counter()
    ranks = groups_l.keys() | groups_r.keys()
    options = [rank_options(groups_l.get(rank, empty), groups_r.get(rank, empty), rank) for rank in ranks]
    minimum = sum(min(a + b for a, b, *_ in choices) for choices in options)
    passed = {cap for cap in caps if minimum <= 2 * cap and solve_options(options, cap, forecast, type_target)}
    assert (minimum, passed) == independent_pair(left, right, pos_l, pos_r, caps, forecast, type_target)
    return minimum, passed


def paired_menu(all_profiles):
    output, audit = [], Counter()
    for a, b in combinations(all_profiles, 2):
        for left, right in product(all_profiles[a], all_profiles[b]):
            audit["pair_candidates"] += 1
            minimum, passes = merged_test(left.observations, right.observations, left.groups, right.groups,
                                          left.positional_groups, right.positional_groups)
            if minimum > 2 * CAP:
                audit["pruned_total_loss"] += 1
            else:
                audit["inside_total_loss"] += 1
            for cap in sorted(passes):
                entry = (short_name(a), short_name(b), left.address - 1, left.warning - 1,
                         right.address - 1, right.warning - 1, (right.anchor - left.anchor) % RANK_COUNT, cap)
                output.append(entry)
    return output, audit


def menu(sequences, physical):
    prepared, local = {}, {}
    for name in sequences:
        prepared[name], total = profiles(sequences[name], physical[name])
        local[short_name(name)] = {"tested": total, "zero": sum(p.cost == 0 for p in prepared[name]),
                                   "four": len(prepared[name]),
                                   "costs_to_four": Counter(p.cost for p in prepared[name])}
    calls, audit = paired_menu(prepared)
    return calls, local, audit


def brute_subsets(left, right, cap, forecast, type_target):
    for n, m in product(range(cap + 1), repeat=2):
        for a, b in product(combinations(range(1, len(left)), n), combinations(range(1, len(right)), m)):
            kept_a = [row for i, row in enumerate(left) if i not in a]
            kept_b = [row for i, row in enumerate(right) if i not in b]
            chart = {}
            valid = True
            for rank, token, _ in kept_a + kept_b:
                if chart.setdefault(rank, token) != token:
                    valid = False
                    break
            if not valid:
                continue
            for trained, checked in ((kept_a, kept_b), (kept_b, kept_a)):
                train_ranks = {rank for rank, _, clause in trained if clause == 0}
                forecasts = [token for rank, token, clause in checked if clause == 1 and rank in train_ranks]
                if len(forecasts) >= forecast and len(set(forecasts)) >= type_target:
                    return True
    return False


def tiny_control(seed):
    rng = random.Random(seed)
    vocabulary = (D, A_TYPES[1], A_TYPES[2])
    sides = []
    cap_choices = (0, 1, 2)
    for _ in range(2):
        a, w = rng.randint(2, 4), rng.randint(2, 3)
        obs = ((0, D, 0),) + tuple(
            (rng.randrange(4), rng.choice(vocabulary), int(i >= a - 1)) for i in range(a + w - 1)
        )
        sides.append(obs)
    left, right = sides
    _, passes = merged_test(left, right, counts(left), counts(right), positional_groups(left),
                            positional_groups(right), cap_choices, forecast=2, type_target=1)
    assert passes == {cap for cap in cap_choices if brute_subsets(left, right, cap, 2, 1)}


def reserve(addr, warn, a, w):
    result = {1: 66}
    result.update(zip(range(addr, addr + len(a)), a))
    result.update(zip(range(warn, warn + len(w)), w))
    return result


def substitute(rng, reserved, positions, alphabet):
    for pos in positions:
        exclude = {66, reserved[pos], reserved.get(pos - 1), reserved.get(pos + 1)}
        reserved[pos] = rng.choice([rank for rank in alphabet if rank not in exclude])


def observations(reserved, a, w):
    anchor = reserved[a]
    return tuple(((reserved[start + i] - anchor) % RANK_COUNT, t, clause)
                 for clause, start, types in ((0, a, A_TYPES), (1, w, W_TYPES))
                 for i, t in enumerate(types))


def describe_crossed(left, right):
    groups = positional_groups(left + right)
    loss = positional_minimum(groups)
    forecasts = []
    for train, target in ((left, right), (right, left)):
        binding = {r: t for r, t, c in train if c == 0}
        offered = [(t, binding[r]) for r, t, c in target if c == 1 and r in binding]
        correct = [t for t, trained in offered if t == trained]
        forecasts.append((len(offered), len(correct), len(set(correct))))
    return {"minimum_joint_erasures": loss, "known_cell_forecasts_by_direction": forecasts}


def conflicting_warning(rng, chart, aliases, left, target_address, a, w, delta, errors):
    shared = sorted(set(ADDRESS) & set(WARNING))
    for trial in range(1, 65):
        order = rng.sample(shared, len(shared))
        relabel = dict(zip(order, order[1:] + order[:1]))
        warning = [(chart[relabel.get(token, token)][i] + delta) % RANK_COUNT for token, i in zip(WARNING, aliases)]
        original = [(chart[token][i] + delta) % RANK_COUNT for token, i in zip(WARNING, aliases)]
        assert partition(warning) == partition(original)
        candidate = reserve(a, w, target_address, warning)
        ranks = sorted(set(warning))
        substitute(rng, candidate, [w + i for i in errors], ranks)
        right = observations(candidate, a, w)
        detail = describe_crossed(left, right)
        if detail["minimum_joint_erasures"] > 2 * CAP:
            return candidate, trial, detail
    return None, 64, None


def control(seed, damaged, cross_known=False, diagnostic_only=False):
    rng = random.Random(seed)
    names = ("east1", "west1")
    widths = [[rng.randint(12, 20) for _ in range(10)] for _ in names]
    starts = [rng.randint(2, 35) for _ in names]
    warns = [i + len(ADDRESS) + rng.randint(0, 16) for i in starts]
    delta = rng.randrange(1, RANK_COUNT)
    train_pool = [r for r in range(RANK_COUNT) if r != 66 and (r + delta) % RANK_COUNT != 66]
    drawn = rng.sample(train_pool, 2 * len(TOKENS))
    chart = dict(zip(TOKENS, zip(drawn[::2], drawn[1::2])))
    translated = {(r + delta) % RANK_COUNT for r in drawn}
    warning_tokens = sorted(set(WARNING))
    wrong_pool = sorted(set(range(RANK_COUNT)) - translated - {66})
    wrong = rng.sample(wrong_pool, 2 * len(warning_tokens))
    bad_chart = dict(zip(warning_tokens, zip(wrong[::2], wrong[1::2])))
    a = [rng.choice(chart[t]) for t in ADDRESS]
    b = [(a[0] + delta) % RANK_COUNT]
    b += [(rng.choice(chart[t]) + delta) % RANK_COUNT for t in ADDRESS[1:]]
    wa = [rng.choice(chart[t]) for t in WARNING]
    wb, ww, aliases = [], [], []
    for token in WARNING:
        choices = [i for i, g in enumerate(chart[token]) if any(
            t == token and value == g for t, value in zip(ADDRESS, a)
        )] if token in ADDRESS else [0, 1]
        index = rng.choice(choices)
        aliases.append(index)
        wb.append((chart[token][index] + delta) % RANK_COUNT)
        ww.append(bad_chart[token][index])
    train, target, crossed = reserve(starts[0], warns[0], a, wa), reserve(starts[1], warns[1], b, wb), reserve(
        starts[1], warns[1], b, ww
    )
    target_errors = []
    if damaged:
        unknown = [i for i, t in enumerate(WARNING) if t not in ADDRESS]
        train_errors, target_errors = rng.sample(unknown, 2), rng.sample(unknown, 2)
        substitute(rng, train, [warns[0] + i for i in train_errors], drawn)
        substitute(rng, target, [warns[1] + i for i in target_errors], sorted(translated))
        substitute(rng, crossed, [warns[1] + i for i in target_errors], wrong)
    train_observed = observations(train, starts[0], warns[0])
    if cross_known:
        crossed, cycles, detail = conflicting_warning(
            rng, chart, aliases, train_observed, b, starts[1], warns[1], delta, target_errors
        )
        if crossed is None:
            return {"seed": seed, "unresolved": True, "cycles": cycles, "true_call": False, "wrong_counts": {}}
    else:
        cycles = 0
        detail = describe_crossed(train_observed, observations(crossed, starts[1], warns[1]))
    if diagnostic_only:
        return detail
    a_seed, b_seed = rng.getrandbits(64), rng.getrandbits(64)
    visits = []
    for rows, reserved, seed_for_filler in ((widths[0], train, a_seed), (widths[1], target, b_seed),
                                            (widths[1], crossed, b_seed)):
        values = fill(sum(rows), reserved, seed_for_filler)
        reconstructed = physical_visits(chartless_row_render(rows, values))
        assert tuple(values) == tuple(visit.glyph for visit in reconstructed)
        visits.append(reconstructed)
    scores = []
    for last in visits[1:]:
        reconstructed = dict(zip(names, (visits[0], last)))
        sequences = glyph_sequences(reconstructed)
        result, _, _ = menu(sequences, sequences)
        scores.append(result)
    coords = ("E1", "W1", *(p - 1 for p in (starts[0], warns[0], starts[1], warns[1])), delta)
    required = 4 if damaged else 0
    alternate = None
    if cross_known and scores[1]:
        assert all(call[:-1] != coords for call in scores[1])
        alternate = min(scores[1], key=lambda call: (call[-1], call))
    return {
        "seed": seed, "positive_coordinates": coords, "cap": required,
        "true_call": any(call == coords + (required,) for call in scores[0]),
        "positive_counts": Counter(row[-1] for row in scores[0]),
        "wrong_counts": Counter(row[-1] for row in scores[1]),
        "cycles": cycles, "planted_wrong_diagnostic": detail,
        "first_wrong_alternate_placement": alternate,
    }


def main():
    start = time.monotonic()
    rng = random.Random(SEED)
    for _ in range(128):
        tiny_control(rng.getrandbits(64))
    physical = glyph_sequences(read_eyes())
    sequences = glyph_sequences(csv_panels())
    assert sequences == physical
    controls = [control(rng.getrandbits(64), i % 2 == 1) for i in range(24)]
    hits, local, audit = menu(sequences, physical)
    result = {
        "seed": SEED, "tiny_exhaustions": 128, "controls": controls,
        "positive_calls": sum(c["true_call"] for c in controls),
        "wrong_calls": sum(bool(c["wrong_counts"]) for c in controls),
        "eye_calls": hits, "eye_local": local, "eye_pairs": audit, "seconds": time.monotonic() - start,
    }
    out = ROOT / "results/work/W448/HOMOPHONES.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print({k: result[k] for k in ("positive_calls", "wrong_calls", "eye_calls", "eye_local", "eye_pairs", "seconds")})


def crossed_controls():
    started = time.monotonic()
    initial = random.Random(SEED)
    for _ in range(128):
        initial.getrandbits(64)
    original = control(initial.getrandbits(64), False, diagnostic_only=True)
    rng = random.Random(CROSSED_SEED)
    controls = [control(rng.getrandbits(64), i % 2 == 1, cross_known=True) for i in range(24)]
    receipt = {"seed": CROSSED_SEED, "first_original_wrong_at_planted_coordinates": original, "controls": controls,
               "positive_calls": sum(c["true_call"] for c in controls),
               "wrong_calls": sum(bool(c["wrong_counts"]) for c in controls),
               "unresolved": sum(c.get("unresolved", False) for c in controls),
               "seconds": time.monotonic() - started}
    out = ROOT / "results/work/W448/CROSSED_ALIASES.json"
    out.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print({k: v for k, v in receipt.items() if k != "controls"})


if __name__ == "__main__":
    if sys.argv[1:] == ["--crossed-controls"]:
        crossed_controls()
    else:
        assert not sys.argv[1:]
        main()
