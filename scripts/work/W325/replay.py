"""Reconstruct W325 from physical rows and compare same-phase equality pairs."""

import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter
from itertools import combinations, permutations, product
from time import perf_counter

from scripts import corpus


ROOT = corpus.ROOT
OUT = ROOT / "results/work/W325"
BOOK = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
PLANTS = ROOT / "generated/work_W325/PLANTS.json"
BODY_ORDER = tuple(name[0].upper() + name[-1] for name in corpus.NAMES)
ORDERS = tuple(permutations((0, 1, 2)))


def physical_data():
    messages = corpus.load()
    physical = {}
    for engine_id, name in enumerate(corpus.NAMES):
        stored = messages[name]
        assert stored["engine_id"] == engine_id
        triangles = corpus.triangles(stored["rows"])
        assert triangles == stored["trigrams"]
        assert [tri["value"] for tri in triangles] == stored["values"]
        physical[name[0].upper() + name[-1]] = triangles
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    expected = []
    for name, cells in zip(corpus.NAMES, physical.values()):
        for cell in cells:
            expected.append(dict(message=name, index=str(cell["index"]),
                                 row_pair=str(cell["row_pair"]), type=cell["type"],
                                 digits_base5="".join(map(str, cell["digits"])),
                                 value=str(cell["value"])))
    assert rows == expected
    bodies = {panel: tuple(int("".join(map(str, c["digits"])), 5) for c in cells[1:])
              for panel, cells in physical.items()}
    return bodies, physical


def book_text(saved):
    lines = BOOK.read_text(encoding="utf-8").splitlines()
    canonical = [unicodedata.normalize("NFC", row.strip().upper()) for row in lines]
    head_a = re.compile(r"LOI SILMÄNSÄ LUOTEHELLE[,:;.!]?")
    head_b = re.compile(r"KÄÄNTI PÄÄTÄ PÄIVÄN ALLE[,:;.!]?")
    starts = [i for i in range(len(lines) - 1)
              if head_a.fullmatch(canonical[i]) and head_b.fullmatch(canonical[i + 1])]
    assert [i + 1 for i in starts[:3]] == [2273, 9433, 18320]
    pattern = re.compile(r"([A-ZÄÖÅ])\1+")
    texts = []
    for start, receipt in zip(starts[:3], saved):
        prefix = lines[:start]
        heading = max(i for i, line in enumerate(prefix, 1)
                      if re.fullmatch(r"    [A-ZÄÖÅ][a-zäöå]+ runo", line))
        assert heading == receipt["heading_line"]
        assert lines[heading - 1].strip() == receipt["heading"]
        assert [txt.strip() for txt in lines[start:start + 4]] == receipt["literal"]
        packed = tuple("".join(pattern.sub(r"\1", token)
                               for token in re.findall("[A-ZÄÖÅ]+", line))
                       for line in canonical[start:start + 4])
        assert list(packed) == receipt["normalized"]
        texts.append(packed)
    head = "".join(texts[0][:2])
    assert all("".join(excerpt[:2]) == head for excerpt in texts)
    return head, tuple(excerpt[2:] for excerpt in texts), len(starts)


def atlas_rows():
    table = ATLAS.read_text(encoding="utf-8").split("## Passage table\n", 1)[1]
    table = table.split("## Context termination table", 1)[0]
    rows = []
    for line in table.splitlines():
        if not line.startswith("| P"):
            continue
        ident, locations, distance, width, counts, *_ = [x.strip() for x in line.split("|")[1:]]
        ends = []
        for text in locations.split(" / "):
            name, interval = text.split(" ")
            a, b = map(int, interval.strip("[)").split(","))
            assert b - a == int(width)
            ends.append((name, a, b))
        assert ends[1][1] - ends[0][1] == int(distance)
        distinct, repeats = map(int, counts.split("/"))
        assert distinct + repeats == int(width)
        rows.append((ident, ends, int(width), repeats))
    assert len(rows) == 18
    return rows


def discrepancies(text, glyphs, period):
    """Return pairs with inequivalent equality tests, in second-cell order."""
    assert len(text) <= len(glyphs)
    return [(lo, hi) for hi in range(len(text)) for lo in range(hi % period, hi, period)
            if (text[lo] == text[hi]) != (glyphs[lo] == glyphs[hi])]


def forecast(head, tail, glyphs, period):
    matches, errors = set(), []
    for i, letter in enumerate(tail, len(head)):
        from_head = [j for j in range(i % period, len(head), period) if head[j] == letter]
        if from_head:
            if glyphs[from_head[0]] == glyphs[i]:
                matches.add((i, letter))
            else:
                errors.append(i)
    return (len(matches), len(errors), len({letter for _, letter in matches}),
            not discrepancies(head + tail, glyphs, period))


