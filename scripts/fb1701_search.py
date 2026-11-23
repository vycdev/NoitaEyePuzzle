"""Bounded top-two search, retaining the original adaptive score mask."""

import ctypes as ct
from hashlib import sha256
from itertools import islice
from time import process_time
from unittest.mock import patch

import numpy as np
from pysat.solvers import Cadical300

import ep1681_worker as fallback
from cw1656_worker import timed_solver
from fm1577_common import awake, write
from pr1688_search import PAIR_SECONDS, PairReplay, active_menu, ranked_rows, row_formula
from ps1648_selector import load_model
from ps1690_stream import BATCH, Readings, check_time
from sr1652_pool import HIST
from sr1652_rule import candidate_score

from fb1701_runtime import WORK
from fb1701_bound import FLOOR, layout, opened_bodies, scan, static_upper, stock_maximum

LIB = WORK / "tmp"
D = ct.POINTER(ct.c_double)
MASK_METRICS = ("nodes", "arc_branches", "rejected_emissions", "leaves",
                "score_prunes", "mask_prunes", "explicit_keys", "has_reference", "invalid_mask")


def flags_for_order(packet, variable):
    supplied = np.frombuffer(PairReplay.serial(packet["crib"]), dtype=np.uint8) != 255
    ends = np.zeros(len(variable), dtype=np.uint8)
    start = 0
    for line in packet["crib"]:
        end = start + len(line)
        varies = variable[start:end]
        affected = ends[start:end]
        for k in range(min(5, len(line))):
            affected[k:] |= varies[:len(line)-k]
        affected[:4] = 0
        start = end
    ends[supplied] = 0
    return ends


def maxima_for(table):
    return [table.reshape(27**k, -1).max(axis=1) for k in range(5)]


def required_arcs(trace):
    """Propagate known emissions with exactly one free update in their path."""
    n = trace.n
    arcs = bytearray([255] * (2*n))

    class Units:
        compatible = True

        def add_clause(self, clause):
            if not clause:
                self.compatible = False
                return
            lit, = clause
            source, target = divmod(lit-1, n)
            self.compatible &= arcs[source] in (255, target)
            arcs[source] = target

    units = Units()
    trace.matrices = [[[1+(row*n+source)*n+target for target in range(n)]
                       for source in range(n)] for row in range(2)]
    trace.prepare(units)
    return bytes(arcs) if units.compatible else None


def project_supplied(trace, deadline, pool, variable, reference):
    """Preserve the frozen SAT projected-key order, without storing its texts."""
    start = awake()
    calls, invalid, legal = 0, 0, 0
    keys, readings = bytearray(), bytearray()
    width = len(trace.cipher_c)

    def flush():
        if readings:
            values = np.frombuffer(readings, dtype=np.uint8).reshape(-1, width)
            variable[:] |= (values != np.frombuffer(reference, dtype=np.uint8)).any(axis=0)
            del values
            readings.clear()

    with Cadical300() as solver, timed_solver(solver, LIB/"deadline.dylib") as (set_deadline, hit):
        set_deadline(deadline)
        solver.configure({"seed": 0})
        trace.matrices = row_formula(solver, trace.n)
        ordering = trace.prepare(solver)
        order = (ct.c_int * len(ordering))(*ordering)
        solver.set_phases([line[destination] for row, matrix in zip(trace.pair, trace.matrices, strict=True)
                           for line, destination in zip(matrix, trace.stock[row][:trace.n], strict=True)])
        complete = False
        while awake() < deadline and not hit():
            outcome = solver.solve()
            calls += 1
            if awake() >= deadline or hit() or outcome is None:
                break
            if outcome is False:
                complete = True
                break
            reading, proof, choices = trace.read(solver.get_model(), order)
            if reading is None:
                invalid += 1
            else:
                legal += 1
                keys.extend(choices)
                if not reference:
                    reference.extend(b"".join(reading))
                readings.extend(b"".join(reading))
                if len(readings) >= 128 * width:
                    flush()
            solver.add_clause([-arc for arc in proof])
        flush()
    return bytes(keys), reference, dict(status="COMPLETE" if complete else "TIME_CAP",
                  calls=calls, invalid_models=invalid, legal_projections=legal, seconds=awake()-start)


