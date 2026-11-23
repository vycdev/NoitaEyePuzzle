"""Feed the frozen legal one-row and two-row traversals into exact reading indexes."""

import ctypes as ct
from itertools import accumulate
from time import process_time
from unittest.mock import patch

import ep1681_worker as fallback
from fm1577_common import awake, write
import ore1638_search as stock
from pr1688_search import PAIR_SECONDS, PairReplay, active_menu, pair_search, ranked_rows
from ps1648_selector import load_model
from ps1690_runtime import WORK
from ps1690_stream import PoolTimeout, Readings, check_time, score_pool, stock_records
from sr1652_pool import HIST, opens_more_bodies, reopen_codec

LIB = WORK / "tmp"
CALLBACK = ct.CFUNCTYPE(ct.c_int, ct.c_void_p, ct.c_size_t)


def load_scores(request, pool, fixed, stop, **options):
    packet, key, language = (request[f] for f in ("packet", "key", "language"))
    model = load_model(HIST / f"model_{language}.ngram.gz")
    profiles, absolute = score_pool(pool, model, packet, key, fixed, stop, **options)
    return dict(profiles=profiles, absolute=absolute)


def consume(function):
    """Surface callback failures in Python after the native traversal unwinds."""
    errors = []

    @CALLBACK
    def receive(pointer, size):
        try:
            function(ct.string_at(pointer, size))
            return 0
        except Exception as error:
            errors.append(error)
            return 2
    return receive, errors


def serial(lines):
    return b"".join(bytes(255 if x is None else x for x in line) for line in lines)


class OneReplay:
    def __init__(self, packet, key):
        self.packet = packet
        self.lengths = list(map(len, packet["crib"]))
        self.length_c = (ct.c_int * len(self.lengths))(*self.lengths)
        self.reset = bytes(key["q"])
        self.rows = serial(key["T"])
        self.sites = bytes(packet["sites"])
        self.cipher = serial(packet["ciphertext"])
        self.crib = serial(packet["crib"])
        self.verify = ct.CDLL(str(LIB / "reopen.dylib")).ep1681_replay
        self.verify.argtypes = [ct.c_int]*3 + [ct.POINTER(ct.c_int)] + [ct.c_char_p]*8 + [ct.c_int]
        self.verify.restype = ct.c_int
        self.reset_batch()

    def reset_batch(self):
        self.moves, self.replacements, self.readings = bytearray(), bytearray(), bytearray()

    def add(self, row, replacement, reading):
        self.moves.append(row % 256)
        self.replacements.extend(replacement or bytes(self.packet["n"]))
        self.readings.extend(b"".join(reading))

    def flush(self):
        count = len(self.moves)
        if count:
            status = self.verify(self.packet["n"], self.packet["a"], len(self.lengths), self.length_c,
                                 self.reset, self.rows, self.sites, self.cipher, self.crib,
                                 bytes(self.moves), bytes(self.replacements), bytes(self.readings), count)
            assert status == count * len(self.lengths), (status, count)
        self.reset_batch()


