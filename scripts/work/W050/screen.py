"""W050 fixed-chart insertion screen. Run from the repository with Python 3."""

import csv
import hashlib
import io
import json
import random
import re
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, product
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
CSV_PATH = "data/derived/trigrams.csv"
JSON_PATH = "data/derived/messages.json"
ATLAS_PATH = "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
NOTE_PATH = "notes/work/WORK_W050.md"
NAMES = dict(zip(
    ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"),
    ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"),
))
CUT = 24
WIDTH = 5
NULL_COUNT = 399
NULL_SEED = 5000050
CONTROL_COUNT = 64
CONTROL_SEED = 5002137
ATTEMPT_CAP = 10_000


@dataclass(frozen=True)
class Endpoint:
    passage: str
    body: str
    start: int
    end: int
    other_body: str
    other_start: int

    def contains(self, start):
        return self.start <= start and start + WIDTH <= self.end

    def disjoint(self, start):
        return start + WIDTH <= self.start or self.end <= start


def paired_endpoints(passage, first, left_start, second, right_start, size):
    return (
        Endpoint(passage, first, left_start, left_start + size, second, right_start),
        Endpoint(passage, second, right_start, right_start + size, first, left_start),
    )


def motif(window):
    x, a, b, c, right = window
    if x == right and len({a, b, c}) == 3 and x not in (a, c):
        return (a, b, c), x
    return None


def equality_pairs(window):
    return frozenset((i, j) for i, j in combinations(range(len(window)), 2)
                     if window[i] == window[j])


ORDINARY = frozenset({(0, 4)})
MIDDLE_FLANK = frozenset({(0, 2), (0, 4), (2, 4)})


def score(bodies, endpoints):
    hits = []
    diverse_groups = []
    placement_groups = []
    qualified_groups = []
    directions = defaultdict(list)
    for endpoint in endpoints:
        directions[endpoint.body].append(endpoint)

    for body, row in bodies.items():
        by_middle = defaultdict(list)
        for start in range(CUT, len(row) - WIDTH + 1):
            found = motif(row[start:start + WIDTH])
            if found:
                middle, x = found
                by_middle[middle].append((start, x))
        for middle, occurrences in sorted(by_middle.items()):
            b = middle[1]
            flanks = sorted({x for _, x in occurrences})
            supports = []
            has_placement = False
            for start, x in occurrences:
                hit = {"body": body, "start": start, "window": list(row[start:start + WIDTH]),
                       "passages": [], "replays": []}
                hits.append(hit)
                for endpoint in directions[body]:
                    if not endpoint.contains(start):
                        continue
                    hit["passages"].append(endpoint.passage)
                    other_start = endpoint.other_start + start - endpoint.start
                    other_window = bodies[endpoint.other_body][other_start:other_start + WIDTH]
                    other = motif(other_window)
                    replay = None
                    if other and (x == b) == (other[1] == other[0][1]):
                        replay = {"passage": endpoint.passage, "body": endpoint.other_body,
                                  "start": other_start, "window": list(other_window)}
                        hit["replays"].append(replay)
                    outside = [occurrence for occurrence in occurrences
                               if endpoint.disjoint(occurrence[0])]
                    for (left_start, left_x), (right_start, right_x) in combinations(outside, 2):
                        support_flanks = {x, left_x, right_x}
                        if len(support_flanks) == 3 and b in support_flanks:
                            has_placement = True
                            if replay:
                                supports.append({"inside": start, "outside": [left_start, right_start],
                                                 "flanks": [x, left_x, right_x], "replay": replay})
            if len(flanks) >= 3 and b in flanks:
                diverse_groups.append({"body": body, "middle": middle, "flanks": flanks})
            if has_placement:
                placement_groups.append({"body": body, "middle": middle})
            if supports:
                qualified_groups.append({"body": body, "middle": middle, "witnesses": supports})

    return {"statistic": len(qualified_groups), "hits": hits,
            "diverse_groups": diverse_groups, "placement_groups": placement_groups,
            "qualified_groups": qualified_groups}


