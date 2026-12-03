"""Certify how many fixed cells would need changing before an injection is possible."""

import json
import random
import time
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations

from bookends import LENGTHS, NAMES, OUT, WIDTH, sha, utc, write_json


SEED = 120043
COMPONENT_CAP = 24


def conflict_edges(tokens, glyphs):
    return tuple((left, right) for left, right in combinations(range(len(tokens)), 2)
                 if (tokens[left] == tokens[right]) != (glyphs[left] == glyphs[right]))


def component_matching(component, adjacency):
    vertices = sorted(component)
    bit = {vertex: 1 << index for index, vertex in enumerate(vertices)}
    masks = [sum(bit[other] for other in adjacency[vertex]) for vertex in vertices]

    @lru_cache(maxsize=None)
    def search(active):
        if not active:
            return ()
        first = active & -active
        index = first.bit_length() - 1
        rest = active ^ first
        best = search(rest)
        available = masks[index] & rest
        while available:
            mate = available & -available
            child = search(rest ^ mate)
            if len(child) + 1 > len(best):
                best = ((vertices[index], vertices[mate.bit_length() - 1]),) + child
            available ^= mate
        return best

    return search((1 << len(vertices)) - 1)


def matching(edges):
    adjacency = defaultdict(set)
    for left, right in edges:
        adjacency[left].add(right)
        adjacency[right].add(left)
    remaining = set(adjacency)
    chosen = []
    sizes = []
    while remaining:
        component = {min(remaining)}
        stack = list(component)
        while stack:
            new = adjacency[stack.pop()] - component
            component.update(new)
            stack.extend(new)
        remaining.difference_update(component)
        sizes.append(len(component))
        if len(component) <= COMPONENT_CAP:
            chosen.extend(component_matching(component, adjacency))
        else:
            free = component.copy()
            for left, right in edges:
                if left in free and right in free:
                    chosen.append((left, right))
                    free.difference_update((left, right))
    return tuple(sorted(chosen)), max(sizes, default=0)


def brute_matching_size(edges):
    for size in range(len(edges), -1, -1):
        for selected in combinations(edges, size):
            if len({vertex for edge in selected for vertex in edge}) == 2 * size:
                return size
    raise AssertionError("the empty matching is legal")


def verify_witness(chosen, tokens, glyphs):
    seen = set()
    for left, right in chosen:
        if left in seen or right in seen or not 0 <= left < right < len(tokens):
            raise ValueError("correction witness reuses a position or goes out of range")
        if tokens[left] == tokens[right]:
            valid = glyphs[left] != glyphs[right]
        else:
            valid = glyphs[left] == glyphs[right]
        if not valid:
            raise ValueError("correction witness does not contradict injection")
        seen.update((left, right))


def tiny_controls():
    checked = 0
    for size in range(1, 6):
        complete = tuple(combinations(range(size), 2))
        for edge_count in range(len(complete) + 1):
            for edges in combinations(complete, edge_count):
                chosen, _ = matching(edges)
                if (len(chosen) != brute_matching_size(edges) or not set(chosen) <= set(edges)
                        or len({vertex for edge in chosen for vertex in edge}) != 2 * len(chosen)):
                    raise ValueError(f"matching differs on the tiny graph {edges}")
                checked += 1
    return checked


def synthetic_controls(tokens):
    rng = random.Random(SEED)
    counts = Counter(tokens)
    vocabulary = tuple(counts)
    singletons = [index for index, token in enumerate(tokens) if counts[token] == 1]
    report = {}
    for error_count in range(9):
        targeted = []
        random_draws = []
        for _ in range(8):
            chart = dict(zip(vocabulary, rng.sample(range(83), len(vocabulary))))
            glyphs = [chart[token] for token in tokens]
            cells = rng.sample(singletons, 2 * error_count)
            for left, right in zip(cells[::2], cells[1::2]):
                glyphs[left] = glyphs[right]
            chosen, _ = matching(conflict_edges(tokens, glyphs))
            verify_witness(chosen, tokens, glyphs)
            if len(chosen) != error_count:
                raise ValueError("targeted corruption control has an incorrect bound")
            targeted.append(len(chosen))
        for _ in range(16 if error_count else 0):
            chart = dict(zip(vocabulary, rng.sample(range(83), len(vocabulary))))
            glyphs = [chart[token] for token in tokens]
            for index in rng.sample(range(len(glyphs)), error_count):
                label = rng.randrange(82)
                glyphs[index] = label + (label >= glyphs[index])
            chosen, _ = matching(conflict_edges(tokens, glyphs))
            verify_witness(chosen, tokens, glyphs)
            if len(chosen) > error_count:
                raise ValueError("correction bound exceeds the number of substituted cells")
            random_draws.append(len(chosen))
        report[error_count] = {"targeted": targeted, "random": random_draws}
    return report


def position_record(index, tokens, glyphs, body_length):
    body_index = index if index < WIDTH else body_length - 2 * WIDTH + index
    return {"raw_index": body_index + 1, "syllable": tokens[index], "glyph": glyphs[index]}


def run():
    started = time.perf_counter()
    menu_path = OUT / "frozen_menu.json"
    menu = json.loads(menu_path.read_text(encoding="utf-8"))
    tokens = tuple(token for span in menu["target"] for line in span["syllables"] for token in line)
    graphs_checked = tiny_controls()
    practice = synthetic_controls(tokens)
    eye_path = OUT / "eye_screen.json"
    eye = json.loads(eye_path.read_text(encoding="utf-8"))
    if eye["frozen_menu_sha256"] != sha(menu_path) or eye["bodies"] != list(NAMES):
        raise ValueError("fixed endpoint receipt differs")

    bounds = {}
    for name, length in zip(NAMES, LENGTHS):
        glyphs = eye["target_glyphs"][name]
        edges = conflict_edges(tokens, glyphs)
        chosen, biggest = matching(edges)
        verify_witness(chosen, tokens, glyphs)
        bounds[name] = {"minimum_corrections_lower_bound": len(chosen), "conflicting_pairs": len(edges),
                        "biggest_component": biggest, "matching_exact": biggest <= COMPONENT_CAP,
                        "witnesses": [[position_record(index, tokens, glyphs, length) for index in pair]
                                      for pair in chosen]}
    payload = {"utc": utc(), "eye_screen_sha256": sha(eye_path), "seed": SEED,
               "tiny_graphs_checked": graphs_checked, "practice": practice, "eye_bounds": bounds}
    payload["elapsed_seconds"] = time.perf_counter() - started
    write_json("error_bound.json", payload)
    print(json.dumps({"utc": payload["utc"], "tiny_graphs_checked": graphs_checked,
                      "eye_bounds": {name: {key: value for key, value in data.items() if key != "witnesses"}
                                     for name, data in bounds.items()},
                      "elapsed_seconds": payload["elapsed_seconds"]}))


if __name__ == "__main__":
    run()
