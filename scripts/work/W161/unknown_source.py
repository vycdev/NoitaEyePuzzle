"""Fit the registered three-copy model without any supplied source letters."""

import argparse
import random
import time
from collections import Counter
from itertools import combinations, product

from residue import ZERO, Residues, letter_assignment, subtract, value
from design import (BOUNDARY, OBSERVED, RESULTS, SOURCE_WIDTH, TYPES, WORK,
                    load, no_doubles, record, save, substitute, tagged, utc)
from common import ALPHABET

RANK = {letter: i for i, letter in enumerate(ALPHABET)}
SEED = 1610501
DELTAS = {"insertion": 1, "deletion": -1, "substitution": 0}
WIDTHS = (16, 24)


def scripts(sites):
    yield ()
    for arity in (1, 2):
        for indices in combinations(sites, arity):
            for kinds in product(TYPES, repeat=arity):
                yield tuple(zip(indices, kinds))


def kind_of(script):
    return "none" if not script else script[0][1] if len(script) == 1 else "two_edits"


def origin_schedule(length, center, script):
    indices = []
    events = []
    choices = dict(script)
    for i in range(length):
        kind = choices.get(i - center)
        if kind is not None:
            events.append((i - center, kind, len(indices)))
        if kind in ("substitution", "insertion"):
            indices.append(None)
        if kind not in ("deletion", "substitution"):
            indices.append(i)
    return indices, events


def phase_forms(b, c, group):
    equations, phases = set(), {}
    for output in (b, c):
        history = [ZERO, ZERO] + [(1 << group[glyph], 0) for glyph in output]
        for index, glyph in enumerate(output):
            expr = subtract(history[index + 1], history[index])
            previous = phases.setdefault(glyph, expr)
            if expr != previous:
                equations.add(subtract(previous, expr))
    return phases, sorted(equations)


def merge(groups, links):
    roots = dict(zip(groups, groups))

    def find(label):
        while roots[label] != label:
            label = roots[label]
        return label

    for x, y in links:
        roots[find(x)] = find(y)
    sets = {}
    for symbol in sorted(groups):
        sets.setdefault(find(symbol), []).append(symbol)
    members = list(sets.values())
    return {symbol: index for index, row in enumerate(members) for symbol in row}, members


def constraints(a, b, observed_c, length, center, script, sites):
    originals, events = origin_schedule(length, center, script)
    if len(originals) < len(b):
        return None, {"status": "short_model"}
    c = list(observed_c)
    history = [-2, -1] + originals
    same_letters = []
    for j, i in enumerate(originals[:len(b)]):
        if i is None:
            continue
        stable = history[j:j + 2] == [i - 2, i - 1]
        if i >= len(c):
            assert stable and i == len(c)
            c.append(b[j])
        elif stable and c[i] != b[j]:
            return None, {"status": "stable_glyph_conflict", "b": j, "c": i}
        same_letters.append((b[j], c[i]))
    if not no_doubles(c):
        return None, {"status": "implied_double"}
    groups, members = merge(set(b) | set(c), same_letters)
    if any(len(cluster) > 3 for cluster in members):
        return None, {"status": "too_many_distinct_tags"}

    clauses = set()
    for site, kind, j in events:
        if kind == "substitution":
            clauses.add(((groups[b[j]], groups[c[center + site]]),))
    if len(script) == 2:
        # A compound source must fail every equal-length zero- or one-edit
        # alignment. For a putative substitution, equality at its skipped
        # cell includes an exact-copy alternative and is already reducible.
        delta = sum(DELTAS[k] for _, k in script)
        for lower in scripts(sites):
            if len(lower) > 1:
                break
            if sum(DELTAS[k] for _, k in lower) != delta:
                continue
            lower_origins, _ = origin_schedule(length, center, lower)
            aligned = {(groups[b[j]], groups[c[i]])
                       for j, i in enumerate(lower_origins[:len(b)]) if i is not None}
            clauses.add(tuple(sorted((x, y) for x, y in aligned if x != y)))
    simplified = sorted({tuple(sorted({tuple(sorted(pair)) for pair in clause if pair[0] != pair[1]}))
                         for clause in clauses})
    if () in simplified:
        return None, {"status": "required_letter_change_impossible"}
    return (c, events, groups, members, simplified), None


def finish_chart(partial, alphabet):
    all_types = {(letter, p) for letter in alphabet for p in range(3)}
    remaining = sorted(all_types - set(partial))
    glyphs = sorted(set(range(len(all_types))) - set(partial.values()))
    assert len(remaining) == len(glyphs)
    return partial | dict(zip(remaining, glyphs)), remaining


def extend_source(prefix, alphabet, length):
    text = prefix
    previous_types = tagged(text)
    while len(text) < length:
        older, last = text[-2:]
        phase = (RANK[last] - RANK[older]) % 3
        char = next(letter for letter in alphabet if (letter, phase) != previous_types[-1])
        previous_types += ((char, phase),)
        text += char
    return text


def different_chart(chart, free):
    one, two = free[:2]
    chart[one], chart[two] = chart[two], chart[one]


