"""Screen the three attested Kalevala continuations under fixed phase charts."""

import hashlib
import json
import random
import unicodedata
from collections import Counter, defaultdict
from itertools import combinations, groupby, permutations, product
from time import perf_counter
from typing import NamedTuple

from scripts.work.W134 import framing


ROOT = framing.ROOT
OUT = ROOT / "results/work/W325"
GENERATED = ROOT / "generated/work_W325"
BOOK = "data/reference_texts/kalevala_finnish_pg7000.txt"
CASES = 24
PLANT_SEED = 32520261204
NULL_DRAWS = 399
NULL_SEED = 325399
ORDERS = tuple(permutations(range(3)))
LABELS = tuple(range(83))
OFFSETS = (0, 4)
FORMULA = ("LOI SILMÄNSÄ LUOTEHELLE", "KÄÄNTI PÄÄTÄ PÄIVÄN ALLE")
LOCATORS = ((2190, 2273), (9424, 9433), (17975, 18320))


def dump(path, payload):
    path.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n",
                    encoding="utf-8")


def words(text):
    letters = unicodedata.normalize("NFC", text.upper())
    return tuple("".join(word) for is_letter, word in groupby(letters, str.isalpha) if is_letter)


def normalized(text):
    return "".join(char for word in words(text) for char, _ in groupby(word))


def source(hashes):
    book = framing.load_text(BOOK, hashes).splitlines()
    pattern = tuple(map(words, FORMULA))
    found = [i for i in range(len(book) - 3)
             if words(book[i]) == pattern[0] and words(book[i + 1]) == pattern[1]][:3]
    assert tuple(i + 1 for i in found) == tuple(line for _, line in LOCATORS)
    excerpts = []
    for (heading, line), i in zip(LOCATORS, found):
        context = [entry.strip() for entry in book[i:i + 4]]
        excerpts.append(dict(heading=book[heading - 1].strip(), heading_line=heading,
                             lines=list(range(line, line + 4)), literal=context,
                             normalized=list(map(normalized, context))))
    heads = {"".join(excerpt["normalized"][:2]) for excerpt in excerpts}
    assert len(heads) == 1
    tails = tuple(tuple(excerpt["normalized"][2:]) for excerpt in excerpts)
    assert len(set(tails)) == 3
    return heads.pop(), tails, excerpts


def eye_csv(hashes):
    document = framing.load_text(framing.CSV, hashes)
    raw = framing.from_csv(document)
    bodies = {name: tuple(record[-1] for record in raw[name][1:]) for name in framing.ORDER}
    assert sum(map(len, bodies.values())) == 1027
    assert {g for body in bodies.values() for g in body} == set(LABELS)
    assert all(body[0] == 66 and all(a != b for a, b in zip(body, body[1:]))
               for body in bodies.values())
    return bodies


def registrations(atlas):
    origins = defaultdict(list)
    for row in atlas:
        for panel, start in row.legs:
            for offset in OFFSETS:
                origins[panel, start + offset].append((row.identifier, offset))
    return dict(sorted(origins.items(), key=lambda item: (framing.ORDER.index(item[0][0]),
                                                          item[0][1])))


class Geometry(NamedTuple):
    positions: tuple
    placements: tuple
    nominal_placements: int
    bounded_placements_by_rivals: dict


def geometry(positions, lengths, head, tails):
    lengths_of_sources = tuple(len(head) + sum(map(len, lines)) for lines in tails)
    limits = tuple(lengths[panel] - start for panel, start in positions)
    possibilities = tuple({v for v, n in enumerate(lengths_of_sources) if n <= remaining}
                          for remaining in limits)
    placements = []
    counts = Counter()
    for triple in combinations(range(len(positions)), 3):
        if len({positions[k][0] for k in triple}) != 3:
            continue
        allowed = tuple(order for order in ORDERS if
                        all(v in possibilities[k] for k, v in zip(triple, order)))
        counts[len(allowed)] += 1
        if allowed:
            placements.append((triple, allowed))
    return Geometry(positions, tuple(placements), sum(counts.values()), dict(counts))


def bind(text, glyphs, start, period):
    """Track the first collision in either direction of each partial chart."""
    forward, inverse = {}, {}
    for offset, (letter, glyph) in enumerate(zip(text, glyphs), start=start):
        phase = offset % period
        seen_letter = forward.get((phase, letter))
        if seen_letter is not None and seen_letter[0] != glyph:
            return None, ("repeat", seen_letter[1], offset)
        seen_glyph = inverse.get((phase, glyph))
        if seen_glyph is not None and seen_glyph[0] != letter:
            return None, ("collision", seen_glyph[1], offset)
        forward.setdefault((phase, letter), (glyph, offset))
        inverse.setdefault((phase, glyph), (letter, offset))
    return {key: value[0] for key, value in forward.items()}, None


