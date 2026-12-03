"""Census of candidate ambiguity, window richness and source-withheld nulls."""

import time
from collections import Counter, defaultdict
from dataclasses import asdict

from model import (
    ROOT, W012, WINDOWS, Index, pattern, tagged, verse_menu, write_receipt,
)
from audit import RESIDUE, audit_menu, direct_types
from replay import words

UNION = slice(2, 30)
COMMON = slice(6, 28)
DISPLACED = slice(7, 31)
MODES = ("left", "right", "joint", "overlap", "union", "oracle")


def pair_bits(sequence):
    """Encode the lower triangle of the equality matrix in one integer."""
    earlier = {}
    rows = 0
    for column, value in enumerate(sequence):
        matching = earlier.get(value, 0)
        rows = (rows << column) | matching
        earlier[value] = matching | (1 << column)
    return rows


def keys(sequence, partition):
    left, right = (partition(sequence[span]) for span in WINDOWS)
    return left, right, (left, right), partition(sequence[COMMON]), partition(sequence[UNION])


def oracle_key(source):
    return RESIDUE[source[0]], RESIDUE[source[1]], source[UNION]


def no_doubles_by_source(text):
    """Equal adjacent emitted types require equal letters and a zero residue sum."""
    return all(
        text[i] != text[i + 1] or sum(RESIDUE[a] for a in text[i - 2:i + 1]) % 3
        for i in range(UNION.start, UNION.stop - 1)
    )


def compute_lookup(index):
    forward = [defaultdict(list) for _ in MODES]
    cross = [{} for _ in MODES]
    cross_backward = [{} for _ in MODES]
    features = {}
    for text in index.strings:
        primary = tagged(text)
        independent = direct_types(text)
        assert primary == independent
        usual = (*keys(primary, pattern), oracle_key(text))
        alternate = (*keys(independent, pair_bits), independent[UNION])
        for lookup, rename, inverse, key, other_key in zip(
            forward, cross, cross_backward, usual, alternate,
        ):
            assert rename.setdefault(key, other_key) == other_key
            assert inverse.setdefault(other_key, key) == key
            lookup[key].append(text)
        no_doubles = all(a != b for a, b in zip(primary[2:29], primary[3:30]))
        assert no_doubles == no_doubles_by_source(text)
        offset_key = pattern(primary[DISPLACED])
        assert (offset_key == usual[1]) == (pair_bits(independent[DISPLACED]) == alternate[1])
        features[text] = usual, no_doubles, offset_key
    assert forward[2] == index.joint
    return forward, features


def quantiles(hist):
    if not hist:
        return []
    levels = (0, 0.25, 0.5, 0.75, 0.95, 1)
    target = [int(level * (sum(hist.values()) - 1)) for level in levels]
    running = 0
    outcome = []
    for value, count in sorted(hist.items()):
        running += count
        while len(outcome) < len(target) and running > target[len(outcome)]:
            outcome.append(value)
    return outcome


