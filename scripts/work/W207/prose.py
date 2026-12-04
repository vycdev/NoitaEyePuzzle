"""Transfer the fixed spelling check to a small, independently tagged prose source."""

from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import accumulate, combinations
import random
import time
import unicodedata

from audit import ALPHABET, ALTS, LABELS, SUFFIXES, all_cuts, direct_sites
from audit import independent_score, intervals, load, training_profiles, verify_null
from gradation import ARMS, BULK, RESULTS, digest, utc, write
from replay import physical_tokens
from sweep import ALL, RuneIndex


SOURCE = BULK / "fi_pud-r2.15.conllu"
SOURCE_SHA = "182e44bf2199b8644383767c84781bc3844542a0828cbe4077dd78b09a8c7808"
ROLE_CASE = ("Gen", "Par", "Ine", "Ela")
SETTINGS = (((2, 2), "learned"), ((2, 2), "open"), ((1, 1), "learned"), ((1, 1), "open"))


def read_prose():
    if digest(SOURCE) != SOURCE_SHA:
        raise ValueError("unexpected r2.15 bytes")
    lines = unicodedata.normalize("NFC", SOURCE.read_text(encoding="utf-8")).splitlines()
    rows = []
    sentences = 0
    sentence = None
    covered = set()
    for physical, line in enumerate(lines, start=1):
        if line.startswith("# sent_id = "):
            sentences += 1
            sentence = line[12:]
            covered.clear()
        if not line or line.startswith("#"):
            continue
        token, surface, lemma, part, _, features, *_ = line.split("\t")
        if "-" in token:
            low, high = map(int, token.split("-"))
            covered.update(range(low, high + 1))
            continue
        word = surface.upper()
        if not token.isdecimal() or int(token) in covered or not set(word) <= ALPHABET:
            continue
        case = next((feature[5:] for feature in features.split("|") if feature.startswith("Case=")), None)
        rows.append((physical, sentence, int(token), lemma.casefold(), part, case, word))
    assert sentences == 1000 and len({(r[1], r[2]) for r in rows}) == len(rows)
    return rows


def full_word_windows(rows):
    offsets = list(accumulate((len(r[-1]) for r in rows), initial=0))
    bounds = []
    for start, offset in enumerate(offsets):
        stop = bisect_left(offsets, offset + 1027, start + 1)
        if stop < len(offsets) and offsets[stop] == offset + 1027:
            bounds.append((start, stop))
    assert bounds == [(a, b) for _, a, b in intervals({0: rows}, 1027)]
    return bounds


def pack(bounds):
    selected = []
    need = 0
    for start, stop in bounds:
        if start >= need:
            selected.append((start, stop))
            need = stop
    return selected


def permute(words, mode, seed, roots):
    profiles = [all_cuts(word)[1] for word in words]
    buckets = defaultdict(list)
    shuffled = words.copy()
    rng = random.Random(seed)
    for i, parsed in enumerate(profiles):
        if parsed is None:
            continue
        stem, side, role = parsed
        key = roots[stem] if mode == "grade" else (len(stem), side, len(SUFFIXES[side][role]))
        buckets[key].append((i, stem, side, role))
    for entries in buckets.values():
        if mode == "ending" and len({roots[row[1]] for row in entries}) < 2:
            continue
        column = 1 if mode == "grade" else 3
        swaps = rng.sample([entry[column] for entry in entries], k=len(entries))
        for (i, stem, side, role), swap in zip(entries, swaps):
            new_stem, new_role = (swap, role) if mode == "grade" else (stem, swap)
            shuffled[i] = new_stem + SUFFIXES[side][new_role]
    assert sum(map(len, words)) == sum(map(len, shuffled))
    return shuffled, verify_null(words, shuffled, mode, roots)


def lexical_checks(records, alt, left_index, right_index, weak_role, raw_lines):
    left = records[left_index]
    right = records[right_index]
    for physical, _, index, lemma, part, case, form in (left, right):
        row = raw_lines[physical - 1].split("\t")
        assert int(row[0]) == index and row[1].upper() == form
        assert row[2].casefold() == lemma and row[3] == part
        flags = dict(item.split("=", 1) for item in row[5].split("|") if "=" in item)
        assert flags.get("Case") == case
    a, _, _ = all_cuts(left[-1])[1]
    b, _, _ = all_cuts(right[-1])[1]
    assert any(first == a and second == b and LABELS[grade] == alt
               for first, second, grade, _, _ in direct_sites(a, b, 1, 1))
    if None in (left[-2], right[-2]) or "_" in (left[3], right[3], left[4], right[4]):
        return "missing"
    if left[3:5] == right[3:5] and left[-2] == "Par" and right[-2] == ROLE_CASE[weak_role]:
        return "corroborated"
    return "unconfirmed"


