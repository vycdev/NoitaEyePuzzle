"""Answer-free exact row search and stock C1 on opened puzzle practice."""
from collections import Counter
import ctypes
from math import comb
from pathlib import Path
from time import process_time
import sys

from cl1466_engine import LayoutCase
from fm1577_common import ROOT, awake, decrypt, legal, read, replay, write
from lr1434_score import Model
import pf1474_select as c1
from sc1409_replay_io import text_hash

CUTS = (80, 83, 96, 83, 111, 101, 97, 97, 92)
WORK = ROOT / "generated/ore1638"
CAP = 300
DERANGEMENTS = (1, 0, 1, 2, 9)


def model_for(packet, language, assets):
    c1.ASSETS = assets
    lm, source = c1.paths(language)
    case = LayoutCase(**(packet | dict(lm=lm, source_model=source,
                                      moves=dict(packet["moves"]), names=dict(packet["names"]))))
    return case, Model(case)


def body_evidence(model, text, language):
    floor = read(c1.GUARDS)["cutoffs"]["worst_message"][language]
    means = []
    for line, hidden in zip(text, model.hidden, strict=True):
        terms = model.terms(line, 4)
        means.append(sum(terms[i] for i in hidden) / len(hidden))
    weak = min(range(len(means)), key=lambda body: (means[body], body))
    preserve = [body for body, mean in enumerate(means) if body != weak and mean >= floor]
    return dict(weak_one_based=weak + 1, means=means, body_floor=floor,
                preserved_one_based=[body + 1 for body in preserve],
                eligible=len(preserve) == 8 and means[weak] < floor)


def constraints(packet, text, weak):
    return [crib if body == weak else line
            for body, (crib, line) in enumerate(zip(packet["crib"], text, strict=True))]


def flat_text(text):
    return b"".join(bytes(line) for line in text)


def score(model, key):
    text = key["plaintext"]
    return dict(flat=flat_text(text), witness=key, text_sha256=text_hash(text),
                old4=model.score(text, 4), S=model.score(text))


def choose(case, entries):
    # Reproduce the step 1628 ending worker's text tie break before stock C1.
    ordered = sorted(entries, key=lambda row: (-row["S"], row["flat"]))
    for rank, row in enumerate(ordered, 1):
        row["rank"] = rank
    return c1.choose_c1(c1.Pool(None, case, ordered, {}), ordered)


def pool_receipt(entries):
    ordered = sorted(entries, key=lambda row: (-row["S"], row["flat"]))
    return [{k: v for k, v in row.items() if k not in ("flat", "witness")}
            for row in ordered[:20]]


def validate(packet, key, fixed, weak):
    n, a = packet["n"], packet["a"]
    assert 1 <= a <= n <= 29
    assert len(packet["sites"]) == a and len(set(packet["sites"])) == a
    assert all(0 <= site < n for site in packet["sites"])
    assert sorted(key["q"]) == list(range(n)) and len(key["T"]) == a
    assert all(legal(row, x, packet["sites"], "W4", n) for x, row in enumerate(key["T"]))
    assert all(key["q"][slot] == glyph for slot, glyph in packet["names"])
    assert all(key["T"][x] == row for x, row in packet["moves"])
    assert 0 <= weak < len(fixed)
    for body, (cipher, crib, required) in enumerate(
            zip(packet["ciphertext"], packet["crib"], fixed, strict=True)):
        assert cipher and len(cipher) == len(crib) == len(required)
        assert all(0 <= glyph < n for glyph in cipher)
        assert all(x is None or 0 <= x < a for x in required)
        assert all(x is None or x == y for x, y in zip(crib, required, strict=True))
        assert body == weak or all(x is not None for x in required)


def native_sweep(packet, key, fixed, weak, library, hits, counts, deadline, all_keys=False):
    validate(packet, key, fixed, weak)
    n, a = packet["n"], packet["a"]
    nums = [n, a, len(fixed), weak, *key["q"], *packet["sites"]]
    for row in key["T"]:
        nums.extend(row)
    for cipher, required in zip(packet["ciphertext"], fixed, strict=True):
        nums.extend([len(cipher), *cipher, *(-1 if x is None else x for x in required)])
    sweep = ctypes.CDLL(str(library)).ore1638_sweep
    sweep.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
                      ctypes.c_double, ctypes.c_bool]
    sweep.restype = ctypes.c_int
    assert sweep(" ".join(map(str, nums)).encode(), str(hits).encode(),
                 str(counts).encode(), deadline, all_keys) == 0
    with counts.open() as stream:
        complete, catalogue, seed_legal, unique = map(int, stream.readline().split())
        by_row = [list(map(int, line.split())) for line in stream]
    assert catalogue == sum(comb(n, k) * DERANGEMENTS[k] for k in range(min(n, 4) + 1))
    assert len(by_row) == a
    assert all(0 <= valid <= tried <= catalogue - 1 for tried, valid in by_row)
    assert not complete or all(tried == catalogue - 1 for tried, _ in by_row)
    return dict(complete=bool(complete), row_domain=catalogue, seed_legal=bool(seed_legal),
                tested_including_seed=1 + sum(tried for tried, _ in by_row),
                expected_including_seed=1 + a * (catalogue - 1),
                legal_keys=seed_legal + sum(valid for _, valid in by_row),
                distinct_texts=unique, row_counts=by_row)