def measure(rows, index, lookups, features, runes_by_text, line_lengths):
    counts = defaultdict(Counter)
    views = defaultdict(lambda: defaultdict(Counter))
    richness = Counter()
    examples = defaultdict(list)
    for row in rows:
        text = row.text
        keys, clean, shifted_right = features[text]
        hits = [lookup[key] for lookup, key in zip(lookups, keys)]
        left, right, joint, overlap, union, oracle = (len(bucket) for bucket in hits)
        assert 1 <= oracle <= union <= joint <= min(left, right) <= max(left, right) <= overlap

        discarded = set(hits[2]) - {text}
        withheld_rune = {other for other in discarded if runes_by_text[other] - {row.rune}}
        shifted = index.joint.get((keys[0], shifted_right), ())
        shift_overlap = pattern(keys[0][4:]) == pattern(shifted_right[:22])
        assert shift_overlap or not shifted

        rich = index.richness[text]
        shape = ["all"]
        if clean:
            shape.append("no_doubles")
            if rich[0] >= 23 and rich[1] >= 21:
                shape.append("no_doubles_at_most_three_excess")
            if rich[0] >= 24 and rich[1] >= 22:
                shape.append("no_doubles_at_most_two_excess")
        if line_lengths[row.line] >= 32 and row.word == 0:
            shape.append("start_and_finish_on_one_verse_line")

        for group in shape:
            stat = counts[group]
            stat["sources"] += 1
            stat["joint_resolves_both_ambiguous"] += joint == 1 and left > 1 and right > 1
            stat["joint_narrows_both"] += joint < min(left, right)
            stat["union_resolves_joint_ambiguity"] += joint > 1 and union == 1
            stat["oracle_resolves_joint_ambiguity"] += joint > 1 and oracle == 1
            stat["invisible_edge_ambiguity_under_oracle"] += oracle > 1
            stat["withheld_truth_nonempty"] += bool(discarded)
            stat["withheld_truth_singleton"] += len(discarded) == 1
            stat["withheld_rune_nonempty"] += bool(withheld_rune)
            stat["withheld_rune_singleton"] += len(withheld_rune) == 1
            stat["displaced_overlap_agrees"] += shift_overlap
            stat["displaced_nonempty"] += bool(shifted)
            stat["displaced_singleton"] += len(shifted) == 1
            stat["displaced_original_retained"] += text in shifted
            for name, bucket in zip(MODES, hits):
                views[group][name][len(bucket)] += 1

        richness["/".join(map(str, rich))] += 1
        for label, alternatives in (
            ("joint_resolution", hits[0] + hits[1] if joint == 1 and left > 1 and right > 1 else []),
            ("oracle_ambiguity", hits[5] if oracle > 1 else []),
            ("withheld_impostor", sorted(discarded) if len(discarded) == 1 else []),
            ("displaced_candidate", shifted),
        ):
            if alternatives and len(examples[label]) < 4:
                examples[label].append({
                    "source": asdict(row), "alternatives": alternatives[:10],
                    "counts": dict(zip(MODES, (len(bucket) for bucket in hits))),
                })

    return {
        "by_group": {group: {
            **stat,
            "views": {mode: {
                "singletons": hist[1], "quantiles_min_p25_p50_p75_p95_max": quantiles(hist),
                "size_histogram": hist,
            } for mode, hist in views[group].items()},
        } for group, stat in counts.items()},
        "richness": richness,
        "examples": examples,
    }


def physical_line_lengths(path):
    lines = W012.upper_nfc(path.read_text(encoding="utf-8-sig")).splitlines()
    by_line = {}
    for i, line in enumerate(lines, 1):
        length = sum(map(len, W012.WORDS.findall(line)))
        assert length == sum(map(len, words(line)))
        by_line[i] = length
    return by_line


def edition(language, inputs):
    path = W012.CORPORA[language]
    placements, alphabet = verse_menu(language, path, inputs)
    independent, alternate_alphabet = audit_menu(language, ROOT / path)
    assert placements == independent and set(alphabet) == alternate_alphabet
    index = Index(placements)
    lookups, features = compute_lookup(index)
    rune_by_text = defaultdict(set)
    first_placement = {}
    for row in placements:
        rune_by_text[row.text].add(row.rune)
        first_placement.setdefault(row.text, row)
    line_lengths = physical_line_lengths(ROOT / path)
    later_lines = [row for row in placements if row.word == 0 and row.rune >= 26]
    result = {
        "signature_bijections_verified": len(index.strings) * len(MODES),
        "distinct_strings": measure(
            first_placement.values(), index, lookups, features, rune_by_text, line_lengths,
        ),
        "later_verse_line_starts": measure(
            later_lines, index, lookups, features, rune_by_text, line_lengths,
        ),
    }
    stats = result["later_verse_line_starts"]["by_group"]["all"]
    result["material_improvement"] = 20 * stats["joint_resolves_both_ambiguous"] >= stats["sources"]
    return result


def main():
    utc = W012.utc()
    start = time.perf_counter()
    inputs = {}
    editions = {language: edition(language, inputs) for language in ("EN", "FI")}
    receipt = {"start": utc, "finish": W012.utc(), "seconds": time.perf_counter() - start,
               "inputs": inputs, "editions": editions}
    write_receipt("census.json", receipt)
    for language, data in editions.items():
        counts = data["later_verse_line_starts"]["by_group"]
        print(language, data["material_improvement"], {
            group: counts[group]["sources"] for group in counts
        }, flush=True)


if __name__ == "__main__":
    main()
