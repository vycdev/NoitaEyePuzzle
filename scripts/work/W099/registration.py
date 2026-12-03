"""Hide alignment and the linear tag coefficients on synthetic copies."""

import itertools
import json
import random
import time
from collections import Counter, defaultdict
from dataclasses import dataclass

from model import RESULTS, RANK, W012, WINDOWS, chart, digest_text, pattern, tagged, verse_menu
from audit import RESIDUE, audit_body, induced_bijection
from corpus_census import pair_bits
from paired import ARMS, CASES, DRAW_CAP, carrier_pair

LAWS = ((0, 0), (1, 0), (0, 1), (1, 1), (1, 2))
TRUE_LAW = (1, 2)
WIDTHS = (26, 24)
STARTS = (range(2, 7), range(2, 9))
SETTINGS = tuple(itertools.product(*STARTS))
MENUS = ("fixed", "rule_only", "offsets_only", "both")


@dataclass(frozen=True)
class Query:
    cohort: str
    arm: str
    number: int
    source: str
    windows: tuple
    declared: tuple
    truth: tuple
    placement: object = None


def types_in_law(ranks, law):
    a, b = law
    previous = older = 0
    stream = []
    for rank in ranks:
        stream.append(3 * rank + (a * previous + b * older) % 3)
        older, previous = previous, rank
    return stream


def direct_law(text, law):
    a, b = law
    previous = [0, 0, *(RESIDUE[letter] for letter in text)]
    return tuple(
        (letter, (b * older + a * nearer) % 3)
        for letter, older, nearer in zip(text, previous, previous[1:])
    )


def overlap_at(windows, offsets):
    low = max(offsets)
    high = min(o + width for o, width in zip(offsets, WIDTHS))
    return tuple(window[low - o:high - o] for window, o in zip(windows, offsets))


def allowed_offsets(windows):
    allowed = []
    for offsets in SETTINGS:
        halves = overlap_at(windows, offsets)
        agrees = pattern(halves[0]) == pattern(halves[1])
        assert agrees == (induced_bijection(*halves) is not None)
        if agrees:
            allowed.append(offsets)
    return tuple(allowed)


def requested_keys(packets, permitted, partition):
    tables = [{offset: defaultdict(set) for offset in starts} for starts in STARTS]
    query_keys = []
    for query, options in zip(packets, permitted):
        fingerprints = tuple(partition(window) for window in query.windows)
        for offsets in options:
            for side, offset in enumerate(offsets):
                tables[side][offset].setdefault(fingerprints[side], set())
        query_keys.append(fingerprints)
    return tables, query_keys


def fill_and_join(texts, law, packets, permitted, *, independent=False):
    partition = pair_bits if independent else pattern
    tables, query_keys = requested_keys(packets, permitted, partition)
    lookups = [
        (offset, offset + width, table)
        for side, width in enumerate(WIDTHS)
        for offset, table in tables[side].items() if table
    ]
    for idx, (text, ranks) in enumerate(texts):
        sequence = direct_law(text, law) if independent else types_in_law(ranks, law)
        for start, stop, dictionary in lookups:
            key = partition(sequence[start:stop])
            matching = dictionary.get(key)
            if matching is not None:
                matching.add(idx)
    answers = [set() for _ in packets]
    for i, (fingerprints, options) in enumerate(zip(query_keys, permitted)):
        for left, right in options:
            a = tables[0][left][fingerprints[0]]
            b = tables[1][right][fingerprints[1]]
            answers[i].update((idx, law, (left, right)) for idx in a & b)
    return answers


def verify_scaling(texts):
    checks = 0
    for text, _ in texts[::1733]:
        for a, b in LAWS[1:]:
            original = direct_law(text, (a, b))
            scaled = direct_law(text, (2 * a % 3, 2 * b % 3))
            assert tuple((letter, 2 * tag % 3) for letter, tag in original) == scaled
            assert pair_bits(original) == pair_bits(scaled)
            checks += 1
    return checks


def draw_fresh(pool, old, rng):
    fresh = []
    for attempt in range(1, DRAW_CAP + 1):
        candidate = rng.choice(pool)
        if any(candidate.overlaps(row) or candidate.text == row.text for row in (*old, *fresh)):
            continue
        fresh.append(candidate)
        if len(fresh) == CASES:
            return fresh, attempt
    raise RuntimeError("Frozen disjoint fresh-source draw cap reached")


def make_windows(bodies, offsets, carriers, charts, random_tags=None):
    windows = []
    for source, width, offset, context, names in zip(bodies, WIDTHS, offsets, carriers, charts):
        text = context.text[:16] + source.text + context.text[16:]
        tags = [random_tags.randrange(3) for _ in text] if random_tags is not None else None
        stream = tuple(zip(text, tags)) if tags is not None else tagged(text)
        glyphs = tuple(names[item] for item in stream)
        audit_body(text, glyphs, names, tags)
        windows.append(glyphs[16 + offset:16 + offset + width])
    return tuple(windows)


