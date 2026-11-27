"""Search W4 prefixes with hidden letters and exact four-position row release."""

from collections import Counter, defaultdict
from contextlib import contextmanager
import json
from resource import RUSAGE_CHILDREN, getrusage
import subprocess
from time import process_time
from unittest.mock import patch

from pysat.solvers import Cadical195

from cd1917_intake import audit
import ff1926_run as reader
from ft1578_runtime import awake, pin, write
from jm1896_solver import (Capped, FrameSAT, filtered, initial_prefixes, inspect_candidate,
                          positions, prefix_intervals, project, routing)
from pf1937_common import ROOT, WORK
from wr1784_rule import bans, row_legal

ROUTE_ENGINE = WORK / "assets/pr1937-v1"
SOURCE = ROOT / "scripts/pf1937_routes.cpp"
DEPTHS = (32, 64, 96, None)
RELEASE_CAP = 4
PREFIX_CPU = 720
DEPTH_CPU = 180
CONFLICT_BATCH = 2500
EXTENSION = 8


def clipped(packet, depth):
    return packet | {k: [row[:depth] for row in packet[k]] for k in ("crib", "ciphertext")}


def known_routes(packet, domains, released, end):
    intervals = list(prefix_intervals(packet))
    items = [[packet["n"], packet["a"], len(intervals), len(packet["names"])], *packet["names"]]
    for x, choices in enumerate(domains):
        items.append([-1] if x in released else [len(choices)])
        if x not in released:
            items.extend(choices)
    for glyph, start, finish, rows in intervals:
        items.append([-1 if glyph is None else glyph, -1 if start is None else start,
                      finish, len(rows), *rows])
    data = "\n".join(" ".join(map(str, row)) for row in items)
    left = end - awake()
    if left <= 0:
        raise Capped()
    call = subprocess.run([ROUTE_ENGINE], input=data, text=True, capture_output=True, check=True,
                          timeout=min(left, 45))
    result = json.loads(call.stdout)
    return result | {"keyless": bool(result["failed_routes"] or result["unmatched_reset_glyphs"])}