def native_records(hits, n):
    with hits.open() as stream:
        for line in stream:
            x, width, *numbers = map(int, line.split())
            row = list(range(n)) if x >= 0 else None
            for i, old in zip(numbers[:2 * width:2], numbers[1:2 * width:2], strict=True):
                row[i] = old
            yield x, row, numbers[2 * width:]


def witness(key, fixed, weak, xd, row, weak_text):
    text = fixed.copy()
    text[weak] = weak_text
    rows = key["T"].copy()
    if xd >= 0:
        rows[xd] = row
    return dict(q=key["q"], T=rows, plaintext=text)


def worker(request, output, assets, deadline):
    cpu, start = process_time(), awake()
    data = read(request)
    packet, key = data["packet"], data["key"]
    language, weak, fixed = data["language"], data["weak"], data["fixed"]
    assert (packet["n"], packet["a"], packet["sites"]) == (29, 27, [29 * x // 27 for x in range(27)])
    assert not packet["names"] and not packet["moves"]
    assert tuple(sum(x is not None for x in line) for line in packet["crib"]) == CUTS
    assert len(fixed) == 9 and fixed[weak] == packet["crib"][weak]
    hits, counts = output.with_suffix(".hits"), output.with_suffix(".counts")
    case, model = model_for(packet, language, assets)
    text = decrypt(packet["ciphertext"], key["q"], key["T"], packet["sites"])
    if text is None:
        seed_evidence, baseline, baseline_rule = None, [], "abstain"
    else:
        seed = key | dict(plaintext=text)
        assert constraints(packet, text, weak) == fixed
        assert replay(packet, seed, "W4") == 9
        seed_evidence = body_evidence(model, text, language)
        baseline = [score(model, seed)]
        _, baseline_rule = choose(case, baseline)
    sweep = native_sweep(packet, key, fixed, weak, WORK / "sweep.dylib", hits, counts, deadline)
    assert sweep["seed_legal"] == (text is not None)

    def result(status, rule, entries=(), picked=None):
        return dict(status=status, rule=rule, sweep=sweep,
                    seed_score=pool_receipt(baseline), seed_bodies=seed_evidence,
                    seed_rule=baseline_rule, pool=pool_receipt(entries),
                    selected=picked["witness"] if picked else None,
                    selected_text_sha256=picked["text_sha256"] if picked else None,
                    awake_seconds=awake() - start, worker_cpu_seconds=process_time() - cpu)

    # A process watchdog can use the completed coverage if scoring is interrupted.
    write(output, result("TIME_CAP", "abstain"))
    if not sweep["complete"] or awake() > deadline:
        return
    entries, observed = [], set()
    key_rows = Counter()
    for x, row, weak_text in native_records(hits, packet["n"]):
        if awake() >= deadline:
            return
        cert = witness(key, fixed, weak, x, row, weak_text)
        assert replay(packet, cert, "W4") == 9
        entry = score(model, cert)
        assert entry["flat"] not in observed
        observed.add(entry["flat"])
        key_rows[x] += 1
        entries.append(entry | dict(changed_row=x if x >= 0 else None))
    assert len(entries) == sweep["distinct_texts"]
    first, rule = choose(case, entries)
    decision = result("COMPLETE", rule, entries, first)
    decision["distinct_text_first_rows"] = dict(sorted(key_rows.items()))
    write(output, decision)
    if awake() > deadline:
        write(output, result("TIME_CAP", "abstain"))


def restrict(allowed):
    safe = {path.resolve() for path in allowed}
    owner = ROOT.parent

    def audit(event, args):
        if event != "open" or not isinstance(args[0], (str, bytes, Path)):
            return
        raw = args[0].decode() if isinstance(args[0], bytes) else args[0]
        path = Path(raw).resolve()
        if path in safe:
            return
        if path.is_relative_to(owner):
            relative = path.relative_to(owner).parts
            if len(relative) >= 2 and relative[0].startswith("NoitaEyePuzzle"):
                if relative[1] in {"generated", "scratch", "raw", "truth", "data", "results"}:
                    raise PermissionError("Practice input outside the worker allowlist")

    sys.addaudithook(audit)


if __name__ == "__main__":
    request, output, assets = map(Path, sys.argv[1:4])
    deadline = float(sys.argv[4])
    restrict([request, output, output.with_suffix(".json.tmp"), output.with_suffix(".hits"),
              output.with_suffix(".counts"), WORK / "sweep.dylib", c1.GUARDS,
              *(assets / name for name in ("lm_en.bin", "lm_fi.bin", "S_en.bin", "S_fi.bin"))])
    worker(request, output, assets, deadline)
