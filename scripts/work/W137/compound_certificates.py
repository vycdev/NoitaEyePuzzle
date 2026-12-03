"""Exhaust one-versus-two source edits under a supplied clean W099 source."""

import time
from collections import Counter, defaultdict
from runpy import run_path

from common import ALPHABET, ARMS, CORE, HALO, HERE, RESULTS, WARM, load, no_doubles, record, save, utc
from plaintext import WORK
from source_certificates import fit, source_menu

SECOND_SITES = range(12, 18)
NET = {"deletion": -1, "substitution": 0, "insertion": 1}
RANK = {letter: i for i, letter in enumerate(ALPHABET)}


def types_after_change(encoded, position, change):
    a, b, c = encoded[position:position + 3]
    return (3 * (a // 3 + change) + a % 3,
            3 * (b // 3) + (b % 3 + change) % 3,
            3 * (c // 3) + (c % 3 + 2 * change) % 3)


def additions(partial, reverse, types, glyphs):
    extra, extra_reverse = {}, {}
    for symbol, glyph in zip(types, glyphs):
        if (partial.get(symbol, glyph) != glyph or reverse.get(glyph, symbol) != symbol
                or extra.setdefault(symbol, glyph) != glyph or extra_reverse.setdefault(glyph, symbol) != symbol):
            return None
    return extra


def find_compounds(text, glyphs, alphabet, encrypt):
    type_labels = {(char, phase): 3 * RANK[char] + phase for char in alphabet for phase in range(3)}
    by_label = {label: item for item, label in type_labels.items()}
    accounting = Counter()
    feasible = {}
    for arm, site, first, base in source_menu(text, alphabet):
        if arm == "none":
            continue
        base_types = encrypt(base, type_labels)
        expected = glyphs[:len(base)]
        for late in SECOND_SITES:
            j = WARM + CORE + late + NET[arm]
            assert base[j] == text[WARM + CORE + late]
            stable_types = base_types[:j] + base_types[j + 3:]
            stable_glyphs = expected[:j] + expected[j + 3:]
            partial, _ = fit(stable_types, stable_glyphs)
            accounting["in_menu"] += len(alphabet) - 1
            if partial is None:
                accounting["rejected_by_stable_pairs"] += len(alphabet) - 1
                continue
            reverse = {value: key for key, value in partial.items()}
            for char in alphabet:
                if char == base[j]:
                    continue
                accounting["literal_local_updates_checked"] += 1
                delta = RANK[char] - RANK[base[j]]
                local = types_after_change(base_types, j, delta)
                statement = base[:j] + char + base[j + 1:]
                changed = encrypt(statement, type_labels)
                assert changed == base_types[:j] + list(local) + base_types[j + 3:]
                extra = additions(partial, reverse, local, expected[j:j + 3])
                if extra is None:
                    accounting["rejected_by_changed_pairs"] += 1
                    continue
                table = partial | extra
                unused_types = sorted(set(by_label) - set(table))
                unused_glyphs = sorted(set(range(len(by_label))) - set(table.values()))
                full = table | dict(zip(unused_types, unused_glyphs))
                alternative = {by_label[label]: glyph for label, glyph in full.items()}
                assert sorted(alternative.values()) == list(range(len(by_label)))
                assert encrypt(statement, alternative) + glyphs[len(base):] == glyphs
                feasible[arm, site, first, late, char] = [
                    [letter, phase, glyph] for (letter, phase), glyph in sorted(alternative.items())
                ]
    assert accounting["in_menu"] == accounting["rejected_by_stable_pairs"] +        + accounting["rejected_by_changed_pairs"] + len(feasible)
    return accounting, feasible


def partition(items):
    earlier = {}
    return tuple(earlier.setdefault(item, i) for i, item in enumerate(items))


def brute(text, glyphs, alphabet, encrypt):
    """Directly re-encrypt each alternative and compare its full repeat partition."""
    names = {(char, phase): i for i, (char, phase) in enumerate(
        (char, phase) for char in alphabet for phase in range(3))}
    expected = {length: partition(glyphs[:length]) for length in (len(text) - 1, len(text), len(text) + 1)}
    possible = set()
    visited = 0
    for arm, shift in NET.items():
        for first_at in range(HALO):
            absolute = WARM + CORE + first_at
            first_options = alphabet if arm != "deletion" else [None]
            for first in first_options:
                chars = list(text)
                if arm == "insertion":
                    chars.insert(absolute, first)
                elif arm == "deletion":
                    chars.pop(absolute)
                else:
                    if first == text[absolute]:
                        continue
                    chars[absolute] = first
                for second in SECOND_SITES:
                    j = WARM + CORE + second + shift
                    for replacement in alphabet:
                        if replacement == text[WARM + CORE + second]:
                            continue
                        chars[j] = replacement
                        visited += 1
                        if partition(encrypt("".join(chars), names)) == expected[len(chars)]:
                            possible.add((arm, first_at, first, second, replacement))
                    chars[j] = text[WARM + CORE + second]
    return visited, possible


def main():
    start_utc, started = utc(), time.perf_counter()
    inputs = load(RESULTS / "plaintext_inputs.json")
    one_edit_receipt = load(RESULTS / "source_certificates.json")
    assert record(WORK / "packets.json") == inputs["packets"]
    assert record(WORK / "truth.json") == inputs["truth"]
    packets, truth = (load(WORK / f"{n}.json") for n in ("packets", "truth"))
    literal = run_path(str(HERE / "replay.py"))
    encrypt = literal["literal_encrypt"]
    audit = Counter()
    overall = defaultdict(Counter)
    examples = {}
    sampled = {}
    for ident, packet in packets.items():
        answer = truth[ident]
        text, arm = answer["source"]["text"], answer["arm"]
        second = packet["bodies"][1]
        src_start = packet["starts"][1] - WARM
        exposed = second[src_start:]
        assert no_doubles(second)
        alphabet = sorted({letter for letter, _, _ in answer["charts"][1]})
        ledger, witnesses = find_compounds(text, exposed, alphabet, encrypt)
        assert ledger["in_menu"] == 16 * len(alphabet) * len(SECOND_SITES) * (len(alphabet) - 1)
        if arm == "two_edits":
            true_second = answer["second_edit"]
            true_tuple = (answer["base_arm"], answer["source_site"], answer["letter"],
                          true_second["site"], true_second["letter"])
            assert true_tuple in witnesses
        if arm not in sampled:
            brute_count, direct = brute(text, exposed, alphabet, encrypt)
            assert brute_count == ledger["in_menu"] and direct == set(witnesses)
            sampled[arm] = {"id": ident, "candidates": brute_count, "exact_matches": len(direct)}
        narrow = {key: chart for key, chart in witnesses.items() if key[1] <= 3}
        one = one_edit_receipt["outcomes"][ident]["survivors"]
        row = overall[arm]
        row["cases"] += 1
        row["two_edit_possible_0_3"] += bool(narrow)
        row["two_edit_possible_0_7"] += bool(witnesses)
        row["two_edit_solutions_0_3"] += len(narrow)
        row["two_edit_solutions_0_7"] += len(witnesses)
        row["both_counts_possible_0_3"] += bool(narrow) and any(one.get(edit, 0) for edit in ARMS[:3])
        row["both_counts_possible_0_7"] += bool(witnesses) and any(one.get(edit, 0) for edit in ARMS[:3])
        audit.update(ledger)
        if witnesses:
            key, chart = next(iter((narrow or witnesses).items()))
            examples[ident] = {"arm": arm, "candidate": key, "chart": chart,
                               "qualifies_narrow": bool(narrow), "count_narrow": len(narrow),
                               "count_wide": len(witnesses)}
    ceilings = {scope: {arm: overall[arm]["cases"] - overall[arm]["two_edit_possible_" + scope] for arm in ARMS[:3]}
                for scope in ("0_3", "0_7")}
    output = {"tallies": overall, "observational_upper_limits": ceilings, "witnesses": examples,
              "candidate_accounting": audit, "direct_audit": sampled,
              "code": record(HERE / "compound_certificates.py"), "start_utc": start_utc,
              "end_utc": utc(), "seconds": time.perf_counter() - started}
    save(RESULTS / "compound_certificates.json", output)
    print({"tallies": overall, "ceilings": ceilings, "candidate_accounting": audit,
           "direct_audit": sampled, "seconds": output["seconds"]})


if __name__ == "__main__":
    main()
