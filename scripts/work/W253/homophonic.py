"""Shared glyph-to-character chart, with independent first-occurrence replay."""

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from itertools import product
from pathlib import Path
import random
from string import ascii_uppercase
from time import perf_counter

import replay
from run import DECOYS, add_raw_header, file_hash, locations, plan_controls, shuffle_forms, write_json
from screen import (
    ARMS, FLOOR, FORM_IDS, FORMS, MARKER, PANELS, ROOT,
    Evaluation, Local, Training, common_prefix, evaluate, normalize, read_direct,
)


CONTROL_SEED = 253226621
SOURCE_SEED = 253226622
GLYPH_SEED = 253226623
ALPHABET = frozenset(ascii_uppercase)
PERMUTED_LABELS = tuple(x for x in range(83) if x != MARKER)
GLYPH_NULL_END = 1 + max(map(len, FORMS))
DRAW_CAP = 256


@dataclass(frozen=True)
class AliasPair:
    common: int
    predictions: tuple
    exact: bool

    @property
    def independent_correct(self):
        return len({actual for _, _, expected, actual in self.predictions
                    if expected == actual and actual in ALPHABET})


def binding(word, glyphs, reserved):
    chart = {}
    for i, (letter, glyph) in enumerate(zip(word, glyphs)):
        if glyph == reserved:
            return Local(glyphs, i, (i, i, "reserved")), {}
        if glyph in chart and chart[glyph][0] != letter:
            return Local(glyphs, i, (chart[glyph][1], i, "glyph_collision")), {}
        chart.setdefault(glyph, (letter, i))
    return Local(glyphs, len(word), ()), {g: letter for g, (letter, _) in chart.items()}


def held_predictions(word, glyphs, start, chart, letters_only):
    return tuple((i, glyphs[i], chart[glyphs[i]], word[i]) for i in range(start, len(word))
                 if glyphs[i] in chart and (not letters_only or word[i] in ALPHABET))


def aliases(word, glyphs):
    allowed = defaultdict(set)
    for letter, glyph in zip(word, glyphs):
        allowed[letter].add(glyph)
    return {letter: tuple(sorted(labels)) for letter, labels in sorted(allowed.items())}


def verify_encoding(word, glyphs, chart):
    assert "".join(chart[g] for g in glyphs) == word
    options = aliases(word, glyphs)
    choice = tuple(options[c].index(g) for c, g in zip(word, glyphs))
    assert tuple(options[c][i] for c, i in zip(word, choice)) == glyphs


def direct(bodies, forms, arm):
    local, training, pairs = {}, {}, {}
    for panel, body in enumerate(bodies):
        assert body[0] == MARKER
        for form, word in enumerate(forms):
            glyphs = body[arm.start:arm.start + len(word)]
            local[panel, form], _ = binding(word, glyphs, arm.reserved)
            if panel < 6:
                cut = 2 * len(word) // 3
                train, chart = binding(word[:cut], glyphs[:cut], arm.reserved)
                tail = held_predictions(word, glyphs, cut, chart, letters_only=False)
                training[panel, form] = Training(cut, tuple(sorted(chart.items())) if train.exact else None, tail)

    common = {(a, b): common_prefix(forms[a], forms[b]) for a, b in product(range(4), repeat=2)}
    for (first, left), train in training.items():
        left_match = local[first, left]
        chart = dict(train.bindings or ())
        for second, right in product(range(6, 9), range(4)):
            if left == right:
                continue
            right_match = local[second, right]
            lcp = common[left, right]
            predictions = held_predictions(forms[right], right_match.glyphs, lcp, chart, letters_only=True)
            exact = False
            if left_match.exact and right_match.exact:
                word = forms[left] + forms[right]
                glyphs = left_match.glyphs + right_match.glyphs
                merged, extension = binding(word, glyphs, arm.reserved)
                exact = merged.exact
                if exact:
                    assert all(extension[g] == letter for g, letter in chart.items())
                    verify_encoding(word, glyphs, extension)
            pairs[first, left, second, right] = AliasPair(lcp, predictions, exact)
    return Evaluation(local, training, pairs)


def oracle_match(word, glyphs, framed):
    for i, first in enumerate(replay.signature(glyphs)):
        if framed and glyphs[i] == 66:
            return Local(glyphs, i, (i, i, "reserved"))
        if word[i] != word[first]:
            return Local(glyphs, i, (first, i, "glyph_collision"))
    return Local(glyphs, len(word), ())