def read_exact(text, glyphs, period, start):
    """Encode and decode an exact supplied literal span by first occurrences."""
    assert len(text) == len(glyphs)
    for phase in range(period):
        chars = text[(phase - start) % period::period]
        observed = glyphs[(phase - start) % period::period]
        letters = tuple(dict.fromkeys(chars))
        labels = tuple(dict.fromkeys(observed))
        assert len(letters) == len(labels)
        assert tuple(labels[letters.index(x)] for x in chars) == tuple(observed)
        assert "".join(letters[labels.index(g)] for g in observed) == chars
    return len(text)


def roster(positions, lengths, head, tails):
    by_panel = {panel: sorted(start for name, start in positions if name == panel)
                for panel in BODY_ORDER}
    sizes = [len(head) + sum(map(len, tail)) for tail in tails]
    geometries = {}
    histogram = Counter()
    for panels in combinations(BODY_ORDER, 3):
        for starts in product(*(by_panel[panel] for panel in panels)):
            legs = tuple(zip(panels, starts))
            bounded = [seq for seq in ORDERS if
                       max(start + sizes[v] - lengths[panel]
                           for panel, start, v in zip(panels, starts, seq)) <= 0]
            histogram[len(bounded)] += 1
            if bounded:
                geometries[legs] = bounded
    return geometries, histogram


def grade(bodies, geometries, head, tails, period=2):
    continuations = tuple(map("".join, tails))
    spans = {(panel, start): bodies[panel][start:] for legs in geometries
             for panel, start in legs}
    viable = {leg for leg, glyphs in spans.items() if not discrepancies(head, glyphs, period)}
    by_leg = {}
    hits, local_ties, exact, active = [], 0, 0, 0
    matches = errors = 0
    outcomes = {}
    for legs, orders in geometries.items():
        if not set(legs) <= viable:
            continue
        scores = []
        for order in orders:
            cells = []
            for leg, v in zip(legs, order):
                if (leg, v) not in by_leg:
                    by_leg[leg, v] = forecast(head, continuations[v], spans[leg], period)
                cells.append(by_leg[leg, v])
            active += 1
            exact += int(all(x[3] for x in cells))
            correct, wrong = sum(x[0] for x in cells), sum(x[1] for x in cells)
            matches += correct
            errors += wrong
            scores.append((correct - wrong, order, cells))
        outcomes[legs] = [[list(order), list(map(list, cells))] for _, order, cells in scores]
        score = max(item[0] for item in scores)
        top = [(order, cells) for total, order, cells in scores if score == total]
        if len(top) > 1:
            local_ties += 1
        elif len(scores) >= 2:
            order, cells = top[0]
            if all(ok and good >= 4 and bad == 0 and diversity >= 3
                   for good, bad, diversity, ok in cells):
                hits.append((score, legs, order))
    score = max((x[0] for x in hits), default=0)
    return (dict(score=score, exact=exact, qualified=len(hits), ties=local_ties,
                 head_legal_assignments=active, forecast_matches=matches, forecast_mismatches=errors),
            hits, outcomes)


def validate_packets(partitions, head, tails, primary):
    raw = PLANTS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == primary["plants_sha256"]
    packets = json.loads(raw)
    assert len(packets) == len(primary["plants"]) == 24
    cross_balance = Counter((tuple(p["order"]), p["cross_shift"]) for p in packets)
    assert cross_balance == {(order, shift): 2 for order in ORDERS for shift in (1, 2)}
    replayed_cells = 0
    for p, receipt in zip(packets, primary["plants"]):
        legs = tuple(map(tuple, p["legs"]))
        true_order = tuple(p["order"])
        assert legs in partitions and len(partitions[legs]) == 6
        assert p["case"] == receipt["case"] and p["order"] == receipt["order"]
        for name in ("positive", "crossed"):
            bodies = p[name]
            spans = {}
            for limb, v in zip(p["limbs"], true_order):
                panel, start = limb["panel"], limb["start"]
                assert (panel, start) in legs and limb["actual_variant"] == v
                charts = limb["charts"]
                assert all(len(chart.values()) == len(set(chart.values())) for chart in charts)
                w = limb["fourth_line"]
                assert w == (v + p["cross_shift"]) % 3
                text = head + tails[v][0] + tails[v if name == "positive" else w][1]
                span = bodies[panel][start:start + len(text)]
                assert len(span) == len(text)
                assert [charts[i % 2][letter] for i, letter in enumerate(text, start)] == span
                replayed_cells += read_exact(text, span, 2, start)
                spans[panel] = (start, start + len(head) + len(tails[v][0])
                                + max(len(tails[v][1]), len(tails[w][1])))
            assert all(len(bodies[panel]) == n for panel, n in primary["lengths"].items())
            assert all(a != b for body in bodies.values() for a, b in zip(body, body[1:]))
            counts, hits, votes = grade(bodies, partitions, head, tails)
            assert counts == receipt[name + "_counts"]
            assert votes[legs] == receipt[name + "_votes"]
            if name == "positive":
                winners = [(l, k) for s, l, k in hits if s == counts["score"]]
                assert (winners == [(legs, true_order)]) == receipt["positive"]
            else:
                assert bool(hits) == receipt["false_call"]
                for panel in bodies:
                    a, b = spans.get(panel, (len(bodies[panel]), len(bodies[panel])))
                    assert p["positive"][panel][:a] == bodies[panel][:a]
                    assert p["positive"][panel][b:] == bodies[panel][b:]
    return replayed_cells


