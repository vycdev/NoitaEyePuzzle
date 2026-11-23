"""Enumerate the legal readings from two free W4 rows with projected SAT."""

from collections import Counter
import ctypes as ct
from itertools import accumulate
from itertools import combinations
from time import process_time

import numpy as np
from pysat.card import CardEnc
from pysat.solvers import Cadical300

from cw1656_worker import timed_solver
from ep1681_worker import reopen, suffix_touches
from fm1577_common import awake
from ps1648_selector import load_model
from sr1652_pool import HIST, inverse_row, score_profiles

ROW_LIMIT = 2
PAIR_SECONDS = 780
CASE_SECONDS = 900
READING_CAP = 200_000


def ranked_rows(packet, first, cuts, witnessed=None, accepted=False):
    """Favor witnessed rare rows and fill a missing partner from suffix-only sightings."""
    sightings = Counter(x for line in packet["crib"] for x in line if x is not None)
    unseen = [row for row in range(packet["a"]) if not sightings[row]]
    offsets = {row: min((line[row] - cut for line, cut, body in
                         zip(first, cuts, packet["crib"], strict=True)
                         if row in line and line[row] + 1 < len(body)), default=float("inf"))
               for row in unseen}
    suffix = sorted((row for row in unseen if offsets[row] < float("inf")),
                    key=lambda row: (offsets[row], row))
    rare = sorted(sightings, key=lambda row: (sightings[row], row))
    eligible = rare if witnessed is None else [row for row in rare if row in witnessed]
    selected = eligible[:ROW_LIMIT]
    if len(selected) == 1:
        partner = [row for row in rare if row not in eligible] if accepted else suffix
        selected += partner[:1]
    remainder = [row for row in (*rare, *suffix, *unseen) if row not in selected]
    return selected, selected + list(dict.fromkeys(remainder))



def row_formula(solver, n):
    """Two push permutations, each changing at most four cyclic destinations."""
    matrices = [[[1 + (index * n + old) * n + new for new in range(n)]
                 for old in range(n)] for index in range(2)]
    top = 2 * n * n
    for matrix in matrices:
        for line in (*matrix, *zip(*matrix, strict=True)):
            clauses = CardEnc.equals(list(line), 1, top_id=top)
            solver.append_formula(clauses.clauses)
            top = clauses.nv
        guard = CardEnc.atmost([-matrix[old][(old-1) % n] for old in range(n)], 4, top_id=top)
        solver.append_formula(guard.clauses)
        top = max(top, guard.nv)
    return matrices


