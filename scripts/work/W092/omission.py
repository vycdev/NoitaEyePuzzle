"""Classify the synthetic one-omission timings by exact reader constraints."""

import json
import random
from itertools import product
from time import perf_counter, process_time

from hold_model import (
    GAPS, SHARED_OUTPUT, SHARED_SOURCE, TARGET, canonical, first_occurrence_after_omission,
    observed, pairwise_after_omission, pairwise_match, partitions, physical_outputs, replay,
    rewind, starts, traced_outputs,
)
from screen import RESULTS, record

ROOT_LIMIT = 50_000
CPU_LIMIT = 240
SIZES = range(2, 83)


class Capped(Exception):
    pass


def next_use(values):
    future = {}
    next_index = []
    for index in reversed(range(len(values))):
        value = values[index]
        next_index.append(future.get(value, len(values)))
        future[value] = index
    return tuple(reversed(next_index))


def return_relations(source, target, *, shared=False):
    """Constrain R(later) - R(released) by the card path after first release."""
    equalities = []
    inequalities = []
    releases = range(1, len(source) + 1) if shared else next_use(source)
    for release, finish in zip(releases, next_use(target)):
        if finish < len(target):
            if finish <= release:
                return None
            equalities.append((source[release], source[finish], finish - release))
        for earlier in range(release + 1, finish):
            inequalities.append((source[release], source[earlier], earlier - release))
    return equalities, inequalities


def reduce_relations(letters, equalities, inequalities):
    """Assign integer offsets; leave cycle closure and inequalities to the modulus."""
    edges = [[] for _ in range(letters)]
    for left, right, step in equalities:
        edges[left].append((right, step))
        edges[right].append((left, -step))
    offsets = [None] * letters
    components = [None] * letters
    residuals = set()
    roots = 0
    for root in range(letters):
        if offsets[root] is not None:
            continue
        offsets[root] = 0
        components[root] = roots
        queue = [root]
        for left in queue:
            for right, step in edges[left]:
                required = offsets[left] + step
                if offsets[right] is None:
                    offsets[right] = required
                    components[right] = roots
                    queue.append(right)
                elif required != offsets[right]:
                    residuals.add(abs(required - offsets[right]))
        roots += 1
    local_forbidden = set()
    external = set()
    for left, right, step in inequalities:
        a, b = components[left], components[right]
        delta = step + offsets[left] - offsets[right]
        if a == b:
            local_forbidden.add(abs(delta))
        elif a < b:
            external.add((a, b, delta))
        else:
            external.add((b, a, -delta))
    return components, offsets, roots, sorted(residuals), sorted(local_forbidden), sorted(external)


def assign_readers(size, reduced, deadline):
    components, offsets, roots, residuals, local_forbidden, external = reduced
    if any(value % size for value in residuals):
        return None, 0
    if any(value % size == 0 for value in local_forbidden):
        return None, 0

    depends = [set() for _ in range(roots)]
    for left, right, delta in external:
        # If left has coordinate l, right may not have coordinate l + delta.
        depends[right].add((left, delta % size))
        depends[left].add((right, -delta % size))
    order = sorted(range(roots), key=lambda root: (-len(depends[root]), root))
    values = [None] * roots
    values[order[0]] = 0  # Rotating all reader sites preserves every relation.
    attempts = 0

    def search(depth):
        nonlocal attempts
        if depth == len(order):
            return True
        root = order[depth]
        forbidden = {(values[other] + delta) % size for other, delta in depends[root]
                     if values[other] is not None}
        for value in range(size):
            attempts += 1
            if attempts > ROOT_LIMIT or (attempts % 256 == 0 and process_time() >= deadline):
                raise Capped
            if value in forbidden:
                continue
            values[root] = value
            if search(depth + 1):
                return True
            values[root] = None
        return False

    if not search(1):
        return None, attempts
    return tuple((values[component] + offset) % size
                 for component, offset in zip(components, offsets)), attempts


def target_menu():
    yield None, None, TARGET
    for gap, hidden in product(GAPS, range(4)):
        yield gap, hidden, TARGET[:gap] + (hidden,) + TARGET[gap:]


def classify():
    deadline = process_time() + CPU_LIMIT
    source_words = {
        width: sorted(partitions(width), key=lambda word: (max(word), word))
        for width in (7, 8)
    }
    menu = []
    for gap, hidden, target in target_menu():
        candidates = []
        for source in source_words[len(target)]:
            relations = return_relations(source, target)
            if relations is not None:
                candidates.append((source, reduce_relations(max(source) + 1, *relations)))
        rows = {}
        max_attempts = 0
        for size in SIZES:
            unknown_minimum = None
            witness = None
            for source, reduced in candidates:
                alphabet = max(source) + 1
                if process_time() >= deadline:
                    unknown_minimum = min(alphabet, unknown_minimum or alphabet)
                    break
                try:
                    readers, attempts = assign_readers(size, reduced, deadline)
                except Capped:
                    unknown_minimum = min(alphabet, unknown_minimum or alphabet)
                    continue
                max_attempts = max(max_attempts, attempts)
                if readers is None:
                    continue
                holders = tuple(range(size, size + alphabet))
                trace = physical_outputs(size, readers, holders, source)
                assert trace == traced_outputs(size, readers, holders, source)
                assert canonical(trace) == canonical(target), (size, target, source, readers, trace)
                witness = dict(alphabet=alphabet, readers=readers, source=source, output=trace)
                break
            rows[size] = dict(witness=witness, unknown_minimum=unknown_minimum)
        menu.append(dict(gap=gap, hidden=hidden, target=target,
                         partitions=len(source_words[len(target)]),
                         first_release_survivors=len(candidates),
                         max_root_attempts=max_attempts, rings=rows))
    return menu


