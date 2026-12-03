"""Require both inflections of each separate stem to fit a short source carrier."""

from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import product
import time

from replay import physical_tokens
from screen import BOOK, LETTERS, PAIRS, RESULTS, corpus_slots, form, grade_changes, mask_table
from screen import only_letters, possible_rows, source, utc, write
from source_followups import disjoint, enumerate_grids, grid_words


WIDTHS = (32, 128, 512, 2048)


def lettering(verse, normalized):
    pieces = defaultdict(list)
    offsets = {}
    lengths = Counter()
    rune = 0
    for line, physical in enumerate(BOOK.read_text(encoding="utf-8-sig").splitlines(), 1):
        pieces_if_heading = physical.split()
        if (len(pieces_if_heading) == 2 and pieces_if_heading[1] == "runo"
                and len(physical) - len(physical.lstrip()) in (2, 4)
                and pieces_if_heading[0].istitle()):
            rune += 1
        if line not in verse:
            continue
        offsets[line] = lengths[rune]
        part = only_letters(verse[line])
        lengths[rune] += len(part)
        pieces[rune].append(part)
    assert rune == 50
    tapes = {rune: "".join(fragments) for rune, fragments in pieces.items()}
    coordinate = defaultdict(lambda: defaultdict(list))
    for token, _, _, _ in normalized:
        prefix = verse[token.line][:token.start]
        start = offsets[token.line] + sum(letter in LETTERS for letter in prefix)
        stop = start + len(token.word)
        assert tapes[token.rune][start:stop] == token.word
        coordinate[token.word][token.rune].append((start, stop, token.line))
    return coordinate, tapes


def containing(rune, x, y):
    start = min(x[0], y[0])
    stop = max(x[1], y[1])
    return stop - start, rune, start, stop, x[2], y[2], x[0], y[0]


def closest(left, right, half):
    searched = best = None
    pair_checks = 0
    for rune in sorted(left.keys() & right.keys()):
        if (rune - 1) // 25 != half:
            continue
        options = right[rune]
        starts = [token[0] for token in options]
        for token in left[rune]:
            pos = bisect_left(starts, token[0])
            alternatives = options[max(0, pos - 1):pos + 1]
            for other in alternatives:
                width = containing(rune, token, other)
                best = width if best is None else min(best, width)
        for token, other in product(left[rune], options):
            brute = containing(rune, token, other)
            searched = brute if searched is None else min(searched, brute)
            pair_checks += 1
    assert best == searched
    return best, pair_checks


def spans(rows, coordinate, tapes, strong_anchors):
    profiles = defaultdict(list)
    checks = Counter()
    for row in rows:
        for a, b in PAIRS:
            first, second = form(row, a), form(row, b)
            for half in (0, 1):
                if row[0] not in strong_anchors[half]:
                    continue
                result, count = closest(coordinate[first], coordinate[second], half)
                checks["literal_pair_placements"] += count
                if result is None:
                    continue
                width, rune, low, high, _, _, begins, ends = result
                assert tapes[rune][begins:begins + len(first)] == first
                assert tapes[rune][ends:ends + len(second)] == second
                assert high - low == width and low <= begins < high and low <= ends < high
                profiles[row[2], a, b, half].append((row, result))
                checks["shortest_row_intervals"] += 1
    return profiles, checks


def cross_half(profiles):
    comparisons = []
    for (side, a, b, half), left in sorted(profiles.items()):
        if half:
            continue
        right = profiles.get((side, a, b, 1), ())
        for (one, window_one), (two, window_two) in product(left, right):
            if len(set(one[:2] + two[:2])) != 4:
                continue
            grid = (one, two, a, b)
            words = grid_words(grid)
            if len(set(words)) != 4:
                continue
            comparisons.append({
                "grid": grid, "words": words, "shortest": [window_one, window_two],
                "max_width": max(window_one[0], window_two[0]),
            })
    comparisons.sort(key=lambda result: (result["max_width"], result["grid"]))
    capacity = {}
    for width in WIDTHS:
        applicable = [entry for entry in comparisons if entry["max_width"] <= width]
        kept = disjoint(applicable)
        breakdown = Counter(f"{rec['grid'][0][2]}:{rec['grid'][2]},{rec['grid'][3]}"
                            for rec in applicable)
        capacity[width] = {"all": len(applicable), "disjoint_lower_bound": len(kept),
                           "by_suffix_pair": dict(breakdown), "witnesses": kept}
    return capacity, comparisons