def prepare(layout, bodies, head, period=2):
    spans, charts, heads = [], [], []
    for panel, start in layout.positions:
        span = bodies[panel][start:]
        chart, conflict = (bind(head, span, start, period) if len(span) >= len(head)
                           else (None, ("head_out_of_bounds",)))
        spans.append(span)
        charts.append(chart)
        heads.append((panel, start, len(span), conflict))
    active = tuple((triple, orders) for triple, orders in layout.placements
                   if all(charts[k] is not None for k in triple))
    return spans, charts, heads, active


class Probe(NamedTuple):
    matches: int
    mismatches: int
    letters: int
    exact: bool


def examine(head, continuation, span, chart, start, period):
    text = head + continuation
    assert len(text) <= len(span)
    good, bad = set(), []
    for i, letter in enumerate(continuation, len(head)):
        predicted = chart.get(((start + i) % period, letter))
        if predicted is None:
            continue
        if predicted == span[i]:
            good.add((i, letter))
        else:
            bad.append(i)
    exact = not bad and bind(text, span, start, period)[0] is not None
    return Probe(len(good), len(bad), len({letter for _, letter in good}), exact)


def grade(layout, prepared, head, tails, period=2):
    spans, charts, _, active = prepared
    continuations = tuple(map("".join, tails))
    cache = {}
    exact, qualified, tied = [], [], []
    all_matches = all_mismatches = tested = maximum = 0
    for triple, orders in active:
        legs = tuple(layout.positions[k] for k in triple)
        scores = []
        for order in orders:
            probes = []
            for (_, start), k, v in zip(legs, triple, order):
                if (k, v) not in cache:
                    cache[k, v] = examine(head, continuations[v], spans[k], charts[k], start, period)
                probes.append(cache[k, v])
            matches = sum(p.matches for p in probes)
            mismatches = sum(p.mismatches for p in probes)
            fits = all(p.exact for p in probes)
            tested += 1
            all_matches += matches
            all_mismatches += mismatches
            record = (legs, order, tuple(probes))
            if fits:
                exact.append(record)
            scores.append((matches - mismatches, record))
        best = max(score for score, _ in scores)
        winners = [record for score, record in scores if score == best]
        if len(winners) != 1:
            tied.append((legs, best, tuple(record[1] for record in winners)))
            continue
        record = winners[0]
        if len(orders) > 1 and all(p.exact and not p.mismatches and p.matches >= 4
                                   and p.letters >= 3 for p in record[2]):
            qualified.append(record)
            maximum = max(maximum, best)
    return dict(score=maximum, exact=exact, qualified=qualified, ties=tied,
                head_legal_assignments=tested, forecast_matches=all_matches,
                forecast_mismatches=all_mismatches)


def check_formula(head, tails, period):
    trained = {(i % period, letter) for i, letter in enumerate(head)}
    full = tuple(map("".join, tails))
    predictable = [[(i, letter) for i, letter in enumerate(text, len(head))
                    if (i % period, letter) in trained] for text in full]
    contrasts = [[a, b, [i for i, (x, y) in enumerate(zip(full[a], full[b]), len(head))
                         if x != y and (i % period, x) in trained
                         and (i % period, y) in trained]]
                 for a, b in combinations(range(3), 2)]
    return dict(predictable=predictable, contrasts=contrasts)


def shuffle_tails(head, tails, rng, period=2):
    result = []
    for tail in tails:
        offset, lines = len(head), []
        for line in tail:
            shuffled = list(line)
            for phase in range(period):
                indices = tuple(range((phase - offset) % period, len(line), period))
                values = [line[i] for i in indices]
                rng.shuffle(values)
                for i, letter in zip(indices, values):
                    shuffled[i] = letter
            lines.append("".join(shuffled))
            offset += len(line)
        result.append(tuple(lines))
    return tuple(result)


def encode(text, charts, start, period):
    return tuple(charts[i % period][letter] for i, letter in enumerate(text, start))


def sample_leg(rng, text, wrong, start, period):
    alphabet = sorted(set(text + wrong))
    for attempt in range(1, 1001):
        charts = [dict(zip(alphabet, rng.sample(LABELS, len(alphabet))))
                  for _ in range(period)]
        good = encode(text, charts, start, period)
        bad = encode(wrong, charts, start, period)
        if all(a != b for encoding in (good, bad) for a, b in zip(encoding, encoding[1:])):
            return charts, good, bad, attempt
    raise RuntimeError("supplied-chart sampling cap")


def carriers(rng, lengths, fixed):
    """Pair two no-double carriers on all positions outside either inserted span."""
    paired = ({}, {})
    for panel, length in lengths.items():
        start, good, bad = fixed.get(panel, (length, (), ()))
        stop = start + max(len(good), len(bad))
        buffers = ([], [])
        for i in range(length):
            forbidden = {seq[-1] for seq in buffers if seq}
            if i + 1 == start:
                forbidden.update(seq[0] for seq in (good, bad) if seq)
            if not start <= i < stop:
                value = rng.choice([g for g in LABELS if g not in forbidden])
                for seq in buffers:
                    seq.append(value)
                continue
            for seq, encoding in zip(buffers, (good, bad)):
                value = (encoding[i - start] if i - start < len(encoding) else
                         rng.choice([g for g in LABELS if g != seq[-1]]))
                seq.append(value)
        for side, seq in zip(paired, buffers):
            assert all(a != b for a, b in zip(seq, seq[1:]))
            side[panel] = seq
    return paired


