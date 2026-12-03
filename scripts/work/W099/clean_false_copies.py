"""Reproduce the exact false windows while both complete bodies avoid doubles."""

import itertools
import json
import time
from collections import defaultdict
from functools import lru_cache

from model import RESULTS, W012, WINDOWS, pattern, tagged, verse_menu, write_receipt
from audit import direct_types
from body_support import carrier, intrinsic, near_join
from false_copies import witness
from known_overlap import OVERLAP
from registration import strict_sources


def representatives(carriers, labels):
    """Keep enough carriers to answer any single exclusion in each coordinate."""
    head = next(carriers, None)
    if head is None:
        return ()
    prefix, suffix = labels(head)
    by_tail = {}
    by_prefix = {}
    for candidate in carriers:
        a, b = labels(candidate)
        if a != prefix and len(by_tail) < 2:
            by_tail.setdefault(b, candidate)
        if b != suffix and len(by_prefix) < 2:
            by_prefix.setdefault(a, candidate)
        if len(by_tail) == len(by_prefix) == 2:
            break
    return tuple(dict.fromkeys((head, *by_tail.values(), *by_prefix.values())))


def compatible(left, right):
    return left[0] != right[0] and left[1] != right[1]


def check_small():
    grid = tuple(itertools.product(range(3), repeat=2))
    count = 0
    for subset in range(1 << len(grid)):
        population = tuple(point for i, point in enumerate(grid) if subset & (1 << i))
        keep = representatives(iter(population), lambda item: item)
        assert len(keep) <= 5
        for partner in itertools.product(range(4), repeat=2):
            assert any(compatible(point, partner) for point in keep) == any(
                compatible(point, partner) for point in population
            )
            count += 1
    return count


def carrier_labels(host):
    return host.final_two, host.suffix


def clean_body(source, context):
    plain = context.text[:16] + source + context.text[16:]
    encoded = direct_types(plain)
    return all(a != b for a, b in zip(encoded, encoded[1:]))


class CleanCarriers:
    def __init__(self, early):
        self.early = tuple(carrier(row.text) for row in early)

    @lru_cache(maxsize=2048)
    def for_joins(self, first, last):
        allowed = (
            c for c in self.early if c.internal_clean
            and not near_join(c.prefix_tail, first) and not near_join(last, c.suffix_head)
        )
        return representatives(allowed, carrier_labels)

    @lru_cache(maxsize=2048)
    def for_source(self, source):
        return () if intrinsic(source) else self.for_joins(source[:3], source[-3:])

    def pair(self, left, right):
        return next((
            (a, b) for a in self.for_source(left) for b in self.for_source(right)
            if compatible(carrier_labels(a), carrier_labels(b))
        ), None)

    def direct(self, source):
        full = (c for c in self.early if clean_body(source, c))
        # Consume the full scan even when a short exact cover can stop early.
        eligible = tuple(full)
        independent = representatives(iter(eligible), carrier_labels)
        assert independent == self.for_source(source)
        return len(eligible)


def strict_receipts(report, placements):
    starts = [row for row in placements if row.word == 0 and row.rune >= 26]
    strict = strict_sources(starts)
    assert len(strict) == len(report["cases"]["strict"])
    cases = []
    for row, proof in zip(strict, report["cases"]["strict"]):
        assert row.text == proof["truth"] and row.line == proof["line"]
        if proof["exact_replacement_pairs_with_different_core"]:
            cases.append((row, proof))
    return cases


def exact_role_pools(placements, cases):
    wanted = defaultdict(list), defaultdict(list)
    for row, proof in cases:
        glyphs = proof["witness"]["window_glyphs"]
        for side, window in enumerate(glyphs):
            wanted[side].setdefault(pattern(window), [])
    for row in placements:
        types = tagged(row.text)
        for span, pool in zip(WINDOWS, wanted):
            key = pattern(types[span])
            if key in pool:
                pool[key].append(row)
    return wanted


