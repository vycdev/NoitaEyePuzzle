"""Check alternative prefix rows and replay one-row practice-puzzle readings."""

from ctypes import CDLL, c_char_p, c_double, c_int, c_size_t, POINTER
from math import comb
from pathlib import Path
import sys

import numpy as np

from br1619_prefix import independent_positions
from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase
from cw1656_worker import timed_solver
from fm1577_common import ROOT, awake, read, write
from fm1577_encoding import assumptions, build, witness
from ore1638_search import DERANGEMENTS, restrict
from ps1648_selector import load_model
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues, SEED
from sr1652_pool import HIST, inverse_row, score_profiles

WORK = ROOT / "generated/emptypool780_1681"
LIBRARY = WORK / "tmp/reopen.dylib"
ROW_CAP = 200_000


def sweep(packet, key, fixed, weak, target, path, deadline, cap=ROW_CAP):
    n, a = packet["n"], packet["a"]
    fields = [n, a, len(fixed), weak, *key["q"], *packet["sites"]]
    for row in key["T"]:
        fields.extend(row)
    for glyphs, required in zip(packet["ciphertext"], fixed, strict=True):
        fields.extend([len(glyphs), *glyphs, *(-1 if x is None else x for x in required)])
    native = CDLL(str(LIBRARY)).ep1681_sweep
    native.argtypes = [c_char_p, c_char_p, c_char_p, c_double, c_int, c_size_t]
    native.restype = c_int
    hits, counts = path.with_suffix(".hits"), path.with_suffix(".counts")
    code = native(" ".join(map(str, fields)).encode(), bytes(hits), bytes(counts), deadline, target, cap)
    assert code == 0
    with counts.open() as stream:
        complete, overflow, domain, seed, readings = map(int, stream.readline().split())
        rows = [list(map(int, line.split())) for line in stream]
    assert domain == sum(comb(n, k) * DERANGEMENTS[k] for k in range(min(n, 4) + 1))
    assert len(rows) == a and not (complete and overflow)
    if target >= 0:
        assert all(row == [0, 0] for i, row in enumerate(rows) if i != target)
        assert not complete or rows[target][0] == domain - 1
        assert not overflow or readings == cap + 1
    summary = dict(status="COMPLETE" if complete else "OVERFLOW" if overflow else "TIME_CAP",
                   domain=domain, tried=sum(row[0] for row in rows), seed_legal=bool(seed),
                   legal_keys=seed + sum(row[1] for row in rows), distinct_texts=readings)
    size = 0 if target == -2 else sum(map(len, fixed))
    return summary, read_hits(hits, n, size)


def read_hits(path, n, size):
    with path.open("rb") as stream:
        while header := stream.read(2):
            changed, width = header[0] - 1, header[1]
            arcs = stream.read(2 * width)
            replacement = list(range(n)) if changed >= 0 else None
            for new, old in zip(arcs[::2], arcs[1::2], strict=True):
                replacement[new] = old
            text = stream.read(size)
            assert len(text) == size
            yield changed, replacement, text


def prefix_witnesses(packet, key, output, deadline):
    # An independently replayed one-row alternative lets the exact stock
    # formula answer a fully specified SAT query before unrestricted search.
    _, records = sweep(packet, key, packet["crib"], 0, -2, output, deadline)
    return {row: replacement for row, replacement, _ in records}


