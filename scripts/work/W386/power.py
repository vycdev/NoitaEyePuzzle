#!/usr/bin/env python3
"""Census of which planted cut pairs permit a certified title-only forecast."""

from collections import Counter, defaultdict
from itertools import product
import time

from replay import masks, segment_word
from screen import HINT, RESULTS, TITLE, shape, utc, word_cuts, write


RUNGS = ("end_supplied", "optimistic_blind", "fresh_gap", "all_continuations")


def no_doubles(cut):
    return all(a != b for a, b in zip(cut, cut[1:]))


def phrase_cuts(words, cutter):
    for chunks in product(*(tuple(cutter(word)) for word in words)):
        yield sum(chunks, ()), chunks


def shared_inventory():
    possible = []
    for words in (TITLE, HINT):
        pieces = set()
        for word in words:
            for cut in word_cuts(word):
                pieces.update(cut)
        possible.append(pieces)
    return possible[0] & possible[1]


def store_intersection(table, key, new):
    if key in table:
        table[key].intersection_update(new)
    else:
        table[key] = set(new)


def title_rungs(title_cuts, shared):
    endings = {}
    possible = {}
    raw_shapes = {}
    for cut in title_cuts:
        labels = shape(cut)
        raw_shapes[cut] = labels
        encountered = set()
        for i, (unit, label) in enumerate(zip(cut, labels), 1):
            if unit in shared:
                encountered.add((unit, label))
            store_intersection(possible, labels[:i], encountered)
        store_intersection(endings, labels, encountered)
    width = sum(map(len, TITLE))
    result = {}
    for cut, labels in raw_shapes.items():
        fixed = endings[labels]
        short = set(fixed)
        for i in range(1, len(labels)):
            end = labels[:i]
            if end in endings:
                short &= endings[end]
        additions = tuple(range(max(labels) + 1, max(labels) + width - len(labels) + 1))
        observed = labels + additions
        fresh = set(short)
        for i in range(len(labels) + 1, width + 1):
            prefix = observed[:i]
            if prefix in endings:
                fresh &= endings[prefix]
        never_lost = short & possible[labels]
        assert never_lost <= fresh <= short <= fixed
        result[cut] = tuple(frozenset(unit for unit, _ in rung)
                            for rung in (fixed, short, fresh, never_lost))
    return result, len(endings)


def reference_titles(shared):
    cuts = [cut for cut, _ in phrase_cuts(TITLE, segment_word) if no_doubles(cut)]
    by_length = defaultdict(lambda: defaultdict(list))
    extension_by_length = defaultdict(lambda: defaultdict(list))
    for cut in cuts:
        first_sites = {}
        for i, unit in enumerate(cut):
            first_sites.setdefault(unit, i)
        for length in range(1, len(cut) + 1):
            pattern = masks(cut[:length])
            projection = frozenset((u, site) for u, site in first_sites.items()
                                   if site < length and u in shared)
            extension_by_length[length][pattern].append(projection)
            if length == len(cut):
                by_length[length][pattern].append(projection)
    checked = {}
    max_length = max(by_length)
    for cut in cuts:
        extension = cut + tuple(range(max_length - len(cut)))
        # A fresh label in the extension cannot equal an alphabetic title unit.
        versions = [set((u, cut.index(u)) for u in set(cut) & shared) for _ in RUNGS]
        for length in by_length:
            compatible = by_length[length].get(masks(extension[:length]), ())
            for possible in compatible:
                if length == len(cut):
                    versions[0] &= possible
                if length <= len(cut):
                    versions[1] &= possible
                    versions[3] &= possible
                versions[2] &= possible
        for possible in extension_by_length[len(cut)][masks(cut)]:
            versions[3] &= possible
        checked[cut] = tuple(frozenset(unit for unit, _ in version) for version in versions)
    return checked


def hint_profiles():
    profiles = Counter()
    witnesses = {}
    size_counts = Counter()
    for cut, chunks in phrase_cuts(HINT, word_cuts):
        if not no_doubles(cut):
            continue
        totals = Counter(cut)
        hosts = Counter(unit for word in chunks for unit in set(word))
        signature = tuple(sorted(totals.items())), frozenset(u for u, c in hosts.items() if c > 1)
        profiles[signature] += 1
        witnesses.setdefault(signature, chunks)
        size_counts[len(cut)] += 1
    return profiles, witnesses, size_counts


