"""W444 follow-up E: overlapping plaintext pairs with a predecessor table."""

from collections import defaultdict
from itertools import combinations, product
import random
from time import perf_counter

import replay
import screen


ORIGINS = ("sentinel", "first_letter_supplied")
SCOPES = ("global", "local")


def make_quotes(halves):
    training, continuation = [screen.normalize(" ".join(part)) for part in halves]
    text = training + continuation
    all_pairs = list(zip("^" + text[:-1], text))
    quotes = {}
    for first_position, origin in enumerate(ORIGINS):
        pairs = all_pairs[first_position:]
        # Tag resets with the beginning of each tested emitted-token stream.
        types = tuple((*pair, int(i > 0 and pair == pairs[i - 1])) for i, pair in enumerate(pairs))
        cut = len(training) - first_position
        previous_types = set(types[:cut])
        quote = screen.Quote(types, cut, tuple(i for i in range(cut, len(types)) if types[i] in previous_types))
        quotes[origin] = quote
    return quotes


def state_of(type_id, scope):
    return type_id[0] if scope == "local" else None


def checked_extension(tokens, wire, anchors, scope, independent=False):
    if independent:
        names_to_glyphs, glyphs_to_names = defaultdict(set), defaultdict(set)
        for type_id, glyph in (*anchors.items(), *zip(tokens, wire)):
            names_to_glyphs[type_id].add(glyph)
            glyphs_to_names[state_of(type_id, scope), glyph].add(type_id)
        if any(len(values) != 1 for values in (*names_to_glyphs.values(), *glyphs_to_names.values())):
            return None
        return {token: next(iter(glyphs)) for token, glyphs in names_to_glyphs.items()}
    forward = dict(anchors)
    inverse = {(state_of(type_id, scope), glyph): type_id for type_id, glyph in anchors.items()}
    for type_id, glyph in zip(tokens, wire):
        key = state_of(type_id, scope), glyph
        if (type_id in forward and forward[type_id] != glyph) or (key in inverse and inverse[key] != type_id):
            return None
        forward[type_id] = glyph
        inverse[key] = type_id
    return forward


def seal(tapes, starts, quotes, independent=False):
    rows = []
    totals = {}
    for origin in ORIGINS:
        quote = quotes[origin]
        if not quote.eligible:
            continue
        for scope in SCOPES:
            totals[origin, scope] = [0, 0]
            for panel, start_options in starts.items():
                for mode, start in enumerate(start_options):
                    wire = tapes[panel][start:start + len(quote.tokens)]
                    assert len(wire) == len(quote.tokens)
                    initial = checked_extension(quote.tokens[:quote.cut], wire[:quote.cut], {}, scope, independent)
                    if initial is None:
                        continue
                    totals[origin, scope][0] += 1
                    if checked_extension(quote.tokens[quote.cut:], wire[quote.cut:], initial, scope, independent) is None:
                        continue
                    totals[origin, scope][1] += 1
                    known = tuple((index, initial[quote.tokens[index]]) for index in quote.forecasts)
                    rows.append((origin, scope, panel, mode, initial, known))
    return rows, totals


def replay_context(tokens, wire, forward, scope):
    inverse = {(state_of(type_id, scope), glyph): type_id for type_id, glyph in forward.items()}
    state = tokens[0][0]
    for token, glyph in zip(tokens, wire):
        assert state == token[0]
        assert inverse[state if scope == "local" else None, glyph] == token
        assert forward[token] == glyph
        state = token[1]


def score(rows, tapes, starts, quotes, independent=False):
    max_score, second_spans = 0, 0
    hits = []
    for origin, scope, left, mode_a, anchors, known in rows:
        quote = quotes[origin]
        for right, start_options in starts.items():
            if left == right:
                continue
            for mode_b, start in enumerate(start_options):
                suffix = tapes[right][start + quote.cut:start + len(quote.tokens)]
                assert len(suffix) + quote.cut == len(quote.tokens)
                hits_here = sum(suffix[i - quote.cut] == glyph for i, glyph in known)
                second_spans += 1
                max_score = max(max_score, hits_here)
                if hits_here != len(known):
                    continue
                extended = checked_extension(quote.tokens[quote.cut:], suffix, anchors, scope, independent)
                if extended is not None:
                    replay_context(quote.tokens[quote.cut:], suffix, extended, scope)
                    hits.append((origin, scope, left, mode_a, right, mode_b, hits_here))
    return {"score": max_score, "hits": hits, "second_spans": second_spans}


def evaluate(tapes, starts, quotes, persist=False):
    rows, totals = seal(tapes, starts, quotes)
    if persist:
        serial = [[origin, scope, panel, mode, [(*token, glyph) for token, glyph in sorted(anchors.items())], known]
                  for origin, scope, panel, mode, anchors, known in rows]
        screen.dump(screen.BULK / "previous_letter_forecasts.json", serial)
    value = score(rows, tapes, starts, quotes)
    check_rows, check_totals = seal(tapes, starts, quotes, independent=True)
    assert rows == check_rows and totals == check_totals
    assert value == score(check_rows, tapes, starts, quotes, independent=True)
    return {**value, "totals": [[*case, *counts] for case, counts in totals.items()]}