class ReleaseCircuit(FrameSAT):
    """The shared permutation in a released row acts on four distinct padded positions."""

    def __init__(self, sat, packet, domains, released, reset=None):
        self.observations = {}
        self.observation = None
        self.context_rows = {}
        if reset is None:
            reset = [(1 << packet["n"]) - 1] * packet["n"]
            for slot, glyph in packet["names"]:
                reset[glyph] &= 1 << slot
        tables = [rows if x not in released else [list(range(packet["n"]))]
                  for x, rows in enumerate(domains)]
        super().__init__(sat, packet, tables, reset)
        self.pads = {x: self.factor() for x in sorted(released)}

    def factor(self):
        width = min(4, self.n)
        locations = [[self.fresh() for _ in range(self.n)] for _ in range(width)]
        for row in locations:
            self.one(row)
        # Prefix ORs enforce strictly increasing positions in linear size.
        for left, right in zip(locations, locations[1:]):
            seen = -self.truth
            for a, b in zip(left, right, strict=True):
                self.add([-b, seen])
                seen = self.either([seen, a])
        perm = [[self.fresh() for _ in range(width)] for _ in range(width)]
        for row in (*perm, *zip(*perm, strict=True)):
            self.one(list(row))
        return locations, perm

    def gate(self, left, right):
        if left == self.truth:
            return right
        if right == self.truth:
            return left
        use = self.fresh()
        self.add([-use, left])
        self.add([-use, right])
        self.add([use, -left, -right])
        return use

    def bind(self, vec, glyph, cond):
        if self.observation is None:
            return super().bind(vec, glyph, cond)
        return super().bind(vec, glyph, self.gate(self.observation, cond))

    def extend(self, message, length):
        while self.lengths[message] < length:
            index = self.lengths[message]
            self.observation = self.fresh()
            self.observations[self.observation] = message, index
            super().extend(message, index + 1)
        self.observation = None

    def symbolic_outputs(self, frame, offset, row, active):
        positions, permutation = self.pads[row]
        gathered = [self.vector() for _ in positions]
        for inputs, data in zip(positions, gathered, strict=True):
            for site, use in enumerate(inputs):
                self.equal_if(data, frame[(site + offset) % self.n], [-use])
        outgoing = [self.vector() for _ in positions]
        for data, options in zip(outgoing, permutation, strict=True):
            for choice, source in zip(options, gathered, strict=True):
                self.equal_if(data, source, [-choice])
        for selectors, data in zip(positions, outgoing, strict=True):
            for site, use in enumerate(selectors):
                yield (site + offset) % self.n, data, self.gate(active, use)

    def advance(self, frame, t, selector, letter):
        if not self.pads or (letter is not None and letter not in self.pads):
            return super().advance(frame, t, selector, letter)
        outputs = defaultdict(lambda: defaultdict(list))
        offset = (t + 1) % self.n
        letters = range(self.packet["a"]) if letter is None else (letter,)
        for x in letters:
            active = self.truth if selector is None else selector[x]
            if x in self.pads:
                for dest, source, use in self.symbolic_outputs(frame, offset, x, active):
                    outputs[dest][source].append(use)
                continue
            for dest, source, use in self.arcs[x]:
                outputs[(dest + offset) % self.n][frame[(source + offset) % self.n]].append(
                    self.gate(active, use))
        next_frame = frame.copy()
        for destination, links in outputs.items():
            output = self.vector()
            used = []
            for source, gates in links.items():
                use = self.either(gates)
                self.equal_if(output, source, [-use])
                used.append(use)
            self.equal_if(output, frame[destination], used)
            next_frame[destination] = output
        return next_frame

    def candidate(self):
        q, rows = super().candidate()
        positive = {literal for literal in self.solver.get_model() if literal > 0}
        for x, (sites, perm) in self.pads.items():
            rows[x] = rows[x].copy()
            selected = [next(i for i, v in enumerate(row) if v in positive) for row in sites]
            for dest, choices in zip(selected, perm, strict=True):
                src = next(i for i, v in enumerate(choices) if v in positive)
                rows[x][dest] = selected[src]
        return q, rows

    def explain(self, traces):
        votes = Counter()
        core = self.solver.get_core()
        for obs in core or ():
            body, tick = self.observations[obs]
            crib = self.packet["crib"][body][:tick]
            votes.update(x for x in crib if x is not None)
            for trace in traces[body]:
                votes.update(trace[:tick])
        return dict(core_observations=len(core or ()),
                    implicated=[[x, 0, votes[x]] for x in sorted(votes)])

    def different(self, letter, move):
        if letter not in self.pads:
            choices = [selector for row, selector in zip(self.domains[letter],
                        self.row_selectors[letter], strict=True) if row != move]
            return self.either(choices) if choices else -self.truth
        sites, perm = self.pads[letter]
        switched = {p for p, source in enumerate(move) if p != source}
        contains = {p: self.either([row[p] for row in sites]) for p in switched}
        differences = [-flag for flag in contains.values()]
        # For each chosen destination, its selected source must be the old row's source.
        for left, by_source in zip(sites, perm, strict=True):
            for right, factor in zip(sites, by_source, strict=True):
                for position, a in enumerate(left):
                    wrong = self.gate(a, -right[move[position]])
                    differences.append(self.gate(factor, wrong))
        return self.either(differences)


def limited(sat, assumptions, guard):
    while True:
        guard()
        sat.conf_budget(CONFLICT_BATCH)
        answer = sat.solve_limited(assumptions=assumptions)
        if answer is not None:
            return answer