def atlas_certificates(rows, head, bodies, geometries):
    certificates, closed, exact_closed = [], set(), set()
    for ident, ends, width, repeats in rows:
        for panel, begin, end in ends:
            assert width - len(set(bodies[panel][begin:end])) == repeats
            for offset in (0, 4):
                start = begin + offset
                prefix = head[:end - start]
                required = sum(len(prefix[p::2]) - len(set(prefix[p::2])) for p in (0, 1))
                count_reject = required > repeats
                bad_pairs = discrepancies(prefix, bodies[panel][start:end], 2)
                if count_reject:
                    closed.add((panel, start))
                    assert bad_pairs
                if bad_pairs:
                    exact_closed.add((panel, start))
                certificates.append((ident, panel, start, end, len(prefix), required, repeats,
                                     count_reject, bad_pairs[:1]))
    return dict(records=certificates, atlas_count_closed_starts=len(closed),
                in_core_closed_starts=len(exact_closed),
                atlas_count_rejected_assignments=sum(len(orders) for legs, orders in geometries.items()
                                                     if closed.intersection(legs)),
                in_core_rejected_assignments=sum(len(orders) for legs, orders in geometries.items()
                                                  if exact_closed.intersection(legs)))


def main():
    started = perf_counter()
    primary = json.loads((OUT / "SCREEN.json").read_text(encoding="utf-8"))
    bodies, physical = physical_data()
    assert {panel: len(body) for panel, body in bodies.items()} == primary["lengths"]
    head, tails, formula_count = book_text(primary["source"])
    assert primary["head"] == head and primary["tails"] == list(map(list, tails))
    rows = atlas_rows()
    positions = {(panel, start + d) for _, ends, _, _ in rows
                 for panel, start, _ in ends for d in (0, 4)}
    assert positions == {tuple(k) for k, _ in primary["registrations"]}
    geometries, histogram = roster(positions, primary["lengths"], head, tails)
    assert sum(histogram.values()) == primary["nominal_placements"]
    assert {str(k): v for k, v in histogram.items()} == primary["bounded_placements_by_rivals"]
    conflicts = []
    for panel, start, available, witness in primary["heads"]:
        actual = bodies[panel][start:start + len(head)]
        assert available == len(bodies[panel]) - start
        if len(actual) < len(head):
            assert witness == ["head_out_of_bounds"]
            continue
        pairs = discrepancies(head, actual, 2)
        assert bool(pairs) == bool(witness)
        if pairs:
            kind, a, b = witness
            assert (a - start, b - start) in pairs and b - start == pairs[0][1]
            assert kind == ("repeat" if head[a - start] == head[b - start] else "collision")
            cells = physical[panel]
            conflicts.append([panel, start, a, b, head[a - start], head[b - start],
                              cells[a + 1]["digits"], cells[b + 1]["digits"],
                              cells[a + 1]["coordinates"], cells[b + 1]["coordinates"]])
    observed, hits, _ = grade(bodies, geometries, head, tails)
    assert observed == {k: len(v) if isinstance(v, list) else v
                        for k, v in primary["observed"].items()}
    for legs, order, _ in primary["observed"]["exact"]:
        for (panel, start), v in zip(legs, order):
            text = head + "".join(tails[v])
            read_exact(text, bodies[panel][start:start + len(text)], 2, start)
    input_invariant_null = observed["head_legal_assignments"] == 0
    if input_invariant_null:
        assert set(primary["null_scores"]) == {0} and primary["inclusive_tail"] == 1
    encoded = validate_packets(geometries, head, tails, primary)
    certificate = atlas_certificates(rows, head, bodies, geometries)
    result = dict(physical_cells=sum(map(len, physical.values())), formula_occurrences=formula_count,
                  bounded_assignments=sum(len(orders) for orders in geometries.values()),
                  observed=observed, qualified=hits, exact_null_invariant=input_invariant_null,
                  synthetic_literal_cells=encoded, main_first_conflicts=conflicts,
                  atlas=certificate, wall_seconds=perf_counter() - started)
    (OUT / "REPLAY.json").write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":"))
                                    + "\n", encoding="utf-8")
    print({k: v for k, v in result.items() if k not in ("main_first_conflicts", "atlas")})
    print({k: v for k, v in certificate.items() if k != "records"})


if __name__ == "__main__":
    main()
