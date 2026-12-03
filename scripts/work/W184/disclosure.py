"""Use partially disclosed source cribs without assuming their complete widths."""

import argparse
import time
from collections import Counter
from itertools import permutations, product

from common import GEN, RESULTS, STARTS, TRAIN, WIDTH, answer_path, digest, input_path, native, read, rng, utc, w150, write
from fit import physical_forecast
from verify import replay_source, source_index

DOSES = (3, 2, 1, 0)
PREFIX = 12
ROUTE_CPU = 1.0


class Capped(Exception):
    pass


class Clock:
    def __init__(self, budget):
        self.deadline = time.process_time() + budget
        self.visits = 0

    def check(self):
        self.visits += 1
        if self.visits % 128 == 0 and time.process_time() >= self.deadline:
            raise Capped


def path(edition, role):
    return GEN / f"disclosure_{edition}_{role}.json"


def free(glyph, value, key, inverse):
    return key.get(glyph, value) == value and inverse.get(value, glyph) == glyph


def forward_bindings(glyphs, text, units, complete, clock):
    """Consume units up to the last observed character or the complete cut."""
    found = set()
    key = {}
    inverse = {}
    total = len(text)

    def walk(i, p):
        clock.check()
        if p >= total:
            if not complete or (p == total and i == len(glyphs)):
                found.add(tuple(sorted(key.items())))
            return
        pending = len(glyphs) - i
        if not pending or total - p > 3 * pending or (complete and total - p < pending):
            return
        glyph = glyphs[i]
        active = key.get(glyph)
        choices = range(len(units)) if active is None else (active,)
        suffix = text[p:]
        for value in choices:
            unit = units[value]
            if not (suffix.startswith(unit) or (not complete and unit.startswith(suffix))):
                continue
            if not free(glyph, value, key, inverse):
                continue
            if active is None:
                key[glyph] = value
                inverse[value] = glyph
            walk(i + 1, p + len(unit))
            if active is None:
                del key[glyph]
                del inverse[value]

    walk(0, 0)
    return sorted(found)


