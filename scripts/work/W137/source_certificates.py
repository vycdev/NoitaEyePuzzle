"""Exhaust one-source-edit ciphertext explanations with the clean source supplied."""

import time
from collections import Counter, defaultdict
from runpy import run_path

from common import ARMS, CORE, HALO, HERE, RESULTS, WARM, load, no_doubles, record, save, utc
from plaintext import WORK


def source_menu(text, alphabet):
    yield "none", None, None, text
    for site in range(HALO):
        i = WARM + CORE + site
        yield "deletion", site, None, text[:i] + text[i + 1:]
        for letter in alphabet:
            yield "insertion", site, letter, text[:i] + letter + text[i:]
            if letter != text[i]:
                yield "substitution", site, letter, text[:i] + letter + text[i + 1:]


def fit(types, glyphs):
    """Return a partial chart or a two-position contradiction."""
    first_type, first_glyph = {}, {}
    for i, (kind, glyph) in enumerate(zip(types, glyphs)):
        a = first_type.setdefault(kind, i)
        b = first_glyph.setdefault(glyph, i)
        if a != b:
            other = a if a != i else b
            assert (types[other] == kind) != (glyphs[other] == glyph)
            return None, (other, i)
    return {kind: glyphs[i] for kind, i in first_type.items()}, None


def literal_fit(text, body, start, table_universe, ranks, encrypt):
    kinds = tuple((letter, (ranks[previous] + 2 * ranks[older]) % 3)
                  for letter, previous, older in zip(text, "A" + text, "AA" + text))
    span = body[start:start + len(text)]
    assert len(span) == len(text)
    partial, reason = fit(kinds, span)
    if reason is not None:
        i, j = reason
        literal_ids = {pair: label for label, pair in enumerate(sorted(table_universe))}
        direct = encrypt(text, literal_ids)
        assert (direct[i] == direct[j]) != (span[i] == span[j])
        return None, reason
    unfixed = sorted(set(table_universe) - set(partial))
    available = sorted(set(table_universe.values()) - set(partial.values()))
    completed = partial | dict(zip(unfixed, available))
    assert set(completed) == set(table_universe)
    assert set(completed.values()) == set(table_universe.values())
    whole = body[:start] + encrypt(text, completed) + body[start + len(text):]
    assert whole == body and no_doubles(whole)
    witness = [[letter, phase, glyph] for (letter, phase), glyph in sorted(completed.items())]
    return witness, None


def main():
    started_utc, started = utc(), time.perf_counter()
    plaintext_input = load(RESULTS / "plaintext_inputs.json")
    plaintext_seal = load(RESULTS / "plaintext_seal.json")
    grades = load(RESULTS / "plaintext_grades.json")
    assert record(WORK / "packets.json") == plaintext_seal["packets"] == plaintext_input["packets"]
    assert record(WORK / "truth.json") == plaintext_input["truth"]
    assert record(WORK / "predictions.json") == plaintext_seal["predictions"]
    packets, truth = (load(WORK / f"{name}.json") for name in ("packets", "truth"))
    literal = run_path(str(HERE / "replay.py"))
    encrypt = literal["literal_encrypt"]
    ranks = {letter: i for i, letter in enumerate(literal["ALPHABET"])}
    by_arm = defaultdict(Counter)
    outcomes = {}
    rejected = {}
    control_certificates = []
    for ident, packet in packets.items():
        answer = truth[ident]
        text, arm = answer["source"]["text"], answer["arm"]
        first, second = packet["bodies"]
        a, b = [i - WARM for i in packet["starts"]]
        tables = [{(letter, phase): glyph for letter, phase, glyph in table} for table in answer["charts"]]
        assert first[a:a + len(text)] == encrypt(text, tables[0])
        alphabet = sorted({letter for letter, _ in tables[1]})
        menu_count = 0
        examples = {}
        surviving = Counter()
        rejection_sample = {}
        rejected[ident] = []
        planted = False
        for kind, site, added, variant in source_menu(text, alphabet):
            menu_count += 1
            alternative, reason = literal_fit(variant, second, b, tables[1], ranks, encrypt)
            if reason:
                rejected[ident].append([kind, site, added, *reason])
                rejection_sample.setdefault(kind, {"site": site, "letter": added,
                                                  "source_positions": reason})
                continue
            examples.setdefault(kind, {"site": site, "letter": added, "chart": alternative})
            surviving[kind] += 1
            planted |= (kind, site, added) == (arm, answer["source_site"], answer["letter"])
        assert menu_count == 1 + 16 * len(alphabet)
        if arm in ARMS[:3]:
            assert planted
        if arm == "clean":
            assert surviving["none"] == 1
        by_arm[arm]["cases"] += 1
        by_arm[arm]["tested"] += menu_count
        by_arm[arm]["surviving"] += sum(surviving.values())
        by_arm[arm]["unchanged_possible"] += bool(surviving["none"])
        edits = any(surviving[kind] for kind in ARMS[:3])
        by_arm[arm]["one_edit_possible"] += edits
        changed_types = [kind for kind in ARMS[:3] if surviving[kind]]
        by_arm[arm]["multiple_edit_types"] += len(changed_types) > 1
        declared = grades["cases"][ident]["calls"]["two_successors"]["call"]
        if arm == "two_edits" and declared in ARMS[:3]:
            matches = bool(surviving[declared])
            by_arm[arm]["false_calls"] += 1
            by_arm[arm]["false_calls_exact_declared_type"] += matches
            control_certificates.append({"id": ident, "declared": declared, "survivors": surviving,
                                         "witness": examples.get(declared)})
        if arm == "two_edits" and edits:
            outcomes[ident] = {"arm": arm, "survivors": surviving, "examples": examples}
        else:
            outcomes[ident] = {"arm": arm, "survivors": surviving, "conflict_examples": rejection_sample}
    out = {"tallies": by_arm, "candidates": sum(c["tested"] for c in by_arm.values()),
           "declared_control_certificates": control_certificates, "outcomes": outcomes,
           "rejected_witnesses": save(WORK / "rejected_witnesses.json", rejected, compact=True),
           "code": record(HERE / "source_certificates.py"), "start_utc": started_utc,
           "end_utc": utc(), "seconds": time.perf_counter() - started}
    save(RESULTS / "source_certificates.json", out)
    print({"tallies": by_arm, "candidates": out["candidates"], "seconds": out["seconds"]})


if __name__ == "__main__":
    main()
