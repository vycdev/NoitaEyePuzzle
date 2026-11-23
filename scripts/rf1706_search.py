"""Certify the frozen top two and discover the adaptive mask in one traversal."""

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

from rf1706_runtime import WORK
from fb1701_bound import FLOOR, ROUNDING, layout, opened_bodies, static_upper, stock_maximum

LIB = WORK / "tmp"
D = ct.POINTER(ct.c_double)
METRICS = ("nodes", "arc_branches", "rejected_emissions", "leaves",
           "rank_prunes", "obligation_prunes", "explicit_keys", "has_reference", "invalid_path",
           "retained_readings", "floor_prunes", "floor_possible", "fringe_cap")
FRINGE_LIMIT = 200_000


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


def project_supplied(trace, deadline):
    """Preserve the frozen SAT projected-key order, without storing its texts."""
    start = awake()
    calls, invalid, legal = 0, 0, 0
    keys = bytearray()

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
            solver.add_clause([-arc for arc in proof])
    return bytes(keys), dict(status="COMPLETE" if complete else "TIME_CAP",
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


def combined_native(trace, order, units, seeds, explicit, table, maxima, rank, body,
                    possible, variable, reference, leaders, scores, floor, stock_max, silence_only, deadline):
    call = ct.CDLL(str(LIB/"rankfloor.dylib")).rf1706_top
    call.argtypes = ([ct.c_int]*3 + [ct.POINTER(ct.c_int)]*2 + [ct.c_char_p]*8 +
                     [ct.c_int, ct.c_char_p, ct.c_int, D, ct.POINTER(D)] +
                     [ct.c_char_p, D, ct.c_char_p, D] + [ct.c_char_p]*5 +
                     [ct.c_int, D, D, ct.c_int, ct.c_int, ct.c_int,
                      ct.c_double, ct.c_double, ct.POINTER(ct.c_uint64)])
    call.restype = ct.c_int
    size = len(trace.cipher_c)
    stride = size+2*trace.n
    lex = (ct.c_int * len(order))(*order)
    var = ct.create_string_buffer(variable.tobytes(), size)
    rep = ct.create_string_buffer(bytes(reference), size)
    best_text = ct.create_string_buffer(leaders, 2*size)
    fringe_limit = 1 if silence_only else FRINGE_LIMIT
    fringe = np.empty(stride * fringe_limit, dtype=np.uint8)
    best = (ct.c_double * 2)(*scores)
    bounds = (ct.c_double * 4)(-np.inf, np.inf, np.inf, -np.inf)
    max_c = (D * 5)(*(values.ctypes.data_as(D) for values in maxima))
    counters = (ct.c_uint64 * len(METRICS))()
    start = awake()
    status = call(trace.n, trace.a, len(order), trace.offset_c, lex, trace.reset, trace.reader,
                  trace.stock_c, trace.pair_c, trace.cipher_c, trace.fixed_c, units, seeds[0], seeds[1],
                  explicit, -1 if explicit is None else len(explicit)//(2*trace.n),
                  table.ctypes.data_as(D), max_c, rank[0], rank[1].ctypes.data_as(D),
                  body[0], body[1].ctypes.data_as(D), possible, var, rep, best_text,
                  ct.c_char_p(fringe.ctypes.data), fringe_limit, best, bounds, bool(reference),
                  stock_max is not None and stock_max >= floor, silence_only, floor, deadline, counters)
    assert status in (0, 2), (status, list(counters))
    rows = dict(zip(METRICS, counters, strict=True))

    def finite(x):
        return float(x) if np.isfinite(x) else None

    report = dict(status="COMPLETE" if status == 0 else ("FRINGE_CAP" if rows["fringe_cap"] else "TIME_CAP"),
                  seconds=awake()-start, **rows,
                  full_gram_incumbent_bits=[finite(score) for score in best],
                  full_gram_open_upper_bits=(finite(bounds[3]) or finite(bounds[2])) if status else None,
                  full_gram_root_upper_bits=finite(bounds[2]),
                  floor_root_upper_bits=finite(bounds[1]),
                  maximum_discarded_body_upper_bits=finite(bounds[0]))
    variable[:] = np.frombuffer(var.raw, dtype=np.uint8)
    return report, fringe[:rows["retained_readings"]*stride].reshape((-1, stride))


def as_reading(trace, raw):
    return tuple(raw[lo:hi] for lo, hi in zip(trace.offsets[:-1], trace.offsets[1:], strict=True))


def adaptive_score(text, ends, table):
    total = 0.0
    for p in ends:
        code = 0
        for x in text[p-4:p+1]:
            code = code*27 + x
        total += float(table[code])
    return total/len(ends) if len(ends) else 0.0


def exact_top(request, fixed, pair, pool, stop, model, *, floor=FLOOR, silence_only=False, snapshot=None):
    packet, key = request["packet"], request["key"]
    used = {x for line in packet["crib"] for x in line if x is not None}
    unseen = sum(row in used for row in pair) == 1
    if unseen:
        pair = tuple(sorted(pair, key=lambda row: row not in used))
    trace = PairReplay(packet, key, fixed, pair, None, LIB/"deadline.dylib")
    tails, signatures = base_index(pool)
    variable, reference = base_mask(pool, tails, signatures)
    n = trace.n
    maxima = maxima_for(model)
    assert -128 < float(model.min()) <= float(maxima[0][0]) <= 0
    opened = opened_bodies(fixed, pool.scoring_fixed)
    all_bodies = [b for b, line in enumerate(packet["crib"]) if None in line[4:]]
    body = layout(packet, fixed, opened, model)
    rank = layout(packet, fixed, all_bodies, model)
    stock_max = stock_maximum(packet, pool, opened, model, stop)
    if stock_max is not None:
        stock_max += ROUNDING
    proof = dict(floor_bits=floor, body_bounds=body[2], stock_max_bits=stock_max,
                 upper_bits=max(static_upper(body[2]), stock_max if stock_max is not None else -np.inf))
    evidence = dict(pair=list(pair), mode="fused native rank, mask and body proof", floor_proof=proof)

    def record(stage, fields):
        evidence[stage] = fields
        if snapshot:
            snapshot(evidence)

    if silence_only and proof["upper_bits"] < floor:
        proof.update(status="FLOOR_SILENT", reason="static body bound for the full union")
        return evidence | dict(status="FLOOR_SILENT")

    order = sorted(range(len(fixed)), key=lambda b: (None in fixed[b], fixed[b].count(None), b))
    seeds, explicit = (bytes([255])*n, -1), None
    possible = bytes(x == 255 or (bool(reference) and reference[j] != x)
                     for j, x in enumerate(trace.fixed_c))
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
    else:
        explicit, domain = project_supplied(trace, stop)
        record("domain", domain)
        if domain["status"] != "COMPLETE":
            return evidence | dict(status="TIME_CAP")

    def restore(signature):
        return b"".join(prefix+tails[b][code] for b, (prefix, code) in enumerate(
            zip(pool.prefixes, pool.indices.unpack(signature), strict=True)))

    rank_flags = np.frombuffer(rank[0], dtype=np.uint8)
    seeds_top = [] if silence_only else base_leaders(pool, tails, signatures, rank_flags, model, stop)
    report, fringe = combined_native(trace, order, units, seeds, explicit, model, maxima, rank, body,
        possible, variable, reference, b"".join(restore(sig) for _, sig in seeds_top),
        [value for value, _ in seeds_top]+[-np.inf]*(2-len(seeds_top)), floor, stock_max, silence_only, stop)
    record("bound_search", report)
    if report["status"] != "COMPLETE":
        return evidence | dict(status=report["status"])
    if report["floor_possible"]:
        proof.update(status="POSSIBLE", reason="a legal reading was not excluded by the body floor")
    else:
        upper = max((x for x in (stock_max, report["maximum_discarded_body_upper_bits"]) if x is not None),
                    default=None)
        assert upper is None or upper < floor
        proof.update(status="FLOOR_SILENT", upper_bits=upper, reason="exhausted the body-floor obligation")
    if silence_only:
        return evidence | dict(status=proof["status"])

    ends = flags_for_order(packet, variable)
    scored = int(ends.sum())
    end_indices = np.flatnonzero(ends)
    leaders = [(score, restore(sig), sig, None) for score, sig in base_leaders(
        pool, tails, signatures, ends, model, stop)]
    for entry in fringe:
        check_time(stop)
        full = entry.tobytes()
        text, witness = full[:-2*n], full[-2*n:]
        signature = pool.signature(as_reading(trace, text))
        if signature in pool.entries:
            continue
        score = adaptive_score(text, end_indices, model)
        leaders.append((score, text, None, witness))
        leaders.sort(key=lambda row: -row[0])
        del leaders[2:]

    top = []
    for score, text, sig, witness in leaders:
        if sig is not None:
            certificate = pool.candidate(packet, key, sig, tails, latest=False)
        else:
            assert trace.replay(n, trace.a, len(fixed), trace.offset_c, trace.deck_c, trace.sites_c,
                trace.stock_c, trace.pair_c, witness, trace.cipher_c, trace.crib_c, text) == 1
            rows = key["T"].copy()
            for row, replacement in trace.rows(witness):
                rows[row] = list(replacement)
            certificate = dict(q=key["q"], T=rows, plaintext=[list(line) for line in as_reading(trace, text)])
        top.append(dict(score=score if scored else None, certificate=certificate, sha256=sha256(text).hexdigest()))
    card = min(2, 1+bool(variable.any())) if report["has_reference"] else 0
    assert card == len(top), (card, report)
    best = top[0]["score"] if card == 2 else None
    lead = leaders[0][0]-leaders[1][0] if card == 2 else None
    candidate = top[0]["certificate"] if card == 1 or (card == 2 and lead > 0) else None
    eligible = dict(certificate=candidate, **candidate_score(model, packet, candidate, opened)) if candidate else None
    row = dict(candidates=card, variable_letters=int(variable.sum()), scored_letters=scored,
               best=best, lead=lead, ties=(1 if lead else 2) if card == 2 else 0)
    return evidence | dict(status="COMPLETE", profiles={"5":dict(evidence=row, best=candidate if card == 2 else None,
                           sha256=top[0]["sha256"] if candidate and card == 2 else None)},
                           absolute=dict(eligible=eligible), top=top)


def repair(request, output, source, stop, *, silence_only=False, archived=False):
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
        if bound is not None:
            bound += ROUNDING
        result = dict(status="NO_PAIR", floor_proof=dict(status="FLOOR_SILENT" if bound is None or bound < FLOOR
            else "POSSIBLE", floor_bits=FLOOR, upper_bits=bound, reason="complete one-row body maximum"))
    else:
        if accepted and rows[1] not in witnessed:
            fixed = fallback.reopen(fixed, first, cuts, rows[0])
        model = load_model(HIST/f"model_{request['language']}.ngram.gz")[5]
        deadline = min(stop-2, awake()+PAIR_SECONDS) if not archived else stop-2

        def snapshot(value):
            write(output, common | dict(status="TIME_CAP", elapsed_seconds=awake()-start,
                                        ranking_progress=value))

        result = exact_top(request, fixed, tuple(rows), pool, deadline, model,
                           silence_only=silence_only, snapshot=snapshot)
    return common | result | dict(elapsed_seconds=awake()-start, cpu_seconds=process_time()-cpu)
