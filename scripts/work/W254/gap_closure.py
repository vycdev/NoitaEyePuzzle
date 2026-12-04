"""Use exact two-point word identities to fill one missing arrow at a time."""

import itertools
import json
import time
from collections import deque

from multipliers import undo
from orbits import parse_maps, scan as triple_scan
from study import CAP, MENUS, OUTPUT, read_archived, save, signed_maps


def reduced(word):
    remaining = []
    for letter in word:
        if remaining and remaining[-1] ^ 1 == letter:
            remaining.pop()
        else:
            remaining.append(letter)
    return tuple(remaining)


def identity_words(alphabet, maps, deadline):
    signed = signed_maps(maps)
    paths = {}
    relators = {}
    edges = 0
    for root in itertools.permutations(range(alphabet), 2):
        if root in paths:
            continue
        paths[root] = ()
        queue = deque([root])
        while queue:
            pair = queue.popleft()
            x, y = pair
            for letter, arrows in signed.items():
                if x not in arrows or y not in arrows:
                    continue
                edges += 1
                if edges % 256 == 0 and time.process_time() >= deadline:
                    raise TimeoutError
                target = (arrows[x], arrows[y])
                proposed = (*paths[pair], letter)
                if target not in paths:
                    paths[target] = proposed
                    queue.append(target)
                else:
                    word = reduced((*proposed, *undo(paths[target])))
                    if word:
                        canonical = min(word, undo(word))
                        relators.setdefault(canonical, root)
    return dict(sorted(relators.items()))


def trace_step(signed, start, word):
    label = start
    for position, letter in enumerate(word):
        image = signed[letter].get(label)
        if image is None:
            return position, label
        label = image
    return len(word), label


def closure(alphabet, maps, relators, deadline, reverse_order=False):
    signed = signed_maps({i: dict(arrows) for i, arrows in maps.items()})
    trace = []
    entries = list(relators)
    labels = range(alphabet)
    if reverse_order:
        entries.reverse()
        labels = reversed(labels)
    labels = tuple(labels)
    passes = 0
    while True:
        passes += 1
        before = len(trace)
        for word in entries:
            if time.process_time() >= deadline:
                raise TimeoutError
            for start in labels:
                position, source = trace_step(signed, start, word)
                if position == len(word):
                    if source != start:
                        conflict = {"kind": "moved", "word": word, "start": start, "end": source}
                        return signed, trace, conflict, passes
                    continue

                suffix = undo(word[position + 1:])
                steps, target = trace_step(signed, start, suffix)
                if steps != len(suffix):
                    continue
                letter = word[position]
                event = {
                    "word": word, "start": start, "gap": position, "letter": letter,
                    "source": source, "target": target,
                }
                old_source = signed[letter ^ 1].get(target)
                if old_source is not None:
                    conflict = {"kind": "range_conflict", "present_source": old_source, **event}
                    return signed, trace, conflict, passes
                signed[letter][source] = target
                signed[letter ^ 1][target] = source
                trace.append(event)
        if len(trace) == before:
            return signed, trace, None, passes


