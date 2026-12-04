"""W247's prospectively fixed within-body border screen."""

import argparse
import base64
import json
import re
import sys
from collections import Counter
from math import comb, prod
from pathlib import Path
from random import Random
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from work.W048.compare_windows import LENGTHS, read_eye_bodies, repeat_free, synthetic_body

ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
OUT = ROOT / "results/work/W247"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
WIDTHS = range(12, 35)
HOLD = 24
SHUFFLE = 34
CAP = 10_000
DRAWS = 399
PLANT_SEED = 24701
NULL_SEED = 24702
PLANT_WIDTHS = (
    (12, 16, 21), (12, 14, 16), (12, 16, 21),
    (12, 19, 26, 34), (12, 19, 26, 34), (12, 19, 26, 34),
    (), (), (12, 13, 13),
)
MULTIPLICITIES = ((3, 2), (2, 2, 2), (3, 2, 2), (4, 2, 2), (2, 2, 2, 2, 2))


class CapReached(RuntimeError):
    pass


def write_json(path, data):
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")


def load_atlas():
    rows = {}
    for line in ATLAS.read_text(encoding="utf-8").splitlines():
        match = re.match(r"\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) \|", line)
        if match:
            name, left, a, b, right, c, d = match.groups()
            assert name not in rows
            rows[name] = [(left, int(a), int(b)), (right, int(c), int(d))]
    assert list(rows) == [f"P{i:02}" for i in range(1, 19)]
    return rows


def geometry(atlas):
    masks = [set() for _ in PANELS]
    for pair in atlas.values():
        for name, start, stop in pair:
            index = PANELS.index(name)
            assert 0 <= start < stop <= LENGTHS[index]
            masks[index].update(range(start, stop))
    assert sum(map(len, masks)) == 363

    widths, slices = [], []
    for length, mask in zip(LENGTHS, masks):
        assert 2 * max(WIDTHS) <= length
        widths.append([width for width in WIDTHS if mask.isdisjoint(range(length - width, length))])
        fixed = [-1, *sorted(mask | set(range(HOLD))), length]
        slices.append([(max(left + 1, right - SHUFFLE), right) for left, right in zip(fixed, fixed[1:])
                       if left + 1 < right])
    return masks, widths, slices


def signature(values):
    names = {}
    return tuple(names.setdefault(value, len(names)) for value in values)


def repeats(pattern):
    counts = Counter(pattern)
    return len(pattern) - len(counts), sum(count >= 2 for count in counts.values())


def qualifies(repeat_counts):
    links, repeated_labels = repeat_counts
    return links >= 3 and repeated_labels >= 2


def profile(body, widths, tail_trim=0):
    stop = len(body) - tail_trim
    rows = []
    for width in widths:
        left = signature(body[:width])
        right = signature(body[stop - width:stop])
        count = repeats(left)
        exact = left == right
        rows.append(dict(width=width, head_repeats=count, tail_repeats=repeats(right),
                         exact=exact, qualifies=exact and qualifies(count)))
    return rows


def packet_score(profiles):
    longest = [max((entry["width"] for entry in series if entry["qualifies"]), default=0)
               for series in profiles]
    return [sum(width > 0 for width in longest), sum(longest)], longest


def shuffle_block(rng, body, start, stop):
    cutoff = len(body) - SHUFFLE
    split = min(max(cutoff, start), stop)
    left, right = body[start:split], body[split:stop]
    before = body[start - 1:start]
    after = body[stop:stop + 1]
    for proposals in range(1, CAP + 1):
        rng.shuffle(left)
        rng.shuffle(right)
        trial = left + right
        if repeat_free(before + trial + after):
            return trial, proposals
    raise CapReached(f"Mutable slice [{start},{stop}) exhausted {CAP} proposals")


def null_packets(bodies, slices, rng):
    for draw in range(DRAWS):
        surrogate, attempts, moves = [], [], bytearray()
        for name, body, spans in zip(PANELS, bodies, slices):
            changed = body.copy()
            run_attempts = []
            for start, stop in spans:
                try:
                    trial, proposals = shuffle_block(rng, body, start, stop)
                except CapReached as error:
                    raise CapReached(f"Draw {draw + 1}, {name}. {error}") from error
                changed[start:stop] = trial
                run_attempts.append(proposals)
                moves.extend(trial)
            assert repeat_free(changed)
            surrogate.append(changed)
            attempts.append(run_attempts)
        yield surrogate, attempts, base64.b64encode(moves).decode("ascii")


def pair_links(values):
    first_positions = {}
    links = set()
    for index, value in enumerate(values):
        positions = first_positions.setdefault(value, [])
        links.update((earlier, index) for earlier in positions)
        positions.append(index)
    return links


