"""Reconstruct packets, literal cuts and spelling edges independently."""

from bisect import bisect_left
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
import json
import re
import time
import unicodedata

from gradation import BULK, ENGLISH, ENGLISH_SHA, RESULTS, digest, utc, write
from replay import physical_tokens


ALPHABET = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ")
VOWEL = "AEIOUYÄÖ"
ALTS = (("KK", "K"), ("TT", "T"), ("PP", "P"), ("K", ""), ("T", "D"),
        ("P", "V"), ("NK", "NG"))
LABELS = tuple(heavy + "/" + (light or "∅") for heavy, light in ALTS)
SUFFIXES = {"back": ("N", "A", "SSA", "STA"), "front": ("N", "Ä", "SSÄ", "STÄ")}
ARMS = ("finnish", "ending", "grade", "english")
WEAK = (0, 2, 3)
CUTS = (None, Fraction("1/10"), Fraction("1/5"), Fraction("1/3"),
        Fraction("1/2"), Fraction("2/3"), Fraction(1))
PATTERNS = {
    grade: re.compile(rf"(?<=[{VOWEL}]){grade}(?=[{VOWEL}])")
    for pair in ALTS for grade in pair
}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def english_tokens():
    assert digest(ENGLISH) == ENGLISH_SHA
    lines = unicodedata.normalize("NFC", ENGLISH.read_bytes().decode("utf-8-sig")).splitlines()
    alphabet = set("IVXLC")
    records = []
    rune = 0
    title = False
    for number, line in enumerate(lines, start=1):
        if line.startswith("*** END"):
            break
        if line.startswith("RUNE ") and line.endswith(".") and set(line[5:-1]) <= alphabet:
            rune += 1
            title = True
            continue
        if not rune or not line.strip():
            continue
        if title:
            title = False
            continue
        upper = line.upper()
        start = 0
        while start < len(upper):
            if not upper[start].isalpha():
                start += 1
                continue
            stop = start + 1
            while stop < len(upper):
                if upper[stop].isalpha():
                    stop += 1
                elif (upper[stop] in "-'’‐‑" and stop + 1 < len(upper)
                      and upper[stop + 1].isalpha()):
                    stop += 2
                else:
                    break
            word = upper[start:stop]
            if set(word) <= ALPHABET:
                records.append((rune, number, start, stop, word))
            start = stop
    assert rune == 50
    return records


def group(records):
    by_rune = defaultdict(list)
    for row in records:
        by_rune[row[0]].append(row)
    return by_rune


@lru_cache(maxsize=None)
def all_cuts(word):
    decompositions = []
    longest = 0
    literal = set(SUFFIXES["back"]) | set(SUFFIXES["front"])
    for ending in literal:
        if len(ending) >= len(word) or word[-len(ending):] != ending:
            continue
        longest = max(longest, len(ending))
        stem = word[:-len(ending)]
        if stem[-1] not in VOWEL:
            continue
        back = any(c in "AOU" for c in stem)
        front = any(c in "ÄÖY" for c in stem)
        if back and front:
            continue
        side = "back" if back else "front"
        if ending in SUFFIXES[side]:
            decompositions.append((stem, side, SUFFIXES[side].index(ending)))
    eligible = tuple(sorted(decompositions))
    selected = tuple(row for row in eligible if len(word) - len(row[0]) == longest)
    assert len(selected) <= 1
    return eligible, selected[0] if selected else None


@lru_cache(maxsize=None)
def edge_index(stem, left_width=2, right_width=2):
    candidates = set()
    for alt, (heavy, light) in enumerate(ALTS):
        for surface in (heavy, light):
            for match in PATTERNS[surface].finditer(stem):
                left, right = stem[:match.start()], stem[match.end():]
                if len(left) >= left_width and len(right) >= right_width:
                    candidates.add((left + heavy + right, left + light + right, alt, left, right))
    return frozenset(candidates)


def direct_sites(one, two, left_width=2, right_width=2):
    """Try every cut in two observed strings, without generating candidate stems."""
    for first, second in ((one, two), (two, one)):
        for alt, (heavy, light) in enumerate(ALTS):
            if len(first) - len(second) != len(heavy) - len(light):
                continue
            for seam in range(left_width, len(first) - len(heavy) - right_width + 1):
                tail_a, tail_b = seam + len(heavy), seam + len(light)
                if (first[seam:tail_a] == heavy and second[seam:tail_b] == light
                        and first[:seam] == second[:seam] and first[tail_a:] == second[tail_b:]
                        and first[seam - 1] in VOWEL and first[tail_a] in VOWEL):
                    yield first, second, alt, first[:seam], first[tail_a:]