def fresh_queries(language, placements, original, alphabet, source_pool, early):
    by_place = {(row.rune, row.offset): row for row in placements}
    old = [by_place[case["source"]["rune"], case["source"]["offset"]]
           for case in original["cases"]]
    first_seed = 99401 if language == "EN" else 99501
    source, offsets, carrier, names, iid, match = (
        random.Random(seed) for seed in range(first_seed, first_seed + 6)
    )
    fresh, attempts = draw_fresh(source_pool, old, source)
    bins = {setting: defaultdict(list)
            for width, starts in zip(WIDTHS, STARTS) for setting in itertools.product((width,), starts)}
    for row in placements:
        stream = tagged(row.text)
        for (width, offset), bins_by_count in bins.items():
            bins_by_count[len(set(stream[offset:offset + width]))].append(row)
    output = []
    for case, truth in enumerate(fresh, 1):
        chosen = tuple(offsets.choice(starts) for starts in STARTS)
        contexts, _ = carrier_pair(early, carrier)
        charts = tuple(chart(alphabet, names) for _ in WIDTHS)
        bodies = (truth, truth)
        first = make_windows(bodies, chosen, contexts, charts)
        randomized = make_windows(bodies, chosen, contexts, charts, iid)
        role_pools = [bins[(width, o)][len(set(window))]
                      for width, o, window in zip(WIDTHS, chosen, first)]
        for _ in range(DRAW_CAP):
            left, right = tuple(match.choice(pool) for pool in role_pools)
            if len({truth.text, left.text, right.text}) == 3 and not left.overlaps(right):
                break
        else:
            raise RuntimeError("Frozen fresh richness-matched source cap reached")
        unrelated = make_windows((left, right), chosen, contexts, charts)
        assert tuple(map(lambda w: len(set(w)), unrelated)) == tuple(map(lambda w: len(set(w)), first))
        for arm, glyphs in zip(("copy", "independent_tags", "matched_sources"),
                               (first, randomized, unrelated)):
            output.append(Query("fresh", arm, case, truth.text, glyphs, chosen, chosen, truth))
    return output, attempts


def original_queries(placements, original, strict):
    by_place = {(row.rune, row.offset): row for row in placements}
    queries = []
    for case in original["cases"]:
        part = case["source"]
        row = by_place[part["rune"], part["offset"]]
        assert row.text == part["text"]
        for arm in ARMS:
            glyphs = tuple(tuple(window) for window in case["arms"][arm]["glyphs"])
            actual = (2, 7) if arm == "displaced" else (2, 6)
            queries.append(Query("primary", arm, case["case"], row.text, glyphs, (2, 6), actual, row))
    for number, row in enumerate(strict, 1):
        types = tagged(row.text)
        visible = tuple(types[span] for span in WINDOWS)
        queries.append(Query("strict", "copy", number, row.text, visible, (2, 6), (2, 6), row))
    return queries


def strict_sources(pool):
    strict = []
    for row in pool:
        visible = tagged(row.text)[2:30]
        if any(a == b for a, b in zip(visible, visible[1:])):
            continue
        if len(set(visible[:26])) >= 24 and len(set(visible[4:])) >= 22:
            strict.append(row)
    return strict


def forced_by_word_boundary(packet, by_place, source_ids):
    allowed_same_text = set()
    if packet.arm not in ("copy", "displaced"):
        return allowed_same_text
    placement = packet.placement
    original = packet.truth
    for options in SETTINGS:
        delta = original[0] - options[0]
        if original[1] - options[1] != delta:
            continue
        earlier = by_place.get((placement.rune, placement.offset + delta))
        if earlier is not None:
            allowed_same_text.add((source_ids[earlier.text], TRUE_LAW, options))
    return allowed_same_text


def accepted_for_menu(hits, packet, menu):
    return {
        hit for hit in hits
        if (menu in ("rule_only", "both") or hit[1] == TRUE_LAW)
        and (menu in ("offsets_only", "both") or hit[2] == packet.declared)
    }


def counts_in_menu(packets, answers, lexicon, by_place):
    source_ids = {text: i for i, text in enumerate(lexicon)}
    outputs = []
    for query, hits in zip(packets, answers):
        expected = source_ids[query.source], TRUE_LAW, query.truth
        unavoidable = forced_by_word_boundary(query, by_place, source_ids)
        assert unavoidable <= hits
        menus = {}
        list_keys = MENUS if query.cohort == "primary" else MENUS[2:]
        for menu in list_keys:
            accepted = accepted_for_menu(hits, query, menu)
            sources = set(row[0] for row in accepted)
            rules = set(row[1] for row in accepted)
            offsets = set(row[2] for row in accepted)
            ordered = sorted((lexicon[i], law, pair) for i, law, pair in accepted)
            menus[menu] = {
                "triples": len(accepted), "sources": len(sources),
                "law_classes": len(rules), "offset_pairs": len(offsets),
                "expected": expected in accepted,
                "truth_retained": expected[0] in sources,
                "true_offsets_only": offsets == {expected[2]},
                "true_law_only": rules == {expected[1]},
                "example_triples": ordered[:4],
                "matches_sha256": digest_text(repr(ordered)),
            }
        outputs.append({
            "cohort": query.cohort, "arm": query.arm, "case": query.number,
            "source": query.source, "rune": query.placement.rune, "line": query.placement.line,
            "true_offsets": query.truth, "absolute_alias_triples": len(unavoidable),
            "absolute_alias_sources": len({row[0] for row in unavoidable}),
            "menus": menus,
        })
    return outputs