def compare_tiny(menu, preflight):
    checked = 0
    for tiny in preflight["tiny_grid"]:
        size = tiny["ring_size"]
        alphabet = tiny["alphabet_size"]
        for item in menu:
            row = item["rings"][size]
            assert row["unknown_minimum"] is None
            listed = row["witness"] is not None and row["witness"]["alphabet"] <= alphabet
            gap, hidden = item["gap"], item["hidden"]
            counted = tiny["exact_hits"] if gap is None else tiny["gap_hits"][gap - 1][hidden]
            assert listed == bool(counted), (tiny, item)
            checked += 1
    return checked


def shared_lifts(fixtures):
    size = 82
    original_lifts = []
    for second_reader in range(size):
        readers = (0, second_reader)
        output = physical_outputs(size, readers, (size, size), SHARED_SOURCE)
        assert output == traced_outputs(size, readers, (size, size), SHARED_SOURCE)
        if canonical(output) == canonical(SHARED_OUTPUT):
            original_lifts.append(readers)

    # Satisfy all consecutive returns in the original eight-step partition.
    readers = (20, 0, 10, 11, 3, 13, 5, 6)
    holders = (size,) * len(readers)
    prefix_step, source = (0,), tuple(range(1, 8))
    rng = random.Random(92082)
    positives = []
    for fixture in fixtures:
        start = fixture["start"]
        local_initial = rng.sample(range(83), k=83)
        trace, _ = replay(size, readers, holders, prefix_step + source, local_initial)
        assert canonical(trace) == canonical(SHARED_OUTPUT)
        _, local_entry = replay(size, readers, holders, prefix_step, local_initial)
        before = tuple(rng.randrange(len(readers)) for _ in range(start))
        after = tuple(rng.randrange(len(readers))
                      for _ in range(fixture["length"] - start - len(TARGET)))
        full_initial = rewind(size, readers, holders, before, local_entry)
        full_source = before + source + after
        assert replay(size, readers, holders, before, full_initial)[1] == local_entry
        full_output, _ = replay(size, readers, holders, full_source, full_initial)
        assert full_output[start:start + len(TARGET)] == trace[1:]
        assert start in starts(full_output, pairwise_match)
        positives.append(dict(
            id=fixture["id"], start=start, local_initial=local_initial, local_trace=trace,
            full_initial=full_initial, full_source=full_source, full_output=full_output,
        ))
    return dict(original_reader_offsets=size, original_lifts=original_lifts,
                lift_readers=readers, lift_seed=92082, positives=positives)


def relabel_deck(witness, gap, labels, size, alphabet):
    matched_slots = observed(tuple(witness["output"]), gap)
    occupied = dict(zip(matched_slots, labels))
    free = iter(sorted(set(range(size + alphabet)) - set(occupied.values())))
    return tuple(occupied[slot] if slot in occupied else next(free)
                 for slot in range(size + alphabet))


def fixture_omissions(menu, fixtures):
    records = []
    for fixture in fixtures:
        size, alphabet = fixture["private_size"], fixture["private_alphabet"]
        for gap in GAPS:
            classes = []
            for item in menu:
                if item["gap"] != gap:
                    continue
                candidate = item["rings"][size]["witness"]
                if candidate is None or candidate["alphabet"] > alphabet:
                    continue
                readers = candidate["readers"] + (0,) * (alphabet - len(candidate["readers"]))
                holders = tuple(range(size, 83))
                source = candidate["source"]
                labels = tuple(fixture["shared_labels"])
                initial = relabel_deck(candidate, gap, labels, size, alphabet)
                trace, _ = replay(size, readers, holders, source, initial)
                assert observed(trace, gap) == labels
                assert first_occurrence_after_omission(trace, gap) and pairwise_after_omission(trace, gap)
                classes.append(dict(hidden=item["hidden"], emitted_hidden=trace[gap], trace=trace))
            records.append(dict(fixture=fixture["id"], size=size, gap=gap, classes=classes))
    return records


def main():
    begin = perf_counter()
    preflight = json.loads((RESULTS / "preflight.json").read_text(encoding="utf-8"))
    fixtures = preflight["fixtures"]
    lifts = shared_lifts(fixtures)
    menu = classify()
    comparison = compare_tiny(menu, preflight)
    omission_replays = fixture_omissions(menu, fixtures)
    receipt = dict(
        settings=dict(ring_range=[min(SIZES), max(SIZES)], root_trial_cap=ROOT_LIMIT,
                      cpu_seconds_cap=CPU_LIMIT),
        shared=lifts, tiny_comparisons=comparison, menu=menu,
        literal_fixture_omissions=omission_replays, seconds=perf_counter() - begin,
    )
    record("omission.json", receipt)
    print(json.dumps(dict(
        original_shared_lifts=lifts["original_lifts"], shared_83_card=len(lifts["positives"]),
        tiny_comparisons=comparison, fixture_replays=sum(len(row["classes"]) for row in omission_replays),
        seconds=receipt["seconds"],
        unknown=sum(row["unknown_minimum"] is not None for item in menu for row in item["rings"].values()),
        representative={
            size: [(item["gap"], item["hidden"], item["rings"][size]["witness"]["alphabet"])
                   for item in menu if item["rings"][size]["witness"] is not None]
            for size in (2, 3, 4, 53, 56, 82)
        },
    )))


if __name__ == "__main__":
    main()