def propagate(packet, domains, released, guard):
    """Narrow menu rows via known routes and retain a trace of the failed constraint."""
    n = packet["n"]
    all_slots = (1 << n) - 1
    reset = [all_slots] * n
    for slot, glyph in packet["names"]:
        reset[glyph] &= 1 << slot
    intervals = list(prefix_intervals(packet))
    reset_usage = [Counter() for _ in range(n)]
    narrowed_by = [Counter() for _ in domains]
    choices = [list(row) for row in domains]
    sizes = []

    def failure(votes, focus=None):
        evidence = [[x, int(x == focus), count] for x, count in sorted(votes.items())]
        if focus is not None and focus not in votes:
            evidence.append([focus, 1, 1])
        return None, reset, dict(propagation_sizes=sizes, implicated=evidence)

    for _ in range(8):
        guard()
        before = (list(map(len, choices)), reset.copy())
        by_slot = {}
        for glyph, slots in enumerate(reset):
            if slots == 0:
                return failure(reset_usage[glyph])
            if slots.bit_count() != 1:
                continue
            if slots in by_slot:
                return failure(reset_usage[glyph] + reset_usage[by_slot[slots]])
            by_slot[slots] = glyph
        pinned = sum(by_slot)
        for glyph, slots in enumerate(reset):
            if slots.bit_count() > 1:
                reset[glyph] &= ~pinned
                if reset[glyph] == 0:
                    votes = reset_usage[glyph].copy()
                    for bit, other in by_slot.items():
                        if slots & bit:
                            votes.update(reset_usage[other])
                    return failure(votes)
        opts, forward, reverse = routing(choices, n)
        for x in released:
            forward[x] = reverse[x] = [all_slots] * n
        allowed = [(1 << len(row)) - 1 for row in choices]
        for index, (glyph, origin, finish, letters) in enumerate(intervals):
            if index % 32 == 0:
                guard()
            left = (1 << origin) if glyph is None else reset[glyph]
            suffix = [1 << finish]
            for x in reversed(letters):
                suffix.append(project(suffix[-1], reverse[x]))
            live = left & suffix[-1]
            if live == 0:
                votes = Counter(letters)
                if glyph is not None:
                    votes.update(reset_usage[glyph])
                for x in set(letters):
                    votes.update(narrowed_by[x])
                return failure(votes)
            if glyph is not None and live != left:
                reset[glyph] = live
                reset_usage[glyph].update(letters)
            for x, right in zip(letters, reversed(suffix[:-1]), strict=True):
                if x not in released and allowed[x].bit_count() > 1:
                    rotated = (live >> 1) | ((live & 1) << (n - 1))
                    common = rotated & right
                    if common.bit_count() <= 4:
                        keep = 0
                        for r in positions(allowed[x]):
                            moved, edges = opts[x][r]
                            if common & ~moved or any(right & d and rotated & s for d, s in edges):
                                keep |= 1 << r
                        if keep != allowed[x]:
                            narrowed_by[x].update(letters)
                            if glyph is not None:
                                narrowed_by[x].update(reset_usage[glyph])
                        if not keep:
                            return failure(narrowed_by[x], x)
                        allowed[x] = keep
                live = project(live, forward[x]) & right
        choices = [[values[i] for i in positions(mask)] for values, mask in zip(choices, allowed, strict=True)]
        sizes.append(list(map(len, choices)))
        if before == (sizes[-1], reset):
            break
    return choices, reset, dict(propagation_sizes=sizes)


