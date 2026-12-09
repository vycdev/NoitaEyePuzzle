"""W444 follow-ups G and H: raw forecast ceilings and cross-word mixed units."""

from collections import Counter
from itertools import accumulate, combinations
import json
import random
from time import perf_counter

import off_opening
import replay
import screen
import word_runs


CUT = 25
CAP = 1_000_000


def ceiling(train, held):
    seen = set(train)
    observed = tuple(i for i, glyph in enumerate(held) if glyph in seen)
    paired = tuple(i for i, glyph in enumerate(held) if any(glyph == earlier for earlier in train))
    assert observed == paired
    return observed


def glyph_ceiling(tapes, halves):
    terms = tuple(word.upper() for half in halves for word in half)
    templates = word_runs.corpus_profiles(terms)
    prior = json.loads((screen.RESULTS / "word_runs.json").read_text())
    results = []
    for panel, tape in tapes.items():
        matches = word_runs.vector_masks(tape, templates)
        assert {str(start): len(indices) for start, indices in matches.items()} == prior["panels"][panel]["all_offsets"]
        for start, indices in sorted(matches.items()):
            for i in indices:
                lengths, end, *_ = templates[i]
                cut = sum(lengths[word] for word in terms[:len(halves[0])])
                eligible = ceiling(tape[start:start + cut], tape[start + cut:start + end])
                results.append({"panel": panel, "start": start, "length_vector": i, "cut": cut,
                                "training_glyph_matches": eligible})
    # Use the same frozen supplied quote/cut generator as F and additionally
    # check the raw ceiling directly when the generating glyphs are available.
    checked = off_opening.fresh_controls(terms, len(halves[0]), raw_audit=ceiling)
    assert len(checked) == 24
    return {"rows": results, "max_raw_ceiling": max((len(row["training_glyph_matches"]) for row in results), default=0),
            "sensitivity_controls": len(checked)}


def solve(text, tape, start, scope, independent=False):
    """Exhaust one fixed literal at one start, preserving each legal cut vector."""
    training = 0
    moves = 0
    capped = False
    matches = []

    def descend(position, units, widths, chart, held_at):
        nonlocal training, moves, capped
        if position == CUT and held_at is None:
            training += 1
            held_at = len(units)
        if position == len(text):
            matches.append((widths, held_at))
            return
        offset = len(units)
        glyph = tape[start + offset]
        for width in ((2, 1) if independent else (1, 2)):
            stop = position + width
            if stop > len(text):
                continue
            if moves >= CAP:
                capped = True
                return
            moves += 1
            tag_boundary = held_at
            if position < CUT < stop:
                training += 1
                tag_boundary = offset
            base = text[position:stop]
            tok = base, int(bool(units) and units[-1][0] == base)
            if independent:
                next_chart = None
                for j, earlier in enumerate(units):
                    value = tape[start + j]
                    if (earlier == tok and value != glyph) or (scope == "injective" and earlier != tok and value == glyph):
                        break
                else:
                    descend(stop, (*units, tok), (*widths, width), next_chart, tag_boundary)
            else:
                next_chart = off_opening.extend((tok,), (glyph,), chart, scope)
                if next_chart is not None:
                    descend(stop, (*units, tok), (*widths, width), next_chart, tag_boundary)
            if capped:
                return

    descend(0, (), (), {}, None)
    return sorted(matches), training, moves, capped


def units_at(text, widths):
    char_ends = tuple(accumulate(widths))
    assert char_ends[-1] == len(text)
    parts = tuple(text[a:b] for a, b in zip((0, *char_ends), char_ends))
    tokens = word_runs.tokens_with_tags(parts)
    held_at = sum(end <= CUT for end in char_ends)
    return tokens, held_at


def chart_forecast(tokens, held_at, wire, scope):
    train, continuation = tokens[:held_at], tokens[held_at:]
    assert len(tokens) == len(wire)
    assert off_opening.extend(tokens, wire, {}, scope) is not None
    known = dict(zip(train, wire[:held_at]))
    forecasts = tuple((i, known[token]) for i, token in enumerate(continuation, held_at) if token in known)
    assert forecasts == tuple((i, wire[tokens.index(tokens[i])]) for i in range(held_at, len(tokens))
                              if tokens.index(tokens[i]) < held_at)
    types = len({tokens[i] for i, _ in forecasts})
    assert len(forecasts) <= len(ceiling(wire[:held_at], wire[held_at:]))
    return tokens, held_at, known, forecasts, types


def widths_for(rng, letters):
    solution = []
    while letters:
        width = rng.randint(1, min(2, letters))
        solution.append(width)
        letters -= width
    return tuple(solution)


