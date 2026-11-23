"""Run the step 1642 sweep, independently verify every reading and score it."""

import ctypes
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from time import process_time

import numpy as np

from cr1642_worker import CachedScores, final_selection, rank
from fm1577_common import LENGTHS, ROOT, awake, read, write
from ore1638_checks import legal_witness
from ore1638_run import pin
from ore1638_search import model_for, native_records, native_sweep, pool_receipt, restrict, text_hash, witness
from ps1648_selector import load_model, profiles

WORK = ROOT / "generated/poolselect1648"


def verify(packet, key, fixed, weak, changed, rows, texts):
    def flatten(bodies):
        return b"".join(bytes(255 if x is None else x for x in body) for body in bodies)

    check = ctypes.CDLL(str(WORK / "replay.dylib")).ps1648_replay
    check.argtypes = [ctypes.c_char_p] * 6 + [ctypes.POINTER(ctypes.c_int), ctypes.c_int] + [
        ctypes.c_char_p] * 3 + [ctypes.c_int]
    check.restype = ctypes.c_int
    args = (bytes(key["q"]), flatten(key["T"]), bytes(packet["sites"]),
            flatten(packet["ciphertext"]), flatten(fixed), flatten(packet["crib"]),
            (ctypes.c_int * 9)(*LENGTHS), weak, changed.tobytes(), rows.tobytes(), texts.tobytes(), len(texts))
    result = check(*args)
    if result != len(texts) * 9:
        raise AssertionError(f"Independent full-deck replay failed at candidate/body check {result}")
    return result


def run(request, output, assets, model_path, deadline):
    cpu, start = process_time(), awake()
    data = read(request)
    packet, key, fixed, weak = (data[k] for k in ("packet", "key", "fixed", "weak"))
    hits, counts = output.with_suffix(".hits"), output.with_suffix(".counts")
    sweep = native_sweep(packet, key, fixed, weak, WORK / "sweep.dylib", hits, counts, deadline)
    after_sweep = awake()
    if not sweep["complete"]:
        write(output, dict(status="TIME_CAP", sweep=sweep))
        return
    case, stock = model_for(packet, data["language"], assets)
    scorer = CachedScores(stock, fixed, weak)
    n = sweep["distinct_texts"]
    rows = np.zeros((n, packet["n"]), dtype=np.uint8)
    texts = np.zeros((n, LENGTHS[weak]), dtype=np.uint8)
    changed = np.full(n, 255, dtype=np.uint8)
    entries = []
    seen = set()
    for i, native in enumerate(native_records(hits, packet["n"])):
        if awake() >= deadline:
            write(output, dict(status="TIME_CAP", sweep=sweep))
            return
        x, row, text = native
        texts[i] = text
        if x >= 0:
            changed[i] = x
            rows[i] = row
        entry = scorer.entry(native)
        if entry["flat"] in seen:
            raise AssertionError("Native stream repeated a supposedly distinct reading")
        seen.add(entry["flat"])
        if entry["text_sha256"] != text_hash([text if b == weak else line
                                             for b, line in enumerate(fixed)]):
            raise AssertionError("Candidate text digest differs from stock framing")
        entries.append(entry)
    assert len(entries) == n
    stock_order = rank(entries)
    selected, stock_rule = final_selection(case, packet, key, fixed, weak, stock_order)
    del seen
    after_stock = awake()

    replays = verify(packet, key, fixed, weak, changed, rows, texts)
    after_replay = awake()
    tables = load_model(model_path)
    bodies = [texts if b == weak else np.array([line], dtype=np.uint8) for b, line in enumerate(fixed)]
    full = profiles(tables, bodies, packet["crib"], n)
    shuffle = list(range(n))
    Random(1648007).shuffle(shuffle)
    permuted = [texts[shuffle] if b == weak else body for b, body in enumerate(bodies)]
    shuffled = profiles(tables, permuted, packet["crib"], n)
    models = {}
    for order, summary in full.items():
        other = shuffled[order]
        assert other.evidence() == summary.evidence()
        assert (shuffle[other.winner] if other.winner is not None else None) == summary.winner
        best = None
        if summary.winner is not None:
            entry = entries[summary.winner]
            x, row, text = entry["native"]
            cert = witness(key, fixed, weak, x, row, list(text))
            assert legal_witness(packet, cert) == 9
            best = dict(key=cert, sha256=entry["text_sha256"])
        models[str(order)] = dict(evidence=summary.evidence(), best=best)
    assert awake() < deadline
    write(output, dict(
        status="COMPLETE", sweep=sweep, independent_body_replays=replays,
        pool_order_invariant=True, model_profiles=models,
        stock_rule=stock_rule, stock_selected=selected["witness"] if selected else None,
        stock_sha256=selected["text_sha256"] if selected else None,
        stock_top20=pool_receipt([{k: v for k, v in row.items() if k != "native"}
                                  for row in stock_order[:20]]),
        native_streams=[pin(path) for path in (hits, counts)],
        seconds=dict(sweep=after_sweep-start, stock=after_stock-after_sweep,
                     independent_replay=after_replay-after_stock, profiling=awake()-after_replay),
        worker_cpu_seconds=process_time()-cpu))


if __name__ == "__main__":
    request, output, assets, model = map(Path, sys.argv[1:5])
    restrict([request, output, output.with_suffix(".json.tmp"), output.with_suffix(".hits"),
              output.with_suffix(".counts"), model, WORK / "replay.dylib", WORK / "sweep.dylib",
              ROOT / "results/guard38_1404_20261118/GUARD_THRESHOLDS.json",
              *(assets / name for name in ("lm_en.bin", "lm_fi.bin", "S_en.bin", "S_fi.bin"))])
    run(request, output, assets, model, float(sys.argv[5]))