def audit_score(bodies, endpoints, observed):
    """Reconstruct hit/replay sets and score by enumerating support triples."""
    hit_keys = set()
    replays = set()
    placed = set()
    qualified = set()
    diverse = set()
    for body, row in bodies.items():
        centers = defaultdict(list)
        for start in range(CUT, len(row) - 4):
            window = row[start:start + 5]
            pattern = equality_pairs(window)
            if pattern in (ORDINARY, MIDDLE_FLANK):
                centers[tuple(window[1:4])].append((start, window[0], pattern))
                hit_keys.add((body, start))
                for end in endpoints:
                    if end.body == body and end.start <= start <= end.end - 5:
                        target = end.other_start + start - end.start
                        other_window = bodies[end.other_body][target:target + 5]
                        if equality_pairs(other_window) == pattern:
                            replays.add((body, start, end.passage, end.other_body, target))
        for middle, occurrences in centers.items():
            group = (body, middle)
            for triple in combinations(occurrences, 3):
                flanks = {x for _, x, _ in triple}
                if len(flanks) != 3 or middle[1] not in flanks:
                    continue
                diverse.add(group)
                for inside, _, _ in triple:
                    outside = [start for start, _, _ in triple if start != inside]
                    for end in endpoints:
                        if end.body != body or not end.start <= inside <= end.end - 5:
                            continue
                        if any(start + 5 > end.start and start < end.end for start in outside):
                            continue
                        placed.add(group)
                        target = end.other_start + inside - end.start
                        if (body, inside, end.passage, end.other_body, target) in replays:
                            qualified.add(group)

    assert hit_keys == {(hit["body"], hit["start"]) for hit in observed["hits"]}
    assert replays == {(hit["body"], hit["start"], rep["passage"], rep["body"], rep["start"])
                       for hit in observed["hits"] for rep in hit["replays"]}
    for rows, expected in (("diverse_groups", diverse), ("placement_groups", placed),
                           ("qualified_groups", qualified)):
        assert expected == {(r["body"], r["middle"]) for r in observed[rows]}
    assert len(qualified) == observed["statistic"]


def inspect_score(bodies, endpoints):
    observed = score(bodies, endpoints)
    audit_score(bodies, endpoints, observed)
    return observed


def short_vowel_insertion(word):
    index = next(i for i, char in enumerate(word) if char in "aiouyäöe")
    return word[:index + 1] + "tiv" + word[index:], index


def controls():
    for window in product(range(4), repeat=5):
        assert bool(motif(window)) == (equality_pairs(window) in (ORDINARY, MIDDLE_FLANK))

    source = list(range(20, 92))
    vowels = {"a": 4, "i": 2, "o": 5}
    chart = {**vowels, "t": 1, "v": 3}
    seeds = {24: "talo", 30: "kivi", 38: "koti", 46: "kivi", 63: "koti"}
    for start, word in seeds.items():
        expanded, first_vowel = short_vowel_insertion(word)
        source[start:start + 5] = [chart[char] for char in expanded[first_vowel:first_vowel + 5]]
    companion = list(range(300, 372))
    companion[35:61] = [label + 100 for label in source[36:62]]
    bodies = {"P": source, "Q": companion}
    endpoints = paired_endpoints("plant", "P", 36, "Q", 35, 25)
    overlaps = paired_endpoints("overlap", "P", 37, "Q", 36, 25)
    positive = inspect_score(bodies, endpoints)
    duplicated = inspect_score(bodies, endpoints + overlaps)
    assert positive["statistic"] == duplicated["statistic"] == 1
    assert {w["inside"] for w in positive["qualified_groups"][0]["witnesses"]} == {38, 46}
    assert len(duplicated["qualified_groups"][0]["witnesses"]) == 4
    damaged = list(companion)
    damaged[37] = damaged[41] = 102
    damaged[49] = 104
    corruption = inspect_score({"P": source, "Q": damaged}, endpoints)
    assert corruption["statistic"] == 0

    rng = random.Random(CONTROL_SEED)
    independent_counts = []
    independent_hits = []
    for _ in range(CONTROL_COUNT):
        packet = {body: list(row) for body, row in bodies.items()}
        for body, offsets, shift in (("P", seeds, 0), ("Q", (37, 45), 100)):
            for start in offsets:
                packet[body][start] = rng.choice(tuple(vowels.values())) + shift
                packet[body][start + 4] = rng.choice(tuple(vowels.values())) + shift
        assert all(no_double(row) for row in packet.values())
        checked = inspect_score(packet, endpoints)
        independent_counts.append(checked["statistic"])
        independent_hits.append(len(checked["hits"]))
    return {"exhaustive_width_five_patterns": 4**5,
            "insertion_words_by_start": seeds, "insertion_plant": positive,
            "overlap_plant": duplicated, "companion_corruption": corruption,
            "independent_flank_seed": CONTROL_SEED,
            "independent_flank_counts": independent_counts,
            "independent_flank_hit_histogram": dict(sorted(Counter(independent_hits).items()))}


def no_double(row):
    return all(a != b for a, b in zip(row, row[1:]))