def plant_menu(layout, lengths, head, tails):
    widest = len(head) + max(len(a[0]) + len(b[1]) for a, b in product(tails, repeat=2))
    return [tuple(layout.positions[k] for k in triple) for triple, _ in layout.placements
            if all(lengths[panel] - start >= widest
                   for panel, start in (layout.positions[k] for k in triple))]


def synthetic(rng, case, eligible, lengths, head, tails, period=2):
    legs = rng.choice(eligible)
    order = ORDERS[case % len(ORDERS)]
    shift = 1 + (case // len(ORDERS)) % 2
    fixed, info = {}, []
    for (panel, start), v in zip(legs, order):
        w = (v + shift) % 3
        text = head + "".join(tails[v])
        wrong = head + tails[v][0] + tails[w][1]
        chart, good, bad, attempts = sample_leg(rng, text, wrong, start, period)
        fixed[panel] = (start, good, bad)
        info.append(dict(panel=panel, start=start, actual_variant=v, fourth_line=w,
                         charts=chart, attempts=attempts))
    good, bad = carriers(rng, lengths, fixed)
    return dict(case=case, legs=legs, order=order, cross_shift=shift, limbs=info,
                positive=good, crossed=bad)


def is_true_winner(graded, packet):
    best = [record for record in graded["qualified"]
            if sum(probe.matches for probe in record[2]) == graded["score"]]
    return len(best) == 1 and best[0][:2] == (packet["legs"], packet["order"])


def simple_counts(graded):
    return {key: len(value) if isinstance(value, list) else value
            for key, value in graded.items()}


def planted_votes(packet, kind, head, tails):
    probes = []
    for panel, start in packet["legs"]:
        span = packet[kind][panel][start:]
        chart, _ = bind(head, span, start, 2)
        assert chart is not None
        probes.append([examine(head, "".join(tail), span, chart, start, 2) for tail in tails])
    return [[order, [row[v] for row, v in zip(probes, order)]] for order in ORDERS]


def main():
    started = perf_counter()
    hashes = {}
    head, tails, excerpts = source(hashes)
    origins = registrations(framing.passages(hashes))
    bodies = eye_csv(hashes)
    lengths = {panel: len(body) for panel, body in bodies.items()}
    layout = geometry(tuple(origins), lengths, head, tails)
    eligible = plant_menu(layout, lengths, head, tails)
    rng = random.Random(PLANT_SEED)
    packets, controls = [], []
    for case in range(CASES):
        packet = synthetic(rng, case, eligible, lengths, head, tails)
        graded = [grade(layout, prepare(layout, packet[kind], head), head, tails)
                  for kind in ("positive", "crossed")]
        passed = is_true_winner(graded[0], packet)
        controls.append(dict(case=case, legs=packet["legs"], order=packet["order"],
                             chart_draws=[item["attempts"] for item in packet["limbs"]],
                             positive=passed, false_call=graded[1]["score"] > 0,
                             positive_counts=simple_counts(graded[0]),
                             crossed_counts=simple_counts(graded[1]),
                             positive_votes=planted_votes(packet, "positive", head, tails),
                             crossed_votes=planted_votes(packet, "crossed", head, tails)))
        packets.append(packet)
    packet_path = GENERATED / "PLANTS.json"
    dump(packet_path, packets)

    prepared = prepare(layout, bodies, head)
    observed = grade(layout, prepared, head, tails)
    rng = random.Random(NULL_SEED)
    null = [grade(layout, prepared, head, shuffle_tails(head, tails, rng))["score"]
            for _ in range(NULL_DRAWS)]
    result = dict(hashes=hashes, source=excerpts, head=head, tails=tails,
                  oracle=check_formula(head, tails, 2), lengths=lengths,
                  registrations=[[leg, markers] for leg, markers in origins.items()],
                  nominal_placements=layout.nominal_placements,
                  bounded_placements_by_rivals=layout.bounded_placements_by_rivals,
                  eligible_plants=len(eligible), plants=controls,
                  plants_sha256=hashlib.sha256(packet_path.read_bytes()).hexdigest(),
                  heads=prepared[2], observed=observed, null_scores=null,
                  inclusive_tail=(1 + sum(score >= observed["score"] for score in null))
                  / (1 + len(null)), wall_seconds=perf_counter() - started)
    dump(OUT / "SCREEN.json", result)
    print(json.dumps(dict(model_source=[len(head), *[len("".join(tail)) for tail in tails]],
                          starts=len(origins), menu=len(layout.placements),
                          controls=[sum(row[k] for row in controls) for k in
                                    ("positive", "false_call")],
                          observed=simple_counts(observed), tail=result["inclusive_tail"],
                          wall_seconds=result["wall_seconds"])))


if __name__ == "__main__":
    main()
