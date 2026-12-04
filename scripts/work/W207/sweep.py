"""Exhaust word-bounded windows with a rune-wide index of stem roles."""

from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import accumulate
import time

from audit import ALTS, LABELS, SUFFIXES, WEAK, all_cuts, direct_sites, edge_index, group
from audit import independent_score, intervals, physical_tokens, training_profiles
from gradation import RESULTS, score, utc, write


WIDTHS = ((2, 2), (2, 1), (1, 2), (1, 1))
LENGTHS = (1027, 2054, 4108)
SPLITS = {"calibration": range(21, 26), "test": range(26, 50)}
ALL = {(side, index, role) for side in SUFFIXES for index in range(len(ALTS)) for role in WEAK}


def has_in_range(positions, start, stop):
    i = bisect_left(positions, start)
    return i < len(positions) and positions[i] < stop


def shortest_words(a, b, offsets):
    best = None
    for one in a:
        j = bisect_left(b, one)
        for two in b[max(0, j - 1):j + 1]:
            chars = offsets[max(one, two) + 1] - offsets[min(one, two)]
            current = chars, one, two
            best = current if best is None else min(current, best)
    return best


class RuneIndex:
    def __init__(self, rows, widths):
        self.rows = rows
        self.positions = defaultdict(lambda: defaultdict(list))
        self.sides = {}
        self.offsets = list(accumulate((len(r[-1]) for r in rows), initial=0))
        self.sites = set()
        for index, row in enumerate(rows):
            parse = all_cuts(row[-1])[1]
            if parse:
                stem, side, role = parse
                self.positions[stem][role].append(index)
                self.sides[stem] = side
        for stem in self.positions:
            self.sites |= edge_index(stem, *widths)
        self.joins = {(a, b) for a, b, *_ in self.sites if a in self.positions and b in self.positions}
        self.candidates = []
        self.witnesses = []
        for a, b, alt, left, right in sorted(self.sites):
            a_roles = self.positions.get(a, {})
            b_roles = self.positions.get(b, {})
            family_roles = a_roles.keys() | b_roles.keys()
            if 1 not in family_roles:
                continue
            side = self.sides.get(a) or self.sides[b]
            for role in WEAK:
                if role not in family_roles:
                    continue
                self.candidates.append((a, b, side, alt, role))
                if role in b_roles and 1 in a_roles:
                    distance, strong, weak = shortest_words(a_roles[1], b_roles[role], self.offsets)
                    best = min((self.offsets[max(x, y) + 1] - self.offsets[min(x, y)], x, y)
                               for x in a_roles[1] for y in b_roles[role])
                    assert best == (distance, strong, weak)
                    assert (a, b, alt, left, right) in direct_sites(a, b, *widths)
                    self.witnesses.append((LABELS[alt], tuple(rows[strong]), tuple(rows[weak]),
                                           distance, a, b, left, right, role))

    def window(self, start, stop, licenses):
        if not licenses:
            return 0, 0
        roots = {}
        roles = {}
        for stem, by_role in self.positions.items():
            arrived = {role for role, positions in by_role.items() if has_in_range(positions, start, stop)}
            if arrived:
                roles[stem] = arrived
                roots[stem] = {stem}
        for a, b in self.joins:
            if a in roots and b in roots and roots[a] is not roots[b]:
                merged = roots[a] | roots[b]
                for stem in merged:
                    roots[stem] = merged
        empty = set()
        opportunities, hits = set(), set()
        for a, b, side, alt, role in self.candidates:
            if (side, alt, role) not in licenses:
                continue
            ar = roles.get(a, empty)
            br = roles.get(b, empty)
            if (1 in ar or 1 in br) and (role in ar or role in br):
                group_id = min(roots[a] if a in roots else roots[b])
                opportunities.add(group_id)
                if 1 in ar and role in br:
                    hits.add(group_id)
        return len(opportunities), len(hits)


def summarize(windows, rune_index, books, width, length, licenses):
    counts = Counter()
    high = Counter()
    last_stop = {}
    independent_checks = 0
    best = None
    for i, (rune, start, stop) in enumerate(windows):
        opp, hits = rune_index[rune].window(start, stop, licenses)
        counts["windows"] += 1
        counts["any_opportunity"] += opp > 0
        counts["any_hit"] += hits > 0
        counts["five_opportunities"] += opp >= 5
        counts["five_opportunities_and_hit"] += opp >= 5 and hits > 0
        high["opportunities"] = max(high["opportunities"], opp)
        high["hits"] = max(high["hits"], hits)
        if opp >= 5 and hits and start >= last_stop.get(rune, 0):
            counts["disjoint_five_and_hit"] += 1
            last_stop[rune] = stop
        current = hits, opp, -rune, -start, -stop
        if best is None or current > best:
            best = current
        if (width == (2, 2) and length == 1027) or i % 173 == 0:
            words = [row[-1] for row in books[rune][start:stop]]
            assert sum(map(len, words)) == length
            if width == (2, 2):
                replay = score(words, licenses)
            else:
                replay, _, _ = independent_score(words, licenses, width, check_pairs=True)
            assert (opp, hits) == (replay["opportunities"], replay["hits"])
            independent_checks += 1
    best_window = None
    if best:
        hits, opp, rune, start, stop = best
        best_window = {"rune": -rune, "tokens": [-start, -stop], "hits": hits, "opportunities": opp}
    return {"counts": counts, "maxima": high, "best": best_window, "replay_windows": independent_checks}


def run():
    started = utc()
    begin = time.monotonic()
    _, records = physical_tokens()
    by_rune = group(records)
    output = {"started_utc": started, "settings": {}}
    for widths in WIDTHS:
        setting = f"{widths[0]}/{widths[1]}"
        train = training_profiles(records, widths)
        result = {"license_count": len(train), "training": [[*key, sorted(rows)] for key, rows in sorted(train.items())]}
        rune_index = {rune: RuneIndex(rows, widths) for rune, rows in by_rune.items() if 21 <= rune < 50}
        for split, runes in SPLITS.items():
            selected = {rune: by_rune[rune] for rune in runes}
            witness = {}
            for rune in runes:
                for entry in rune_index[rune].witnesses:
                    key = entry[0], entry[1][-1], entry[2][-1]
                    if key not in witness or entry[3] < witness[key][3]:
                        witness[key] = entry
            result[split] = {"witnesses": [witness[key] for key in sorted(witness)]}
            for length in LENGTHS:
                windows = list(intervals(selected, length))
                result[split][str(length)] = {
                    name: summarize(windows, rune_index, selected, widths, length, licenses)
                    for name, licenses in (("learned", train), ("open", ALL))
                }
            row = result[split]["1027"]["open"]
            print(setting, split, len(train), row["maxima"], row["counts"],
                  "witness types", len(witness), flush=True)
        output["settings"][setting] = result
    output["finished_utc"] = utc()
    output["seconds"] = round(time.monotonic() - begin, 4)
    write(RESULTS / "sweep.json", output)


if __name__ == "__main__":
    run()
