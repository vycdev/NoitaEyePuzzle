"""Exhaust larger edit menus by prefix contradictions under the shared chart."""

import time
from collections import Counter
from math import comb

from design import BOUNDARY, RESULTS, WORK, load, no_doubles, operations, record, save, tagged, utc
from unknown_source import RANK


MENUS = ((4, 2), (8, 2), (4, 3), (8, 3), (8, 4))
BRANCH_CAP = 250_000


class Capped(Exception):
    pass


def menu_count(sites, budget, q):
    return sum(comb(sites, n) * (2 * q) ** n for n in range(min(sites, budget) + 1))


def label_count(trace):
    n = len(trace)
    if n <= 1:
        return trace[0][1] if n else "none"
    return "two_edits" if n == 2 else f"{n}_edits"


def assess(text, alphabet, b, c, sites, depth, center=BOUNDARY):
    clean_kinds = tagged(text)
    assert len(b) >= center and len(c) == len(text) and no_doubles(b) and no_doubles(c)
    forward, reverse = {}, {}
    for i, (kind, glyph) in enumerate(zip(clean_kinds, c)):
        assert forward.get(kind, (glyph,))[0] == glyph
        assert reverse.get(glyph, (kind,))[0] == kind
        forward.setdefault(kind, (glyph, ["C", i]))
        reverse.setdefault(glyph, (kind, ["C", i]))
    assert [forward[kind][0] for kind in clean_kinds[:center]] == b[:center]
    script_counts = {(left, edits): menu_count(left, edits, len(alphabet))
                     for left in range(sites + 1) for edits in range(depth + 1)}
    rejected = Counter()
    examples = {}
    alternatives = {}
    branches = compatible = 0

    def emit(prefix, last, content):
        additions = []
        for letter in content:
            i = len(prefix)
            kind = (letter, (RANK[prefix[-1]] - RANK[prefix[-2]]) % 3)
            if kind == last:
                return prefix + letter, kind, additions, ("double", [["B", i - 1], ["B", i]])
            if i < len(b):
                glyph = b[i]
                bound = forward.get(kind)
                inverse = reverse.get(glyph)
                if bound is not None and bound[0] != glyph:
                    return prefix + letter, kind, additions, ("forward", [bound[1], ["B", i]])
                if inverse is not None and inverse[0] != kind:
                    return prefix + letter, kind, additions, ("reverse", [inverse[1], ["B", i]])
                if bound is None and inverse is None:
                    forward[kind] = (glyph, ["B", i])
                    reverse[glyph] = (kind, ["B", i])
                    additions.append((kind, glyph))
            prefix += letter
            last = kind
        return prefix, last, additions, None

    def withdraw(additions):
        for kind, glyph in additions:
            del forward[kind]
            del reverse[glyph]

    def prune(prefix, flaw, count):
        reason, addresses = flaw
        rejected[reason] += count
        examples.setdefault(reason, [prefix, addresses])

    def visit(at, prefix, last, history):
        nonlocal branches, compatible
        if at == sites:
            if branches >= BRANCH_CAP:
                raise Capped
            branches += 1
            output, _, additions, flaw = emit(prefix, last, text[center + at:])
            if flaw is not None:
                prune(output, flaw, 1)
            elif len(output) < len(b):
                rejected["short"] += 1
            else:
                compatible += 1
                old = alternatives.get(output)
                if old is None or len(history) < len(old):
                    alternatives[output] = history
            withdraw(additions)
            return
        char = text[center + at]
        options = [("none", None, char)]
        if len(history) < depth:
            options.extend(operations(char, alphabet))
        for kind, symbol, content in options:
            if branches >= BRANCH_CAP:
                raise Capped
            branches += 1
            next_history = history if kind == "none" else history + ((at, kind, symbol),)
            changed, latest, additions, flaw = emit(prefix, last, content)
            if flaw is None:
                visit(at + 1, changed, latest, next_history)
            else:
                prune(changed, flaw, script_counts[sites - at - 1, depth - len(next_history)])
            withdraw(additions)

    capped = False
    try:
        visit(0, text[:center], clean_kinds[center - 1], ())
    except Capped:
        capped = True
    raw = script_counts[sites, depth]
    unaccounted = raw - compatible - sum(rejected.values())
    assert unaccounted >= 0 and (unaccounted == 0 or capped)
    survivors = [[label_count(history), source, history] for source, history in alternatives.items()]
    counts = Counter(k for k, _, _ in survivors)
    return {
        "raw": raw, "branches": branches, "compatible_scripts": compatible, "rejected": rejected,
        "examples": examples, "unresolved": unaccounted, "counts": counts, "survivors": survivors,
        "call": next(iter(counts)) if not capped and len(counts) == 1 else None,
    }


def main():
    utc_begin, clock = utc(), time.perf_counter()
    inputs = load(RESULTS / "inputs.json")
    assert inputs["packets"] == record(WORK / "packets.json")
    packets = load(WORK / "packets.json")
    results = {}
    volumes = Counter()
    for ident, packet in packets.items():
        _, b, c = packet["observed"]
        rows = {}
        for sites, depth in MENUS:
            key = f"{sites}:{depth}"
            rows[key] = assess(packet["intact"], packet["alphabet"], b, c, sites, depth)
            volumes[key] += rows[key]["raw"]
        results[ident] = rows
    receipt = {"packets": record(WORK / "packets.json"),
               "answers": save(WORK / "wider_calls.json", results, compact=True),
               "volumes": volumes, "start_utc": utc_begin, "end_utc": utc(),
               "seconds": time.perf_counter() - clock}
    save(RESULTS / "wider_seal.json", receipt)
    print(receipt)


if __name__ == "__main__":
    main()