def stock_pool(request, output, stop):
    start = awake()
    packet, key, fixed, weak = (request[f] for f in ("packet", "key", "fixed", "weak"))
    pool = Readings(packet)
    pool.scoring_fixed = fixed
    n, a = packet["n"], packet["a"]
    partial = opens_more_bodies(fixed, weak)
    static = tuple(bytes(line) if b != weak and not partial else None for b, line in enumerate(fixed))
    decode = reopen_codec(packet, key) if partial else None
    verifier = OneReplay(packet, key)
    weak_length = len(fixed[weak])
    record_size = 10 + weak_length
    replayed = 0
    fields = [n, a, len(fixed), weak, *key["q"], *packet["sites"]]
    check_fixed = [[0 if x is None and b != weak else x for x in line] for b, line in enumerate(fixed)]
    stock.validate(packet, key, check_fixed, weak)
    for row in key["T"]:
        fields.extend(row)
    for glyphs, required in zip(packet["ciphertext"], fixed, strict=True):
        fields.extend([len(glyphs), *glyphs, *(-1 if x is None else x for x in required)])

    def receive(block):
        nonlocal replayed
        check_time(stop)
        assert len(block) % record_size == 0
        for i in range(0, len(block), record_size):
            row, width = block[i] - 1, block[i+1]
            weak_text = block[i+10:i+record_size]
            changed = None
            token = b""
            if row >= 0:
                token = bytes((row, width)) + block[i+2:i+2+width]
                changed = bytearray(range(n))
                for dest, src in zip(token[2::2], token[3::2], strict=True):
                    changed[dest] = src
            if partial:
                reading = decode(row, changed)
                assert reading[weak] == weak_text
            else:
                reading = (*static[:weak], weak_text, *static[weak+1:])
            if pool.add(reading, token, latest=partial):
                verifier.add(row, changed, reading)
                replayed += 1
        verifier.flush()

    callback, errors = consume(receive)
    native = ct.CDLL(str(LIB / "stock.dylib")).ps1690_stock
    native.argtypes = [ct.c_char_p, ct.c_double, CALLBACK, ct.POINTER(ct.c_uint64)]
    native.restype = ct.c_int
    counts = (ct.c_uint64 * (2 + 2*a))()
    result = native(" ".join(map(str, fields)).encode(), stop, callback, counts)
    if errors and not isinstance(errors[0], PoolTimeout):
        raise errors[0]
    assert result in (0, 2), result
    by_row = list(map(list, zip(counts[2::2], counts[3::2], strict=True)))
    catalogue, seed = list(counts)[:2]
    if result == 0:
        assert all(tried == catalogue - 1 for tried, _ in by_row)
    sweep = dict(complete=result == 0, row_domain=catalogue, seed_legal=bool(seed),
                 tested_including_seed=1 + sum(tried for tried, _ in by_row),
                 expected_including_seed=1 + a*(catalogue-1),
                 legal_keys=seed + sum(valid for _, valid in by_row),
                 distinct_texts=len(pool), row_counts=by_row)
    evidence = dict(sweep=sweep, independent_body_replays=replayed * len(fixed))
    return finish_one(request, pool, output, stop, start, result == 0, evidence, latest=partial)


def finish_one(request, pool, output, stop, start, complete, evidence, *, latest=False):
    result = evidence | dict(status="TIME_CAP", distinct_lower_bound=len(pool), elapsed_seconds=awake()-start)
    write(output, result)
    if not complete:
        return result
    try:
        values = load_scores(request, pool, pool.scoring_fixed, stop, latest=latest)
        pool.stock_size = len(pool)
        pool.save(output.with_suffix(".pool"))
        check_time(stop)
    except PoolTimeout:
        return result | dict(elapsed_seconds=awake()-start)
    return result | values | dict(status="COMPLETE", elapsed_seconds=awake()-start)


def archive_pool(request, raw, stream, output, stop):
    start = awake()
    pool = Readings(request["packet"])
    pool.scoring_fixed = raw.get("scoring_fixed", request["fixed"])
    latest = not raw.get("stored_fallback") and opens_more_bodies(request["fixed"], request["weak"])
    for count, (reading, witness) in enumerate(stock_records(request, raw, stream)):
        if not count % 2048:
            check_time(stop)
        pool.add(reading, pool.encode(witness), latest=latest)
    assert len(pool) == raw["sweep"]["distinct_texts"]
    return finish_one(request, pool, output, stop, start, True, dict(sweep=raw["sweep"]), latest=latest)