def base_index(pool):
    tails = [list(table) for table in pool.bodies]
    return tails, list(pool.entries)


def base_mask(pool, tails, signatures):
    if not signatures:
        return np.zeros(sum(pool.lengths), dtype=np.uint8), bytearray()
    first = bytearray()
    variable = np.zeros(sum(pool.lengths), dtype=np.uint8)
    start = 0
    for prefix, length, options in zip(pool.prefixes, pool.lengths, tails, strict=True):
        size = length-len(prefix)
        first.extend(prefix + options[0])
        if size > 0:
            values = np.frombuffer(b"".join(options), dtype=np.uint8).reshape(-1, size)
            variable[start+len(prefix):start+length] = (values != values[0]).any(axis=0)
        start += length
    return variable, first


def base_leaders(pool, tails, signatures, ends, table, deadline):
    """Rescore the complete one-row index under the exact widened score mask."""
    count = int(ends.sum())
    if not signatures or not count:
        return [(0.0, signatures[0])] if signatures else []
    layouts = []
    start = 0
    for prefix, length, options in zip(pool.prefixes, pool.lengths, tails, strict=True):
        positions = np.flatnonzero(ends[start:start+length])
        if len(positions):
            body = np.frombuffer(b"".join(prefix + tail for tail in options), dtype=np.uint8).reshape(-1, length)
        else:
            body = None
        layouts.append((body, positions))
        start += length
    leaders = []
    source = iter(signatures)
    while keys := list(islice(source, BATCH)):
        check_time(deadline)
        ids = np.frombuffer(b"".join(keys), dtype="<u4").reshape(len(keys), len(tails))
        sums = np.zeros(len(keys), dtype=np.float64)
        for b, (body, positions) in enumerate(layouts):
            if body is None:
                continue
            letters = body[ids[:, b]]
            for end in positions:
                code = np.zeros(len(ids), dtype=np.int32)
                for j in range(end-4, end+1):
                    code *= 27
                    code += letters[:, j]
                sums += table[code]
        sums /= count
        for i in range(min(2, len(keys))):
            index = int(sums.argmax())
            leaders.append((float(sums[index]), keys[index]))
            sums[index] = -np.inf
        leaders = sorted(leaders, key=lambda row: -row[0])[:2]
    return leaders


def top_native(trace, order, units, seeds, explicit, table, maxima, ends, possible,
               variable, reference, leaders, keys, scores, mask, deadline):
    call = ct.CDLL(str(LIB/"top.dylib")).tk1693_top
    call.argtypes = ([ct.c_int]*3 + [ct.POINTER(ct.c_int)]*2 + [ct.c_char_p]*8 +
                     [ct.c_int, ct.c_char_p, ct.c_int, D, ct.POINTER(D)] +
                     [ct.c_char_p]*6 + [D, ct.c_int, ct.c_int, ct.c_double, ct.POINTER(ct.c_uint64)])
    call.restype = ct.c_int
    size = len(trace.cipher_c)
    has_reference = bool(reference)
    lex = (ct.c_int * len(order))(*order)
    var = ct.create_string_buffer(variable.tobytes(), size)
    rep = ct.create_string_buffer(bytes(reference), size)
    out = ct.create_string_buffer(leaders, 2*size)
    key = ct.create_string_buffer(keys, 4*trace.n)
    best = (ct.c_double * 2)(*scores)
    max_c = (D * 5)(*(values.ctypes.data_as(D) for values in maxima))
    counters = (ct.c_uint64 * len(MASK_METRICS))()
    start = awake()
    status = call(trace.n, trace.a, len(order), trace.offset_c, lex, trace.reset, trace.reader,
                  trace.stock_c, trace.pair_c, trace.cipher_c, trace.fixed_c, units, seeds[0], seeds[1],
                  explicit, -1 if explicit is None else len(explicit)//(2*trace.n),
                  table.ctypes.data_as(D), max_c, ends.tobytes(), possible, var, rep, out, key,
                  best, mask, has_reference, deadline, counters)
    assert status in (0, 2), (status, list(counters))
    rows = dict(zip(MASK_METRICS, counters, strict=True))
    report = dict(status="COMPLETE" if status == 0 else "TIME_CAP", seconds=awake()-start, **rows)
    variable[:] = np.frombuffer(var.raw, dtype=np.uint8)
    if rows["has_reference"] and not has_reference:
        reference.extend(rep.raw)
    return report, out.raw, key.raw, tuple(best)


