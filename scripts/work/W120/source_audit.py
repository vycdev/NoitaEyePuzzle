"""Audit the corpus control bank, source aliases and the exact joint-score ceiling."""

import json
import random
import re
import time
import unicodedata
from collections import Counter, defaultdict
from itertools import combinations

from bookends import BOOK, CONTROL_COUNT, CONTROL_SEED, LENGTHS, NAMES, OUT, WIDTH, sha, utc, write_json


LETTERS = frozenset("abcdefghijklmnopqrstuvwxyzåäöšž")
VOWEL_SET = "aeiouyäöå"
LONG = "|".join(vowel * 2 for vowel in VOWEL_SET)
COMMON = "ai|ei|oi|ui|yi|äi|öi|ey|iy|äy|öy|au|eu|iu|ou"
INITIAL_NUCLEUS = re.compile(f"{LONG}|{COMMON}|ie|uo|yö|[{VOWEL_SET}]")
LATER_NUCLEUS = re.compile(f"{LONG}|{COMMON}|[{VOWEL_SET}]")


def tokenize(line):
    normalized = unicodedata.normalize("NFC", unicodedata.normalize("NFC", line).lower())
    word_list = []
    buffer = []
    for symbol in normalized + " ":
        if symbol in LETTERS:
            buffer.append(symbol)
        elif symbol not in "'’ʼ" and buffer:
            word_list.append("".join(buffer))
            buffer.clear()

    syllables = []
    for word in word_list:
        first = INITIAL_NUCLEUS.search(word)
        if first is None:
            return ()
        starts = [0]
        for nucleus in LATER_NUCLEUS.finditer(word, first.end()):
            cut = nucleus.start()
            if word[cut - 1] not in VOWEL_SET:
                cut -= 1
            starts.append(cut)
        starts.append(len(word))
        syllables.extend(word[start:end] for start, end in zip(starts[:-1], starts[1:]))
    return tuple(syllables)


def verse_windows():
    lines = BOOK.read_text(encoding="utf-8-sig").splitlines()
    first = lines.index("  Ensimmäinen runo")
    last = next(i for i, line in enumerate(lines[first:], first) if line.startswith("*** END OF"))
    verse = {}
    headings = 0
    for index in range(first, last):
        line = lines[index]
        stripped = line.strip()
        if stripped.endswith(" runo") and len(stripped.split()) == 2:
            headings += 1
        elif line[:2] == "  " and stripped:
            tokens = tokenize(stripped)
            if tokens:
                verse[index + 1] = tokens
    windows = {}
    for start, first_line in verse.items():
        triple = (first_line, verse.get(start + 1, ()), verse.get(start + 2, ()))
        if all(len(row) == 8 for row in triple):
            windows[start] = triple
    return lines, verse, windows, headings


def flatten_window(window):
    return tuple(token for line in window for token in line)


def audit_bank(menu, lines, verse, windows, headings):
    blocked = set()
    for span in menu["target"]:
        start = span["line"]
        if [lines[index - 1].strip() for index in range(start, start + 3)] != span["text"]:
            raise ValueError(f"physical source text changed at {start}")
        if [list(verse[index]) for index in range(start, start + 3)] != span["syllables"]:
            raise ValueError(f"independent regex segmentation disagrees at {start}")
        blocked.update(range(start, start + 3))
    collapsed = {}
    matched = 0
    for start, triple in windows.items():
        if blocked.isdisjoint(range(start, start + 3)):
            matched += 1
            collapsed.setdefault(triple, start)
    indices = list(collapsed.values())
    rng = random.Random(CONTROL_SEED)
    accepted = set()
    proposals = 0
    for record in menu["controls"]:
        while proposals < 1_000_000:
            proposals += 1
            left, right = sorted(rng.sample(indices, 2))
            opening = set(flatten_window(windows[left]))
            shared = sum(token in opening for row in windows[right] for token in row)
            if right > left + 2 and shared >= 3 and (left, right) not in accepted:
                break
        else:
            raise ValueError("could not independently reproduce the sampled bank")
        accepted.add((left, right))
        if (record["lines"] != [left, right] or record["reusable"] != shared
                or record["opening"] != [list(row) for row in windows[left]]
                or record["closing"] != [list(row) for row in windows[right]]):
            raise ValueError(f"sampled comparison differs at {(left, right)}")
    census = {"runo_count": headings, "tokenized_lines": len(verse),
              "matched_windows_before_deduplication": matched, "unique_matched_windows": len(indices),
              "proposals": proposals}
    if census != menu["source_census"] or len(accepted) != CONTROL_COUNT:
        raise ValueError("independent source census differs")
    return {
        "target_line_placements_replayed": 6,
        "matched_pairs_replayed": len(accepted),
        "control_line_placements_replayed": len(accepted) * 6,
        "physical_matched_windows_including_anchors": len(windows),
        **census,
    }


def repeated_positions(items):
    positions = defaultdict(list)
    for index, value in enumerate(items):
        positions[value].append(index)
    return tuple(sorted(tuple(group) for group in positions.values() if len(group) > 1))


def two_way_map(reference, candidate):
    forward = {}
    reverse = {}
    for expected, observed in zip(reference, candidate):
        if forward.setdefault(expected, observed) != observed or reverse.setdefault(observed, expected) != expected:
            return False
    return True