@contextmanager
def exact_prefix(packet, domains, released, guard):
    status, witness, core = "KEYLESS", None, {}
    traces = [[] for _ in packet["crib"]]
    domains, reset, proof = propagate(packet, domains, released, guard)
    if domains is None:
        yield None, None, dict(status="KEYLESS", tries=0, **proof)
        return
    with Cadical195() as sat:
        circuit = ReleaseCircuit(sat, packet, domains, released, reset)
        for body, length in enumerate(initial_prefixes(packet)):
            for tick in range(length):
                guard()
                circuit.extend(body, tick + 1)
        tries = 0
        while True:
            if limited(sat, list(circuit.observations), guard) is False:
                core = circuit.explain(traces)
                break
            tries += 1
            q, moves = circuit.candidate()
            text, fail = inspect_candidate(packet, q, moves)
            if all(index is None for index in fail):
                witness = dict(q=q, T=moves, plaintext=text)
                audit(packet, witness)
                status = "KEY"
                break
            for body, index in enumerate(fail):
                if index is None:
                    continue
                assert circuit.lengths[body] <= index
                traces[body].append(text[body])
                traces[body] = traces[body][-8:]
                for tick in range(circuit.lengths[body], min(index + EXTENSION, len(packet["crib"][body]))):
                    guard()
                    circuit.extend(body, tick + 1)
        stats = dict(status=status, tries=tries, variables=circuit.top, clauses=circuit.clauses,
                     lengths=circuit.lengths, **proof, **core)
        yield witness, circuit, stats


def choose_row(implicated, released, fixed):
    choices = [row for row in implicated if row[0] not in released and row[0] not in fixed]
    if not choices:
        return None
    return min(choices, key=lambda row: (-row[1], -row[2], row[0]))[0]


def prefix_search(packet, domains, cap, end):
    """Increase exact replay depth and release only after a certified scoped failure."""
    started = process_time()
    released, events = set(), []
    forced = {0: list(range(packet["n"]))} | dict(packet["moves"])
    fixed = forced.keys()
    saved = None
    final = "CAPPED"
    initial = getrusage(RUSAGE_CHILDREN)
    initial_children = initial.ru_utime + initial.ru_stime

    def spent():
        children = getrusage(RUSAGE_CHILDREN)
        return process_time() - started + children.ru_utime + children.ru_stime - initial_children

    def guard():
        if spent() >= limit or awake() >= end:
            raise Capped()

    for depth in DEPTHS:
        prefix = clipped(packet, depth)
        choices = filtered(prefix, domains)
        observed = bans(prefix["crib"], prefix["ciphertext"], prefix["a"])
        for x, row in forced.items():
            choices[x] = [row] if row_legal(row, x, prefix["sites"], prefix["n"], observed[x]) else []
        limit = min(cap, spent() + DEPTH_CPU)
        while True:
            event = dict(depth=depth, released=sorted(released), prefix_lengths=list(map(len, prefix["crib"])))
            try:
                guard()
                empty = [x for x, rows in enumerate(choices) if not rows and x not in released]
                if empty:
                    proof = dict(keyless=True, reason="empty row domain", implicated=[[x, 1, 1] for x in empty])
                else:
                    proof = known_routes(prefix, choices, released, end)
                event["routes"] = proof
                if proof["keyless"]:
                    witness = None
                    evidence = proof
                else:
                    with exact_prefix(prefix, choices, released, guard) as (witness, circuit, stats):
                        event["sat"] = stats
                        evidence = stats
                if witness is not None:
                    saved = prefix, choices, set(released), witness
                    event["status"] = "KEY"
                    final = "LEGAL_KEY"
                    events.append(event)
                    break
                event["status"] = "MENU_KEYLESS"
                row = choose_row(evidence.get("implicated", []), released, fixed)
                if row is None or len(released) >= RELEASE_CAP:
                    all_rows = fixed | released == set(range(packet["a"]))
                    forced_row_conflict = bool(empty) and set(empty) <= fixed
                    final = "PROVED_KEYLESS" if all_rows or forced_row_conflict else "MENU_KEYLESS"
                    events.append(event)
                    break
                event["release"] = row
                released.add(row)
                events.append(event)
            except (Capped, subprocess.TimeoutExpired):
                event["status"] = "CAPPED"
                events.append(event)
                break
        if ((final in {"MENU_KEYLESS", "PROVED_KEYLESS"} and event["status"] == "MENU_KEYLESS")
                or spent() >= cap or awake() >= end):
            break
    return saved, events, spent(), final