def reverse_bindings(glyphs, text, units, complete, clock):
    """Work backward from the exact source end or the unit crossing a prefix end."""
    spells = {spelling: i for i, spelling in enumerate(units)}
    found = set()

    def rewind(i, end, key, used):
        clock.check()
        if i < 0:
            if end == 0:
                found.add(tuple(sorted(key.items())))
            return
        if not i + 1 <= end <= 3 * (i + 1):
            return
        glyph = glyphs[i]
        for first in range(end - 1, max(-1, end - 4), -1):
            value = spells.get(text[first:end])
            if value is None:
                continue
            if glyph in key:
                if key[glyph] == value:
                    rewind(i - 1, first, key, used)
            elif value not in used:
                rewind(i - 1, first, {**key, glyph: value}, used | {value})

    if complete:
        rewind(len(glyphs) - 1, len(text), {}, set())
    else:
        for width in range(1, min(3, len(text)) + 1):
            split = len(text) - width
            final = text[split:]
            tail_values = [value for value, unit in enumerate(units) if unit.startswith(final)]
            for position in range((split + 2) // 3, min(len(glyphs) - 1, split) + 1):
                last = glyphs[position]
                for value in tail_values:
                    rewind(position - 1, split, {last: value}, {value})
    return sorted(found)


def infer(rows, units, route, budget=ROUTE_CPU, width=WIDTH):
    clock = Clock(budget)
    pools = []
    starts = [set() for _ in rows]
    witness = {}
    forced = {}
    count = 0
    visits_before_join = 0
    try:
        for row in rows:
            choices = []
            for start in row["starts"]:
                glyphs = row["view"][start:start + width]
                if any(a == b for a, b in zip(glyphs, glyphs[1:])):
                    continue
                local = route(glyphs, row["text"], units, row["complete"], clock)
                choices.extend((start, pairs) for pairs in local)
            pools.append(choices)
        visits_before_join = clock.visits
        order = sorted(range(len(rows)), key=lambda i: (len(pools[i]), i if route is forward_bindings else -i))
        ends = [-1] * len(rows)
        key = {}
        inverse = {}

        def join(depth):
            nonlocal count, forced
            clock.check()
            if depth == len(order):
                count += 1
                forced = (dict(key) if count == 1 else
                          {glyph: value for glyph, value in forced.items() if key.get(glyph) == value})
                for i, start in enumerate(ends):
                    if start not in starts[i]:
                        starts[i].add(start)
                        witness[i, start] = (list(ends), dict(key))
                return
            crib = order[depth]
            options = pools[crib] if route is forward_bindings else reversed(pools[crib])
            for start, pairs in options:
                clock.check()
                if not all(free(glyph, value, key, inverse) for glyph, value in pairs):
                    continue
                added = [(glyph, value) for glyph, value in pairs if glyph not in key]
                for glyph, value in added:
                    key[glyph] = value
                    inverse[value] = glyph
                ends[crib] = start
                join(depth + 1)
                for glyph, value in added:
                    del key[glyph]
                    del inverse[value]

        join(0)
        complete = True
    except Capped:
        complete = False
    return dict(complete=complete, starts=[sorted(s) for s in starts], forced=forced,
                witnesses=[dict(starts=ends, chart=key, established=list(pair))
                           for pair, (ends, key) in sorted(witness.items())],
                leaves=count, local=[len(entries) for entries in pools], visits=clock.visits,
                local_visits=visits_before_join)


def prepare(edition):
    public = read(input_path(edition))
    for row in public["packets"]:
        assert all(len(crib["source"]) >= PREFIX for crib in row["windows"][:TRAIN])
    for full in DOSES:
        packets = []
        for row in public["packets"]:
            training = [dict(view=crib["view"], starts=STARTS, complete=i < full,
                             text=crib["source"] if i < full else crib["source"][:PREFIX])
                        for i, crib in enumerate(row["windows"][:TRAIN])]
            packets.append(dict(id=row["id"], training=training, targets=row["windows"][TRAIN:]))
        write(path(edition, f"inputs_{full}"), dict(units=public["units"], packets=packets,
                                                   source_sha=digest(input_path(edition))))


def run(edition, full):
    began = native.cpu()
    source = path(edition, f"inputs_{full}")
    public = read(source)
    units = public["units"]
    cases = []
    for packet in public["packets"]:
        rows = packet["training"]
        fast = infer(rows, units, forward_bindings)
        back = infer(rows, units, reverse_bindings)
        complete = fast["complete"] and back["complete"]
        if complete:
            assert all(fast[key] == back[key] for key in ("starts", "forced", "leaves", "local"))
        forecasts = [None] * 4
        if complete and fast["leaves"]:
            domains = {glyph: 1 << value for glyph, value in fast["forced"].items()}
            support = [dict(status="SAT", domains=domains)]
            forecasts = [physical_forecast(target["view"], STARTS, support, units)
                         for target in packet["targets"]]
        cases.append(dict(id=packet["id"], forward=fast, reverse=back, complete=complete, calls=forecasts))
    write(path(edition, f"sealed_{full}"), dict(time=utc(), source_sha=digest(source),
                                                rows=cases, cpu=native.cpu() - began))


def seal():
    artifacts = [path(edition, f"sealed_{full}") for edition in w150.ALPHABET for full in DOSES]
    write(RESULTS / "disclosure_seal.json", dict(time=utc(), sha256={p.name: digest(p) for p in artifacts}))


def replay_key(witness, window, units):
    partial = {int(glyph): value for glyph, value in witness["chart"].items()}
    assert len(set(partial.values())) == len(partial)
    unbound = sorted(set(range(len(units))) - partial.keys())
    spare = sorted(set(range(len(units))) - set(partial.values()))
    chart = {**partial, **dict(zip(unbound, spare))}
    assert sorted(chart.values()) == list(range(len(units)))
    reverse = {value: glyph for glyph, value in chart.items()}
    for row, start in zip(window, witness["starts"]):
        glyphs = row["view"][start:start + WIDTH]
        encoded = [chart[glyph] for glyph in glyphs]
        text = "".join(units[value] for value in encoded)
        assert [reverse[value] for value in encoded] == glyphs
        matched = text == row["text"] if row["complete"] else text.startswith(row["text"])
        assert matched
    row, start = witness["established"]
    assert start == witness["starts"][row]


def score_dose(rows, targets, true, model, units):
    pinned = [2 - item["crop"] for item in true["windows"][:TRAIN]]
    possible = set()
    witnesses = 0
    for route in ("forward", "reverse"):
        for witness in model[route]["witnesses"]:
            replay_key(witness, rows, units)
            possible.add(tuple(witness["established"]))
            witnesses += 1
    recorded = model["forward"]["starts"] if model["complete"] else None
    exact = recorded == [[start] for start in pinned]
    verified = []
    for call, public, window in zip(model["calls"], targets, true["windows"][TRAIN:]):
        if not call:
            continue
        first = call["start"] - 2 + window["crop"]
        end = call["stop"] - 2 + window["crop"]
        cut = window["blocks"][first:end]
        expected = "".join(window["blocks"][first:])[:8]
        physical = public["view"][call["start"]:call["stop"]]
        correct = expected == call["context"]
        if true["arm"] == "variable":
            correct = correct and cut == call["parts"] and [true["key"][piece] for piece in cut] == physical
        verified.append(dict(**call, expected=expected, correct=correct))
    return dict(complete=model["complete"], calls=verified, support=recorded,
                known_correct=exact, qualifies=exact and bool(verified) and all(c["correct"] for c in verified),
                admitted_wrong_starts=sum(s != pinned[i] for i, s in possible), witnesses=witnesses,
                solutions=[model[r]["leaves"] for r in ("forward", "reverse")],
                local=[model[r]["local"] for r in ("forward", "reverse")])


def grade(edition):
    began = native.cpu()
    hashes = read(RESULTS / "disclosure_seal.json")["sha256"]
    seals = {}
    inputs = {}
    for full in DOSES:
        source = path(edition, f"sealed_{full}")
        data = path(edition, f"inputs_{full}")
        assert digest(source) == hashes[source.name]
        seals[full] = read(source)
        inputs[full] = read(data)
        assert seals[full]["source_sha"] == digest(data)
        assert inputs[full]["source_sha"] == digest(input_path(edition))
    main = read(input_path(edition))
    truth = {row["id"]: row for row in read(answer_path(edition))}
    _, _, indexed = source_index(edition)
    rows = []
    totals = Counter()
    for i, original in enumerate(main["packets"]):
        answer = truth[original["id"]]
        source_cuts = [replay_source(location, indexed) for location in answer["windows"][:TRAIN]]
        doses = {}
        for full in DOSES:
            packet = inputs[full]["packets"][i]
            recorded = seals[full]["rows"][i]
            assert packet["id"] == recorded["id"] == original["id"]
            for disclosed, source_row, cut in zip(packet["training"], original["windows"], source_cuts):
                assert source_row["source"] == "".join(cut)
                expected = source_row["source"] if disclosed["complete"] else source_row["source"][:PREFIX]
                assert disclosed["text"] == expected
            score = score_dose(packet["training"], packet["targets"], answer, recorded, inputs[full]["units"])
            doses[full] = score
            prefix = f"{answer['arm']}:{full}"
            totals[f"{prefix}:caps"] += not score["complete"]
            totals[f"{prefix}:calls"] += len(score["calls"])
            totals[f"{prefix}:call_packets"] += bool(score["calls"])
            totals[f"{prefix}:qualify"] += score["qualifies"]
            totals[f"{prefix}:placement"] += score["known_correct"]
            totals[f"{prefix}:wrong_start_packets"] += bool(score["admitted_wrong_starts"])
            totals[f"{prefix}:witnesses"] += score["witnesses"]
        rows.append(dict(case=answer["case"], arm=answer["arm"], doses=doses))
    write(RESULTS / f"disclosure_{edition}.json", dict(
        time=utc(), totals=dict(totals), rows=rows,
        fit_cpu=sum(seal["cpu"] for seal in seals.values()), audit_cpu=native.cpu() - began,
    ))


def tiny():
    units = ["A", "B", "AA", "AB", "BA"]
    draw = rng("EN", 0, "tiny", cohort="disclosure")
    total = 0
    valid = 0
    for trial in range(120):
        width = 2 if trial % 2 else 3
        rows = [dict(
            view=[draw.randrange(len(units)) for _ in range(width + 2)], starts=STARTS,
            complete=bool(draw.randrange(2)),
            text="".join(draw.choice("AB") for _ in range(draw.randrange(1, width * 3 + 1))),
        ) for _ in range(2)]
        expected = set()
        all_keys = []
        for starts in product(STARTS, repeat=2):
            sequences = [row["view"][start:start + width] for row, start in zip(rows, starts)]
            if any(any(a == b for a, b in zip(sequence, sequence[1:])) for sequence in sequences):
                continue
            for chart in permutations(units):
                literals = ["".join(chart[glyph] for glyph in sequence) for sequence in sequences]
                if all(value == row["text"] if row["complete"] else value.startswith(row["text"])
                       for row, value in zip(rows, literals)):
                    expected.add(starts)
                    all_keys.append(chart)
        forward = infer(rows, units, forward_bindings, width=width)
        reverse = infer(rows, units, reverse_bindings, width=width)
        assert forward["complete"] and reverse["complete"]
        for key in ("forced", "starts", "leaves", "local"):
            assert forward[key] == reverse[key]
        assert forward["starts"] == [sorted({starts[i] for starts in expected}) for i in range(2)]
        assert all(all(chart[glyph] == units[value] for chart in all_keys)
                   for glyph, value in forward["forced"].items())
        total += len(all_keys)
        valid += bool(expected)
    write(RESULTS / "disclosure_tiny.json", dict(time=utc(), cases=120, feasible=valid, full_charts=total))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "run", "seal", "grade", "tiny"))
    parser.add_argument("edition", nargs="?", choices=w150.ALPHABET)
    parser.add_argument("full", type=int, nargs="?", choices=DOSES)
    args = parser.parse_args()
    if args.stage in ("seal", "tiny"):
        {"seal": seal, "tiny": tiny}[args.stage]()
    elif args.stage == "run":
        run(args.edition, args.full)
    else:
        {"prepare": prepare, "grade": grade}[args.stage](args.edition)