def training_profiles(records, widths=(2, 2)):
    strong_by_side = defaultdict(set)
    weak_slots = defaultdict(set)
    for rune, _, _, _, word in records:
        if rune > 20:
            continue
        parsed = all_cuts(word)[1]
        if parsed:
            stem, side, role = parsed
            if role == 1:
                strong_by_side[side].add(stem)
            else:
                weak_slots[stem, side].add(role)
    support = defaultdict(set)
    for (weak, side), roles in weak_slots.items():
        for a, b, alt, left, right in edge_index(weak, *widths):
            if b == weak and a in strong_by_side[side]:
                assert (a, b, alt, left, right) in set(direct_sites(a, b, *widths))
                for role in roles:
                    support[side, alt, role].add((a, b))
    return dict(support)


def independent_score(words, licenses, widths=(2, 2), check_pairs=False):
    observed = defaultdict(dict)
    sides = {}
    for i, word in enumerate(words):
        parsed = all_cuts(word)[1]
        if parsed:
            stem, side, role = parsed
            sides[stem] = side
            observed[stem].setdefault(role, i)
    edges = set().union(*(edge_index(stem, *widths) for stem in observed))
    neighbors = {stem: set() for stem in observed}
    actual = set()
    for a, b, alt, left, right in edges:
        if a in observed and b in observed:
            neighbors[a].add(b)
            neighbors[b].add(a)
            actual.add((a, b, alt, left, right))
    if check_pairs:
        direct = {edge for a, b in combinations(observed, 2) for edge in direct_sites(a, b, *widths)}
        assert actual == direct
    families = {}
    for start in sorted(neighbors):
        todo = [start]
        while todo:
            node = todo.pop()
            if node not in families:
                families[node] = start
                todo.extend(neighbors[node])
    by_alt = [set() for _ in ALTS]
    witnesses = defaultdict(list)
    for a, b, alt, left, right in edges:
        one, two = observed.get(a, {}), observed.get(b, {})
        member = a if a in observed else b
        side = sides[member]
        if 1 not in one and 1 not in two:
            continue
        for role in WEAK:
            if (side, alt, role) not in licenses or (role not in one and role not in two):
                continue
            key = alt, families[member]
            by_alt[alt].add(key[1])
            if 1 in one and role in two:
                witnesses[key].append((one[1], two[role], left, right, role))
    return {
        "opportunities": len(set().union(*by_alt)),
        "hits": len({stem for _, stem in witnesses}),
        "alternations": [[len(roots), sum(key[0] == alt for key in witnesses)]
                         for alt, roots in enumerate(by_alt)],
        "witnesses": [[LABELS[alt], root, *min(entries)]
                      for (alt, root), entries in sorted(witnesses.items())],
    }, actual, families


def intervals(by_rune, length):
    """Generate exact widths by two pointers on word boundaries."""
    for rune, rows in sorted(by_rune.items()):
        letters, start = 0, 0
        for stop, record in enumerate(rows, start=1):
            letters += len(record[-1])
            while letters > length:
                letters -= len(rows[start][-1])
                start += 1
            if letters == length:
                yield rune, start, stop


def decision(entry, threshold):
    if entry["opportunities"] < 5:
        return "abstain"
    ratio = Fraction(entry["hits"], entry["opportunities"])
    if threshold is None:
        return "pass" if ratio else "fail"
    return "pass" if ratio >= threshold else "fail"


def verify_null(original, other, mode, family):
    old_slots = [all_cuts(word)[1] for word in original]
    new_slots = [all_cuts(word)[1] for word in other]
    assert len(old_slots) == len(new_slots)
    old_groups, new_groups = Counter(), Counter()
    groups = defaultdict(list)
    for i, (one, two) in enumerate(zip(old_slots, new_slots)):
        if one is None:
            assert two is None and original[i] == other[i]
            continue
        a, side, role_a = one
        b, side_check, role_b = two
        assert side == side_check
        if mode == "ending":
            assert a == b and len(original[i]) == len(other[i])
            stratum = side, len(a), len(original[i]) - len(a)
            old_groups[stratum, role_a] += 1
            new_groups[stratum, role_b] += 1
            groups[stratum].append((family[a], role_a))
        else:
            assert role_a == role_b and family[a] == family[b]
            stratum = family[a]
            old_groups[stratum, a] += 1
            new_groups[stratum, b] += 1
            groups[stratum].append((family[a], a))
    assert old_groups == new_groups
    eligible = sum(len(rows) for rows in groups.values() if len({r[1] for r in rows}) > 1
                   and (mode == "grade" or len({r[0] for r in rows}) > 1))
    return {"eligible": eligible, "changed": sum(a != b for a, b in zip(original, other))}


