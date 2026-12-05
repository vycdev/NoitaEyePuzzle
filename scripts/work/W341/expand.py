"""Check the two fixed W341 verses at every start inside the 18 atlas cores."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random
from time import perf_counter

import replay
import screen

NULL_SEED = 20261203342
PLANT_SEED = 20261203343


@dataclass(frozen=True)
class Placement:
    row: str
    swap: bool
    eagle: tuple
    hawk: tuple
    offsets: tuple

    @property
    def edge(self):
        return tuple(sorted((self.eagle[0], self.hawk[0])))

    @property
    def group(self):
        first, second = self.offsets
        if first in screen.OFFSETS and second in screen.OFFSETS:
            return "original" if first == second else "crossed_0_4"
        return "other_aligned" if first == second else "other_crossed"


def placements(rows, text):
    for row in rows:
        allowed = (range(row.width - len(text.eagle) + 1), range(row.width - len(text.hawk) + 1))
        for swap in (False, True):
            (ep, estart), (hp, hstart) = row.legs[::-1] if swap else row.legs
            for eo, ho in product(*allowed):
                yield Placement(row.identifier, swap, (ep, estart + eo),
                                (hp, hstart + ho), (eo, ho))


def get_ranks(text, location, bodies, clock):
    ranks = []
    for (body, start), width in zip((location.eagle, location.hawk), (len(text.eagle), len(text.hawk))):
        ranks.append(tuple((raw - clock * i) % screen.MOD
                           for i, raw in enumerate(bodies[body][start:start + width], start)))
        assert len(ranks[-1]) == width
    return tuple(ranks)


def labels(tokens):
    names = {}
    return tuple(names.setdefault(token, len(names)) for token in tokens)


def source_labels(text):
    return labels(text.eagle + text.hawk)


def shared_words_scramble(sub_seed):
    rng = Random(sub_seed)
    variants, word_lines = {}, {}
    for units, lines in screen.FORMS.items():
        copies = {}
        order = []
        for words in lines:
            shuffled = []
            for word in words:
                spelling = tuple(word)
                if spelling not in copies:
                    tokens = list(spelling)
                    rng.shuffle(tokens)
                    copies[spelling] = tuple(tokens)
                shuffled.append((spelling, copies[spelling]))
            sizes = defaultdict(list)
            for i, word in enumerate(words):
                sizes[len(word)].append(i)
            for slots in sizes.values():
                content = [shuffled[i] for i in slots]
                rng.shuffle(content)
                for i, member in zip(slots, content):
                    shuffled[i] = member
            order.append(shuffled)
        new_e, new_h = order
        words_e = {source: new for source, new in new_e}
        flattened = [[], []]
        held = []
        for index, words in enumerate(order):
            assert [len(new) for _, new in words] == list(map(len, lines[index]))
            assert sorted(original for original, _ in words) == sorted(map(tuple, lines[index]))
            for original, shuffled in words:
                assert Counter(original) == Counter(shuffled)
                start = len(flattened[index])
                flattened[index].extend(shuffled)
                if index == 1 and original in words_e:
                    assert shuffled == words_e[original]
                    held.append((start, len(flattened[index])))
        assert len(held) == 2 and sum(stop - start for start, stop in held) in (5, 12)
        variants[units] = screen.Text(tuple(flattened[0]), tuple(flattened[1]), tuple(held))
        word_lines[units] = tuple(tuple(new for _, new in line) for line in order)
    return variants, word_lines


def synthesize(text, site, clock, rng, index):
    locations = site.eagle, site.hawk
    units = text.eagle, text.hawk
    all_tokens = text.eagle + text.hawk
    chart, spans, attempts = screen.draw_chart(
        [(tokens, start) for tokens, (_, start) in zip(units, locations)], all_tokens, clock, rng
    )
    positive = {panel: screen.carrier(start, span, rng) for (panel, start), span in zip(locations, spans)}
    adverse = {panel: ranks.copy() for panel, ranks in positive.items()}
    hawk, start = site.hawk
    if index < 12:
        word = (index + index // 4) % 2
        lo, hi = text.shared_ranges[word]
        cell = start + rng.randrange(lo, hi)
        neighbors = {adverse[hawk][cell - 1], adverse[hawk][cell + 1]}
        replacement = rng.choice([rank for rank in range(83)
                                  if (rank - clock * cell) % 83 not in chart.values()
                                  and rank not in neighbors])
        adverse[hawk][cell] = replacement
        change = [cell, positive[hawk][cell], replacement]
        rival_chart = None
    else:
        rival_chart, (span,), _ = screen.draw_chart([(text.hawk, start)], all_tokens, clock, rng)
        adverse[hawk] = screen.carrier(start, span, rng)
        change = None
    assert all(map(screen.no_doubles, adverse.values()))
    return dict(positive=positive, adverse=adverse, chart=chart, attempts=attempts,
                change=change, rival_chart=rival_chart)


def qualify(rows, texts, forms):
    start_time = perf_counter()
    rng = Random(PLANT_SEED)
    locations = {
        arm: rng.sample([place for place in placements(rows, texts[arm[0]])
                         if place.group != "original"], 6)
        for arm in screen.ARMS
    }
    tally, plant_records = Counter(), []
    for index in range(24):
        units, clock = screen.ARMS[index % 4]
        site = locations[units, clock][index // 4]
        text = texts[units]
        case = synthesize(text, site, clock, rng, index)
        grades = {}
        for variant in ("positive", "adverse"):
            bodies = case[variant]
            state, forecasts, conflict = screen.assess(text, get_ranks(text, site, bodies, clock))
            target = dict(state=state, forecasts=[list(item) for item in forecasts], conflict=conflict)
            replay.check_grade(target, vars(site), forms[units], clock, bodies)
            tally[variant] += state == "pass"
            grades[variant] = state
        for (panel, start), tokens in zip((site.eagle, site.hawk), (text.eagle, text.hawk)):
            assert all((raw - clock * j) % 83 == case["chart"][token]
                       for j, (raw, token) in enumerate(zip(case["positive"][panel][start:], tokens), start))
        if case["rival_chart"] is not None:
            panel, start = site.hawk
            assert all((raw - clock * j) % 83 == case["rival_chart"][token]
                       for j, (raw, token) in enumerate(zip(case["adverse"][panel][start:], text.hawk), start))
        else:
            assert sum(a != b for panel in case["positive"] for a, b in
                       zip(case["positive"][panel], case["adverse"][panel])) == 1
        plant_records.append(dict(site=vars(site), arm=screen.arm_name(units, clock),
                                  grades=grades, case=case))
    qualified = tally["positive"] >= 18 and tally["adverse"] <= 2
    screen.dump("expanded_plants.json", dict(seed=PLANT_SEED, tally=tally, qualified=qualified,
                                            records=plant_records, seconds=perf_counter() - start_time))
    assert qualified
    return tally


def outcome(index, source, scorer):
    edges = {screen.arm_name(*arm): index[arm].get(source[arm[0]], set()) for arm in screen.ARMS}
    return scorer(edges)


def best_matching(edges):
    return max(map(screen.maximum_disjoint_bodies, edges.values()))


def index_eyes(rows, bodies, texts):
    index = {arm: defaultdict(set) for arm in screen.ARMS}
    decisions, forecasts, distinct = defaultdict(Counter), Counter(), set()
    closest = defaultdict(lambda: [-1, 0])
    passes = []
    for units, clock in screen.ARMS:
        text = texts[units]
        for site in placements(rows, text):
            raw = get_ranks(text, site, bodies, clock)
            profile = labels(raw[0] + raw[1])
            key = units, clock, site.row, site.swap, site.eagle, site.hawk
            assert (profile == source_labels(text)) == (screen.assess(text, raw)[0] == "pass")
            index[units, clock][profile].add(site.edge)
            state, predictions, conflict = screen.assess(text, raw)
            decisions[site.group][screen.arm_name(units, clock), state] += 1
            forecasts[site.group] += len(predictions)
            distinct.add((units, clock, site.eagle, site.hawk))
            if predictions:
                correct = sum(expected == actual for _, expected, actual in predictions)
                frame = closest[site.group, screen.arm_name(units, clock)]
                if correct > frame[0]:
                    frame[:] = [correct, 1]
                elif correct == frame[0]:
                    frame[1] += 1
            if state == "pass":
                passes.append(dict(site=vars(site), arm=screen.arm_name(units, clock)))
            yield key, profile, (state, predictions, conflict)
    return index, decisions, forecasts, distinct, closest, passes


def independent_sites(atlas, forms, ranks):
    index = {arm: defaultdict(set) for arm in screen.ARMS}
    for identifier, regions in atlas.items():
        for swap in (False, True):
            (e, lo_e, hi_e), (h, lo_h, hi_h) = regions[::-1] if swap else regions
            for units, clock in screen.ARMS:
                words = forms[units]
                le, lh = (len(replay.flatten(leg)) for leg in words)
                for es in range(lo_e, hi_e - le + 1):
                    for hs in range(lo_h, hi_h - lh + 1):
                        site = dict(eagle=(e, es), hawk=(h, hs))
                        state, forecasts, residues = replay.site_result(site, words, clock, ranks)
                        signature = replay.kernel(residues)
                        index[units, clock][signature].add(tuple(sorted((e, h))))
                        yield (units, clock, identifier, swap, (e, es), (h, hs)), (
                            state, forecasts, residues, signature
                        )
    return index


def take_until_done(iterator, population):
    while True:
        try:
            key, *rest = next(iterator)
        except StopIteration as exhausted:
            return exhausted.value
        assert key not in population
        population[key] = rest


def grouped_counts(records):
    answer = {}
    for group, values in records.items():
        by_arm = defaultdict(dict)
        for (arm, outcome_), count in values.items():
            by_arm[arm][outcome_] = count
        answer[group] = by_arm
    return answer


def main():
    begin = perf_counter()
    hashes = {}
    rows = screen.framing.passages(hashes)
    texts = screen.original_texts()
    forms = replay.sources()
    control_score = qualify(rows, texts, forms)
    prior = replay.load("screen.json")
    bodies = screen.framing.eye_bodies(hashes)
    physical, coordinates = replay.physical_bodies()
    assert hashes == {name: digest for name, digest in prior["hashes"].items() if name in hashes}
    assert bodies == {panel: tuple(values) for panel, values in physical.items()}
    assert len(coordinates) == 9
    primary, independent = {}, {}
    index, counts, forecasts, distinct, closest, passes = take_until_done(
        index_eyes(rows, bodies, texts), primary
    )
    independent_index = take_until_done(independent_sites(replay.read_atlas(), forms, physical), independent)
    assert primary.keys() == independent.keys()
    for key, (_, (state, expected, conflict)) in primary.items():
        units, clock, _, _, eagle, hawk = key
        (replayed, raw_forecasts, residues, _) = independent[key][0]
        assert replayed == state
        assert tuple((i, (p - clock * (hawk[1] + i)) % 83, (o - clock * (hawk[1] + i)) % 83)
                     for _, i, p, o in raw_forecasts) == expected
        if conflict is not None:
            i, j, kind = conflict
            literal = texts[units].eagle + texts[units].hawk
            assert (literal[i] == literal[j]) == (kind == "letter")
            assert (residues[i] != residues[j]) == (kind == "letter")
    orig = {kind: source_labels(text) for kind, text in texts.items()}
    orig_independent = {kind: replay.kernel(text.eagle + text.hawk) for kind, text in texts.items()}
    actual = outcome(index, orig, best_matching)
    assert actual == outcome(independent_index, orig_independent, replay.exact_score)
    rng = Random(NULL_SEED)
    exact_total = {}
    null_records = {}
    null_forced = defaultdict(Counter)
    draws = [rng.getrandbits(64) for _ in range(screen.DRAWS)]
    for kind, seeds in (("primary", prior["draw_seeds"]), ("shared_words", draws)):
        scores, signatures = [], set()
        for seed in seeds:
            if kind == "primary":
                text = screen.shuffled_texts(Random(seed))
                independent_text = replay.scrambled(forms, seed)
            else:
                text, word_order = shared_words_scramble(seed)
                independent_text = {key: replay.kernel(replay.flatten(order[0]) + replay.flatten(order[1]))
                                    for key, order in word_order.items()}
            source = {u: source_labels(t) for u, t in text.items()}
            signatures.add(tuple(source.items()))
            for u, signature in source.items():
                null_forced[kind][u] += signature == orig[u]
            score = outcome(index, source, best_matching)
            assert score == outcome(independent_index, independent_text, replay.exact_score)
            scores.append(score)
        exact_total[kind] = len(signatures)
        null_records[kind] = dict(
            histogram=Counter(scores), scores=scores,
            tail=(1 + sum(score >= actual for score in scores)) / (screen.DRAWS + 1),
        )
    structured = grouped_counts(counts)
    assert structured["original"] == prior["observed"]["counts"]
    assert sum(count for group in counts.values() for count in group.values()) == len(primary)
    screen.dump("expanded.json", dict(
        raw_settings=len(primary), distinct_absolute_settings=len(distinct),
        control_score=control_score, eye_score=actual, hashes=hashes,
        eye_counts=structured, eye_forecasts=forecasts, eye_passes=passes,
        max_correct_shared_forecasts={f"{g}/{a}": counts for (g, a), counts in closest.items()},
        unique_signatures=exact_total, original_aliases_by_arm=null_forced,
        second_null_master_seed=NULL_SEED, second_null_seeds=draws, nulls=null_records,
        null_eye_comparisons=len(primary) * 2 * screen.DRAWS, seconds=perf_counter() - begin,
    ))
    print(f"Expanded {len(primary):,} settings ({len(distinct):,} distinct), "
          f"{len(passes)} Eye passes; matching statistic {actual}")


if __name__ == "__main__":
    main()