def make_witness(a, b, c, length, center, alphabet, groups, phases, vector, assignment, events):
    decoded = {g: (assignment[index], value(phases[g], vector)) for g, index in groups.items()}
    shared, free_shared = finish_chart({kind: label for label, kind in decoded.items()}, alphabet)
    intact = extend_source("".join(decoded[label][0] for label in c), alphabet, length)
    edits = [(site, kind, None if kind == "deletion" else decoded[b[j]][0])
             for site, kind, j in events]
    variant = intact
    for edit in reversed(edits):
        variant = substitute(variant, edit, center)
    a_chart, free_a = finish_chart(dict(zip(tagged(intact), a)), alphabet)
    if a_chart == shared:
        if len(free_a) >= 2:
            different_chart(a_chart, free_a)
        else:
            assert len(free_shared) >= 2
            different_chart(shared, free_shared)
    assert a_chart != shared
    assert [a_chart[kind] for kind in tagged(intact)][:len(a)] == a
    assert [shared[kind] for kind in tagged(intact)][:len(c)] == c
    assert [shared[kind] for kind in tagged(variant)][:len(b)] == b
    assert no_doubles(tagged(intact)) and no_doubles(tagged(variant))
    return {
        "status": "viable", "intact": intact, "edited": variant, "edits": edits,
        "a_chart": [[*kind, g] for kind, g in sorted(a_chart.items())],
        "shared_chart": [[*kind, g] for kind, g in sorted(shared.items())],
    }


def solve_script(a, b, observed_c, length, center, script, sites, alphabet, rng, deadline):
    problem, rejected = constraints(a, b, observed_c, length, center, script, sites)
    if rejected is not None:
        return rejected
    c, events, groups, members, clauses = problem
    phases, equal = phase_forms(b, c, groups)
    unequal = [subtract(phases[x], phases[y]) for row in members for x, y in combinations(row, 2)]
    residues = Residues(len(members), equal, unequal, deadline)
    if not residues.count:
        return {"status": "phase_budget" if residues.capped else "phase_inconsistent"}
    slots = [tuple(letter for letter in alphabet if RANK[letter] % 3 == r) for r in range(3)]
    trials, unresolved = 0, residues.capped
    for index in residues.indices(rng):
        if time.process_time() >= deadline:
            break
        trials += 1
        vector = residues.vector(index)
        ranks = [1 if vector[0] & (1 << i) else 2 if vector[1] & (1 << i) else 0
                 for i in range(len(members))]
        masks = [sum(1 << value(phases[label], vector) for label in row) for row in members]
        assignment, capped = letter_assignment(ranks, masks, slots, clauses, deadline)
        unresolved |= capped
        if assignment is not None:
            witness = make_witness(a, b, c, length, center, alphabet, groups, phases,
                                   vector, assignment, events)
            return witness | {"residue_trials": trials, "residue_vectors": residues.count}
    complete = trials == residues.count and not unresolved
    return {"status": "letter_exhausted" if complete else "letter_budget",
            "residue_trials": trials, "residue_vectors": residues.count}


def same_partition(a, c):
    return len(set(zip(a, c))) == len(set(a)) == len(set(c))


def assess(a, b, c, alphabet, ident, length=SOURCE_WIDTH, center=BOUNDARY, sites=range(4)):
    deadline = time.process_time() + 8.0
    case = []
    charts_impossible = a == c[:len(a)] and len(set(a)) >= 3 * len(alphabet) - 1
    for number, script in enumerate(scripts(sites)):
        if not same_partition(a, c[:len(a)]) or charts_impossible:
            verdict = {"status": "independent_A_conflict"}
        elif time.process_time() >= deadline:
            verdict = {"status": "case_budget"}
        else:
            rng = random.Random(f"{SEED}:{ident}:{number}:{len(c)}")
            verdict = solve_script(a, b, c, length, center, script, sites, alphabet, rng, deadline)
        case.append(verdict | {"script": script, "class": kind_of(script)})
    return case


def export():
    inputs = load(RESULTS / "inputs.json")
    assert inputs["packets"] == record(WORK / "packets.json")
    packets = load(WORK / "packets.json")
    observations = {ident: {key: packet[key] for key in ("observed", "alphabet")}
                    for ident, packet in packets.items()}
    print(save(WORK / "anonymous.json", observations, compact=True))


def score():
    utc_begin, clock = utc(), time.perf_counter()
    packet_path = WORK / "anonymous.json"
    packets = load(packet_path)
    calls = {}
    statuses = Counter()
    for ident, packet in packets.items():
        a, b, c = packet["observed"]
        calls[ident] = {}
        for width in WIDTHS:
            verdicts = assess(a, b, c[:BOUNDARY + width], packet["alphabet"], ident)
            calls[ident][str(width)] = verdicts
            statuses.update(row["status"] for row in verdicts)
    receipt = {
        "packets": record(packet_path), "answers": save(WORK / "source_free_calls.json", calls, compact=True),
        "script_checks": sum(statuses.values()), "statuses": statuses,
        "start_utc": utc_begin, "end_utc": utc(), "seconds": time.perf_counter() - clock,
    }
    save(RESULTS / "source_free_seal.json", receipt)
    print(receipt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("export", "score"))
    {"export": export, "score": score}[parser.parse_args().stage]()