def source_aliases(menu, windows):
    base_opening, base_closing = (flatten_window(span["syllables"]) for span in menu["target"])
    opening_shape, closing_shape = map(repeated_positions, (base_opening, base_closing))
    candidates = [(start, flatten_window(window)) for start, window in windows.items()]
    openings = [(start, units) for start, units in candidates if repeated_positions(units) == opening_shape]
    closings = [(start, units) for start, units in candidates if repeated_positions(units) == closing_shape]
    eligible = 0
    order_matched = 0
    aliases = []
    distinct = set()
    reference = base_opening + base_closing
    for start, opening in openings:
        known = set(opening)
        for stop, closing in closings:
            if stop < start + 3:
                continue
            order_matched += 1
            if sum(token in known for token in closing) < 3:
                continue
            eligible += 1
            candidate = opening + closing
            mapped = two_way_map(reference, candidate)
            shape = repeated_positions(reference) == repeated_positions(candidate)
            if mapped != shape:
                raise ValueError("source alias checkers disagree")
            if mapped:
                aliases.append([start, stop])
                distinct.add(candidate)
    if [span["line"] for span in menu["target"]] not in aliases:
        raise ValueError("named source pair failed its own pattern")
    return {"matching_opening_placements": [start for start, _ in openings],
            "matching_closing_placements": [start for start, _ in closings],
            "forward_nonoverlapping_pairs": order_matched, "pairs_with_minimum_reuse": eligible,
            "full_alias_placements": aliases, "distinct_full_syllable_sequences": len(distinct)}


def joint_ceiling(eye):
    lengths = dict(zip(NAMES, LENGTHS))
    endpoints = {name: tuple(eye["target_glyphs"][name]) for name in NAMES}
    closing = {name: row[WIDTH:] for name, row in endpoints.items()}
    groups = Counter(endpoints.values())
    ending_groups = Counter(closing.values())
    pairs = []
    for a, b in combinations(NAMES, 2):
        final_differences = [index for index in range(WIDTH) if closing[a][index] != closing[b][index]]
        endpoint_distance = sum(left != right for left, right in zip(endpoints[a], endpoints[b]))
        position = final_differences[-1] if final_differences else None
        witness = None
        if position is not None:
            witness = {"from_end": WIDTH - position, "raw_indices": [lengths[a] - WIDTH + position + 1,
                                                                    lengths[b] - WIDTH + position + 1],
                       "glyphs": [closing[a][position], closing[b][position]]}
        pairs.append({"bodies": (a, b), "endpoint_distance": endpoint_distance,
                      "closing_distance": len(final_differences), "last_closing_difference": witness})
    exact_pairs_from_rows = sum(row["endpoint_distance"] == 0 for row in pairs)
    exact_pairs_from_groups = sum(size * (size - 1) // 2 for size in groups.values())
    exact_close_from_rows = sum(row["closing_distance"] == 0 for row in pairs)
    exact_close_from_groups = sum(size * (size - 1) // 2 for size in ending_groups.values())
    if (exact_pairs_from_rows, exact_close_from_rows) != (exact_pairs_from_groups, exact_close_from_groups):
        raise ValueError("pair enumeration and endpoint bucket sizes differ")
    return {"joint_score_ceiling": max(groups.values()), "closing_only_ceiling": max(ending_groups.values()),
            "minimum_endpoint_distance": min(pair["endpoint_distance"] for pair in pairs),
            "minimum_closing_distance": min(pair["closing_distance"] for pair in pairs),
            "pairs_identical_at_last_glyph": sum(pair["last_closing_difference"] is None
                                                  or pair["last_closing_difference"]["from_end"] > 1 for pair in pairs),
            "max_common_suffix": max(WIDTH if pair["last_closing_difference"] is None
                                     else pair["last_closing_difference"]["from_end"] - 1 for pair in pairs),
            "pairs": pairs}


def run():
    started = time.perf_counter()
    menu_path = OUT / "frozen_menu.json"
    menu = json.loads(menu_path.read_text(encoding="utf-8"))
    if menu["source_sha256"] != sha(BOOK):
        raise ValueError("edition changed after freezing")
    raw_lines, verse, windows, headings = verse_windows()
    audit = audit_bank(menu, raw_lines, verse, windows, headings)
    aliases = source_aliases(menu, windows)
    eye_path = OUT / "eye_screen.json"
    eye = json.loads(eye_path.read_text(encoding="utf-8"))
    if eye["frozen_menu_sha256"] != sha(menu_path) or eye["bodies"] != list(NAMES):
        raise ValueError("fixed endpoint receipt differs")
    ceiling = joint_ceiling(eye)
    payload = {"utc": utc(), "frozen_menu_sha256": sha(menu_path), "eye_screen_sha256": sha(eye_path),
               "bank_audit": audit, "source_aliases": aliases, "eye_endpoint_ceiling": ceiling}
    payload["elapsed_seconds"] = time.perf_counter() - started
    write_json("source_audit.json", payload)
    print(json.dumps({"utc": payload["utc"], "bank_audit": audit, "source_aliases": aliases,
                      "eye_endpoint_ceiling": {k: v for k, v in ceiling.items() if k != "pairs"},
                      "elapsed_seconds": payload["elapsed_seconds"]}))


if __name__ == "__main__":
    run()