def reference_hint(forced):
    """Convolve the five words while remembering only relevant repeat state."""
    layer = Counter({(None, frozenset(), False, 0): 1})
    for word in HINT:
        upcoming = Counter()
        for pieces in segment_word(word):
            if not no_doubles(pieces):
                continue
            present = frozenset(pieces) & forced
            added = sum(piece in forced for piece in pieces)
            for (prev, visited, shared, count), ways in layer.items():
                if prev == pieces[0]:
                    continue
                upcoming[pieces[-1], visited | present, shared or bool(present & visited),
                         count + added] += ways
        layer = upcoming
    distribution = Counter()
    for (_, _, shared, count), ways in layer.items():
        distribution[count if shared else 0] += ways
    return distribution


def verify_example(tc, hc, forced, expected):
    flattened = sum(hc, ())
    labels = shape(tc)
    chart = dict(zip(tc, labels))
    title_units = set(chart)
    for unit in flattened:
        chart.setdefault(unit, len(chart))
    assert len(chart) == len(set(chart.values()))
    cipher = [chart[unit] for unit in flattened]
    gap = list(range(len(chart), len(chart) + 22 - len(tc)))
    body = list(labels) + gap + cipher
    assert no_doubles(body) and no_doubles(cipher)
    assert body[22:] == cipher and all(u in title_units for u in forced)
    calls = [(word, unit, chart[unit]) for word, units in enumerate(hc) for unit in units
             if unit in forced]
    assert len(calls) == expected
    assert len({unit for _, unit, _ in calls}) < len({(word, unit) for word, unit, _ in calls})
    return dict(title=tc, hint=hc, forced=sorted(forced), forecasts=calls)


def run():
    started, before = utc(), time.process_time()
    shared = shared_inventory()
    all_titles = [cut for cut, _ in phrase_cuts(TITLE, word_cuts)]
    legal_titles = [cut for cut in all_titles if no_doubles(cut)]
    title, shapes = title_rungs(legal_titles, shared)
    profiles, examples, hint_lengths = hint_profiles()
    forced_sets = {units for rungs in title.values() for units in rungs}
    histograms = {}
    examples_by_set = {}
    for subset in forced_sets:
        score = Counter()
        for signature, n in profiles.items():
            counts, reuse = signature
            tally = sum(f for u, f in counts if u in subset)
            score[tally if reuse & subset else 0] += n
            if tally >= 4 and reuse & subset:
                if subset not in examples_by_set or tally < examples_by_set[subset][0]:
                    examples_by_set[subset] = tally, examples[signature]
        assert score == reference_hint(subset)
        histograms[subset] = score
    assert title == reference_titles(shared)
    assert time.process_time() - before < 300

    aggregate = {}
    retained_examples = {}
    for index, rung in enumerate(RUNGS):
        per_mask = Counter(rungs[index] for rungs in title.values())
        score_counts = Counter()
        width_support = Counter()
        eligible_titles = 0
        for subset, num_titles in per_mask.items():
            local = histograms[subset]
            for score, count in local.items():
                score_counts[score] += num_titles * count
            if subset in examples_by_set:
                eligible_titles += num_titles
        for cut, rungs in title.items():
            subset = rungs[index]
            if subset not in examples_by_set:
                continue
            width_support[len(cut)] += 1
            score, hc = examples_by_set[subset]
            if rung not in retained_examples or score < len(retained_examples[rung]["forecasts"]):
                retained_examples[rung] = verify_example(cut, hc, subset, score)
        aggregate[rung] = dict(
            forced_sizes=dict(Counter(len(rungs[index]) for rungs in title.values())),
            distinct_sets=len(per_mask), qualified_title_cuts=eligible_titles,
            qualified_pair_count=sum(count for score, count in score_counts.items() if score >= 4),
            qualified_titles_by_width=width_support, score_counts=score_counts,
        )
    writers = ({u for u in sorted(shared) if any(u in mask for mask in forced_sets)})
    receipt = dict(
        started=started, finished=utc(), cpu=time.process_time() - before,
        shared_units=sorted(shared), actually_forced_somewhere=sorted(writers),
        title_cuts=len(all_titles), eligible_title_cuts=len(legal_titles),
        title_pattern_classes=shapes, title_widths=dict(Counter(map(len, legal_titles))),
        hint_cuts=sum(1 for _ in phrase_cuts(HINT, word_cuts)), hint_widths=hint_lengths,
        eligible_hint_cuts=sum(hint_lengths.values()), pairs=len(legal_titles) * sum(hint_lengths.values()),
        distinct_forced_sets=len(forced_sets), audited_title_cut_rungs=len(title) * len(RUNGS),
        rungs=aggregate, example_witnesses=retained_examples,
    )
    write(RESULTS / "power.json", receipt)


if __name__ == "__main__":
    run()
