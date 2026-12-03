"""Verify complete-chart aliases and their invariance under longer continuations."""

import random
import time
from collections import Counter, defaultdict
from itertools import permutations, product

from design import ARMS, BOUNDARY, RESULTS, TYPES, WORK, load, no_doubles, record, save, utc
from metadata import assess_metadata
from unknown_source import RANK
from unknown_replay import CAPS, ENCRYPT, MATERIALIZE, MENU, direct_scripts


def chart(rows):
    return {(char, phase): glyph for char, phase, glyph in rows}


def chart_metadata(table):
    inverse = {glyph: [RANK[char] % 3, phase] for (char, phase), glyph in table.items()}
    return [inverse[glyph] for glyph in range(len(table))]


def transported_a(first, old_shared, new_shared):
    changed = {glyph: kind for kind, glyph in new_shared.items()}
    return {changed[old_shared[kind]]: glyph for kind, glyph in first.items()}


def check_witness(packet, answer, row):
    source, variant = row["intact"], row["edited"]
    table, old = chart(row["shared_chart"]), chart(answer["charts"][1])
    assert chart_metadata(table) == packet["metadata"]
    assert len(table) == len(set(table.values())) == 3 * len(packet["alphabet"])
    assert MATERIALIZE(source, row["edits"]) == variant
    witness_type = row["class"]
    if witness_type == "two_edits":
        assert all(MATERIALIZE(source, script) != variant
                   for script in direct_scripts(source, packet["alphabet"], BOUNDARY, range(4), 1))
    for site, kind, letter in row["edits"]:
        if kind == "substitution":
            assert source[BOUNDARY + site] != letter
    first = transported_a(chart(answer["charts"][0]), old, table)
    assert first != table
    actual = [ENCRYPT(source, first), ENCRYPT(variant, table), ENCRYPT(source, table)]
    assert actual == packet["observed"]
    for glyphs, body, (before, after) in zip(actual, answer["bodies"], answer["carriers"]):
        assert before + glyphs + after == body and no_doubles(body)
    return first, table


def coherent_control(packet, answer, old, first):
    alphabet = packet["alphabet"]
    naming = {}
    for residue in range(3):
        labels = [letter for letter in alphabet if RANK[letter] % 3 == residue]
        naming.update(zip(labels, reversed(labels)))
    source = answer["source"]["text"]
    edits = answer["edits"]
    renamed = "".join(naming[letter] for letter in source)
    alternative = [(at, kind, None if letter is None else naming[letter]) for at, kind, letter in edits]
    emitted_b = MATERIALIZE(renamed, alternative)
    shared = {(naming[char], phase): label for (char, phase), label in old.items()}
    a_chart = {(naming[char], phase): label for (char, phase), label in first.items()}
    assert [ENCRYPT(renamed, a_chart), ENCRYPT(emitted_b, shared),
            ENCRYPT(renamed, shared)] == packet["observed"]
    lower = [script for script in direct_scripts(renamed, alphabet, BOUNDARY, range(4), 1)
             if MATERIALIZE(renamed, script) == emitted_b]
    canonical = "two_edits" if not lower else lower[0][0][1] if lower[0] else "none"
    assert canonical == answer["arm"]


def future_check(packet, answer, row, first, alt, seed):
    rng = random.Random(seed)
    alphabet = packet["alphabet"]
    original, old_first = chart(answer["charts"][1]), chart(answer["charts"][0])
    original_source = answer["source"]["text"]
    original_edited = MATERIALIZE(original_source, answer["edits"])
    longer = original_source
    for _ in range(64):
        available = [letter for letter in alphabet if no_doubles(ENCRYPT(longer[-4:] + letter, original)[-2:])]
        longer += rng.choice(available)
    future = longer[len(original_source):]
    inverse = {glyph: letter for (letter, _), glyph in alt.items()}
    renamed = "".join(inverse[glyph] for glyph in ENCRYPT(longer, original)[len(original_source):])
    assert MATERIALIZE(row["intact"] + renamed, row["edits"]) == row["edited"] + renamed
    assert ENCRYPT(longer, original) == ENCRYPT(row["intact"] + renamed, alt)
    assert ENCRYPT(longer, old_first) == ENCRYPT(row["intact"] + renamed, first)
    assert ENCRYPT(original_edited + future, original) == ENCRYPT(row["edited"] + renamed, alt)
    assert no_doubles(ENCRYPT(longer, original))


def candidate_charts(alphabet, metadata):
    cells = defaultdict(list)
    for g, label in enumerate(metadata):
        cells[tuple(label)].append(g)
    keys, options = [], []
    for (r, phase), glyphs in sorted(cells.items()):
        letters = [x for x in alphabet if RANK[x] % 3 == r]
        keys.append([(g, phase) for g in glyphs])
        options.append(list(permutations(letters)))
    for assignment in product(*options):
        yield {(letter, phase): glyph for cell, names in zip(keys, assignment)
               for (glyph, phase), letter in zip(cell, names)}


