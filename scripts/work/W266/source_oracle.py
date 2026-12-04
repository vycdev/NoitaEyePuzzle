"""Enumerate the planted-source oracle, with and without local chart drift."""

import time
from collections import Counter, defaultdict
from itertools import combinations

from literal import apply, edit_menu, encrypt, witness
from setup_w266 import (BOUNDARY, RESULTS, SITES, SOURCE_WIDTH, WORK,
                        chart_rows, chart_table, load, no_doubles, record, save, tagged, utc)
from design import operations

STAGES = ("AB", "ABC", "ABC_swap", "full_chart")
SECONDS_PER_CASE = 12.0


def attempt_bind(keys, values):
    forward, reverse = {}, {}
    for key, glyph in zip(keys, values):
        if forward.setdefault(key, glyph) != glyph or reverse.setdefault(glyph, key) != key:
            return None
    return forward


def joint(c, b, pair=None):
    if pair is None:
        transform = {}
    else:
        x, y = pair
        transform = {x: y, y: x}
    candidate = c.copy()
    reverse = {value: key for key, value in candidate.items()}
    for key, glyph in b.items():
        g = transform.get(glyph, glyph)
        if candidate.setdefault(key, g) != g or reverse.setdefault(g, key) != key:
            return None
    return candidate


def transposition_candidates(c, b, options):
    """Use one mismatching known tag to force a swap, or one collision to narrow it."""
    for key in b.keys() & c.keys():
        if b[key] != c[key]:
            pair = tuple(sorted((b[key], c[key])))
            return (pair,) if set(pair) <= options else ()
    by_glyph = {glyph: key for key, glyph in c.items()}
    for key, glyph in b.items():
        if glyph in by_glyph and by_glyph[glyph] != key:
            return tuple(tuple(sorted((glyph, other))) for other in sorted(options - {glyph})
                         if glyph in options)
    raise AssertionError("a failed joint fit must have a tag mismatch or a glyph collision")


def legal_variant_rows(text, alphabet):
    """Enumerate by replacing fixed original source spans."""
    local = [list(operations(text[BOUNDARY + site], alphabet)) for site in SITES]
    first = {text}
    yield (), text
    for site, edits in zip(SITES, local):
        at = BOUNDARY + site
        for kind, ch, middle in edits:
            variant = text[:at] + middle + text[at + 1:]
            first.add(variant)
            yield ((site, kind, ch),), variant
    for left, right in combinations(SITES, 2):
        i, j = BOUNDARY + left, BOUNDARY + right
        for kind_l, ch_l, segment_l in local[left]:
            for kind_r, ch_r, segment_r in local[right]:
                variant = text[:i] + segment_l + text[i + 1:j] + segment_r + text[j + 1:]
                if variant not in first:
                    yield ((left, kind_l, ch_l), (right, kind_r, ch_r)), variant


def script_of(edits):
    return tuple((site, kind) for site, kind, _ in edits)


def fit_source(packet, text, fixed_chart, deadline):
    alphabet, word = packet["alphabet"], packet["word"]
    a, b, c = packet["registered"]
    at_a, at_b, at_c = [cell - off for cell, off in zip(packet["crib_cells"], packet["offsets"])]
    assert text[at_a:at_a + len(word)] == text[at_c:at_c + len(word)] == word
    clean = tagged(text)
    initial = attempt_bind(clean, a)
    chart_c = attempt_bind(clean, c)
    assert initial is not None and chart_c is not None
    movable = set(range(3 * len(alphabet))) - set(c[:BOUNDARY] + c[at_c:at_c + len(word)])
    eligible_drifts = at_b == at_c
    outputs = {stage: {} for stage in STAGES}
    counts = Counter()

    def keep(stage, edits, variant, encoding, pair=None):
        outputs[stage].setdefault(script_of(edits), (edits, variant, encoding, pair))

    for edits, variant in legal_variant_rows(text, alphabet):
        if time.process_time() >= deadline:
            return None, counts
        counts["primary_variants"] += 1
        if variant[at_b:at_b + len(word)] != word or len(variant) < len(b):
            continue
        kinds = tagged(variant)
        if not no_doubles(kinds):
            continue
        chart_b = attempt_bind(kinds, b)
        if chart_b is None:
            continue
        counts["ab_compatible_variants"] += 1
        keep("AB", edits, variant, chart_b)
        if all(fixed_chart[k] == glyph for k, glyph in chart_b.items()):
            keep("full_chart", edits, variant, fixed_chart)
        shared = joint(chart_c, chart_b)
        if shared is not None:
            keep("ABC", edits, variant, shared)
            keep("ABC_swap", edits, variant, shared)
        elif eligible_drifts:
            for pair in transposition_candidates(chart_c, chart_b, movable):
                counts["target_swap_checks"] += 1
                shifted = joint(chart_c, chart_b, pair)
                if shifted is not None:
                    keep("ABC_swap", edits, variant, shifted, pair)
                    break
    return outputs, counts


def signature(seq):
    return tuple(seq.index(x) for x in seq)