def fallback_pool(request, output, stop):
    start = awake()
    packet, key, fixed, weak = (request[f] for f in ("packet", "key", "fixed", "weak"))
    first, cuts, touches = fallback.suffix_touches(packet, key)
    ranked = sorted((int(row) for row, result in request["backbone"]["rows"].items()
                     if result["status"] != "FORCED"), key=lambda row: (-touches[row], row))
    ranked = ranked[:request["row_limit"]]
    pool = Readings(packet)
    pool.scoring_fixed = [line.copy() for line in fixed]
    report = dict(ranked=ranked, touches=touches, attempts=[])
    order = [i for i in range(len(fixed)) if i != weak] + [weak]
    ordinal = sorted(range(len(order)), key=order.__getitem__)
    positions = list(accumulate((len(fixed[i]) for i in order), initial=0))
    verify = OneReplay(packet, key)
    for row in ranked:
        row_start = awake()
        row_stop = min(stop, row_start + request["row_seconds"])
        opened = fallback.reopen(fixed, first, cuts, row)
        path = output.with_name(f"{output.stem}-row{row}")
        # Keep the frozen row traversal and row-time budgets, but no reading cap.
        summary, records = fallback.sweep(packet, key, opened, weak, row, path, row_stop,
                                         cap=ct.c_size_t(-1).value)
        report["attempts"].append(dict(row=row, seconds=awake()-row_start, **summary,
                                      opened_bodies=[i+1 for i, line in enumerate(opened) if None in line]))
        if summary["status"] != "COMPLETE":
            return report | dict(status=summary["status"], elapsed_seconds=awake()-start,
                                 partial_union_size=len(pool), distinct_lower_bound=len(pool))
        for i, (changed, replacement, symbols) in enumerate(records):
            if not i % 2048:
                verify.flush()
                check_time(stop)
            assert changed in (-1, row)
            flat = bytes(symbols)
            reading = tuple(flat[positions[j]:positions[j+1]] for j in ordinal)
            moves = () if changed < 0 else ((changed, replacement),)
            if pool.add(reading, pool.encode(moves)):
                verify.add(changed, replacement, reading)
        verify.flush()
        path.with_suffix(".hits").unlink()
        for current, exposed in zip(pool.scoring_fixed, opened, strict=True):
            for i, symbol in enumerate(exposed):
                if symbol is None:
                    current[i] = None
        write(output, report | dict(status="TIME_CAP", distinct_lower_bound=len(pool)))
    return finish_one(request, pool, output, stop, start, True,
                      report | dict(sweep=dict(distinct_texts=len(pool)), union_size=len(pool),
                                    scoring_fixed=pool.scoring_fixed, stored_fallback=True))


def unseen(packet, key, fixed, pair, stop, pool, snapshot):
    start = awake()
    domain, calls, factored = active_menu(packet, key, fixed, pair, LIB / "deadline.dylib", stop)
    report = dict(pair=pair, mode="SAT prefix domain plus complete suffix-only row sweep",
                  calls=calls, status="TIME_CAP", new_readings=0)
    if domain is None or awake() >= stop:
        return report | dict(seconds=awake()-start)
    trace = PairReplay(packet, key, fixed, pair, None, LIB / "deadline.dylib")
    n = trace.n
    order = trace.prepare(None)
    order_c = (ct.c_int * len(order))(*order)
    native = trace.native.ps1690_unseen_sweep
    native.argtypes = ([ct.c_int]*3 + [ct.POINTER(ct.c_int)]*2 + [ct.c_char_p]*7
                       + [ct.c_int] + [ct.c_char_p]*3 + [CALLBACK, ct.c_double, ct.POINTER(ct.c_uint64)])
    native.restype = ct.c_int
    counts = (ct.c_uint64 * 4)()
    before = len(pool)
    witness_overlaps = set()
    size = 2*n + trace.offsets[-1]
    body_ranges = tuple((2*n+lo, 2*n+hi) for lo, hi in zip(trace.offsets, trace.offsets[1:]))

    def receive(block):
        check_time(stop)
        assert len(block) % size == 0
        for pos in range(0, len(block), size):
            reading = tuple(block[pos+lo:pos+hi] for lo, hi in body_ranges)
            signature = pool.signature(reading, add=True)
            known = pool.entries.get(signature)
            if known is not None:
                if signature in stock_keys:
                    witness_overlaps.add(signature)
                continue
            choices = block[pos:pos+2*n]
            assert trace.replay(trace.n, trace.a, len(fixed), trace.offset_c, trace.deck_c,
                                trace.sites_c, trace.stock_c, trace.pair_c, choices,
                                trace.cipher_c, trace.crib_c, block[pos+2*n:pos+size]) == 1
            pool.entries[signature] = pool.encode(trace.rows(choices))
        if awake() >= next_snapshot[0]:
            snapshot(report | dict(new_readings=len(pool)-before,
                                   pair_local_readings=len(pool)-before+len(witness_overlaps),
                                   seconds=awake()-start))
            next_snapshot[0] = awake() + 6

    # Only the base signatures need a second label to count overlap with the repair.
    stock_keys = frozenset(pool.entries)
    next_snapshot = [awake()+6]
    callback, errors = consume(receive)
    result = native(n, trace.a, len(fixed), trace.offset_c, order_c, trace.reset, trace.deck_c,
                    trace.reader, trace.sites_c, trace.stock_c, trace.pair_c, domain,
                    -1 if factored else len(domain)//n, trace.cipher_c, trace.crib_c,
                    trace.fixed_c, callback, stop, counts)
    if errors and not isinstance(errors[0], PoolTimeout):
        raise errors[0]
    assert result in (0, 2), result
    return report | dict(status="COMPLETE" if result == 0 else "TIME_CAP", seconds=awake()-start,
                         active_domain=None if factored else len(domain)//n, factored_unary_domain=factored,
                         active_rows_tried=counts[1], suffix_catalogue=counts[0], suffix_trials=counts[2],
                         legal_key_projections=counts[3],
                         pair_local_readings=len(pool)-before+len(witness_overlaps),
                         new_readings=len(pool)-before)