def released_backbone(packet, domains, witness, released, cap, end):
    """Only fix observed invariants within this prefix's declared menu scope."""
    started = process_time()

    def guard():
        if process_time() - started >= cap or awake() >= end:
            raise Capped()

    rows = {x for x, choices in enumerate(domains) if x not in released and len(choices) == 1}
    slots = {slot for slot, _ in packet["names"]}
    pending_rows = set(range(packet["a"])) - rows
    pending_slots = set(range(packet["n"])) - slots
    alternatives = 0
    status = "COMPLETE"
    try:
        with exact_prefix(packet, domains, released, guard) as (checked, circuit, _stats):
            assert checked is not None
            sat = circuit.solver
            different = {x: circuit.different(x, witness["T"][x]) for x in pending_rows}
            other_glyphs = {
                slot: [literal for glyph, literal in circuit.reset_selectors[slot]
                       if glyph != witness["q"][slot]] for slot in pending_slots
            }
            while pending_rows or pending_slots:
                guard()
                block = circuit.fresh()
                circuit.add([-block, *[different[x] for x in sorted(pending_rows)],
                             *[lit for p in sorted(pending_slots) for lit in other_glyphs[p]]])
                while True:
                    if limited(sat, [*circuit.observations, block], guard) is False:
                        rows.update(pending_rows)
                        slots.update(pending_slots)
                        pending_rows.clear()
                        pending_slots.clear()
                        break
                    q, moves = circuit.candidate()
                    _, failed = inspect_candidate(packet, q, moves)
                    if all(t is None for t in failed):
                        alternatives += 1
                        pending_rows = {x for x in pending_rows if moves[x] == witness["T"][x]}
                        pending_slots = {p for p in pending_slots if q[p] == witness["q"][p]}
                        break
                    for body, tick in enumerate(failed):
                        if tick is not None:
                            guard()
                            circuit.extend(body, min(len(packet["crib"][body]), tick + EXTENSION))
                circuit.add([-block])
    except Capped:
        status = "CAPPED"
    return dict(status=status, cpu_seconds=process_time() - started, alternative_keys=alternatives,
                rows=sorted(rows), supports=sorted(rows), slots=sorted(slots))


def decode_case(packet, domains, label, cap, end):
    """Replace the prefix and its backbone, then hand off through ff1930-v2."""
    inherited_backbone = reader.backbone
    selected = {}

    def prefix_once(full, original, _label, d, _dropped, allowance, deadline):
        candidate, events, cpu, status = prefix_search(full, original, allowance, deadline)
        if status == "PROVED_KEYLESS":
            candidate = None
        if candidate is None:
            released = set(events[-1]["released"]) if events else set()
            prefix, choices, witness = full, original, None
        else:
            prefix, choices, released, witness = candidate
            status = "LEGAL_KEY" if status != "PROVED_KEYLESS" else status
        active = list(range(full["a"]))
        lengths = list(map(len, prefix["crib"]))
        selected.update(released=released, status=status, events=events)
        trace = reader.folder(label) / "release_events.json"
        write(trace, events)
        result = dict(d=d, dropped=[], prefix_lengths=lengths, lengths_sum=sum(lengths),
                      menu_cpu_seconds=cpu, menu_status=status, release_events=pin(trace),
                      released=sorted(released), attempts=len(events))
        return result, prefix, choices, active, witness

    def backbone(prefix, choices, witness, allowance, deadline):
        if not selected["released"]:
            return inherited_backbone(prefix, choices, witness, allowance, deadline)
        return released_backbone(prefix, choices, witness, selected["released"],
                                 allowance, deadline)

    with patch.multiple(reader, prefix_once=prefix_once, backbone=backbone,
                        D_LADDER=(2,), MENU_CPU=PREFIX_CPU):
        result, key = reader.decode_case(packet, domains, label, cap, end)
    if key is None and "d" not in result:
        result["status"] = selected.get("status", result["status"])
    return result, key