def independent_trace(maps, relators, trace, conflict):
    """Replay using the original forward maps and inverse scans, without the solver."""
    forward = {i: dict(arrows) for i, arrows in maps.items()}

    def walk(label, word, arrows):
        for i in word:
            if i % 2:
                label = next((x for x, y in arrows[i // 2].items() if y == label), None)
            else:
                label = arrows[i // 2].get(label)
            if label is None:
                return None
        return label

    for word, anchors in relators.items():
        assert anchors[0] != anchors[1] and word and len(reduced(word)) == len(word)
        assert all(walk(label, word, maps) == label for label in anchors)

    def infer(event):
        word = event["word"]
        start = event["start"]
        gap = event["gap"]
        assert word in relators and word[gap] == event["letter"]
        left = walk(start, word[:gap], forward)
        right = walk(start, undo(word[gap + 1:]), forward)
        assert left is not None and right is not None
        assert (left, right) == (event["source"], event["target"])
        assert walk(left, word[gap:gap + 1], forward) is None
        return left, right

    for event in trace:
        left, right = infer(event)
        letter = event["letter"]
        assert walk(right, (letter ^ 1,), forward) is None
        if letter % 2:
            forward[letter // 2][right] = left
        else:
            forward[letter // 2][left] = right

    if conflict is not None:
        assert conflict["word"] in relators
        if conflict["kind"] == "moved":
            endpoint = walk(conflict["start"], conflict["word"], forward)
            assert endpoint == conflict["end"] and endpoint != conflict["start"]
        else:
            assert conflict["kind"] == "range_conflict"
            left, right = infer(conflict)
            present = walk(right, (conflict["letter"] ^ 1,), forward)
            assert present == conflict["present_source"] and present != left
    return signed_maps(forward)


def scan(alphabet, maps, replay=True):
    start = time.process_time()
    deadline = start + CAP
    try:
        relators = identity_words(alphabet, maps, deadline)
        saturated, trace, conflict, passes = closure(alphabet, maps, relators, deadline)
        assert independent_trace(maps, relators, trace, conflict) == saturated
        if replay:
            other, other_trace, other_conflict, _ = closure(
                alphabet, maps, relators, deadline, reverse_order=True,
            )
            assert bool(conflict) == bool(other_conflict)
            assert independent_trace(maps, relators, other_trace, other_conflict) == other
            if conflict is None:
                assert saturated == other
        if time.process_time() >= deadline:
            raise TimeoutError
    except TimeoutError:
        return {"complete": False, "cpu_seconds": time.process_time() - start}, None
    return {
        "complete": True, "cpu_seconds": time.process_time() - start,
        "relators": [{"word": word, "fixed_labels": pair} for word, pair in relators.items()],
        "passes": passes, "deduced_arrows": len(trace), "trace": trace, "conflict": conflict,
        "reverse_order_replay": replay,
    }, saturated


def chain_control():
    clean = {0: {0: 1, 2: 3, 10: 11}, 1: {0: 1, 2: 3, 4: 5, 6: 7}, 2: {4: 5, 6: 7, 10: 11}}
    mutant = {i: dict(arrows) for i, arrows in clean.items()}
    mutant[2][10] = 12
    triple, _ = triple_scan(83, mutant)
    assert triple["complete"] and triple["witness"] is None
    allowed, _ = scan(83, clean)
    rejected, _ = scan(83, mutant)
    assert allowed["complete"] and allowed["deduced_arrows"] > 0 and allowed["conflict"] is None
    assert rejected["complete"] and rejected["deduced_arrows"] > 0 and rejected["conflict"] is not None
    return {"clean": allowed, "mutant": rejected, "mutant_triple_check": triple}


def main():
    qualification = json.loads((OUTPUT / "controls.json").read_text())
    assert qualification["qualified"]
    chain = chain_control()
    plants = []
    for case in qualification["plants"]:
        coordinate = {label: value for value, label in enumerate(case["naming"])}
        clean, saturated = scan(83, parse_maps(case["clean"]), replay=False)
        mutant, _ = scan(83, parse_maps(case["mutant"]), replay=False)
        assert clean["complete"] and clean["conflict"] is None
        assert mutant["complete"] and mutant["conflict"] is not None
        for i, (a, b) in enumerate(case["coefficients"]):
            assert all(coordinate[y] == (a * coordinate[x] + b) % 83
                       for x, y in saturated[2 * i].items())
        plants.append({"menu": case["menu"], "case": case["case"], "clean": clean, "mutant": mutant})

    maps = read_archived()
    results = {}
    for menu in ("W1-E2", "A-E"):
        ids = MENUS[menu]
        result, _ = scan(83, {i: maps[i] for i in ids})
        results[menu] = {"ids": ids, "result": result}
    save("gap_closure.json", {"results": results, "plants": plants, "chain": chain, "cpu_cap": CAP})


if __name__ == "__main__":
    main()