def literal_source_search(packet, text, true_chart, deadline):
    alphabet = packet["alphabet"]
    a, b, c = packet["registered"]
    word = packet["word"]
    _, at_b, at_c = [cell - off for cell, off in zip(packet["crib_cells"], packet["offsets"])]
    symbols = {(ch, p): (ch, p) for ch in alphabet for p in range(3)}
    true_tags = encrypt(text, symbols)
    fixed = set(c[:BOUNDARY] + c[at_c:at_c + len(word)])
    movable = sorted(set(range(len(symbols))) - fixed)
    swaps = [None]
    if at_b == at_c:
        swaps.extend(combinations(movable, 2))
    signature_b = signature(b)
    sets = {stage: set() for stage in STAGES}
    counts = Counter()
    one_edit_and_clean = {v for _, v in edit_menu(text, alphabet, BOUNDARY, SITES, 1)}
    for edits, variant in edit_menu(text, alphabet, BOUNDARY, SITES):
        if time.process_time() >= deadline:
            return None, counts
        if len(edits) > 1 and variant in one_edit_and_clean:
            continue
        counts["replay_variants"] += 1
        if variant[at_b:at_b + len(word)] != word or len(variant) < len(b):
            continue
        types = encrypt(variant, symbols)
        if not no_doubles(types) or signature(types[:len(b)]) != signature_b:
            continue
        path = script_of(edits)
        sets["AB"].add(path)
        if encrypt(variant, true_chart)[:len(b)] == b:
            sets["full_chart"].add(path)
        needs = set(zip(types, b))
        clean_links = set(zip(true_tags, c))
        for pair in swaps:
            counts["replay_swap_checks"] += 1
            if pair is None:
                altered = needs
            else:
                x, y = pair
                altered = {(tag, y if g == x else x if g == y else g) for tag, g in needs}
            keys = clean_links | altered
            if len(keys) == len({t for t, _ in keys}) == len({g for _, g in keys}):
                sets["ABC_swap"].add(path)
                if pair is None:
                    sets["ABC"].add(path)
                break
    return sets, counts


def fill(partial, alphabet):
    keys = sorted({(x, p) for x in alphabet for p in range(3)} - partial.keys())
    free = sorted(set(range(3 * len(alphabet))) - set(partial.values()))
    return dict(partial) | dict(zip(keys, free))


def certificate(packet, text, stage, run):
    edits, variant, chart_b, pair = run
    a = packet["registered"][0]
    alphabet = packet["alphabet"]
    identity = {(letter, p): (letter, p) for letter in alphabet for p in range(3)}
    a_keys = encrypt(text, identity)
    raw_a = dict(zip(a_keys, a))
    first = fill(raw_a, alphabet)
    shared = fill(chart_b, alphabet)
    if first == shared:
        movable = sorted(first.keys() - raw_a.keys())
        x, y = movable[:2]
        first[x], first[y] = first[y], first[x]
    row = {"intact": text, "edited": variant, "edits": edits,
           "a_chart": chart_rows(first), "shared_chart": chart_rows(shared)}
    cells = witness(packet, row, 2 if stage == "AB" else 3,
                    SOURCE_WIDTH, BOUNDARY, SITES, pair)
    return cells, {"witness": row, "swap": pair}


def main():
    start, clock = utc(), time.perf_counter()
    inputs = load(RESULTS / "inputs.json")
    assert inputs["observations"] == record(WORK / "packets.json")
    assert inputs["answers"] == record(WORK / "answers.json")
    packets, truth = (load(WORK / f"{name}.json") for name in ("packets", "answers"))
    details, witnesses, counts = {}, {}, Counter()
    summary = defaultdict(Counter)
    for ident, packet in packets.items():
        answer = truth[ident]
        if answer["arm"] != "plant":
            continue
        text = answer["source"]["text"]
        actual_chart = chart_table(answer["charts"][1])
        expected = script_of(answer["edits"])
        deadline = time.process_time() + SECONDS_PER_CASE
        outputs, visited = fit_source(packet, text, actual_chart, deadline)
        counts.update(visited)
        if outputs is None:
            details[ident] = {"capped": "primary"}
            continue
        direct, tested = literal_source_search(packet, text, actual_chart, deadline)
        counts.update(tested)
        if direct is None:
            details[ident] = {"capped": "independent"}
            continue
        assert counts["primary_variants"] >= counts["ab_compatible_variants"]
        assert visited["primary_variants"] == tested["replay_variants"]
        row, cases = {}, {}
        for stage in STAGES:
            scripts = set(outputs[stage])
            assert scripts == direct[stage] and expected in scripts, (ident, stage, scripts, direct[stage])
            by_stage = summary[answer["language"], stage]
            by_stage["cases"] += 1
            by_stage["exact_site"] += scripts == {expected}
            by_stage["exact_kind"] += all(len(path) == 1 and path[0][1] == expected[0][1] for path in scripts)
            by_stage["witnessed_rivals"] += any(path != expected for path in scripts)
            by_stage["cross_kind_rivals"] += any(len(path) != 1 or path[0][1] != expected[0][1] for path in scripts)
            by_stage["exact_site_" + expected[0][1]] += scripts == {expected}
            row[stage] = sorted(scripts)
            candidates = [p for p in scripts if p != expected]
            replay_path = (min(candidates, key=lambda p: (len(p) == 1 and p[0][1] == expected[0][1], p))
                           if candidates else expected)
            n, cases[stage] = certificate(packet, text, stage, outputs[stage][replay_path])
            counts["replayed_registered_cells"] += n
            counts["certificates"] += 1
        assert set(outputs["full_chart"]) <= set(outputs["ABC"]) <= set(outputs["ABC_swap"]) <= set(outputs["AB"])
        details[ident], witnesses[ident] = row, cases
    seal = save(WORK / "oracle_witnesses.json", witnesses, compact=True)
    receipt = {"stages": {".".join(key): value for key, value in summary.items()},
               "counts": counts, "cases": details, "witnesses": seal,
               "start_utc": start, "end_utc": utc(),
               "seconds": time.perf_counter() - clock}
    save(RESULTS / "source_oracle.json", receipt)
    print({"stages": receipt["stages"], "counts": counts,
           "capped": {i: row["capped"] for i, row in details.items() if "capped" in row},
           "seconds": receipt["seconds"]})


if __name__ == "__main__":
    main()