def summarize(rows):
    stats = defaultdict(lambda: defaultdict(lambda: defaultdict(Counter)))
    for row in rows:
        for name, result in row["menus"].items():
            data = stats[row["cohort"]][name][row["arm"]]
            data["n"] += 1
            data["nonempty"] += result["sources"] > 0
            data["true_source_retained"] += result["truth_retained"]
            data["true_setting_retained"] += result["expected"]
            data["singleton_source"] += result["sources"] == 1
            data["correct_source_singleton"] += result["sources"] == 1 and result["truth_retained"]
            data["correct_triple_singleton"] += result["triples"] == 1 and result["expected"]
            data["correct_offsets_only"] += result["true_offsets_only"]
            data["correct_law_only"] += result["true_law_only"]
            data["forced_multiple_source_alias"] += row["absolute_alias_sources"] > 1
    return stats


def qualify(stats, menu):
    return all(
        stats[cohort][menu]["copy"]["true_source_retained"] >= 18
        and stats[cohort][menu]["copy"]["correct_triple_singleton"] >= 12
        and all(stats[cohort][menu][arm]["singleton_source"] <= 2
                for arm in ("independent_tags", "matched_sources"))
        for cohort in ("primary", "fresh")
    )


def edition(language, original, inputs):
    placements, alphabet = verse_menu(language, W012.CORPORA[language], inputs)
    lexicon = tuple(dict.fromkeys(row.text for row in placements))
    assert len(placements) == original["verse_placements"]
    assert len(lexicon) == original["candidate_strings"]
    texts = tuple((text, tuple(RANK[letter] for letter in text)) for text in lexicon)
    pool = [p for p in placements if p.rune >= 26 and p.word == 0]
    early = [p for p in placements if p.rune <= 25]
    strict = strict_sources(pool)
    assert len(strict) == (155 if language == "EN" else 31)
    packets = original_queries(placements, original, strict)
    fresh, attempts = fresh_queries(language, placements, original, alphabet, pool, early)
    packets.extend(fresh)
    permitted = [allowed_offsets(packet.windows) for packet in packets]
    answers = [set() for _ in packets]
    replay_ids = [
        i for i, p in enumerate(packets)
        if (p.cohort in ("fresh", "primary") and p.arm == "copy" and p.number in (1, 13))
        or (p.cohort == "primary" and p.arm in ("independent_tags", "matched_sources") and p.number == 1)
        or (p.cohort == "strict" and p.number == 1)
    ]
    replay_packets = [packets[i] for i in replay_ids]
    for law in LAWS:
        found = fill_and_join(texts, law, packets, permitted)
        independent = fill_and_join(
            texts, law, replay_packets, [SETTINGS] * len(replay_packets), independent=True,
        )
        for i, replay in zip(replay_ids, independent):
            assert found[i] == replay
        for accepted, at_law in zip(answers, found):
            accepted.update(at_law)
    by_place = {(row.rune, row.offset): row for row in placements}
    rows = counts_in_menu(packets, answers, lexicon, by_place)
    for query, result in zip(packets, rows):
        if query.arm in ("copy", "displaced"):
            assert result["menus"]["both"]["expected"]
    totals = summarize(rows)
    return {
        "fresh_source_attempts": attempts, "scaling_checks": verify_scaling(texts),
        "audited_packet_law_pairs": len(replay_packets) * len(LAWS),
        "qualifies": {menu: qualify(totals, menu) for menu in MENUS[2:]},
        "stats": totals, "cases": rows,
    }


def main():
    utc = W012.utc()
    start = time.perf_counter()
    primary = json.loads((RESULTS / "primary.json").read_text(encoding="utf-8"))
    inputs = {}
    editions = {language: edition(language, original, inputs)
                for language, original in primary["editions"].items()}
    assert inputs == primary["inputs"]
    run = {"start": utc, "finish": W012.utc(), "seconds": time.perf_counter() - start,
           "inputs": inputs, "rule_classes": LAWS, "offset_pairs": SETTINGS,
           "editions": editions}
    (RESULTS / "registration.json").write_text(
        json.dumps(run, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    for language, data in editions.items():
        print(language, data["qualifies"], flush=True)


if __name__ == "__main__":
    main()