def repair_pool(request, output, source, stop):
    start, cpu = awake(), process_time()
    packet, key, fixed, weak = (request[f] for f in ("packet", "key", "fixed", "weak"))
    pool = Readings.load(source)
    base = len(pool)
    pool.other_witnesses.clear()  # 1688 takes the first witness in the combined pool.
    first, cuts, _ = fallback.suffix_touches(packet, key)
    known = [line[:cut] for line, cut in zip(packet["crib"], cuts, strict=True)]
    cropped = packet | dict(crib=known, ciphertext=[line[:cut] for line, cut in
                            zip(packet["ciphertext"], cuts, strict=True)])
    with patch.object(fallback, "LIBRARY", LIB / "diagnosis.dylib"):
        proof, records = fallback.sweep(cropped, key, known, weak, -2,
                                        output.with_suffix(".probe"), min(stop, awake()+25))
    if proof["status"] != "COMPLETE":
        return dict(status=proof["status"], elapsed_seconds=awake()-start, stock_size=base,
                    row_probe=proof, pairs=[], distinct_lower_bound=base)
    witnessed = {row for row, _, _ in records}
    accepted = request["stock_accepted"]
    rows, _ = ranked_rows(packet, first, cuts, witnessed, accepted)
    if accepted and len(rows) == 2 and rows[1] not in witnessed:
        fixed = fallback.reopen(fixed, first, cuts, rows[0])
    combined = [[None if x is None else y for x, y in zip(current, prior, strict=True)]
                for current, prior in zip(fixed, pool.scoring_fixed, strict=True)]

    def summary(status, pairs):
        return dict(status=status, elapsed_seconds=awake()-start, cpu_seconds=process_time()-cpu,
                    ranked=rows, row_probe=proof, witnessed_rows=sorted(witnessed), pairs=pairs,
                    stock_size=base, union_size=len(pool), new_readings=len(pool)-base,
                    distinct_lower_bound=len(pool), pair_count=len(rows)*(len(rows)-1)//2)

    if len(rows) < 2:
        return summary("NO_PAIR", [])
    pair = tuple(rows)
    used = {x for line in packet["crib"] for x in line if x is not None}
    pair_stop = min(stop, awake()+PAIR_SECONDS)
    if sum(row in used for row in pair) == 1:
        ordered = tuple(sorted(pair, key=lambda row: row not in used))
        report = unseen(packet, key, fixed, ordered, pair_stop, pool, lambda progress:
                        write(output, summary("TIME_CAP", [progress | dict(pair=pair)])))
        report["pair"] = pair
    else:
        report = pair_search(packet, key, fixed, pair, LIB / "deadline.dylib",
                             pair_stop, pool, float("inf"))
    result = summary("TIME_CAP", [report])
    write(output, result)
    if report["status"] != "COMPLETE":
        return result | dict(status=report["status"])
    try:
        values = load_scores(request, pool, combined, stop)
        if request["retain_membership"]:
            pool.save(output.with_suffix(".pool"))
        check_time(stop)
    except PoolTimeout:
        return result | dict(elapsed_seconds=awake()-start)
    return summary("COMPLETE", [report]) | values | dict(sweep=dict(distinct_texts=len(pool)),
                                independently_replayed_new_readings=len(pool)-base)