def read_eye_inputs():
    data = {path: (ROOT / path).read_bytes() for path in (CSV_PATH, JSON_PATH, ATLAS_PATH)}
    full_rows = {body: [] for body in NAMES.values()}
    reader = csv.DictReader(io.StringIO(data[CSV_PATH].decode("utf-8-sig"), newline=""))
    for record in reader:
        row = full_rows[NAMES[record["message"]]]
        digits = record["digits_base5"]
        value = int(record["value"])
        assert int(record["index"]) == len(row)
        assert len(digits) == 3 and int(digits, 5) == value
        row.append(value)
    named_messages = json.loads(data[JSON_PATH])["messages"]
    for name, body in NAMES.items():
        assert full_rows[body] == named_messages[name]["values"]
        assert full_rows[body][1] == 66 and no_double(full_rows[body])
    bodies = {body: row[1:] for body, row in full_rows.items()}
    assert sum(map(len, bodies.values())) == 1027
    assert len({label for row in bodies.values() for label in row}) == 83

    pattern = (r"^\| (P\d\d) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) "
               r"\[(\d+),(\d+)\) \| (-?\d+) \| (\d+) \|")
    atlas_rows = re.findall(pattern, data[ATLAS_PATH].decode("utf-8"), flags=re.MULTILINE)
    assert [row[0] for row in atlas_rows] == [f"P{i:02}" for i in range(1, 19)]
    endpoints = []
    for passage, first, s, e, second, t, u, offset, size in atlas_rows:
        s, e, t, u, offset, size = map(int, (s, e, t, u, offset, size))
        assert CUT <= s < e <= len(bodies[first]) and CUT <= t < u <= len(bodies[second])
        assert e - s == u - t == size and t - s == offset
        assert equality_pairs(bodies[first][s:e]) == equality_pairs(bodies[second][t:u])
        endpoints.extend(paired_endpoints(passage, first, s, second, t, size))

    return bodies, endpoints, {p: hashlib.sha256(raw).hexdigest() for p, raw in data.items()}


def shuffled_bodies(bodies, rng):
    packet = {}
    attempt_counts = []
    for body, row in bodies.items():
        suffix = row[CUT:]
        for attempt in range(1, ATTEMPT_CAP + 1):
            rng.shuffle(suffix)
            if row[CUT - 1] != suffix[0] and no_double(suffix):
                break
        else:
            raise RuntimeError(f"UNKNOWN: {body} exhausted {ATTEMPT_CAP} no-double shuffle draws")
        shuffled = row[:CUT] + suffix
        assert len(shuffled) == len(row) and shuffled[:CUT] == row[:CUT]
        assert Counter(suffix) == Counter(row[CUT:]) and no_double(shuffled)
        attempt_counts.append(attempt)
        packet[body] = shuffled
    return packet, attempt_counts


def main():
    started = time.perf_counter()
    note = (ROOT / NOTE_PATH).read_text(encoding="utf-8")
    protocol = note.split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## What was run\n", 1)[0].strip()
    control_receipt = controls()
    controls_done = time.perf_counter()
    bodies, endpoints, hashes = read_eye_inputs()
    eye = inspect_score(bodies, endpoints)
    eye_done = time.perf_counter()

    rng = random.Random(NULL_SEED)
    draws = []
    counts = []
    for _ in range(NULL_COUNT):
        packet, attempts = shuffled_bodies(bodies, rng)
        draws.extend(attempts)
        null = inspect_score(packet, endpoints)
        counts.append([null["statistic"], len(null["hits"]), len(null["diverse_groups"]),
                       len(null["placement_groups"]), sum(bool(h["passages"]) for h in null["hits"]),
                       sum(bool(h["replays"]) for h in null["hits"])])
    exceedances = sum(row[0] >= eye["statistic"] for row in counts)
    tail = (1 + exceedances) / (NULL_COUNT + 1)
    verdict = "NOTHING" if eye["statistic"] == 0 else ("SIGNAL" if tail <= .05 else "UNCLEAR")
    receipt = {
        "verdict": verdict,
        "settings": {"cut": CUT, "width": WIDTH, "menu": 1, "null_seed": NULL_SEED,
                     "null_count": NULL_COUNT, "shuffle_attempt_cap_per_body": ATTEMPT_CAP,
                     "directions": len(endpoints), "body_lengths": {b: len(r) for b, r in bodies.items()},
                     "windows_by_body": {b: max(0, len(r) - CUT - WIDTH + 1) for b, r in bodies.items()}},
        "sha256": {**hashes, "protocol_section": hashlib.sha256(protocol.encode()).hexdigest(),
                   "script": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},
        "controls": control_receipt,
        "eyes": eye,
        "nulls": {"columns": ["qualified_groups", "hits", "diverse_groups", "placement_groups",
                              "passage_hits", "passage_replays"], "counts_per_packet": counts,
                  "at_least_eye": exceedances, "inclusive_upper_tail": tail,
                  "total_body_draws": sum(draws), "max_draws_per_body": max(draws)},
        "seconds": {"controls": controls_done - started, "eye": eye_done - controls_done,
                    "total": time.perf_counter() - started},
    }
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