def tagged_reference(records):
    groups = defaultdict(set)
    target, any_orientation = set(), set()
    for _, _, _, lemma, part, case, word in records:
        parsed = all_cuts(word)[1]
        if parsed and case == ROLE_CASE[parsed[-1]] and lemma != "_" and part != "_":
            groups[lemma, part].add((parsed[0], parsed[-1]))
    for key, words in groups.items():
        for (a, role_a), (b, role_b) in combinations(sorted(words), 2):
            if a == b or role_a == role_b:
                continue
            roles = {a: role_a, b: role_b}
            for strong, weak, alt, _, _ in direct_sites(a, b, 1, 1):
                any_orientation.add((LABELS[alt], *key))
                if roles[strong] == 1 and roles[weak] != 1:
                    target.add((LABELS[alt], *key))
    return target, any_orientation


def run():
    started = utc()
    begin = time.monotonic()
    rows = read_prose()
    raw_lines = unicodedata.normalize("NFC", SOURCE.read_text(encoding="utf-8")).splitlines()
    _, verse_records = physical_tokens()
    bounds = full_word_windows(rows)
    packed = pack(bounds)
    windows = random.Random(207041).sample(packed, k=min(32, len(packed)))
    english = [bundle["english"] for bundle in load(BULK / "test_words.json")]
    output = {"started_utc": started, "source_sha256": SOURCE_SHA, "source_bytes": SOURCE.stat().st_size,
              "tokens": len(rows), "letters": sum(len(r[-1]) for r in rows), "all_windows": len(bounds),
              "maximum_disjoint_windows": len(packed), "selected": windows, "settings": {}}
    for widths, policy in SETTINGS:
        licenses = training_profiles(verse_records, widths) if policy == "learned" else ALL
        full = RuneIndex(rows, widths)
        pairs = [full.window(start, stop, licenses) for start, stop in bounds]
        summary = {
            "licenses": len(licenses), "maximum_opportunities": max(opp for opp, _ in pairs),
            "maximum_hits": max(hits for _, hits in pairs),
            "windows_with_opportunity": sum(opp > 0 for opp, _ in pairs),
            "windows_with_hit": sum(hits > 0 for _, hits in pairs),
            "disjoint_windows_eligible_to_pass": len(pack([
                interval for interval, (opp, hits) in zip(bounds, pairs) if opp >= 5 and hits])),
            "packets": [],
        }
        qualities = defaultdict(Counter)
        numbers = defaultdict(Counter)
        examples = {}
        for i, (start, stop) in enumerate(windows):
            records = rows[start:stop]
            true = [r[-1] for r in records]
            authentic, _, families = independent_score(true, licenses, widths, check_pairs=True)
            other, mobility = {}, {}
            for arm, offset in (("ending", 0), ("grade", 1)):
                altered, motion = permute(true, arm, 2074102 + 2 * i + offset, families)
                other[arm] = independent_score(altered, licenses, widths, check_pairs=True)[0]
                mobility[arm] = motion
            other["english"] = independent_score(english[i], licenses, widths, check_pairs=True)[0]
            packet = {"finnish": authentic, **other}
            shapes = {arm: (packet[arm]["opportunities"], packet[arm]["hits"]) for arm in ARMS}
            assert shapes["finnish"] == full.window(start, stop, licenses)
            reference, freer = tagged_reference(records)
            for kind, keys in (("annotated_opportunities", reference), ("either_orientation", freer)):
                for alt, lemma, part in keys:
                    qualities[alt][kind] += 1
            confirmed = set()
            for alt, _, a, b, _, _, role in authentic["witnesses"]:
                status = lexical_checks(records, alt, a, b, role, raw_lines)
                qualities[alt][status] += 1
                examples.setdefault((alt, status), [records[a], records[b]])
                if status == "corroborated":
                    key = (alt, *records[a][3:5])
                    assert key in reference
                    confirmed.add(key)
            for alt, _, _ in confirmed:
                qualities[alt]["covered_annotated_opportunities"] += 1
            summary["packets"].append({"range": [start, stop], "shapes": shapes, "mobility": mobility})
            for arm in ARMS:
                opportunity, hits = shapes[arm]
                outcome = "abstain" if opportunity < 5 else ("pass" if hits else "fail")
                numbers[arm][outcome] += 1
                for alt, (n, h) in zip(LABELS, packet[arm]["alternations"]):
                    qualities[alt][f"{arm}_opportunities"] += n
                    qualities[alt][f"{arm}_hits"] += h
                    qualities[alt][f"{arm}_packet_coverage"] += n > 0
        replay_checks = 0
        for i, (a, b) in enumerate(bounds):
            if i % 173 == 0:
                direct, _, _ = independent_score([r[-1] for r in rows[a:b]], licenses, widths, check_pairs=True)
                assert (direct["opportunities"], direct["hits"]) == pairs[i]
                replay_checks += 1
        summary.update(outcomes=numbers, per_alternation=qualities, replay_checks=replay_checks,
                       examples=[[alt, status, records] for (alt, status), records in sorted(examples.items())])
        output["settings"][f"{widths[0]}/{widths[1]} {policy}"] = summary
        print(widths, policy, summary["maximum_opportunities"], summary["maximum_hits"], numbers, flush=True)
    output["finished_utc"] = utc()
    output["seconds"] = round(time.monotonic() - begin, 4)
    write(RESULTS / "prose.json", output)


if __name__ == "__main__":
    run()