def oracle_hold(word, glyphs, begin, training_word, training_values, letters_only):
    predictions = []
    for i in range(begin, len(word)):
        glyph = glyphs[i]
        if glyph in training_values and (not letters_only or word[i] != " "):
            predictions.append((i, glyph, training_word[training_values.index(glyph)], word[i]))
    return tuple(predictions)


def oracle(raw, original_forms, arm):
    raw_start = 2 if arm.start else 1
    framed = raw_start == 2
    forms = tuple(word if arm.spaces else "".join(word.split(" ")) for word in original_forms)
    local, training, pairs = {}, {}, {}
    for panel, raw_values in enumerate(raw):
        assert raw_values[1] == 66
        for form, word in enumerate(forms):
            glyphs = tuple(raw_values[i] for i in range(raw_start, raw_start + len(word)))
            match = oracle_match(word, glyphs, framed)
            local[panel, form] = match
            if panel < 6:
                cut = len(word) - (len(word) + 2) // 3
                if match.compatible < cut:
                    training[panel, form] = Training(cut, None, ())
                else:
                    values = glyphs[:cut]
                    chart = tuple((g, word[values.index(g)]) for g in sorted(set(values)))
                    tail = oracle_hold(word, glyphs, cut, word[:cut], values, letters_only=False)
                    training[panel, form] = Training(cut, chart, tail)

    lcp = {(a, b): next((i for i, (x, y) in enumerate(zip(forms[a], forms[b])) if x != y),
                        min(len(forms[a]), len(forms[b]))) for a, b in product(range(4), repeat=2)}
    for (first, left), train in training.items():
        left_values = local[first, left].glyphs
        training_values = () if train.bindings is None else left_values[:train.cut]
        for second in range(6, 9):
            for right in range(4):
                if left == right:
                    continue
                right_match = local[second, right]
                common = lcp[left, right]
                predictions = oracle_hold(forms[right], right_match.glyphs, common,
                                          forms[left][:train.cut], training_values, letters_only=True)
                exact = False
                if local[first, left].exact and right_match.exact:
                    source = forms[left] + forms[right]
                    glyphs = left_values + right_match.glyphs
                    firsts = replay.signature(glyphs)
                    exact = all(source[i] == source[j] for i, j in enumerate(firsts))
                    if exact:
                        assert "".join(source[j] for j in firsts) == source
                        assert tuple(glyphs[j] for j in firsts) == glyphs
                pairs[first, left, second, right] = AliasPair(common, predictions, exact)
    return Evaluation(local, training, pairs)


def crosscheck(bodies, raw, original_forms, arm):
    main = direct(bodies, normalize(original_forms, arm), arm)
    other = oracle(raw, original_forms, arm)
    assert main == other
    assert (len(main.local), len(main.training), len(main.pairs)) == (36, 24, 216)
    return main


def build_plant(plan, rng):
    first, left, second, right = plan.target
    arm = plan.arm
    forms = normalize(FORMS, arm)
    names = sorted(set("".join(forms)))
    names_with_unfixed_codes = [c for c in names for _ in range(3 if c == "N" else 2)]
    if not arm.start:
        names_with_unfixed_codes.remove("I")
    chart = {c: [] for c in names}
    if not arm.start:
        chart["I"].append(MARKER)
    for c, g in zip(names_with_unfixed_codes, rng.sample(PERMUTED_LABELS, len(names_with_unfixed_codes))):
        chart[c].append(g)
    unused = set(PERMUTED_LABELS) - {g for group in chart.values() for g in group}
    filler = sorted(unused)[:2]
    true_forms = {first: forms[left], second: forms[right]}
    bodies = []
    for panel in range(9):
        word = true_forms.get(panel, "")
        values = [MARKER] if arm.start or not word else []
        counts = Counter()
        for letter in word:
            counts[letter] += 1
            g = chart[letter][0]
            if letter == "N" and counts["N"] == 2:
                g = chart["N"][1 if panel == first else 2]
            elif values and values[-1] == g:
                g = chart[letter][1]
            values.append(g)
        while len(values) < 64:
            values.append(filler[0] if values[-1] != filler[0] else filler[1])
        assert values[0] == MARKER and all(a != b for a, b in zip(values, values[1:]))
        bodies.append(tuple(values))
    return tuple(bodies), chart