def source_only_suffix_pair(train, target, rows):
    offered = {(row[2], a, b) for row, _, a, b in enumerate_grids(mask_table(train), rows)}
    train_masks = mask_table(train)
    seen_roles = defaultdict(set)
    locations = {}
    new_anchors = {}
    for token, stem, _, role in target:
        seen_roles[stem].add(role)
        locations.setdefault(token.word, [token.rune, token.line, token.start])
    for _, stem, side, role in target:
        if role == 1 and not train_masks[stem] & 2:
            new_anchors[stem] = side
    candidates = []
    new_rows = [(stem, left + light + right, side, left, heavy, light, right)
                for stem, side in new_anchors.items()
                for left, heavy, light, right in grade_changes(stem)]
    for (side, a, b) in sorted(offered):
        complete = []
        prefix = []
        for row in new_rows:
            if row[2] != side:
                continue
            if form(row, a) in locations:
                prefix.append(row)
                if form(row, b) in locations:
                    complete.append(row)
        for one, two in product(complete, prefix):
            if one >= two:
                continue
            grid = one, two, a, b
            if len(set(one[:2] + two[:2])) != 4:
                continue
            words = grid_words(grid)
            if len(set(words)) == 4:
                candidates.append({"grid": grid, "words": words, "given": [locations[w] for w in words[:3]]})
    candidates.sort(key=lambda entry: entry["grid"])
    picks = disjoint(candidates)
    for row in candidates:
        two, right_role = row["grid"][1], row["grid"][3]
        pickup = locations.get(row["words"][3])
        assert (pickup is not None) == (right_role in seen_roles[two[0 if right_role == 1 else 1]])
        row["held_attestation"] = pickup
    return {"training_menu": [list(entry) for entry in sorted(offered)], "new_target_rows": len(new_rows),
            "all_candidates": candidates, "independent_candidates": picks,
            "independent_attested": sum(rec["held_attestation"] is not None for rec in picks)}


if __name__ == "__main__":
    started = utc()
    begin = time.monotonic()
    verse, tokens = source()
    independently_normalized, token_records = physical_tokens()
    assert independently_normalized == verse
    assert [(t.rune, t.line, t.start, t.stop, t.word) for t in tokens] == token_records
    usable = corpus_slots(tokens)
    rows = possible_rows(mask_table(usable))
    scopes = [[slot for slot in usable if slot[0].half == half] for half in (0, 1)]
    anchors = [{stem for _, stem, _, role in scope if role == 1} for scope in scopes]
    coordinates, tapes = lettering(verse, usable)
    profiles, audited = spans(rows, coordinates, tapes, anchors)
    capacity, candidates = cross_half(profiles)
    transfer = {"first-to-second": source_only_suffix_pair(*scopes, rows),
                "second-to-first": source_only_suffix_pair(*scopes[::-1], rows)}
    result = {"followup": "H", "started_utc": started, "finished_utc": utc(),
              "seconds": time.monotonic() - begin, "audit": audited,
              "shortest_cross_half": candidates[:6], "capacities": capacity, "new_stem_transfer": transfer}
    write(RESULTS / "split_carriers.json", result)
    print({width: (r["all"], r["disjoint_lower_bound"]) for width, r in capacity.items()},
          "best width", candidates[0]["max_width"] if candidates else None)
    print({label: (len(r["all_candidates"]), len(r["independent_candidates"]), r["independent_attested"])
           for label, r in transfer.items()}, audited)