def backbone(packet, key, output, deadline, per_row):
    used = sorted({x for body in packet["crib"] for x in body})
    assert independent_positions(packet, key | dict(plaintext=packet["crib"]))["messages"] == len(packet["crib"])
    print("Checking available one-row witnesses", flush=True)
    hints = prefix_witnesses(packet, key, output, min(deadline, awake() + 20))
    case = LayoutCase(**(packet | {field: dict(packet[field]) for field in ("moves", "names")} |
                         dict(lm=None, source_model=None)))
    results = {}
    with CheckedCadical() as solver, timed_solver(solver, LIBRARY) as (set_deadline, hit):
        set_deadline(deadline)
        solver.configure({"seed": SEED})
        print("Building the pinned prefix formula", flush=True)
        pool = build(solver, case, "W4")
        assert pool.names is not None
        n, formula = pool.n, pool.formula
        recovered = assumptions(pool, key["q"], key["T"])
        assert FALSE not in recovered
        flags = {}
        for row in used:
            choices = recovered[(row + 1) * n:(row + 2) * n]
            flag = formula.fresh()
            formula.add(-flag, *(-lit for lit in choices if lit != TRUE))
            flags[row] = flag
        print("Setting the prefix phases", flush=True)
        solver.set_phases([*formula.phases, *(lit for lit in recovered if lit != TRUE)])
        values = ProjectedModel(FixedValues(solver))
        alternative = {}
        for row in used:
            start = awake()
            stop = min(deadline, start + per_row)
            flag = flags[row]
            set_deadline(stop)
            print(f"Checking used row {row}", flush=True)
            suggested = alternative.get(row)
            if row in hints:
                rows = key["T"].copy()
                rows[row] = hints[row]
                suggested = key | dict(T=rows)
            known = ([flag] + [lit for lit in assumptions(pool, suggested["q"], suggested["T"])
                               if lit != TRUE] if suggested is not None else None)
            answer = None
            proof = None
            while not hit() and awake() < stop - 0.25:
                solver.conf_budget(240)
                solver.dec_budget(max(12_000, 2 * formula.variables))
                answer = solver.solve_limited(assumptions=known or [flag])
                if awake() >= stop or hit():
                    answer = None
                    break
                if answer is True:
                    candidate, _ = witness(pool, values)
                    assert candidate["T"][row] != key["T"][row]
                    proof = independent_positions(packet, candidate)
                    for other in used:
                        if candidate["T"][other] != key["T"][other]:
                            alternative[other] = candidate
                    break
                if answer is False:
                    assert known is None, "A verified hint failed the stock formula"
                    break
            results[row] = dict(status="ALTERNATIVE" if answer is True else
                                "FORCED" if answer is False else "TIME_CAP",
                                seconds=awake() - start, cap_seconds=per_row, hint=suggested is not None,
                                independent_replay=proof)
            write(output, dict(rows=results, expected_rows=used, complete=False))
    return dict(rows=results, expected_rows=used, complete=awake() < deadline)


def suffix_touches(packet, key):
    """Count hidden emissions downstream of a row's first possible application."""
    cut = [line.index(None) if None in line else len(line) for line in packet["crib"]]
    readers = dict(zip(packet["sites"], range(packet["a"]), strict=True))
    reset = bytes(key["q"].index(glyph) for glyph in range(packet["n"]))
    moves = [inverse_row(row) for row in key["T"]]
    first = []
    for glyphs in packet["ciphertext"]:
        state, seen = reset, {}
        for i, glyph in enumerate(glyphs):
            symbol = readers.get(state[glyph])
            if symbol is None:
                break
            seen.setdefault(symbol, i)
            state = state.translate(moves[symbol])
        first.append(seen)
    touches = {row: sum(max(0, len(line) - max(lo, seen.get(row, len(line)) + 1))
                        for line, lo, seen in zip(packet["crib"], cut, first, strict=True))
               for row in range(packet["a"])}
    return first, cut, touches


def reopen(fixed, first, cuts, row):
    return [line[:lo] + [None] * (len(line) - lo)
            for line, seen, cut in zip(fixed, first, cuts, strict=True)
            for lo in [min(len(line), max(cut, seen.get(row, len(line)) + 1))]]


def collect(packet, key, fixed, weak, row, path, deadline, cap=ROW_CAP):
    summary, records = sweep(packet, key, fixed, weak, row, path, deadline, cap)
    readings = {}
    if summary["status"] == "COMPLETE":
        # The native sweep emits in the pinned traversal order, weak body last.
        order = [i for i in range(len(fixed)) if i != weak] + [weak]
        lengths = list(map(len, fixed))
        for changed, replacement, symbols in records:
            assert changed in {-1, row}
            at, decoded = 0, [None] * len(fixed)
            for i in order:
                decoded[i] = bytes(symbols[at:at + lengths[i]])
                at += lengths[i]
            assert at == len(symbols)
            readings[tuple(decoded)] = (changed, replacement)
        assert len(readings) == summary["distinct_texts"]
    return summary, readings


