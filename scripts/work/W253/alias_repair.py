"""Exact collision counts for shared homophony with one erasure per span."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import random
from time import perf_counter

from homophonic import build_plant, column_null
from repair import Setting, retained
import replay
from run import DECOYS, PlantPlan, add_raw_header, file_hash, shuffle_forms, write_json
from screen import Arm, FLOOR, FORM_IDS, FORMS, MARKER, PANELS, ROOT, common_prefix, read_direct


TINY_SEED = 253226641
CONTROL_SEED = 253226642
SOURCE_SEED = 253226643
COLUMN_SEED = 253226644
SETTINGS = tuple(Setting(start, spaces, False) for start, spaces in product(range(3), (True, False)))
PAIR_KEYS = tuple((first, left, second, right)
                  for first, left, second, right in product(range(6), range(4), range(6, 9), range(4))
                  if left != right)


def minimum_erasure(word, glyphs, reserved):
    groups = defaultdict(Counter)
    for letter, glyph in zip(word, glyphs):
        groups[glyph][letter] += 1
    return sum(sum(counts.values()) - (0 if g == reserved else max(counts.values()))
               for g, counts in groups.items())


def independent_minimum(word, glyphs, reserved):
    kept = 0
    for label in set(glyphs) - {reserved}:
        letters = tuple(word[i] for i, glyph in enumerate(glyphs) if glyph == label)
        kept += max(letters.count(c) for c in set(letters))
    return len(glyphs) - kept


def cross_conflicts(word_a, a, word_b, b):
    return tuple((i, j) for j, (letter, glyph) in enumerate(zip(word_b, b))
                 for i, (other_letter, other_glyph) in enumerate(zip(word_a, a))
                 if glyph == other_glyph and letter != other_letter)


def oracle_ok(word, glyphs, reserved):
    return reserved not in glyphs and all(word[i] == word[j] for i, j in enumerate(replay.signature(glyphs)))


def local_options(word, observed, reserved):
    forbidden = [(i, i) for i, g in enumerate(observed) if g == reserved]
    conflicts = forbidden + list(cross_conflicts(word, observed, word, observed))
    if conflicts:
        possible = set(conflicts[0])
        for conflict in conflicts[1:]:
            possible.intersection_update(conflict)
        direct = tuple(sorted(possible))
    else:
        direct = (None, *range(len(word)))
    other = tuple(i for i in (None, *range(len(word)))
                  if oracle_ok(retained(word, i), retained(observed, i), reserved))
    assert direct == other
    return direct


def joint_options(word_a, a, options_a, word_b, b, options_b, reserved):
    if not options_a or not options_b:
        return ()
    cross = cross_conflicts(word_a, a, word_b, b)
    direct, independent = [], []
    for left, right in product(options_a, options_b):
        if all(i == left or j == right for i, j in cross):
            direct.append((left, right))
        source = retained(word_a, left) + retained(word_b, right)
        glyphs = retained(a, left) + retained(b, right)
        if oracle_ok(source, glyphs, reserved):
            independent.append((left, right))
    assert direct == independent
    return tuple(direct)


def predicted_letters(word_a, a, drop_a, word_b, b, drop_b):
    cut = 2 * len(word_a) // 3
    common = common_prefix(word_a, word_b)
    trained_word = retained(word_a[:cut], drop_a)
    trained_values = retained(a[:cut], drop_a)
    chart = dict(zip(trained_values, trained_word))
    agreed = {letter for i, (letter, glyph) in enumerate(zip(word_b, b))
              if i >= common and i != drop_b and letter != " " and chart.get(glyph) == letter}
    other = set()
    for i in range(common, len(word_b)):
        if i == drop_b or word_b[i] == " " or b[i] not in trained_values:
            continue
        if trained_word[trained_values.index(b[i])] == word_b[i]:
            other.add(word_b[i])
    assert agreed == other
    # Retain exact per-cell alias choices as a verification witness.
    chars = retained(word_a, drop_a) + retained(word_b, drop_b)
    values = retained(a, drop_a) + retained(b, drop_b)
    aliases = defaultdict(set)
    for c, g in zip(chars, values):
        aliases[c].add(g)
    alias_order = {c: sorted(group) for c, group in aliases.items()}
    codes = tuple(alias_order[c].index(g) for c, g in zip(chars, values))
    assert tuple(alias_order[c][i] for c, i in zip(chars, codes)) == values
    decoding = dict(zip(values, chars))
    assert tuple(decoding[g] for g in values) == chars
    return "".join(sorted(agreed))


def run_setting(bodies, raw, original_forms, setting, census=False):
    words = original_forms if setting.spaces else tuple(word.replace(" ", "") for word in original_forms)
    reserved = setting.reserved
    values, options = {}, {}
    for panel, body in enumerate(bodies):
        assert body[0] == raw[panel][1] == MARKER
        for form, word in enumerate(words):
            observed = body[setting.start:setting.start + len(word)]
            assert observed == tuple(raw[panel][i] for i in range(1 + setting.start, 1 + setting.start + len(word)))
            values[panel, form] = observed
            options[panel, form] = local_options(word, observed, reserved)
    cases = []
    min_histogram = Counter()
    for first, left, second, right in PAIR_KEYS:
        left_word, right_word = words[left], words[right]
        a, b = values[first, left], values[second, right]
        joint = joint_options(left_word, a, options[first, left], right_word, b, options[second, right], reserved)
        if census:
            low = minimum_erasure(left_word + right_word, a + b, reserved)
            assert low == independent_minimum(left_word + right_word, a + b, reserved)
            min_histogram[low] += 1
            if joint:
                assert low <= min((x is not None) + (y is not None) for x, y in joint)
        if joint:
            witnesses = [(x, y, predicted_letters(left_word, a, x, right_word, b, y)) for x, y in joint]
            best = max(len(letters) for _, _, letters in witnesses)
            cases.append({
                "first_panel": PANELS[first], "first_form": FORM_IDS[left], "first_text": left_word,
                "second_panel": PANELS[second], "second_form": FORM_IDS[right], "second_text": right_word,
                "erasure_choice_count": len(joint), "score": best,
                "best": [(x, y, letters) for x, y, letters in witnesses if len(letters) == best],
            })
    return {
        "local_exact": sum(None in choices for choices in options.values()),
        "local_with_cap": sum(bool(choices) for choices in options.values()),
        "local_by_form": {FORM_IDS[i]: sum(bool(options[p, i]) for p in range(9)) for i in range(4)},
        "joint_with_cap": len(cases), "score": max((row["score"] for row in cases), default=0),
        "pairs": cases, "minimum_total_histogram": dict(min_histogram),
    }


def all_subsets(word, glyphs, reserved):
    legal = []
    for n in range(len(word) + 1):
        for dropped in combinations(range(len(word)), n):
            left = [(letter, glyph) for i, (letter, glyph) in enumerate(zip(word, glyphs)) if i not in dropped]
            same_name = all(a == b for (a, x), (b, y) in combinations(left, 2) if x == y)
            if same_name and all(glyph != reserved for _, glyph in left):
                legal.append(dropped)
    return legal


def tiny_controls():
    rng = random.Random(TINY_SEED)
    distribution = Counter()
    for case in range(96):
        word_a, word_b = ("".join(rng.choices("ABC", k=rng.randint(2, 4))) for _ in range(2))
        a, b = (tuple(rng.choices((0, 1, 2, MARKER), k=len(word))) for word in (word_a, word_b))
        reserved = MARKER if case % 2 else None
        options_a, options_b = (local_options(word, values, reserved)
                                for word, values in ((word_a, a), (word_b, b)))
        for word, glyphs, options in ((word_a, a, options_a), (word_b, b, options_b)):
            expected = {None if not dropped else dropped[0]
                        for dropped in all_subsets(word, glyphs, reserved) if len(dropped) <= 1}
            assert set(options) == expected
        legal = all_subsets(word_a + word_b, a + b, reserved)
        best = min(map(len, legal))
        assert best == minimum_erasure(word_a + word_b, a + b, reserved)
        assert best == independent_minimum(word_a + word_b, a + b, reserved)
        expected = set()
        for dropped in legal:
            left = [i for i in dropped if i < len(a)]
            right = [i - len(a) for i in dropped if i >= len(a)]
            if len(left) <= 1 and len(right) <= 1:
                expected.add((left[0] if left else None, right[0] if right else None))
        assert set(joint_options(word_a, a, options_a, word_b, b, options_b, reserved)) == expected
        distribution[best] += 1
    return dict(distribution)


def full_controls():
    rng = random.Random(CONTROL_SEED)
    detail = []
    for setting, (left, right) in product(SETTINGS, ((1, 2), (2, 3))):
        arm = Arm(min(1, setting.start), setting.spaces)
        words = FORMS if arm.spaces else tuple(word.replace(" ", "") for word in FORMS)
        word_a, word_b = words[left], words[right]
        common = common_prefix(word_a, word_b)
        cut = 2 * len(word_a) // 3
        eligible = tuple(i for i, c in enumerate(word_b) if i >= common and c != " " and c in word_a[:cut])
        plan = PlantPlan(arm, (0, left, 6, right), cut, common, eligible)
        bodies, _ = build_plant(plan, rng)
        if setting.start == 2:
            spacer = min(set(range(83)).difference(g for body in bodies for g in body))
            bodies = tuple((body[0], spacer, *body[1:]) for body in bodies)
        a, b = (list(bodies[i][setting.start:setting.start + len(word)])
                for i, word in ((0, word_a), (6, word_b)))
        first_bad, second_bad = len(a) - 1, len(b) - 1
        left_conflict, right_conflict = (next(i for i, (c, g) in enumerate(zip(word, values))
                                              if c != word[-1] and g != MARKER)
                                         for word, values in ((word_a, a), (word_b, b)))
        a[first_bad], b[second_bad] = a[left_conflict], b[right_conflict]
        a, b = tuple(a), tuple(b)
        options_a, options_b = (local_options(word, values, setting.reserved)
                                for word, values in ((word_a, a), (word_b, b)))
        assert None not in options_a and None not in options_b
        assert (first_bad, second_bad) in joint_options(word_a, a, options_a, word_b, b, options_b,
                                                        setting.reserved)
        letters = predicted_letters(word_a, a, first_bad, word_b, b, second_bad)
        assert len(letters) >= FLOOR
        corrupt_u, corrupt_v = next(
            (u, v) for u, v in combinations(range(second_bad), 2)
            if right_conflict not in (u, v) and word_b[u] != word_b[v] and b[u] != MARKER
        )
        negative_b = tuple(b[corrupt_u] if i == corrupt_v else g for i, g in enumerate(b))
        assert not local_options(word_b, negative_b, setting.reserved)
        negative_min = minimum_erasure(word_b, negative_b, setting.reserved)
        assert negative_min >= 2
        assert negative_min == independent_minimum(word_b, negative_b, setting.reserved)
        detail.append({
            "setting": setting.name, "pair": (FORM_IDS[left], FORM_IDS[right]),
            "positive_erasures": (first_bad, second_bad), "predicted_letters": letters,
            "negative_conflicts": ((right_conflict, second_bad), (corrupt_u, corrupt_v)),
            "negative_minimum": negative_min,
        })
    return detail


def null_run(bodies, raw, words):
    checked = [run_setting(bodies, raw, words, setting) for setting in SETTINGS]
    return {"score": max(row["score"] for row in checked),
            "local_with_cap": sum(row["local_with_cap"] for row in checked),
            "joint_with_cap": sum(row["joint_with_cap"] for row in checked)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    clock = perf_counter()
    note = (ROOT / "notes/work/WORK_W253.md").read_text()
    protocol = note.split("### Follow-up 3 — One damaged cell per invocation under homophony\n", 1)[1]
    protocol = protocol.split("\nPending.\n", 1)[0].split("\n#### Outcome\n", 1)[0]
    tiny = tiny_controls()
    plants = full_controls()
    print(f"Alias-repair controls passed ({perf_counter() - clock:.3f}s)", flush=True)

    raw, bodies = read_direct()
    independent_raw, _ = replay.read_physical()
    assert raw == independent_raw
    eye = {setting.name: run_setting(bodies, independent_raw, FORMS, setting, census=True)
           for setting in SETTINGS}
    score = max(row["score"] for row in eye.values())
    source_rng = random.Random(SOURCE_SEED)
    column_rng = random.Random(COLUMN_SEED)
    source_null, column_nulls = [], []
    for _ in range(DECOYS):
        source_null.append(null_run(bodies, independent_raw, shuffle_forms(source_rng)))
        permuted, attempts = column_null(bodies, column_rng)
        column_nulls.append({**null_run(permuted, add_raw_header(permuted), FORMS), "attempts": attempts})
    tails = {null: [1 + sum(row["score"] >= score for row in rows), DECOYS + 1]
             for null, rows in (("source", source_null), ("column", column_nulls))}
    write_json("alias_repair.json", {
        "started_utc": args.started_utc, "seconds": perf_counter() - clock,
        "script_sha256": file_hash(Path(__file__)), "protocol_sha256": sha256(protocol.encode()).hexdigest(),
        "tiny_seed": TINY_SEED, "tiny_minimum_histogram": tiny,
        "control_seed": CONTROL_SEED, "controls": plants,
        "eye": eye, "observed_maximum": score, "tails": tails, "source_seed": SOURCE_SEED,
        "source_null": source_null, "column_seed": COLUMN_SEED, "column_null": column_nulls,
    })
    for name, row in eye.items():
        print(name, "local", row["local_with_cap"], "joint", row["joint_with_cap"], "score", row["score"])
    print(f"Tails {tails}. Elapsed {perf_counter() - clock:.3f}s")


if __name__ == "__main__":
    main()