class PairReplay:
    """Physical replay and the SAT literals that determine each observed path."""

    def __init__(self, packet, key, fixed, pair, matrices, library):
        self.n = packet["n"]
        self.cipher = list(map(bytes, packet["ciphertext"]))
        self.fixed = fixed
        self.reset = bytes(key["q"].index(glyph) for glyph in range(self.n))
        reader = bytearray([255] * self.n)
        for symbol, site in enumerate(packet["sites"]):
            reader[site] = symbol
        self.reader = bytes(reader)
        self.sites = packet["sites"]
        self.stock = [inverse_row(row) for row in key["T"]]
        self.pair = pair
        self.which = {row: index for index, row in enumerate(pair)}
        self.matrices = matrices
        self.offsets = list(accumulate(map(len, self.cipher), initial=0))
        self.offset_c = (ct.c_int * len(self.offsets))(*self.offsets)
        self.cipher_c = b"".join(self.cipher)
        self.fixed_c = self.serial(fixed)
        self.crib_c = self.serial(packet["crib"])
        self.stock_c = b"".join(row[:self.n] for row in self.stock)
        self.pair_c = bytes(pair)
        self.deck_c = bytes(key["q"])
        self.sites_c = bytes(self.sites)
        self.a = packet["a"]
        self.text_c = ct.create_string_buffer(len(self.cipher_c))
        self.mask_c = ct.c_uint64()
        native = ct.CDLL(str(library.with_name("trace.dylib")))
        self.native = native
        self.trace = native.pr1688_trace
        self.trace.argtypes = ([ct.c_int] * 3 + [ct.POINTER(ct.c_int)] * 2 + [ct.c_char_p] * 8
                               + [ct.POINTER(ct.c_uint64)])
        self.trace.restype = ct.c_int
        self.replay = native.pr1688_replay
        self.replay.argtypes = [ct.c_int] * 3 + [ct.POINTER(ct.c_int)] + [ct.c_char_p] * 8
        self.replay.restype = ct.c_int

    @staticmethod
    def serial(lines):
        return b"".join(bytes(255 if x is None else x for x in line) for line in lines)

    def prepare(self, solver, units=None):
        """Propagate all fixed emissions whose path crosses just one free update."""
        score = []
        for index, (cipher, known) in enumerate(zip(self.cipher, self.fixed, strict=True)):
            state, free, trailing, first = self.reset, None, bytes(range(self.n)), None
            for i, (glyph, expected) in enumerate(zip(cipher, known, strict=True)):
                if expected is None:
                    break
                if free is None:
                    if self.reader[state[glyph]] != expected:
                        if solver is not None:
                            solver.add_clause([])
                            return [index]
                        break
                else:
                    row, previous = free
                    old = previous[glyph]
                    new = trailing.index(self.sites[expected])
                    if solver is not None:
                        solver.add_clause([self.matrices[row][old][new]])
                        if units is not None:
                            assert row == 0
                            units[old] = new
                if expected in self.which:
                    if free is not None:
                        break
                    first = i
                    free = self.which[expected], state
                elif free is None:
                    state = state.translate(self.stock[expected])
                else:
                    trailing = trailing.translate(self.stock[expected])
            # Early fixed mismatches and unreadable suffixes prune a pair first.
            baseline = self.reset
            fail = len(cipher)
            for i, (glyph, expected) in enumerate(zip(cipher, known, strict=True)):
                symbol = self.reader[baseline[glyph]]
                if symbol == 255 or (expected is not None and symbol != expected):
                    fail = i
                    break
                baseline = baseline.translate(self.stock[symbol])
            score.append((fail == len(cipher), first is not None, fail, index))
        return [row[-1] for row in sorted(score)]

    def read(self, model, order):
        choices = bytes((lit-1) % self.n for lit in model[:2*self.n*self.n] if lit > 0)
        assert len(choices) == 2*self.n
        status = self.trace(self.n, self.a, len(self.cipher), self.offset_c, order,
                            self.reset, self.reader, self.stock_c, self.pair_c, choices,
                            self.cipher_c, self.fixed_c, self.text_c, ct.byref(self.mask_c))
        assert status in (0, 1)
        mask, proof = self.mask_c.value, []
        while mask:
            index = (mask & -mask).bit_length() - 1
            proof.append(self.matrices[index // self.n][index % self.n][choices[index]])
            mask &= mask - 1
        if not status:
            return None, proof, choices
        full = self.text_c.raw
        reading = tuple(full[lo:hi] for lo, hi in zip(self.offsets[:-1], self.offsets[1:], strict=True))
        return reading, proof, choices

    def certificate(self, choices):
        assert self.replay(self.n, self.a, len(self.cipher), self.offset_c,
                           self.deck_c, self.sites_c, self.stock_c, self.pair_c, choices,
                           self.cipher_c, self.crib_c, self.text_c) == 1
        return self.rows(choices)

    def rows(self, choices):
        moved = []
        for index in range(2):
            row = bytearray(self.n)
            for old in range(self.n):
                row[choices[index*self.n + old]] = (old-1) % self.n
            moved.append(bytes(row))
        return tuple(zip(self.pair, moved, strict=True))


def pair_search(packet, key, fixed, pair, library, stop, distinct, cap):
    start = awake()
    calls, invalid, legal = 0, 0, 0
    status = "TIME_CAP"
    with Cadical300() as solver, timed_solver(solver, library) as (set_deadline, hit):
        set_deadline(stop)
        solver.configure({"seed": 0})
        matrices = row_formula(solver, packet["n"])
        trace = PairReplay(packet, key, fixed, pair, matrices, library)
        replay_order = trace.prepare(solver)
        order = (ct.c_int * len(replay_order))(*replay_order)
        before = len(distinct)
        solver.set_phases([line[destination] for row, matrix in zip(pair, matrices, strict=True)
                           for line, destination in zip(matrix, trace.stock[row][:trace.n], strict=True)])
        while awake() < stop and not hit():
            outcome = solver.solve()
            calls += 1
            if awake() >= stop or hit():
                break
            if outcome is False:
                status = "COMPLETE"
                break
            if outcome is None:
                break
            reading, proof, choices = trace.read(solver.get_model(), order)
            if reading is None:
                invalid += 1
            else:
                legal += 1
                if reading not in distinct:
                    distinct[reading] = trace.certificate(choices)
                    if len(distinct) > cap:
                        status = "OVERFLOW"
                        break
            solver.add_clause([-arc for arc in proof])
        return dict(pair=pair, status=status, seconds=awake()-start, calls=calls,
                    invalid_models=invalid, legal_projections=legal, new_readings=len(distinct)-before)


def active_menu(packet, key, fixed, pair, library, stop):
    """Use SAT for the exact crop domain of the row that can occur there."""
    lengths = [min(next((i for i, value in enumerate(line) if value is None), len(line)),
                   next((i+1 for i, value in enumerate(line) if value == pair[1]), len(line)))
               for line in fixed]
    known = [line[:cut] for line, cut in zip(fixed, lengths, strict=True)]
    shortened = packet | dict(crib=known, ciphertext=[line[:cut] for line, cut in
                              zip(packet["ciphertext"], lengths, strict=True)])
    domain = bytearray()
    calls = 0
    with Cadical300() as solver, timed_solver(solver, library) as (set_deadline, hit):
        set_deadline(stop)
        solver.configure({"seed": 0})
        matrices = row_formula(solver, packet["n"])
        trace = PairReplay(shortened, key, known, pair, matrices, library)
        factored = all(line[:-1].count(pair[0]) <= 1 for line in known)
        units = bytearray([255]*trace.n) if factored else None
        replay_order = trace.prepare(solver, units=units)
        order = (ct.c_int * len(replay_order))(*replay_order)
        for line, dest in zip(matrices[1], trace.stock[pair[1]][:trace.n], strict=True):
            solver.add_clause([line[dest]])
        while awake() < stop and not hit():
            result = solver.solve()
            calls += 1
            if awake() >= stop or hit():
                break
            if result is False:
                return bytes(domain), calls, False
            if result is None:
                break
            reading, proof, choices = trace.read(solver.get_model(), order)
            if reading is None:
                solver.add_clause([-lit for lit in proof])
                continue
            assert reading == tuple(map(bytes, known))
            if factored:
                return bytes(units), calls, True
            selected = choices[:trace.n]
            domain.extend(selected)
            changed = [line[dest] for i, (line, dest) in
                       enumerate(zip(matrices[0], selected, strict=True)) if dest != (i-1) % trace.n]
            if len(changed) < 4:
                changed = [line[dest] for line, dest in zip(matrices[0], selected, strict=True)]
            solver.add_clause([-lit for lit in changed])
    return None, calls, False


def unseen_pair(packet, key, fixed, pair, library, stop, distinct, cap, stream):
    start = awake()
    domain, calls, factored = active_menu(packet, key, fixed, pair, library, stop)
    report = dict(pair=pair, mode="SAT prefix domain plus complete suffix-only row sweep",
                  calls=calls, status="TIME_CAP", new_readings=0)
    if domain is None or awake() >= stop:
        return report | dict(seconds=awake()-start)
    n = packet["n"]
    trace = PairReplay(packet, key, fixed, pair, None, library)
    order = trace.prepare(None)
    order_c = (ct.c_int * len(order))(*order)
    native = trace.native.pr1688_unseen_sweep
    native.argtypes = ([ct.c_int] * 3 + [ct.POINTER(ct.c_int)] * 2 + [ct.c_char_p] * 7
                       + [ct.c_int] + [ct.c_char_p] * 4 + [ct.c_int, ct.c_double,
                                                          ct.POINTER(ct.c_uint64)])
    native.restype = ct.c_int
    counts = (ct.c_uint64 * 4)()
    status = native(n, trace.a, len(fixed), trace.offset_c, order_c, trace.reset, trace.deck_c,
                    trace.reader, trace.sites_c, trace.stock_c, trace.pair_c, domain, -1 if factored else len(domain)//n,
                    trace.cipher_c, trace.crib_c, trace.fixed_c, bytes(stream), cap, stop, counts)
    assert status in (0, 1, 2), status
    catalogue, active, trials, legal = counts
    before = len(distinct)
    if status == 0:
        offsets = list(accumulate(map(len, fixed), initial=2*n))
        with stream.open("rb") as file:
            for _ in range(legal):
                if awake() >= stop:
                    status = 2
                    break
                block = file.read(offsets[-1])
                assert len(block) == offsets[-1]
                reading = tuple(block[lo:hi] for lo, hi in zip(offsets[:-1], offsets[1:], strict=True))
                distinct.setdefault(reading, trace.rows(block[:2*n]))
                if len(distinct) > cap:
                    status = 1
                    break
    return report | dict(status=("COMPLETE", "OVERFLOW", "TIME_CAP")[status], seconds=awake()-start,
                         active_domain=None if factored else len(domain)//n, factored_unary_domain=factored,
                         active_rows_tried=active, suffix_catalogue=catalogue,
                         suffix_trials=trials, pair_local_readings=legal, new_readings=len(distinct)-before)


def search_pair(packet, key, fixed, pair, library, stop, distinct, cap, stream):
    used = {x for line in packet["crib"] for x in line if x is not None}
    if sum(row in used for row in pair) == 1:
        ordered = tuple(sorted(pair, key=lambda row: row not in used))
        search = unseen_pair(packet, key, fixed, ordered, library, stop, distinct, cap, stream)
        return search | dict(pair=pair)
    return pair_search(packet, key, fixed, pair, library, stop, distinct, cap)

def stock_readings(packet, key, fixed, weak, raw, output):
    from ore1638_search import native_records
    from sr1652_pool import opens_more_bodies, reopen_codec

    if raw.get("stored_fallback"):
        n = packet["n"]
        offsets = list(accumulate(map(len, fixed), initial=1+n))
        entries = {}
        with output.with_suffix(".one").open("rb") as stream:
            while record := stream.read(offsets[-1]):
                assert len(record) == offsets[-1]
                reading = tuple(record[lo:hi] for lo, hi in zip(offsets[:-1], offsets[1:], strict=True))
                row = record[0]
                entries[reading] = ((row, record[1:1+n]),) if row != 255 else ()
        assert raw["union_size"] == len(entries)
        return entries
    partial = opens_more_bodies(fixed, weak)
    decode = reopen_codec(packet, key) if partial else None
    distinct = {}
    for row, replacement, text in native_records(output.with_suffix(".hits"), packet["n"]):
        if partial:
            reading = decode(row, replacement)
        else:
            reading = tuple(bytes(text if i == weak else line) for i, line in enumerate(fixed))
        distinct.setdefault(reading, ((row, bytes(replacement)),) if row >= 0 else ())
    assert len(distinct) == raw["sweep"]["distinct_texts"]
    return distinct


def union(request, output, library, stop, snapshot, membership):
    start, cpu = awake(), process_time()
    packet, key, fixed, weak = (request[field] for field in ("packet", "key", "fixed", "weak"))
    stock = request["stock"]
    distinct = stock_readings(packet, key, fixed, weak, stock, output)
    first, cuts, _ = suffix_touches(packet, key)
    import ep1681_worker as one

    one.LIBRARY = library.with_name("diagnosis.dylib")
    known = [line[:cut] for line, cut in zip(packet["crib"], cuts, strict=True)]
    cropped = packet | dict(crib=known, ciphertext=[line[:cut] for line, cut in
                            zip(packet["ciphertext"], cuts, strict=True)])
    proof, records = one.sweep(cropped, key, known, weak, -2, membership.with_suffix(".probe"),
                               min(stop, awake()+25))
    if proof["status"] != "COMPLETE":
        return dict(status=proof["status"], elapsed_seconds=awake()-start,
                    stock_size=len(distinct), row_probe=proof, pairs=[])
    witnessed = {row for row, _, _ in records}
    accepted = request["stock_accepted"]
    rows, _ = ranked_rows(packet, first, cuts, witnessed, accepted)
    assert len(rows) <= ROW_LIMIT
    if accepted and len(rows) == 2 and rows[1] not in witnessed:
        fixed = reopen(fixed, first, cuts, rows[0])
    combined = [[None if x is None else y for x, y in zip(current, prior, strict=True)]
                for current, prior in zip(fixed, stock.get("scoring_fixed", fixed), strict=True)]
    records = []
    base = len(distinct)

    def summary(status):
        return dict(status=status, elapsed_seconds=awake()-start, cpu_seconds=process_time()-cpu,
                    ranked=rows, row_probe=proof, witnessed_rows=sorted(witnessed),
                    pairs=records, stock_size=base, union_size=len(distinct),
                    new_readings=len(distinct)-base, pair_count=len(rows)*(len(rows)-1)//2)

    if len(rows) < 2:
        return summary("NO_PAIR")
    for pair in combinations(rows, 2):
        pair_report = search_pair(packet, key, fixed, pair, library,
                                  min(stop, awake()+PAIR_SECONDS), distinct, READING_CAP,
                                  membership.with_suffix(".bin"))
        records.append(pair_report)
        if pair_report["status"] != "COMPLETE":
            return summary(pair_report["status"])
        snapshot(summary("TIME_CAP"))

    count = len(distinct)
    # Store a compact digest index for grading membership after the blind seal.
    from hashlib import sha256
    with membership.open("wb") as stream:
        for index, reading in enumerate(distinct):
            stream.write(bytes([index >= base]) + sha256(b"".join(reading)).digest())
    if awake() >= stop:
        return summary("TIME_CAP")
    texts, moves = list(distinct), list(distinct.values())
    bodies = [np.frombuffer(b"".join(text[b] for text in texts), dtype=np.uint8).reshape(count, len(line))
              for b, line in enumerate(fixed)]

    def candidate(index):
        rows = key["T"].copy()
        for row, replacement in moves[index]:
            rows[row] = list(replacement)
        return dict(q=key["q"], T=rows, plaintext=[list(line) for line in texts[index]])

    model = load_model(HIST / f"model_{request['language']}.ngram.gz") if count else dict.fromkeys((3, 4, 5))
    profiles, absolute = score_profiles(model, bodies, packet, count, candidate, combined)
    return summary("COMPLETE" if awake() < stop else "TIME_CAP") | dict(profiles=profiles, absolute=absolute,
                sweep=dict(distinct_texts=count), independently_replayed_new_readings=count-base)