def union_pool(case, output, deadline):
    packet, key, fixed, weak = (case[field] for field in ("packet", "key", "fixed", "weak"))
    first, cuts, touches = suffix_touches(packet, key)
    ranked = sorted((int(row) for row, proof in case["backbone"]["rows"].items()
                     if proof["status"] != "FORCED"), key=lambda row: (-touches[row], row))
    ranked = ranked[:case["row_limit"]]
    distinct, attempts, scoring_fixed = {}, [], [line.copy() for line in fixed]
    report = dict(ranked=ranked, touches=touches, attempts=attempts)
    for row in ranked:
        start = awake()
        stop = min(deadline, start + case["row_seconds"])
        opened = reopen(fixed, first, cuts, row)
        summary, readings = collect(packet, key, opened, weak, row,
                                    output.with_name(f"{output.stem}-row{row}"), stop)
        if awake() > stop and summary["status"] == "COMPLETE":
            summary["status"] = "TIME_CAP"
        attempts.append(dict(row=row, seconds=awake() - start, **summary,
                             opened_bodies=[i + 1 for i, line in enumerate(opened) if None in line]))
        if summary["status"] != "COMPLETE":
            return report | dict(status=summary["status"], partial_union_size=len(distinct))
        for reading, evidence in readings.items():
            distinct.setdefault(reading, evidence)
        for body, line in enumerate(opened):
            for i, symbol in enumerate(line):
                if symbol is None:
                    scoring_fixed[body][i] = None
        write(output, report | dict(status="TIME_CAP", partial_union_size=len(distinct)))
    return score_union(packet, key, distinct, scoring_fixed, case["language"], deadline, report)


def score_union(packet, key, distinct, fixed, language, deadline, report):
    from ore1638_checks import legal_witness

    readings = list(distinct)
    count = len(readings)
    lengths = list(map(len, fixed))
    bodies = [np.frombuffer(b"".join(text[b] for text in readings), dtype=np.uint8).reshape(count, length)
              for b, length in enumerate(lengths)]
    changed = bytes(distinct[text][0] % 256 for text in readings)
    replacements = b"".join(bytes(distinct[text][1] or [0] * packet["n"]) for text in readings)
    if count:
        def flatten(rows):
            return b"".join(bytes(255 if x is None else x for x in row) for row in rows)

        verify = CDLL(str(LIBRARY)).ep1681_replay
        verify.argtypes = [c_int] * 3 + [POINTER(c_int)] + [c_char_p] * 8 + [c_int]
        verify.restype = c_int
        for offset in range(0, count, 2048):
            if awake() >= deadline:
                return report | dict(status="TIME_CAP", partial_union_size=count)
            batch = min(2048, count - offset)
            end = offset + batch
            n = packet["n"]
            replayed = verify(n, packet["a"], len(lengths), (c_int * len(lengths))(*lengths),
                              bytes(key["q"]), flatten(key["T"]), bytes(packet["sites"]),
                              flatten(packet["ciphertext"]), flatten(packet["crib"]), changed[offset:end],
                              replacements[offset*n:end*n], b"".join(b"".join(text) for text in readings[offset:end]),
                              batch)
            assert replayed == batch * len(lengths), (offset, replayed)

    def candidate_at(i):
        row, replacement = distinct[readings[i]]
        rows = key["T"].copy()
        if row >= 0:
            rows[row] = replacement
        result = dict(q=key["q"], T=rows, plaintext=[list(line) for line in readings[i]])
        assert legal_witness(packet, result) == len(fixed)
        return result

    model = load_model(HIST / f"model_{language}.ngram.gz")
    profiles, absolute = score_profiles(model, bodies, packet, count, candidate_at, fixed)
    return report | dict(status="COMPLETE" if awake() < deadline else "TIME_CAP",
                         union_size=count, profiles=profiles, absolute=absolute,
                         independent_body_replays=count * len(fixed))


def main():
    mode, request, output, stop = sys.argv[1:]
    request, output = Path(request), Path(output)
    CDLL(None).pthread_set_qos_class_self_np(9, 0)
    # All paths are task-local and derived from the single explicit request.
    allowed = [request, output, output.with_suffix(".json.tmp"), LIBRARY, WORK / "tmp/replay.dylib",
               output.with_suffix(".hits"), output.with_suffix(".counts"),
               *(HIST / f"model_{lang}.ngram.gz" for lang in ("en", "fi"))]
    if mode == "union":
        for row in range(27):
            path = output.with_name(f"{output.stem}-row{row}")
            allowed.extend(path.with_suffix(ext) for ext in (".hits", ".counts"))
    restrict(allowed)
    case = read(request)
    result = (backbone(case["packet"], case["key"], output, float(stop), case["per_row_seconds"])
              if mode == "backbone" else union_pool(case, output, float(stop)))
    write(output, result)


if __name__ == "__main__":
    main()