def plant_case(rng, length, width, counts):
    counts = (*counts, *([1] * (width - sum(counts))))
    labels = rng.sample(range(83), len(counts))
    head = [value for value, count in zip(labels, counts) for _ in range(count)]
    for head_proposals in range(1, CAP + 1):
        rng.shuffle(head)
        if repeat_free(head):
            break
    else:
        raise CapReached("No legal synthetic head")
    stem = head.copy()
    for _ in range(length - 2 * width):
        value = rng.randrange(82)
        stem.append(value + int(value >= stem[-1]))
    for chart_proposals in range(1, CAP + 1):
        chart = dict(zip(labels, rng.sample(range(83), len(labels))))
        ending = [chart[value] for value in head]
        if ending != head and stem[-1] != ending[0]:
            break
    else:
        raise CapReached("No legal planted chart")
    moved = ending.copy()
    target_links = pair_links(ending)
    for control_proposals in range(1, CAP + 1):
        rng.shuffle(moved)
        if repeat_free([stem[-1], *moved]) and target_links.isdisjoint(pair_links(moved)):
            break
    else:
        raise CapReached("No legal moved-link control")
    return stem, ending, moved, sorted(chart.items()), [head_proposals, chart_proposals, control_proposals]


def plants(widths):
    rng = Random(PLANT_SEED)
    cases = []
    for name, length, schedule, menu in zip(PANELS, LENGTHS, PLANT_WIDTHS, widths):
        for width in schedule:
            assert width in menu
            counts = MULTIPLICITIES[len(cases) % len(MULTIPLICITIES)]
            stem, end, moved, chart, proposals = plant_case(rng, length, width, counts)
            positive = profile(stem + end, menu)
            negative = profile(stem + moved, menu)
            cases.append(dict(panel=name, width=width, stem=stem, ending=end, moved_ending=moved,
                              chart=chart, proposals=proposals,
                              detections=[row["width"] for row in positive if row["qualifies"]],
                              false_detections=[row["width"] for row in negative if row["qualifies"]]))
    assert len(cases) == 24
    hits = sum(case["width"] in case["detections"] for case in cases)
    false_hits = sum(bool(case["false_detections"]) for case in cases)
    return dict(seed=PLANT_SEED, positive_detected=hits, matched_detected=false_hits,
                passed=hits >= 18 and false_hits <= 2, cases=cases)


def uniform_probability(width, alphabet):
    stirling = [1]
    for length in range(1, width + 1):
        stirling = [0] + [(stirling[k - 1] + (k * stirling[k] if k < length else 0))
                          for k in range(1, length + 1)]
    all_partitions = rich_partitions = 0
    for kinds in range(1, min(width, alphabet) + 1):
        squared = prod(range(alphabet - kinds + 1, alphabet + 1)) ** 2
        all_partitions += stirling[kinds] * squared
        if width - kinds >= 3:
            rich_partitions += (stirling[kinds] - comb(width, width - kinds + 1)) * squared
    return all_partitions, rich_partitions, alphabet ** (2 * width)


def uniform_reference(widths):
    result = []
    for width in WIDTHS:
        numerator, rich_numerator, denominator = uniform_probability(width, 83)
        eligible = sum(width in menu for menu in widths)
        result.append(dict(width=width, all_probability=numerator / denominator,
                           rich_probability=rich_numerator / denominator,
                           eligible_exposures=eligible,
                           full_menu_rich_expectation=9 * rich_numerator / denominator,
                           eligible_rich_expectation=eligible * rich_numerator / denominator))
    return result


def eye_run(widths, slices):
    bodies = read_eye_bodies()
    observed = [profile(body, menu) for body, menu in zip(bodies, widths)]
    score, longest = packet_score(observed)
    draws = []
    try:
        for surrogate, attempts, moves in null_packets(bodies, slices, Random(NULL_SEED)):
            shuffled = [profile(body, menu) for body, menu in zip(surrogate, widths)]
            null_score, null_longest = packet_score(shuffled)
            draws.append(dict(score=null_score, longest=null_longest, proposals=attempts, moves=moves))
    except CapReached as error:
        return dict(profiles=observed, score=score, longest=longest, nulls=draws, cap=str(error))
    inclusive = sum(draw["score"] >= score for draw in draws)
    return dict(profiles=observed, score=score, longest=longest, nulls=draws, cap=None,
                seed=NULL_SEED, inclusive_count=inclusive, tail=(1 + inclusive) / (DRAWS + 1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plants", "eyes"))
    stage = parser.parse_args().stage
    start = perf_counter()
    atlas = load_atlas()
    masks, widths, slices = geometry(atlas)
    if stage == "plants":
        try:
            result = plants(widths)
        except CapReached as error:
            result = dict(passed=False, cap=str(error))
    else:
        qualification = json.loads((OUT / "plants.json").read_text(encoding="utf-8"))
        if not qualification["passed"]:
            raise RuntimeError("Positive or moved-link qualification failed")
        result = eye_run(widths, slices)
        result.update(atlas=atlas, mask_sizes=list(map(len, masks)), widths=widths, slices=slices,
                      uniform=uniform_reference(widths), panels=PANELS, lengths=LENGTHS)
    result["seconds"] = perf_counter() - start
    write_json(OUT / f"{stage}.json", result)
    print({key: value for key, value in result.items()
           if key in {"positive_detected", "matched_detected", "passed", "cap", "score", "inclusive_count",
                      "tail", "seconds"}})


if __name__ == "__main__":
    main()