def run():
    started = utc()
    begin = time.monotonic()
    _, fi = physical_tokens()
    en = english_tokens()
    sources = {"finnish": group(fi), "english": group(en)}
    train = training_profiles(fi)
    all_profiles = {(side, index, role) for side in SUFFIXES for index in range(len(ALTS)) for role in WEAK}
    report = {"started_utc": started, "training_profiles": len(train), "stages": {}}
    seen = defaultdict(set)
    for stage, starting, ending in (("calibration", 21, 25), ("test", 26, 49)):
        receipt = load(RESULTS / f"{stage}.json")
        bulk_path = BULK / f"{stage}_words.json"
        assert digest(bulk_path) == receipt["bulk_sha256"]
        arrays = load(bulk_path)
        profiles = {(side, alt, role): {tuple(x) for x in pairs}
                    for side, alt, role, pairs in receipt["training"]}
        assert profiles == train
        counts = defaultdict(Counter)
        table = [Counter() for _ in CUTS]
        decisions = defaultdict(Counter)
        for (rune, fi_bounds, en_bounds), packet, words in zip(receipt["layout"], receipt["packets"], arrays):
            assert starting <= rune <= ending
            for arm, bounds in (("finnish", fi_bounds), ("english", en_bounds)):
                raw = sources[arm][rune][slice(*bounds)]
                assert [row[-1] for row in raw] == words[arm]
                intervals_read = {(row[1], row[2]) for row in raw}
                assert not seen[arm] & intervals_read
                seen[arm] |= intervals_read
            base, actual, roots = independent_score(words["finnish"], all_profiles)
            for arm in ARMS:
                assert sum(map(len, words[arm])) == 1027
                scored, actual, _ = independent_score(words[arm], train, check_pairs=True)
                assert scored == packet[arm]
                loose, _, _ = independent_score(words[arm], all_profiles)
                counts[arm]["packets"] += 1
                counts[arm]["observed_grade_edges"] += len(actual)
                counts[arm]["all_profile_opportunities"] += loose["opportunities"]
                counts[arm]["all_profile_hits"] += loose["hits"]
                counts[arm]["alternate_ending_cuts"] += sum(len(all_cuts(w)[0]) > 1 for w in set(words[arm]))
                counts[arm]["multiple_sites"] += sum(n > 1 for n in Counter((a, b) for a, b, *_ in actual).values())
                counts[arm]["checked_words"] += len(words[arm])
                for i, cutoff in enumerate(CUTS):
                    table[i][arm] += decision(scored, cutoff) == "pass"
                decisions[arm][decision(scored, CUTS[receipt["cutoff_index"]])] += 1
                if arm in ("ending", "grade"):
                    motion = verify_null(words["finnish"], words[arm], arm, roots)
                    assert motion == packet["shuffle_movement"][arm]
                    counts[arm]["in_movable_groups"] += motion["eligible"]
                    counts[arm]["changed_tokens"] += motion["changed"]
                    counts[arm]["identical_packets"] += int(motion["changed"] == 0)
                    counts[arm]["score_ties"] += int(scored == packet["finnish"])
        if stage == "calibration":
            assert table == receipt["calibration_passes"]
            options = [k for k in range(len(CUTS)) if sum(table[k][a] for a in ARMS[1:]) == 0]
            if options and max(table[k]["finnish"] for k in options):
                selected = sorted(options, key=lambda k: (table[k]["finnish"], k))[-1]
            else:
                selected = options[0] if options else len(CUTS) - 1
            assert selected == receipt["cutoff_index"]
        else:
            assert selected == receipt["cutoff_index"]
        assert decisions == receipt["decisions"]
        report["stages"][stage] = counts
    report["finished_utc"] = utc()
    report["seconds"] = round(time.monotonic() - begin, 4)
    write(RESULTS / "audit.json", report)
    print(report)


if __name__ == "__main__":
    run()