def plants(text, halves, audit_control=None):
    rng = random.Random(44480)
    actual_boundaries = set(accumulate(len(word) for half in halves for word in half)) - {len(text)}
    rows = []
    for i in range(24):
        crossing = bool(i % 2)
        scope = off_opening.SCOPES[(i // 2) % 2]
        for _ in range(100_000):
            widths = ((widths_for(rng, 24) + (2,) + widths_for(rng, 24)) if crossing else
                      widths_for(rng, 25) + widths_for(rng, 25))
            if set(widths) != {1, 2} or not actual_boundaries.difference(accumulate(widths)):
                continue
            tokens, held_at = units_at(text, widths)
            known_types = set(tokens[:held_at])
            held_types = [token for token in tokens[held_at:] if token in known_types]
            if len(held_types) >= 6 and len(set(held_types)) >= 3:
                break
        else:
            raise RuntimeError("could not generate a strong cross-word control")
        assert (CUT not in set(accumulate(widths))) == crossing
        types = sorted(set(tokens))
        chart = dict(zip(types, rng.sample([g for g in range(83) if g != 66], len(types))))
        if scope == "forward":
            adjacent = {frozenset(pair) for pair in zip(tokens, tokens[1:])}
            options = [(a, b) for a, b in combinations(types, 2) if frozenset((a, b)) not in adjacent]
            a, b = rng.choice(options)
            chart[b] = chart[a]
        wire = [chart[token] for token in tokens]
        first_start, second_start = [1, 25][i % 2], [1, 25][(i // 2) % 2]
        first, second = (screen.make_tape(rng, wire, start) for start in (first_start, second_start))
        quote = chart_forecast(tokens, held_at, first[first_start:first_start + len(wire)], scope)
        if audit_control is not None:
            audit_control(first, first_start, widths, scope)
        assert (off_opening.extend(tokens, wire, {}, "injective") is not None) == (scope == "injective")
        assert off_opening.transfer(quote, second, second_start, scope)
        offset, _ = rng.choice(quote[-2])
        k = second_start + offset
        second[k] = rng.choice([glyph for glyph in range(83) if glyph not in wire and glyph not in second[k - 1:k + 2]])
        assert all(a != b for a, b in zip(second, second[1:]))
        assert not off_opening.transfer(quote, second, second_start, scope)
        rows.append({"trial": i, "crossing_cut": crossing, "scope": scope, "length": len(wire),
                     "forecasts": len(quote[-2]), "forecast_types": quote[-1]})
    return rows


def main():
    begun = perf_counter()
    halves = replay.source_terms()
    text = "".join(word.upper() for half in halves for word in half)
    assert len(text) == 50 and sum(map(len, halves[0])) == CUT
    controls = plants(text, halves)
    tapes, starts, _ = replay.physical()
    raw_result = glyph_ceiling(tapes, halves)
    cases = []
    prepared = []
    for name, tape in tapes.items():
        for start in starts[name]:
            for scope in off_opening.SCOPES:
                records, training, moves, cap1 = solve(text, tape, start, scope)
                alternate, trained, other_moves, cap2 = solve(text, tape, start, scope, independent=True)
                if cap1 or cap2:
                    cases.append({"panel": name, "start": start, "scope": scope, "unknown": True,
                                  "visited": [moves, other_moves]})
                    continue
                assert records == alternate and training == trained and moves == other_moves
                opportunities = Counter()
                for widths, held_at in records:
                    tokens, split = units_at(text, widths)
                    assert held_at == split
                    quote = chart_forecast(tokens, held_at, tape[start:start + len(widths)], scope)
                    counts = len(quote[-2]), quote[-1]
                    opportunities[counts] += 1
                    if counts[0] >= 6 and counts[1] >= 3:
                        prepared.append((name, start, scope, widths, quote))
                cases.append({"panel": name, "start": start, "scope": scope, "training": training,
                              "full": len(records), "visited": moves, "opportunities": sorted(opportunities.items())})
    screen.dump(screen.BULK / "cross_word_forecasts.json", [
        [name, start, scope, widths, quote[-2]] for name, start, scope, widths, quote in prepared])
    checked = 0
    transfers = []
    for name, start, scope, widths, quote in prepared:
        for panel, tape in tapes.items():
            if panel == name:
                continue
            for at in starts[panel]:
                checked += 1
                if off_opening.transfer(quote, tape, at, scope):
                    transfers.append({"first": [name, start], "second": [panel, at], "scope": scope,
                                      "widths": widths, "forecasts": quote[-2]})
    result = {"glyph_ceiling": raw_result, "cross_word": cases, "controls": controls, "second_checks": checked,
              "transfers": transfers, "seconds": perf_counter() - begun}
    screen.dump(screen.RESULTS / "cross_word.json", result)
    print(f"Raw ceiling: {raw_result['max_raw_ceiling']} at {len(raw_result['rows'])} count vectors")
    print(f"Cross-word training {sum(row.get('training', 0) for row in cases)}; "
          f"full fits {sum(row.get('full', 0) for row in cases)}; {len(prepared)} eligible; "
          f"{len(transfers)} exact transfers; {sum(row.get('unknown', False) for row in cases)} capped")
    print(f"{result['seconds']:.3f}s")


if __name__ == "__main__":
    main()