def qualify(check):
    return [key for key, row in check.pairs.items() if row.exact and row.independent_correct >= FLOOR]


def controls():
    rng = random.Random(CONTROL_SEED)
    proofs = []
    for plan in plan_controls():
        target = plan.target
        first, left, second, right = target
        arm = plan.arm
        forms = normalize(FORMS, arm)
        bodies, chart = build_plant(plan, rng)
        positive = crosscheck(bodies, add_raw_header(bodies), FORMS, arm)
        trained = positive.training[first, left]
        pair = positive.pairs[target]
        assert pair.exact and pair.independent_correct >= FLOOR
        assert trained.bindings is not None
        assert all(wanted == actual for _, _, wanted, actual in trained.tail)
        assert not evaluate(bodies, forms, arm).pairs[target].exact
        for panel, form in ((first, left), (second, right)):
            observed = positive.local[panel, form].glyphs
            assert all(g in chart[c] for c, g in zip(forms[form], observed))
            assert positive.local[panel, form].exact

        i = next(i for i, _, expected, actual in pair.predictions if expected == actual and actual != "N")
        new_glyph = chart["N"][1]
        assert dict(trained.bindings)[new_glyph] == "N"
        assert new_glyph not in positive.local[second, right].glyphs
        changed = arm.start + i
        mutated = list(bodies[second])
        assert mutated[changed] != new_glyph
        mutated[changed] = new_glyph
        assert sum(a != b for a, b in zip(bodies[second], mutated)) == 1
        negative_bodies = tuple(tuple(mutated) if panel == second else body for panel, body in enumerate(bodies))
        negative = crosscheck(negative_bodies, add_raw_header(negative_bodies), FORMS, arm)
        assert negative.local[first, left].exact and negative.local[second, right].exact
        assert negative.training[first, left] == trained
        assert not negative.pairs[target].exact
        assert (i, new_glyph, "N", forms[right][i]) in negative.pairs[target].predictions
        proofs.append({
            "arm": arm.name, "target": target, "chart": chart, "changed_body_cell": changed,
            "changed_equation": (i, new_glyph, "N", forms[right][i]),
            "positive": asdict(pair), "negative": asdict(negative.pairs[target]),
            "all_positive_qualified": qualify(positive), "all_negative_qualified": qualify(negative),
        })
    return proofs


def column_null(bodies, rng):
    new = [list(body) for body in bodies]
    attempts = 0
    for i in range(1, GLYPH_NULL_END):
        for _ in range(DRAW_CAP):
            attempts += 1
            permutation = dict(zip(PERMUTED_LABELS, rng.sample(PERMUTED_LABELS, len(PERMUTED_LABELS))))
            mapped = tuple(permutation.get(body[i], MARKER) for body in bodies)
            if any(g == new[n][i - 1] for n, g in enumerate(mapped)):
                continue
            if i == GLYPH_NULL_END - 1 and any(g == bodies[n][i + 1] for n, g in enumerate(mapped)):
                continue
            for n, g in enumerate(mapped):
                new[n][i] = g
            break
        else:
            raise RuntimeError(f"column {i} exceeded the null draw cap")
        assert replay.signature(body[i] for body in new) == replay.signature(body[i] for body in bodies)
    for before, after in zip(bodies, new):
        assert before[0] == after[0]
        assert before[GLYPH_NULL_END:] == tuple(after[GLYPH_NULL_END:])
        assert all((a == MARKER) == (b == MARKER) for a, b in zip(before, after))
        assert all(a != b for a, b in zip(after, after[1:]))
    return tuple(tuple(body) for body in new), attempts


def null_record(rows):
    return {
        "maximum": max(row.score for row in rows),
        "local_exact": sum(p.exact for row in rows for p in row.local.values()),
        "joint_exact": sum(p.exact for row in rows for p in row.pairs.values()),
        "legal_training": sum(p.bindings is not None for row in rows for p in row.training.values()),
    }


