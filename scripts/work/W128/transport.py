"""Transfer role charts using independent attested cross-family token pairs."""

from collections import Counter, defaultdict
from dataclasses import dataclass
import random
import time

from replay import legal_map, physical_tokens
from screen import ENDINGS, RESULTS, corpus_slots, draw_recipes, form, source, utc, write
from seams import charts, classify, fit, forecast, samples, verify


RUNGS = (0, 1, 2, 4, 8, 16, 24, 32)


@dataclass(frozen=True)
class Bridge:
    word: str
    stem: str
    ending: str
    a_line: int
    b_line: int
    mask: frozenset

    @property
    def shape(self):
        return len(self.stem), self.ending


class SharedWords:
    def __init__(self, slots):
        self.parses = {}
        self.occurrences = defaultdict(lambda: [[], []])
        self.frequency = Counter()
        for token, stem, side, role in slots:
            ending = ENDINGS[side][role]
            self.parses[token.word] = stem, ending
            self.occurrences[token.word][token.half].append(token.line)
            if token.half == 0:
                self.frequency.update((0, letter) for letter in stem)
                self.frequency.update((1, letter) for letter in ending)
        self.shared = sorted(word for word, segments in self.occurrences.items() if all(segments))

    def eligible(self, reserved_lines, withheld_words):
        for word in self.shared:
            if word in withheld_words:
                continue
            openings = self.occurrences[word]
            a = next((line for line in openings[0] if line not in reserved_lines), None)
            b = next((line for line in openings[1] if line not in reserved_lines), None)
            if a is not None and b is not None:
                stem, ending = self.parses[word]
                mask = frozenset((role, letter)
                                 for role, part in enumerate((stem, ending)) for letter in part)
                yield Bridge(word, stem, ending, a, b, mask)


def acquire(inventory, ordered, frequency=None):
    remaining = list(ordered)
    chosen = []
    seen = set()
    while remaining and len(chosen) < RUNGS[-1]:
        if frequency is not None:
            position = max(range(len(remaining)),
                           key=lambda slot: sum(frequency[row] for row in inventory[remaining[slot]].mask - seen))
        else:
            position = 0
        winner = remaining[position]
        chosen.append(inventory[winner])
        seen.update(inventory[winner].mask)
        blocked = {inventory[winner].a_line, inventory[winner].b_line}
        remaining = [index for index in remaining if not blocked & {inventory[index].a_line,
                                                                    inventory[index].b_line}]
    return chosen


def corrupt_pairs(inventory, selected, rng):
    choices = defaultdict(list)
    order = list(inventory)
    rng.shuffle(order)
    blocked = {bridge.b_line for bridge in selected}
    for candidate in order:
        if candidate.b_line not in blocked:
            choices[candidate.shape].append(candidate)
    result = []
    for true in selected:
        decoy = next((candidate for candidate in choices[true.shape]
                      if candidate.b_line not in blocked and candidate.word != true.word), None)
        if decoy is None:
            break
        result.append((true, decoy))
        blocked.add(decoy.b_line)
    return result


def encoding(word, charts_for_word):
    return forecast(charts_for_word, word.stem, word.ending, 0)


def build_alignment(pairs, a_charts, b_charts, physical, audit):
    packet = []
    for aa, bb in pairs:
        assert aa.shape == bb.shape
        for loc, word in ((aa.a_line, aa), (bb.b_line, bb)):
            assert word.stem + word.ending == word.word and (loc, word.word) in physical
        data_a = encoding(aa, a_charts)
        data_b = encoding(bb, b_charts)
        stem_width = len(aa.stem)
        for role, slc in enumerate((slice(None, stem_width), slice(stem_width, None))):
            part_a, part_b = (aa.stem, bb.stem) if role == 0 else (aa.ending, bb.ending)
            inv_a = {glyph: char for char, glyph in a_charts[role].items()}
            inv_b = {glyph: char for char, glyph in b_charts[role].items()}
            assert "".join(inv_a[name] for name in data_a[slc]) == part_a
            assert "".join(inv_b[name] for name in data_b[slc]) == part_b
            audit["bridge_glyphs_replayed"] += 2 * len(part_a)
        packet.append((stem_width, data_a, data_b, aa.word, bb.word))
    return packet


def transport(pairs):
    charts_by_role = [{}, {}]
    inverses = [{}, {}]
    conflict = False
    oracle_relations = [set(), set()]
    for stem_width, data_a, data_b, _, _ in pairs:
        for pos, (glyph_a, glyph_b) in enumerate(zip(data_a, data_b)):
            role = int(pos >= stem_width)
            current, inverse = charts_by_role[role], inverses[role]
            conflict |= current.get(glyph_a, glyph_b) != glyph_b or inverse.get(glyph_b, glyph_a) != glyph_a
            current[glyph_a] = glyph_b
            inverse[glyph_b] = glyph_a
        oracle_relations[0].update(zip(data_a[:stem_width], data_b[:stem_width]))
        oracle_relations[1].update(zip(data_a[stem_width:], data_b[stem_width:]))
    oracle = [legal_map(relation) for relation in oracle_relations]
    if conflict:
        assert any(chart is None for chart in oracle)
        return None
    assert oracle == charts_by_role
    return charts_by_role


def apply_transport(a_learned, movement):
    if movement is None:
        return None
    return [{letter: relabel[glyph] for letter, glyph in chart.items() if glyph in relabel}
            for chart, relabel in zip(a_learned, movement)]


def target_rows(target):
    _, stem, ending, _, _ = target
    return {(chart, letter) for chart, part in enumerate((stem, ending)) for letter in part}