def as_reading(trace, raw):
    return tuple(raw[lo:hi] for lo, hi in zip(trace.offsets[:-1], trace.offsets[1:], strict=True))


def exact_top(request, fixed, pair, pool, stop, model, *, legacy_order=True, snapshot=None):
    packet, key = request["packet"], request["key"]
    used = {x for line in packet["crib"] for x in line if x is not None}
    unseen = sum(row in used for row in pair) == 1
    if unseen:
        pair = tuple(sorted(pair, key=lambda row: row not in used))
    trace = PairReplay(packet, key, fixed, pair, None, LIB/"deadline.dylib")
    tails, signatures = base_index(pool)
    variable, reference = base_mask(pool, tails, signatures)
    n, size = trace.n, len(trace.cipher_c)
    maxima = maxima_for(model)
    # This range supports the native rounding allowance, including rare Finnish grams.
    assert -128 < float(model.min()) <= float(maxima[0][0]) <= 0
    order = sorted(range(len(fixed)), key=lambda b: (None in fixed[b], fixed[b].count(None), b))
    seeds, explicit = (bytes([255])*n, -1), None
    baseline_key = None
    possible = bytes(x == 255 or (bool(reference) and reference[j] != x)
                     for j, x in enumerate(trace.fixed_c))
    evidence = dict(pair=list(pair), mode="suffix arc branch and bound" if unseen else
                    "projected SAT legality with prefix score bounds")

    def record(stage, fields):
        evidence[stage] = fields
        if snapshot:
            snapshot(evidence)

    units = required_arcs(trace)
    if units is None:
        explicit, units = b"", bytes([255])*(2*n)
        record("domain", dict(status="COMPLETE", conflicting_required_arcs=True))
    elif unseen:
        candidates, calls, factored = active_menu(packet, key, fixed, pair, LIB/"deadline.dylib", stop)
        record("domain", dict(calls=calls, factored=factored,
                             active_rows=None if candidates is None or factored else len(candidates)//n))
        if candidates is None:
            return evidence | dict(status="TIME_CAP")
        seeds = candidates, -1 if factored else len(candidates)//n
    elif legacy_order:
        explicit, reference, domain = project_supplied(trace, stop, pool, variable, reference)
        record("domain", domain)
        if domain["status"] != "COMPLETE":
            return evidence | dict(status="TIME_CAP")
        if not signatures and explicit:
            baseline_key = explicit[:2*n]

    empty = np.zeros(size, dtype=np.uint8)
    if explicit is None:
        mask, _, raw_keys, _ = top_native(trace, order, units, seeds, None, model, maxima, empty, possible,
                                          variable, reference, b"", b"", (-np.inf, -np.inf), True, stop)
        record("variable_mask", mask)
        if mask["status"] != "COMPLETE":
            return evidence | dict(status="TIME_CAP")
        if not signatures and reference:
            baseline_key = raw_keys[:2*n]
    ends = flags_for_order(packet, variable)
    scored = int(ends.sum())
    chosen = base_leaders(pool, tails, signatures, ends, model, stop)
    initial = [b"".join(pool.prefixes[b]+tails[b][code] for b, code in enumerate(pool.indices.unpack(sig)))
               for _, sig in chosen]
    card = min(2, 1 + bool(variable.any())) if reference else 0
    scores = tuple([value for value, _ in chosen] + [-np.inf] * (2-len(chosen)))
    if card == 2:
        projected, raw_text, raw_keys, scores = top_native(
            trace, order, units, seeds, explicit, model, maxima, ends, possible, variable, reference,
            b"".join(initial), b"", scores, False, stop)
        record("bound_search", projected)
        if projected["status"] != "COMPLETE":
            return evidence | dict(status="TIME_CAP")
        assert all(np.isfinite(scores)), scores
        texts = [raw_text[:size], raw_text[size:]]
        choices = [raw_keys[:2*n], raw_keys[2*n:]]
    elif card == 1:
        texts, choices = [bytes(reference)], [baseline_key]
    else:
        texts, choices = [], []
    top = []
    for i, (text, witness) in enumerate(zip(texts, choices, strict=True)):
        lines = as_reading(trace, text)
        signature = pool.signature(lines)
        if signature in pool.entries:
            certificate = pool.candidate(packet, key, signature, tails, latest=False)
        else:
            assert witness is not None and trace.replay(n, trace.a, len(fixed), trace.offset_c,
                trace.deck_c, trace.sites_c, trace.stock_c, trace.pair_c, witness,
                trace.cipher_c, trace.crib_c, text) == 1
            rows = key["T"].copy()
            for row, replacement in trace.rows(witness):
                rows[row] = list(replacement)
            certificate = dict(q=key["q"], T=rows, plaintext=[list(line) for line in lines])
        top.append(dict(score=scores[i] if scored else None, certificate=certificate,
                        sha256=sha256(text).hexdigest()))
    candidate = top[0]["certificate"] if card == 1 or (card == 2 and scores[0] > scores[1]) else None
    opened = [b for b, (current, previous) in enumerate(zip(fixed, pool.scoring_fixed, strict=True))
              if None in current or None in previous]
    eligible = dict(certificate=candidate, **candidate_score(model, packet, candidate, opened)) if candidate else None
    best = top[0]["score"] if card == 2 else None
    lead = scores[0]-scores[1] if card == 2 else None
    row = dict(candidates=card, variable_letters=int(variable.sum()), scored_letters=scored,
               best=best, lead=lead, ties=(1 if lead else 2) if card == 2 else 0)
    return evidence | dict(status="COMPLETE", profiles={"5":dict(evidence=row, best=candidate if card == 2 else None,
                           sha256=top[0]["sha256"] if candidate and card == 2 else None)},
                           absolute=dict(eligible=eligible), top=top)


def floor_test(request, fixed, pair, pool, stop, model, *, floor=FLOOR, snapshot=None):
    packet, key = request["packet"], request["key"]
    opened = opened_bodies(fixed, pool.scoring_fixed)
    ends, ceilings, bodies = layout(packet, fixed, opened, model)
    upper = static_upper(bodies)
    assert np.isfinite(upper)
    stock_max = stock_maximum(packet, pool, opened, model, stop)
    evidence = dict(floor_bits=floor, body_bounds=bodies, stock_max_bits=stock_max,
                    upper_bits=max(upper, stock_max) if stock_max is not None else upper,
                    pair=list(pair))

    def record(stage, details):
        evidence[stage] = details
        if snapshot:
            snapshot(evidence)

    if stock_max is not None and stock_max >= floor:
        return evidence | dict(status="POSSIBLE", reason="one-row reading reaches floor")
    if upper < floor:
        return evidence | dict(status="FLOOR_SILENT", reason="static body score below floor")

    used = {x for line in packet["crib"] for x in line if x is not None}
    unseen = sum(row in used for row in pair) == 1
    if unseen:
        pair = tuple(sorted(pair, key=lambda row: row not in used))
    trace = PairReplay(packet, key, fixed, pair, None, LIB/"deadline.dylib")
    units = required_arcs(trace)
    if units is None:
        return evidence | dict(status="FLOOR_SILENT", upper_bits=stock_max,
                               reason="conflicting required arcs")
    seeds = bytes([255])*trace.n, -1
    if unseen:
        candidates, calls, factored = active_menu(packet, key, fixed, pair, LIB/"deadline.dylib", stop)
        record("domain", dict(calls=calls, factored=factored,
                             active_rows=None if candidates is None or factored else len(candidates)//trace.n))
        if candidates is None:
            return evidence | dict(status="TIME_CAP", reason="active row domain capped")
        seeds = candidates, -1 if factored else len(candidates)//trace.n
    # Fully fixed bodies constrain the free rows before any reopened body is scored.
    # Their order, and then shortest remaining suffix, match the archived traversal.
    order = sorted(range(len(fixed)), key=lambda b: (None in fixed[b], fixed[b].count(None), b))
    proof = scan(trace, order, units, seeds, None, model, maxima_for(model), ends, ceilings, floor, stop)
    record("scan", proof)
    if proof["status"] != "EXHAUSTED":
        return evidence | dict(status=proof["status"], reason="native body score proof")
    covered = [x for x in (proof["maximum_discarded_upper_bits"], stock_max) if x is not None]
    bound = max(covered, default=None)
    assert bound is None or bound < floor
    return evidence | dict(status="FLOOR_SILENT", upper_bits=bound, reason="native body score proof")


def repair(request, output, source, stop, *, floor_seconds=25, exact_required=False):
    start, cpu = awake(), process_time()
    packet, key, fixed, weak = (request[f] for f in ("packet", "key", "fixed", "weak"))
    pool = Readings.load(source)
    first, cuts, _ = fallback.suffix_touches(packet, key)
    known = [line[:cut] for line, cut in zip(packet["crib"], cuts, strict=True)]
    cropped = packet | dict(crib=known, ciphertext=[line[:cut] for line, cut in
                            zip(packet["ciphertext"], cuts, strict=True)])
    with patch.object(fallback, "LIBRARY", LIB/"diagnosis.dylib"):
        proof, records = fallback.sweep(cropped, key, known, weak, -2,
                                        output.with_suffix(".probe"), min(stop, awake()+25))
    witnessed = {row for row, _, _ in records}
    accepted = request["stock_accepted"]
    rows, _ = ranked_rows(packet, first, cuts, witnessed, accepted)
    common = dict(ranked=rows, row_probe=proof, witnessed_rows=sorted(witnessed), stock_size=len(pool))
    if proof["status"] != "COMPLETE":
        result = dict(status=proof["status"])
    elif len(rows) < 2:
        model = load_model(HIST/f"model_{request['language']}.ngram.gz")[5]
        opened = opened_bodies(pool.scoring_fixed, pool.scoring_fixed)
        bound = stock_maximum(packet, pool, opened, model, stop)
        result = dict(status="NO_PAIR", floor_proof=dict(status="FLOOR_SILENT" if bound is None or bound < FLOOR
            else "POSSIBLE", floor_bits=FLOOR, upper_bits=bound, reason="complete one-row body maximum"))
    else:
        if accepted and rows[1] not in witnessed:
            fixed = fallback.reopen(fixed, first, cuts, rows[0])
        model = load_model(HIST/f"model_{request['language']}.ngram.gz")[5]
        deadline = min(stop-1, awake()+PAIR_SECONDS) if floor_seconds == 25 else stop-1
        def snapshot(field, value):
            write(output, common | dict(status="TIME_CAP", elapsed_seconds=awake()-start, **{field:value}))
        floor = (floor_test(request, fixed, tuple(rows), pool, min(deadline, awake()+floor_seconds), model,
                            snapshot=lambda p:snapshot("floor_proof", p))
                 if not exact_required else None)
        if floor is not None and floor["status"] == "FLOOR_SILENT":
            result = dict(status="FLOOR_SILENT")
        elif awake() >= deadline:
            result = dict(status="TIME_CAP")
        else:
            result = exact_top(request, fixed, tuple(rows), pool, deadline, model,
                               snapshot=lambda p:snapshot("ranking_progress", p))
        result["floor_proof"] = floor
    return common | result | dict(elapsed_seconds=awake()-start, cpu_seconds=process_time()-cpu)