def tiny_controls():
    rng = random.Random(1610702)
    alphabet, size, center, sites = "ABDE", 10, 4, (0, 1)
    keys = [(x, phase) for x in alphabet for phase in range(3)]
    counts = Counter()
    for index in range(30):
        kind = ARMS[index % len(ARMS)]
        while True:
            text = "".join(rng.choices(alphabet, k=size))
            first = dict(zip(keys, rng.sample(range(len(keys)), len(keys))))
            shared = dict(zip(keys, rng.sample(range(len(keys)), len(keys))))
            c = ENCRYPT(text, shared)
            possible = [variant for variant, k in MENU(text, alphabet, center, sites).items()
                        if kind == k and no_doubles(ENCRYPT(variant, shared))]
            if first != shared and no_doubles(c) and possible:
                break
        a = ENCRYPT(text, first)
        b = ENCRYPT(rng.choice(possible), shared)
        metadata = chart_metadata(shared)
        test = assess_metadata(a, b, c, alphabet, metadata, size, center, sites)
        assert not any(row["status"] in CAPS for row in test)
        exact = set()
        for alternate in candidate_charts(alphabet, metadata):
            counts["candidate_charts"] += 1
            inverse = {glyph: letter for (letter, _), glyph in alternate.items()}
            intact = "".join(inverse[glyph] for glyph in c)
            edited = "".join(inverse[glyph] for glyph in b)
            assert ENCRYPT(intact, alternate) == c and ENCRYPT(edited, alternate) == b
            menu = MENU(intact, alphabet, center, sites)
            for edits in direct_scripts(intact, alphabet, center, sites):
                counts["candidate_script_trials"] += 1
                wanted = "none" if not edits else edits[0][1] if len(edits) == 1 else "two_edits"
                if MATERIALIZE(intact, edits, center) == edited and menu[edited] == wanted:
                    exact.add(tuple((site, op) for site, op, _ in edits))
        assert exact == {row["script"] for row in test if row["status"] == "viable"}
        counts["cases"] += 1
    return counts


def main():
    utc_begin, clock = utc(), time.perf_counter()
    seal = load(RESULTS / "metadata_seal.json")
    assert seal["answers"] == record(WORK / "metadata_calls.json")
    assert seal["packets"] == record(WORK / "metadata_packets.json")
    assert load(RESULTS / "inputs.json")["edit_manifest"] == record(WORK / "edits.json")
    packets, truth, calls = (load(WORK / f"{n}.json") for n in ("metadata_packets", "edits", "metadata_calls"))
    known, unknown = (load(RESULTS / f"{name}.json")["cases"] for name in ("grades", "source_free_grades"))
    stats, examples = defaultdict(Counter), {}
    for ident, rows in calls.items():
        answer = truth[ident]
        arm, packet = answer["arm"], packets[ident]
        original_first, original_shared = [chart(mapping) for mapping in answer["charts"]]
        coherent_control(packet, answer, original_shared, original_first)
        stat = stats[arm]
        stat["assigned"] += 1
        classes, capped = Counter(), Counter()
        for row in rows:
            if row["status"] == "viable":
                first, shared = check_witness(packet, answer, row)
                classes[row["class"]] += 1
                if row["class"] != arm and ident not in examples:
                    future_check(packet, answer, row, first, shared, f"1610703:{ident}")
                    examples[ident] = {
                        "true_class": arm, "rival_class": row["class"], "rival_edits": row["edits"],
                        "rival_source": row["intact"], "rival_edit_text": row["edited"],
                        "same_metadata_chart_changes": [
                            [letter, phase, original_shared[letter, phase], label]
                            for (letter, phase), label in shared.items()
                            if label != original_shared[letter, phase]
                        ],
                    }
            elif row["status"] in CAPS:
                capped[row["class"]] += 1
        assert classes[arm]
        assert set(classes) <= set(unknown[ident]["widths"]["24"]["witnesses"]) | set(
            unknown[ident]["widths"]["24"]["caps"])
        rival = any(k != arm for k in classes)
        stat["proven_rival"] += rival
        stat["proven_rival_among_known_source_ambiguous"] += rival and known[ident]["calls"]["C24"] is None
        stat["proven_rival_among_no_source_ambiguous"] += rival and unknown[ident]["widths"]["24"]["call"] is None
        stat["unresolved"] += bool(capped)
        stat["witnesses_replayed"] += sum(classes.values())
        stat["coherent_control_pass"] += 1
    out = {"tallies": stats, "cases_with_64_added_cells_replayed": len(examples),
           "witness_examples": examples, "tiny_oracle": tiny_controls(), "start_utc": utc_begin,
           "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "metadata_grades.json", out)
    print({"tallies": stats, "cases_with_64_added_cells_replayed": len(examples),
           "tiny_oracle": out["tiny_oracle"], "seconds": out["seconds"]})


if __name__ == "__main__":
    main()