def evaluate(counters, true, wrong, targets, a_learned, selected, stats):
    for rung in RUNGS:
        if len(true) < rung:
            counters[rung]["unavailable true"] += 1
            continue
        true_moves = transport(true[:rung])
        assert true_moves is not None
        b_learned = apply_transport(a_learned, true_moves)
        hits = 0
        bridge_rows = set().union(*(bridge.mask for bridge in selected[:rung]))
        direct_words = {word_a: output_b for _, _, output_b, word_a, _ in true[:rung]}
        for target in targets:
            result = classify(b_learned, 0, target)
            oracle_support = all(letter in a_learned[chart] and (chart, letter) in bridge_rows
                                 for chart, letter in target_rows(target))
            assert result == ("exact" if oracle_support else "uncovered")
            counters[rung][f"true {result}"] += 1
            hits += result == "exact"
            direct = direct_words.get(target[1] + target[2])
            assert direct is None
            counters[rung]["unsplit abstained"] += 1
            stats["true_target_replays"] += 1
        counters[rung]["true qualifiers"] += hits >= 12
        if len(wrong) < rung:
            counters[rung]["unavailable wrong"] += 1
            continue
        wrong_moves = transport(wrong[:rung])
        bad_chart = apply_transport(a_learned, wrong_moves)
        outcomes = Counter(classify(bad_chart, 0, target) for target in targets)
        counters[rung]["wrong qualifiers"] += outcomes["exact"] >= 12 and not outcomes["wrong"]
        counters[rung].update({f"mismatch {key}": count for key, count in outcomes.items()})
        stats["wrong_target_replays"] += len(targets)


def run():
    _, tokens = source()
    physical_verse, physical_tokens_read = physical_tokens()
    physical = {(line, word) for _, line, start, stop, word in physical_tokens_read
                if physical_verse[line][start:stop] == word}
    slots = corpus_slots(tokens)
    corpus = SharedWords(slots)
    counters = {strat: {rung: Counter() for rung in RUNGS} for strat in ("uniform", "greedy")}
    stats = Counter()
    receipts = []
    for seed in range(1283001, 1283097):
        rng = random.Random(seed)
        recipes = draw_recipes(tokens, slots, rng)
        a_maps, b_maps = charts(rng), charts(rng)
        paired = samples(recipes, a_maps)
        a_seen = [rec for rec in paired if rec[0][0] == 0 and rec[0][2:] != (1, 1)]
        a_learned, contradiction = fit(a_seen, 0)
        verify(a_seen, 0, a_learned, contradiction)
        b_encoded = samples(recipes, b_maps)
        inverses = [{glyph: char for char, glyph in chart.items()} for chart in b_maps]
        for _, stem, ending, data, _ in b_encoded:
            assert "".join(inverses[0][name] for name in data[:len(stem)]) == stem
            assert "".join(inverses[1][name] for name in data[len(stem):]) == ending
            stats["B_packet_items_inverted"] += 1
        targets = [rec for rec in b_encoded if rec[0][0] == 1 and rec[0][2:] == (1, 1)]
        stats["naive_shared_prediction"] += sum(classify(a_learned, 0, target) == "exact" for target in targets)
        stats["target_count"] += len(targets)
        reserved_lines = {token.line for recipe in recipes for token in recipe[-2:]}
        reserved_words = {form(recipe[5], role) for recipe in recipes for role in range(4)}
        inventory = tuple(corpus.eligible(reserved_lines, reserved_words))
        potential_rows = set().union(*(bridge.mask for bridge in inventory))
        optimistic = sum(all((role, letter) in potential_rows and letter in a_learned[role]
                             for role, letter in target_rows(target)) for target in targets)
        sheet = {"seed": seed, "inventory_size": len(inventory), "optimistic_b_fourth": optimistic}
        random_indexes = list(range(len(inventory)))
        random.Random(seed * 10 + 1).shuffle(random_indexes)
        menus = {"uniform": (random_indexes, None), "greedy": (range(len(inventory)), corpus.frequency)}
        for index, (strat, (ordering, frequency)) in enumerate(menus.items()):
            selected = acquire(inventory, ordering, frequency)
            lines = [line for bridge in selected for line in (bridge.a_line, bridge.b_line)]
            assert len(lines) == len(set(lines)) and not reserved_lines & set(lines)
            decoy = corrupt_pairs(inventory, selected, random.Random(seed * 10 + index + 2))
            compared = build_alignment([(bridge, bridge) for bridge in selected], a_maps, b_maps, physical, stats)
            wrong = build_alignment(decoy, a_maps, b_maps, physical, stats)
            evaluate(counters[strat], compared, wrong, targets, a_learned, selected, stats)
            sheet[strat] = [len(selected), len(wrong)]
            if seed == 1283001:
                sheet[f"{strat} examples"] = [[bridge.word, bridge.a_line, bridge.b_line] for bridge in selected]
        receipts.append(sheet)
    first_qualifier = {}
    for strat, by_rung in counters.items():
        first_qualifier[strat] = next((rung for rung, count in by_rung.items()
                                      if count["true qualifiers"] >= 72
                                      and count["wrong qualifiers"] + count["unavailable wrong"]
                                      + count["unavailable true"] <= 8), None)
    return {"rungs": RUNGS, "summary": counters, "audits": stats,
            "first_qualifier": first_qualifier, "per_packet": receipts}


if __name__ == "__main__":
    started = utc()
    begin = time.monotonic()
    result = run()
    result.update(followup="E", started_utc=started, finished_utc=utc(), seconds=time.monotonic() - begin)
    write(RESULTS / "transport.json", result)
    print(result["first_qualifier"])
    for name, rungs in result["summary"].items():
        print(name, [(rung, counts["true qualifiers"], counts["wrong qualifiers"], counts["unavailable wrong"])
                     for rung, counts in rungs.items()])
