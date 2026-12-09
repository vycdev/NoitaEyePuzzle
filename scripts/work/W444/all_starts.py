"""W444 follow-up I: target six forecasts at every feasible forward start."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from time import perf_counter

import cross_word
import off_opening
import replay
import screen


CAP_SECONDS = 600


@dataclass(frozen=True)
class Shape:
    crosses: bool
    before: int
    after: int
    train_masks: tuple
    held_masks: tuple
    train_sets: tuple
    held_sets: tuple


def room(letters, units):
    return units <= letters <= 2 * units


def slot_sets(text, count):
    """Possible units at each position when exactly count units tile text."""
    direct = []
    for i in range(count):
        options = {text[start:start + width] for start in range(i, 2 * i + 1)
                   for width in (1, 2) if room(len(text) - start - width, count - i - 1)}
        direct.append(frozenset(options))
    reachable = [{0}]
    for _ in range(count):
        reachable.append({pos + width for pos in reachable[-1] for width in (1, 2) if pos + width <= len(text)})
    assert len(text) in reachable[-1]
    for i, expected in enumerate(direct):
        options = {text[a:b] for a in reachable[i] for b in (a + 1, a + 2)
                   if len(text) - b in reachable[count - i - 1]}
        assert expected == options
    return tuple(direct)


def shapes(text):
    vocabulary = sorted({text[i:i + w] for w in (1, 2) for i in range(len(text) - w + 1)})
    unit_bits = {unit: 1 << i for i, unit in enumerate(vocabulary)}
    result = defaultdict(list)
    for crosses in (False, True):
        limit = cross_word.CUT - crosses
        train = text[:limit]
        for before in range((len(train) + 1) // 2, len(train) + 1):
            pre = slot_sets(train, before)
            for after in range(13, 26):
                if crosses:
                    post = (frozenset({text[limit:limit + 2]}), *slot_sets(text[limit + 2:], after - 1))
                else:
                    post = slot_sets(text[limit:], after)
                pre_masks = tuple(sum(unit_bits[unit] for unit in slots) for slots in pre)
                post_masks = tuple(sum(unit_bits[unit] for unit in slots) for slots in post)
                result[crosses, before].append(Shape(crosses, before, after, pre_masks, post_masks, pre, post))
    assert sum(map(len, result.values())) == 338
    return result, unit_bits


def prefilter(tape, start, groups, deadline):
    retained = {}
    number = 0
    raw_short = 0
    source_short = 0
    for key, candidates in groups.items():
        if perf_counter() >= deadline:
            raise TimeoutError("follow-up I's 600-second processing cap")
        _, before = key
        if len(tape) - start < before + 13:
            continue
        start_hold = start + before
        pre = tape[start:start_hold]
        known = set(pre)
        suffix = tape[start_hold:start_hold + 25]
        fits = [shape for shape in candidates if shape.after <= len(suffix)]
        number += len(fits)
        if sum(glyph in known for glyph in suffix) < 6:
            raw_short += len(fits)
            continue
        bits = defaultdict(int)
        base_names = defaultdict(set)
        for glyph, mask, units in zip(pre, fits[0].train_masks, fits[0].train_sets):
            bits[glyph] |= mask
            base_names[glyph].update(units)
        for shape in fits:
            bits_bound = tuple(i for i, (glyph, mask) in enumerate(zip(suffix, shape.held_masks)) if bits[glyph] & mask)
            set_bound = tuple(i for i, (glyph, units) in enumerate(zip(suffix, shape.held_sets)) if base_names[glyph] & units)
            assert bits_bound == set_bound
            if len(bits_bound) >= 6:
                retained.setdefault(key, []).append(shape)
            else:
                source_short += 1
    assert number == raw_short + source_short + sum(map(len, retained.values()))
    return retained, number, raw_short, source_short


def exact(tape, start, text, scope, groups, unit_bits, deadline, independent=False):
    witnesses = []
    visited = 0
    active_prefixes = 0
    capped = False
    widths = (2, 1) if independent else (1, 2)

    def tick():
        nonlocal visited, capped
        if visited == cross_word.CAP or (visited % 1024 == 0 and perf_counter() >= deadline):
            capped = True
            return False
        visited += 1
        return True

    def allowed(token, glyph, old_units, raw_index, chart):
        if not independent:
            return off_opening.extend((token,), (glyph,), chart, scope)
        before = tape[start:raw_index]
        if any((earlier == token and value != glyph) or (scope == "injective" and earlier != token and value == glyph)
               for earlier, value in zip(old_units, before)):
            return None
        # Keep a dictionary only to project the already-verified training names.
        return {**chart, token: glyph}

    def suffix(shape, limit, units, recipe, known):
        nonlocal active_prefixes
        start_hold = start + shape.before
        names = defaultdict(set)
        masks = defaultdict(int)
        for (base, _), glyph in known.items():
            names[glyph].add(base)
            masks[glyph] |= unit_bits[base]
        held_wire = tape[start_hold:start_hold + shape.after]
        if independent:
            forecastable = [bool(names[glyph] & slots) for glyph, slots in zip(held_wire, shape.held_sets)]
        else:
            forecastable = [bool(masks[glyph] & slots) for glyph, slots in zip(held_wire, shape.held_masks)]
        remaining = [0] * (shape.after + 1)
        for i in range(shape.after - 1, -1, -1):
            remaining[i] = forecastable[i] + remaining[i + 1]
        if remaining[0] < 6:
            return
        active_prefixes += 1

        def visit(pos, history, widths_used, chart, hits, seen):
            index = len(history) - shape.before
            if hits + remaining[index] < 6:
                return
            if index == shape.after:
                assert pos == len(text)
                if hits >= 6 and len(seen) >= 3:
                    witnesses.append((widths_used, shape.before))
                return
            for width in ((2,) if shape.crosses and index == 0 else widths):
                if not room(len(text) - pos - width, shape.after - index - 1):
                    continue
                if not tick():
                    return
                base = text[pos:pos + width]
                token = base, int(base == history[-1][0])
                glyph = held_wire[index]
                extended = allowed(token, glyph, history, start_hold + index, chart)
                if extended is not None:
                    is_known = token in known
                    visit(pos + width, (*history, token), (*widths_used, width), extended,
                          hits + is_known, seen | {token} if is_known else seen)
                if capped:
                    return

        visit(limit, units, recipe, known, 0, set())

    for (crosses, before), possibilities in groups.items():
        limit = cross_word.CUT - crosses

        def prefix(pos, units, recipe, chart):
            used = len(units)
            if used == before:
                assert pos == limit
                for shape in possibilities:
                    suffix(shape, limit, units, recipe, chart)
                    if capped:
                        break
                return
            for width in widths:
                if not room(limit - pos - width, before - used - 1):
                    continue
                if not tick():
                    return
                base = text[pos:pos + width]
                token = base, int(bool(units) and units[-1][0] == base)
                glyph = tape[start + used]
                extended = allowed(token, glyph, units, start + used, chart)
                if extended is not None:
                    prefix(pos + width, (*units, token), (*recipe, width), extended)
                if capped:
                    return

        prefix(0, (), (), {})
        if capped:
            break
    return sorted(set(witnesses)), active_prefixes, visited, capped


def main():
    started = perf_counter()
    deadline = started + CAP_SECONDS
    halves = replay.source_terms()
    text = "".join(word.upper() for half in halves for word in half)
    groups, unit_bits = shapes(text)
    sensitivity = []

    def audit_control(tape, start, widths, scope):
        tokens, cut = cross_word.units_at(text, widths)
        crossing_flag = sum(widths[:cut]) == cross_word.CUT - 1
        choices, *_ = prefilter(tape, start, groups, deadline)
        retained = [shape for shape in choices[crossing_flag, cut] if shape.after == len(tokens) - cut]
        assert len(retained) == 1
        setting = {(crossing_flag, cut): retained}
        if len(sensitivity) < 4:
            tested, _, _, capped = exact(tape, start, text, scope, setting, unit_bits, deadline)
            recovered, _, _, other_cap = exact(tape, start, text, scope, setting, unit_bits, deadline, independent=True)
            assert not capped and not other_cap and tested == recovered and (widths, cut) in tested
        sensitivity.append({"scope": scope, "crossing": crossing_flag, "before": cut, "after": len(tokens) - cut})

    cross_word.plants(text, halves, audit_control=audit_control)
    tapes, _, _ = replay.physical()
    observations = []
    prepared = []
    counts = Counter()
    for panel, tape in tapes.items():
        for start in range(len(tape) - 25 + 1):
            counts["sites"] += 1
            try:
                retained, settings, raw_short, source_short = prefilter(tape, start, groups, deadline)
            except TimeoutError:
                counts["unfiltered_sites"] += 1
                continue
            counts.update({"settings": settings, "raw_short": raw_short, "source_short": source_short})
            if not retained:
                continue
            retained_count = sum(map(len, retained.values()))
            counts["retained_sites"] += 1
            counts["retained_settings"] += retained_count
            entry = {"panel": panel, "start": start, "settings": retained_count, "scopes": {}}
            for scope in off_opening.SCOPES:
                primary, active_a, visits_a, cap_a = exact(tape, start, text, scope, retained, unit_bits, deadline)
                audit, active_b, visits_b, cap_b = exact(tape, start, text, scope, retained, unit_bits, deadline, independent=True)
                record = {"unknown": cap_a or cap_b, "steps": [visits_a, visits_b]}
                if not record["unknown"]:
                    assert primary == audit and active_a == active_b and visits_a == visits_b
                    record["eligible"] = len(primary)
                    for widths, split in primary:
                        units, cut = cross_word.units_at(text, widths)
                        assert cut == split
                        quote = cross_word.chart_forecast(units, cut, tape[start:start + len(widths)], scope)
                        assert len(quote[-2]) >= 6 and quote[-1] >= 3
                        prepared.append((panel, start, scope, widths, quote))
                entry["scopes"][scope] = record
            observations.append(entry)
    screen.dump(screen.BULK / "all_starts_forecasts.json", [
        [panel, start, scope, widths, quote[-2]] for panel, start, scope, widths, quote in prepared])
    transfers = []
    second_checks = 0
    unchecked_second_rows = 0
    for panel_a, start_a, scope, widths, quote in prepared:
        for panel_b, tape in tapes.items():
            if panel_a == panel_b:
                continue
            for start_b in range(len(tape) - len(widths) + 1):
                if perf_counter() >= deadline:
                    unchecked_second_rows += 1
                    continue
                second_checks += 1
                if off_opening.transfer(quote, tape, start_b, scope):
                    transfers.append({"first": [panel_a, start_a], "second": [panel_b, start_b], "scope": scope,
                                      "widths": widths, "forecasts": quote[-2]})
    result = {"counts": counts, "controls": sensitivity, "retained_sites": observations,
              "qualifying_first_spans": len(prepared), "second_checks": second_checks,
              "unchecked_second_rows": unchecked_second_rows, "transfers": transfers,
              "unknown_scope_sites": sum(s["unknown"] for row in observations for s in row["scopes"].values()),
              "seconds": perf_counter() - started}
    screen.dump(screen.RESULTS / "all_starts.json", result)
    print(dict(counts))
    print(f"{len(prepared)} eligible first spans, {second_checks} second checks, {len(transfers)} exact transfers; "
          f"{result['unknown_scope_sites']} scoped sites unresolved, {result['seconds']:.3f}s")


if __name__ == "__main__":
    main()