def describe(check, physical, arm):
    forms = normalize(FORMS, arm)
    local_matches = []
    smallest_conflict = Counter()
    for (panel, form), match in check.local.items():
        if match.exact:
            word = forms[form]
            inventory = aliases(word, match.glyphs)
            local_matches.append({
                "panel": PANELS[panel], "form": FORM_IDS[form], "text": word, "glyphs": match.glyphs,
                "aliases": inventory, "extra_aliases": sum(len(values) - 1 for values in inventory.values()),
                "maximum_aliases": max(map(len, inventory.values())),
            })
        else:
            left, right, reason = match.conflict
            smallest_conflict[(right, reason)] += 1
    joint_matches = []
    for (first, left, second, right), pair in check.pairs.items():
        if pair.exact:
            inventory = aliases(forms[left] + forms[right],
                                check.local[first, left].glyphs + check.local[second, right].glyphs)
            joint_matches.append({
                "first_panel": PANELS[first], "first_form": FORM_IDS[left], "first_text": forms[left],
                "second_panel": PANELS[second], "second_form": FORM_IDS[right], "second_text": forms[right],
                **asdict(pair), "distinct_correct": pair.independent_correct,
                "extra_aliases": sum(len(values) - 1 for values in inventory.values()),
                "maximum_aliases": max(map(len, inventory.values())),
            })
    # Record one independent physical witness for the earliest conflict.
    witnesses = [(match.conflict[1], panel, form, match.conflict)
                 for (panel, form), match in check.local.items() if match.conflict]
    witness = None
    if witnesses:
        _, panel, form, (left, right, reason) = min(witnesses)
        witness = {"panel": PANELS[panel], "form": FORM_IDS[form], "reason": reason,
                   "letters": [forms[form][i] for i in (left, right)],
                   "locations": locations(physical, panel, arm, (left, right))}
    return {
        **null_record((check,)),
        "local_matches": local_matches, "joint_matches": joint_matches, "earliest_conflict": witness,
        "conflict_histogram": {f"{i}-{reason}": count for (i, reason), count in smallest_conflict.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    clock = perf_counter()
    note = (ROOT / "notes/work/WORK_W253.md").read_text()
    protocol = note.split("### Follow-up 1 — Shared homophonic chart\n", 1)[1].split("\nPending.\n", 1)[0].split("\n#### Outcome\n", 1)[0]
    from hashlib import sha256
    protocol_digest = sha256(protocol.encode()).hexdigest()
    proofs = controls()
    controls_done = perf_counter()
    print(f"Follow-up controls passed ({controls_done - clock:.3f}s)", flush=True)

    raw, bodies = read_direct()
    independent_raw, physical = replay.read_physical()
    assert raw == independent_raw
    eye = {arm.name: describe(crosscheck(bodies, independent_raw, FORMS, arm), physical, arm) for arm in ARMS}
    observed = max(row["maximum"] for row in eye.values())
    source_rng = random.Random(SOURCE_SEED)
    glyph_rng = random.Random(GLYPH_SEED)
    source_counts, glyph_counts = [], []
    for _ in range(DECOYS):
        words = shuffle_forms(source_rng)
        source_counts.append(null_record(tuple(crosscheck(bodies, independent_raw, words, arm) for arm in ARMS)))
        alternative, attempts = column_null(bodies, glyph_rng)
        mutant_raw = add_raw_header(alternative)
        glyph_counts.append({
            **null_record(tuple(crosscheck(alternative, mutant_raw, FORMS, arm) for arm in ARMS)),
            "attempts": attempts,
        })
    tails = {null: (1 + sum(row["maximum"] >= observed for row in rows), DECOYS + 1)
             for null, rows in (("source", source_counts), ("glyph", glyph_counts))}
    print(json_summary(eye, tails), flush=True)
    write_json("homophonic.json", {
        "started_utc": args.started_utc, "control_seconds": controls_done - clock,
        "elapsed_seconds": perf_counter() - clock, "control_seed": CONTROL_SEED, "controls": proofs,
        "source_seed": SOURCE_SEED, "source_null": source_counts, "glyph_seed": GLYPH_SEED,
        "glyph_null": glyph_counts, "glyph_null_end": GLYPH_NULL_END, "tail_fractions": tails,
        "protocol_sha256": protocol_digest, "script_sha256": file_hash(Path(__file__)),
        "eye": eye, "observed_maximum": observed,
    })


def json_summary(eye, tails):
    import json
    rows = {name: {key: row[key] for key in ("local_exact", "joint_exact", "legal_training", "maximum")}
            for name, row in eye.items()}
    return json.dumps({"eye": rows, "tails": tails}, sort_keys=True)


if __name__ == "__main__":
    main()