def random_wire(rng, quote, scope):
    types = sorted(set(quote.tokens))
    chart = dict(zip(types, rng.sample([g for g in range(83) if g != 66], len(types))))
    if scope == "local":
        adjacent = {frozenset(pair) for pair in zip(quote.tokens, quote.tokens[1:])}
        allowed = [(a, b) for a, b in combinations(types, 2)
                   if a[0] != b[0] and frozenset((a, b)) not in adjacent]
        a, b = rng.choice(allowed)
        chart[b] = chart[a]
    wire = [chart[token] for token in quote.tokens]
    replay_context(quote.tokens, wire, chart, scope)
    assert (checked_extension(quote.tokens, wire, {}, "global") is not None) == (scope == "global")
    assert all(a != b for a, b in zip(wire, wire[1:]))
    return wire


def controls(quotes):
    modes = list(product(range(2), repeat=2))
    starts = {panel: (1, 25) for panel in screen.NAMES}
    rows = []
    for ordinal, origin in enumerate(ORIGINS):
        rng = random.Random(44460 + ordinal)
        quote = quotes[origin]
        for i in range(24):
            scope = SCOPES[i // 12]
            mode_a, mode_b = modes[i % 4]
            panel_a, panel_b = rng.sample(screen.NAMES, 2)
            expected = (origin, scope, panel_a, mode_a, panel_b, mode_b)
            at = {panel_a: starts[panel_a][mode_a], panel_b: starts[panel_b][mode_b]}
            wire = random_wire(rng, quote, scope)
            true = {panel: screen.make_tape(rng, wire, at[panel]) if panel in at else screen.make_tape(rng)
                    for panel in starts}
            changed = wire.copy()
            kind = "independent_chart" if i % 2 == 0 else "changed_forecast"
            if kind == "independent_chart":
                while all(changed[j] == wire[j] for j in quote.forecasts):
                    changed = random_wire(rng, quote, scope)
            else:
                j = rng.choice(quote.forecasts)
                physical = at[panel_b] + j
                vicinity = true[panel_b][physical - 1:physical + 2]
                changed[j] = rng.choice([glyph for glyph in range(83) if glyph not in wire and glyph not in vicinity])
            wrong = true.copy()
            second = true[panel_b].copy()
            position = at[panel_b]
            second[position:position + len(changed)] = changed
            for j in (position - 1, position + len(changed)):
                neighbors = second[max(0, j - 1):j] + second[j + 1:j + 2]
                if second[j] in neighbors:
                    assert j != 0
                    second[j] = rng.choice([glyph for glyph in range(83) if glyph not in neighbors])
            wrong[panel_b] = second
            assert all(a != b for a, b in zip(second, second[1:]))
            good, bad = (evaluate(tapes, starts, quotes) for tapes in (true, wrong))
            rows.append({"trial": i, "declared": expected, "wrong_kind": kind,
                         "recovered": any(hit[:6] == expected for hit in good["hits"]),
                         "positive": good, "wrong": bad})
    return rows


def main():
    started = perf_counter()
    halves = replay.source_terms()
    quotes = make_quotes(halves)
    assert all(quote.eligible for quote in quotes.values())
    reported_opportunities = {name: quote.opportunities for name, quote in quotes.items()}
    qualification = controls(quotes)
    tapes, starts, _ = replay.physical()
    outcome = evaluate(tapes, starts, quotes, persist=True)
    rng = random.Random(44462)
    attempts = 0
    null = []
    while len(null) < 399 and attempts < 100_000:
        attempts += 1
        shuffled = [rng.sample(part, len(part)) for part in halves]
        variants = make_quotes(shuffled)
        if {name: quote.opportunities for name, quote in variants.items()} != reported_opportunities:
            continue
        candidate = evaluate(tapes, starts, variants)
        null.append({"terms": shuffled, "max_score": candidate["score"]})
    if len(null) != 399:
        raise RuntimeError("predecessor null cap; comparison UNKNOWN")
    outcome["max_tail"] = (1 + sum(row["max_score"] >= outcome["score"] for row in null)) / 400
    outcome["hit_tails"] = [(1 + sum(row["max_score"] >= hit[-1] for row in null)) / 400 for hit in outcome["hits"]]
    result = {"opportunities": reported_opportunities, "nominal_menu": 1152, "eye": outcome,
              "null_attempts": attempts, "null": null, "controls": qualification, "seconds": perf_counter() - started}
    screen.dump(screen.RESULTS / "previous_letter.json", result)
    for name in ORIGINS:
        batch = [row for row in qualification if row["declared"][0] == name]
        print(name, reported_opportunities[name], sum(row["recovered"] for row in batch),
              sum(bool(row["wrong"]["hits"]) for row in batch))
    print(outcome)
    print(f"{result['seconds']:.3f}s")


if __name__ == "__main__":
    main()
