"""Fresh matched sheets and exhaustive small-wheel controls for W110."""

from collections import Counter
from hashlib import sha256
from itertools import accumulate, combinations, permutations, product
from random import Random
import time

from audit import audit_mask, find_embedding, mask_menu, offset_rows
from replay import discordant_clocks, replay_proof, respects_offsets


def seed(arm, case):
    return int.from_bytes(sha256(f'W110/{arm}/{case}'.encode()).digest(), 'big')


def advance(deck, start, actions):
    return tuple(deck[position % len(deck)] for position in accumulate(actions, initial=start))[1:]


def rotate_emit(deck, start, actions):
    """Literal second interpreter: rotate the wheel left and read its front."""
    face = deck[start:] + deck[:start]
    output = []
    for action in actions:
        face = face[action:] + face[:action]
        output.append(face[0])
    return tuple(output)


def extract(messages, layout):
    return tuple(tuple(messages[name][start:start + len(family['pattern'])]
                       for name, start in family['locations'])
                 for family in layout)


def difference_profile(baseline, changed, wheel, modulus):
    return tuple((wheel[altered] - wheel[original]) % modulus
                 for original, altered in zip(baseline, changed))


def generate_sheet(layout, lengths, case, arm):
    design = Random(seed('design', case))
    rng = Random(seed(arm, case))
    modulus = 83
    deck = rng.sample(range(modulus), modulus)
    coordinates = [deck.index(label) for label in range(modulus)]
    kind = 'adjacent' if arm == 'plant' else ('nonlocal' if (case // 3) % 2 == 0 else 'persistent')
    pair = list(combinations(range(len(layout)), 2))[case % 3]
    actions = {message: [rng.randrange(1, modulus) for _ in range(length)]
               for message, length in lengths.items()}
    chosen = {}
    occupied = set()
    for family_index, family in enumerate(layout):
        locations = family['locations']
        classes = [letter if letter != '-' else str(clock)
                   for clock, letter in enumerate(family['pattern'])]
        if family_index in pair:
            clock = design.randrange(2, len(classes) - 2)
            edited = design.randrange(len(locations))
            chosen[family_index] = (edited, clock)
        distinct = list(dict.fromkeys(classes))
        while True:
            slots = dict(zip(distinct, rng.sample(range(modulus), len(distinct))))
            path = [slots[label] for label in classes]
            increments = [(right - left) % modulus for left, right in zip(path, path[1:])]
            # Both contrasts use a genuine action change, including the paired nonlocal arm.
            if family_index not in chosen or len(set(increments[clock - 1:clock + 2])) == 3:
                break
        entries = rng.sample(range(1, modulus), len(locations))
        for (message, start), entry in zip(locations, entries):
            assert start + len(classes) <= lengths[message]
            for relative in range(len(classes)):
                assert (message, start + relative) not in occupied
                occupied.add((message, start + relative))
            actions[message][start:start + len(classes)] = [entry, *increments]
    edited_actions = {name: word.copy() for name, word in actions.items()}
    expected = {name: [0] * len(word) for name, word in actions.items()}
    edits = []
    for family_index, (which, clock) in chosen.items():
        message, start = layout[family_index]['locations'][which]
        index = start + clock
        word = edited_actions[message]
        if kind == 'persistent':
            old = word[index]
            word[index] = rng.choice([action for action in range(1, modulus) if action != old])
            delta = (word[index] - old) % modulus
            for output_clock in range(index, len(word)):
                expected[message][output_clock] = (expected[message][output_clock] + delta) % modulus
        else:
            end = index + (1 if kind == 'adjacent' else 2)
            delta = (word[end] - word[index]) % modulus
            word[index], word[end] = word[end], word[index]
            expected[message][index:end] = [delta] * (end - index)
        assert delta
        edits.append([family_index, which, clock, delta])
    starts = {name: rng.randrange(modulus) for name in actions}
    baseline = {name: advance(deck, starts[name], word) for name, word in actions.items()}
    changed = {name: advance(deck, starts[name], word) for name, word in edited_actions.items()}
    assert all(all(a != b for a, b in zip(values, values[1:])) for values in changed.values())
    for name in actions:
        assert rotate_emit(deck, starts[name], actions[name]) == baseline[name]
        assert rotate_emit(deck, starts[name], edited_actions[name]) == changed[name]
        assert difference_profile(baseline[name], changed[name], coordinates, modulus) == tuple(expected[name])
    baseline_windows = extract(baseline, layout)
    windows = extract(changed, layout)
    assert all(not set().union(*discordant_clocks(family, coordinates, modulus))
               for family in baseline_windows)
    memberships = [set().union(*discordant_clocks(family, coordinates, modulus)) for family in windows]
    for family, which, clock, _ in edits:
        affected = {clock} if kind == 'adjacent' else ({clock, clock + 1} if kind == 'nonlocal'
                    else set(range(clock, len(windows[family][0]))))
        assert memberships[family] == affected
        expected_pairs = tuple(frozenset(affected) if which in (0, i) else frozenset()
                               for i in range(1, len(windows[family])))
        assert discordant_clocks(windows[family], coordinates, modulus) == expected_pairs
    assert not memberships[next(index for index in range(len(layout)) if index not in pair)]
    nominated = tuple((chosen[index][1],) if index in chosen else () for index in range(len(layout)))
    return windows, coordinates, nominated, {'case': case, 'seed': str(seed(arm, case)),
                                               'design_seed': str(seed('design', case)),
                                               'kind': kind, 'edits': edits,
                                               'changed_emissions': sum(value != 0 for diff in expected.values()
                                                                        for value in diff)}


def full_size_calibration(layout, lengths):
    modulus = 83
    menu = tuple(mask_menu([len(family['pattern']) for family in layout]))
    assert len(menu) == 274
    records = []
    for arm in ('plant', 'control'):
        for case in range(12):
            families, wheel, nominated, record = generate_sheet(layout, lengths, case, arm)
            true_masks = []
            relaxed = 0
            terms = 0
            for masks in menu:
                result = audit_mask(families, masks, modulus)
                truth = respects_offsets(families, masks, wheel, modulus)
                if truth:
                    true_masks.append(masks)
                    assert result['proof'] is None
                if result['proof'] is None:
                    relaxed += 1
                else:
                    terms += replay_proof(families, result, modulus)
            if arm == 'plant':
                assert true_masks == [nominated]
            else:
                assert not true_masks
            records.append({**record, 'arm': arm, 'menu': len(menu), 'true_wheel_masks': len(true_masks),
                            'relaxed_masks': relaxed, 'replayed_terms': terms})
    return {'full_size_records': records, 'message_lengths': lengths,
            'emissions_for_baseline_and_edited': 2 * len(records) * sum(lengths.values())}


def tiny_timing():
    counts = {}
    for modulus in (3, 5):
        totals = Counter()
        for wheel in permutations(range(modulus)):
            coordinates = [wheel.index(label) for label in range(modulus)]
            for word in product(range(1, modulus), repeat=4):
                baselines = [rotate_emit(wheel, start, word) for start in range(modulus)]
                assert baselines == [advance(wheel, start, word) for start in range(modulus)]
                changes = []
                for left, right in ((1, 2), (2, 3), (1, 3)):
                    edited = list(word)
                    edited[left], edited[right] = edited[right], edited[left]
                    difference = (word[right] - word[left]) % modulus
                    changes.append(('adjacent' if right == left + 1 else 'nonlocal', edited,
                                    tuple(difference if left <= clock < right else 0 for clock in range(4))))
                for clock, action in product((1, 2), range(1, modulus)):
                    if word[clock] != action:
                        edited = list(word)
                        edited[clock] = action
                        difference = (action - word[clock]) % modulus
                        changes.append(('persistent', edited, (0,) * clock + (difference,) * (4 - clock)))
                for kind, edited, expected in changes:
                    edited_paths = [rotate_emit(wheel, start, edited) for start in range(modulus)]
                    assert edited_paths == [advance(wheel, start, edited) for start in range(modulus)]
                    for reference, altered in product(baselines, edited_paths):
                        profile = difference_profile(reference, altered, coordinates, modulus)
                        assert tuple((shift - profile[0]) % modulus for shift in profile) == expected
                        totals[kind] += 1
        counts[modulus] = dict(totals)
    return counts


def tiny_sheets(independent_profile=None, alternative_solver=None):
    records = []
    for modulus in (5, 7):
        for case in range(12):
            rng = Random(seed(f'tiny-{modulus}', case))
            deck = rng.sample(range(modulus), modulus)
            widths = (4, 5, 6)
            pair = list(combinations(range(3), 2))[case % 3]
            kind = ('adjacent', 'nonlocal', 'persistent', 'random')[case // 3]
            families = []
            for index, width in enumerate(widths):
                word = [rng.randrange(1, modulus) for _ in range(width)]
                # Force distinct first edited increments in each nonrandom contrast.
                word[1:4] = rng.sample(range(1, modulus), 3)
                altered = word.copy()
                if index in pair:
                    if kind == 'adjacent':
                        altered[1], altered[2] = altered[2], altered[1]
                    elif kind == 'nonlocal':
                        altered[1], altered[3] = altered[3], altered[1]
                    elif kind == 'persistent':
                        altered[1] = altered[2]
                windows = tuple(rotate_emit(deck, rng.randrange(modulus), actions)
                                for actions in (word, altered, word))
                if kind == 'random':
                    windows = tuple(tuple(rng.randrange(modulus) for _ in range(width)) for _ in windows)
                families.append(windows)
            menu = tuple(mask_menu(widths))
            oracle = Counter()
            for wheel in permutations(range(modulus)):
                broken = [set().union(*discordant_clocks(windows, wheel, modulus)) for windows in families]
                if any(len(clocks) > 1 for clocks in broken):
                    continue
                for masks in menu:
                    if all(clocks.issubset(removed) for clocks, removed in zip(broken, masks)):
                        oracle[masks] += 1
            totals = Counter()
            for masks in menu:
                result = audit_mask(families, masks, modulus)
                if independent_profile is not None:
                    rank, collisions = independent_profile(families, masks, modulus)
                    assert rank == result['rank']
                    assert bool(collisions) == (result['proof'] is not None)
                status, wheel, _ = find_embedding(offset_rows(families, masks, modulus), modulus,
                                                  time.monotonic() + 10, time.process_time() + 10)
                assert status in ('injective', 'infeasible')
                assert (status == 'injective') == bool(oracle[masks])
                if wheel is not None:
                    assert respects_offsets(families, masks, wheel, modulus)
                if alternative_solver is not None:
                    alternative, aligned_wheel, _ = alternative_solver(
                        families, masks, modulus, time.monotonic() + 10, time.process_time() + 10)
                    assert alternative == status
                    if aligned_wheel is not None:
                        assert respects_offsets(families, masks, aligned_wheel, modulus)
                if result['proof'] is not None:
                    replay_proof(families, result, modulus)
                    assert not oracle[masks]
                    totals['signed_collision'] += 1
                elif not oracle[masks]:
                    totals['linear_only'] += 1
                else:
                    totals['injective'] += 1
            records.append({'modulus': modulus, 'case': case, 'kind': kind, 'masks': len(menu),
                            'literal_wheel_orders': 120 if modulus == 5 else 5040,
                            **dict(totals)})
    return records