def search_case(original, receipt, pools, clean, alphabet):
    glyphs = receipt["witness"]["window_glyphs"]
    sides = [
        [row for row in pool[pattern(glyph)] if row.text != original.text]
        for pool, glyph in zip(pools, glyphs)
    ]
    core_different = 0
    survived = 0
    first = None
    original_carriers = clean.pair(original.text, original.text)
    all_texts = {original.text}
    for a in sides[0]:
        for b in sides[1]:
            if a.overlaps(b) or a.text[OVERLAP] == b.text[OVERLAP]:
                continue
            core_different += 1
            all_texts.update((a.text, b.text))
            if original_carriers is None:
                continue
            alternative = clean.pair(a.text, b.text)
            if alternative is None:
                continue
            survived += 1
            if first is None:
                assert all(clean_body(row.text, h) for row, h in zip((a, b), alternative))
                assert all(clean_body(original.text, host) for host in original_carriers)
                selected = witness((a, b), glyphs, tuple(h.text for h in alternative), alphabet)
                planted = witness((original, original), glyphs,
                                  tuple(h.text for h in original_carriers), alphabet)
                assert selected["core_plaintext_distances"] > 0
                first = {"replacement": selected, "copy": planted}
    assert core_different == receipt["exact_replacement_pairs_with_different_core"]
    return {
        "original_true_window_source": original.text, "line": original.line, "rune": original.rune,
        "singleton_plant": receipt["singleton_plant"],
        "different_core_replacement_pairs": core_different,
        "original_has_clean_pair": original_carriers is not None,
        "different_core_pairs_with_both_models_clean": survived,
        "witness": first,
    }, all_texts


def edition(language, original, report, inputs):
    placements, alphabet = verse_menu(language, W012.CORPORA[language], inputs)
    assert len(placements) == original["verse_placements"]
    cases = strict_receipts(report, placements)
    pools = exact_role_pools(placements, cases)
    clean = CleanCarriers([row for row in placements if row.rune <= 25])
    output = []
    involved = set()
    for row, receipt in cases:
        result, texts = search_case(row, receipt, pools, clean, alphabet)
        output.append(result)
        involved.update(texts)
    ordered = sorted(involved)
    audited = {}
    for i in sorted({0, len(ordered) // 2, len(ordered) - 1}):
        audited[ordered[i]] = clean.direct(ordered[i])
    witnesses = sum(row["witness"] is not None for row in output)
    clean.for_joins.cache_clear()
    clean.for_source.cache_clear()
    return {
        "audited_complete_carrier_populations": audited, "carrier_placements": len(clean.early),
        "contested_placements": len(cases), "involved_source_strings": len(involved),
        "original_has_clean_pair": sum(row["original_has_clean_pair"] for row in output),
        "still_has_false_copy": witnesses,
        "still_has_false_copy_despite_singleton": sum(
            row["singleton_plant"] and row["witness"] is not None for row in output
        ),
        "eligible_false_pairs": sum(row["different_core_pairs_with_both_models_clean"] for row in output),
        "physical_body_witnesses": 4 * witnesses, "cases": output,
    }


def main():
    utc = W012.utc()
    start = time.perf_counter()
    original = json.loads((RESULTS / "primary.json").read_text(encoding="utf-8"))
    prior = json.loads((RESULTS / "false_copies.json").read_text(encoding="utf-8"))
    inputs = {}
    toy = check_small()
    editions = {language: edition(language, primary, prior["editions"][language], inputs)
                for language, primary in original["editions"].items()}
    assert inputs == original["inputs"] == prior["inputs"]
    write_receipt("clean_false_copies.json", {
        "start": utc, "finish": W012.utc(), "seconds": time.perf_counter() - start,
        "inputs": inputs, "tiny_carrier_exclusions": toy, "editions": editions,
    })
    for language, data in editions.items():
        print(language, {key: value for key, value in data.items() if key != "cases"}, flush=True)


if __name__ == "__main__":
    main()
