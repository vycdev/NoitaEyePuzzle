"""Frozen BANKPORT3 decoding and independent synthetic puzzle certification."""
import ast
from concurrent.futures import ThreadPoolExecutor
import ctypes
import datetime as dt
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / "generated/bp1400"
R = ROOT / "results/bankport3_1400_20261118"
BF = ROOT / "results/bankfinish_1396_20261118"
RB = ROOT / "results/bankrebuild_1388_20261117"
OLD = ROOT / "generated/rb1388"
HARD_CAP = 13500
DECODE_CAP = 1200
FLOOR = -2.46
MARGIN = .00533242767891994
MIN_CORRECT = 1007
ORDER = ("gate_null", "EN_b", "FI_c", "FI_b", "EN_a", "FI0")
BEAMS = ("original", "wider")
WIDTH = dict(original=20000, wider=60000)
BIN = dict(original=OLD / "refill", wider=ROOT / "generated/bf1396/refill")
for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS",
            "RAYON_NUM_THREADS", "UV_THREADPOOL_SIZE"):
    os.environ[key] = "1"
os.environ.update(TMPDIR=str(G / "tmp"), TEMP=str(G / "tmp"), TMP=str(G / "tmp"),
                  XDG_CACHE_HOME=str(G / "cache"), CLANG_MODULE_CACHE_PATH=str(G / "cache"),
                  PYTHONDONTWRITEBYTECODE="1")
sys.dont_write_bytecode = True
ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
import numpy as np


def extract(filename, names, namespace=None):
    path = ROOT / "scripts" / filename
    nodes = [node for node in ast.parse(path.read_text()).body
             if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names]
    assert {node.name for node in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"),
         globals() if namespace is None else namespace)


extract("tq1283_common.py", {"readers", "inverse", "defect", "legal", "encrypt", "decrypt", "certificate"})
extract("lb1370_run.py", {"bankread", "bankwrite", "physical"})
extract("fb1385_run.py", {"parse_input"})
extract("mc1383_run.py", {"applyrule"})


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def read(path):
    return json.loads(Path(path).read_text())


def write(path, data):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(path)


def pin(path):
    path = Path(path)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size, sha256=digest)


def check_pin(expected):
    path = ROOT / expected["path"]
    assert pin(path) == expected, ("pin mismatch", path)
    return path


def event(log, **fields):
    with (R / (log + ".jsonl")).open("a") as stream:
        stream.write(json.dumps(dict(utc=utc(), **fields)) + "\n")


def clock(stage, *, launch=False, duration=0):
    start = read(R / "START.json")
    elapsed = awake() - start["start_awake"]
    free = shutil.disk_usage(ROOT).free
    event("CLOCK", stage=stage, awake_seconds=elapsed, free_bytes=free)
    assert elapsed + duration < HARD_CAP, ("awake limit", stage, elapsed, duration)
    if launch:
        assert free >= start["launch_floor_bytes"], ("disk floor", stage, free)
    return elapsed


def checkpoint(stage, **data):
    write(R / (stage + ".json"), dict(utc=utc(), awake_seconds=clock(stage), **data))


def timed(args, label, seconds, *, cap_is_result=False):
    """Wait on one task-owned process, kill its group at the wall cap, and reap it."""
    clock("launch " + label, launch=True, duration=seconds)
    args = list(map(str, args))
    log = G / "tmp" / (label + ".log")
    with log.open("w") as stream:
        started = time.monotonic()
        process = subprocess.Popen(args, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                                   start_new_session=True)
        capped = False
        try:
            event("CHILDREN", event="launch", label=label, pid=process.pid,
                  wall_cap_seconds=seconds, argv=args)
            process.wait(timeout=max(0, started + seconds - time.monotonic()))
        except subprocess.TimeoutExpired:
            capped = True
        finally:
            if process.poll() is None:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            process.wait()
            elapsed = time.monotonic() - started
            event("CHILDREN", event="reap", label=label, pid=process.pid,
                  elapsed_seconds=elapsed, returncode=process.returncode, timed_out=capped)
    if (capped and not cap_is_result) or (not capped and process.returncode):
        raise RuntimeError((label, process.returncode, log.read_text()[-3000:]))
    return dict(wall_seconds=elapsed, watchdog_capped=capped, returncode=process.returncode)


def inputcopy(source, destination, seconds, width):
    lines = Path(source).read_text().splitlines()
    header = lines[0].split()
    header[3] = str(seconds)
    lines[0] = " ".join(header)
    lines[-1] = str(width)
    destination.write_text("\n".join(lines) + "\n")
    return destination


def run_beam(beam, label, source, domains, seconds, *, width=None, nodes=None, binary=None):
    inp = inputcopy(source, G / "inputs" / (label + ".txt"), seconds,
                    WIDTH[beam] if width is None else width)
    out = G / "outputs" / (label + ".json")
    stream = Path(str(out) + ".texts.jsonl")
    assert not out.exists() and not stream.exists(), out
    args = [binary or BIN[beam], inp, out, "--freq-order", "--domains", domains]
    if nodes is not None:
        args += ["--nodes", nodes]
    receipt = timed(args, label, seconds, cap_is_result=nodes is None)
    stats = None
    if out.exists():
        try:
            stats = read(out)
        except (ValueError, OSError):
            if not receipt["watchdog_capped"]:
                raise
    assert stats is not None or receipt["watchdog_capped"]
    return dict(beam=beam, input=pin(inp), output=pin(out) if out.exists() else None,
                stream=pin(stream) if stream.exists() else None, **receipt,
                native_snapshot={key: stats[key] for key in (
                    "status", "elapsed_seconds", "nodes", "expanded", "expansion_hash",
                    "beam_pruned", "distinct_texts", "frontier_cap", "enqueued",
                    "invalid_suffixes", "trace_queries", "maximum_depth", "peak_rss_bytes",
                    "first_certificate_seconds")} if stats else None)


def run_pair(label, source, domains, seconds, **options):
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(run_beam, beam, label + "_" + beam, source, domains, seconds,
                            **options) for beam in BEAMS]
        return [job.result() for job in jobs]


def packet_assets(source):
    lines = Path(source).read_text().splitlines()
    return tuple(Path(lines[index]) for index in (-5, -3, -2))


def read_records(receipt, cap):
    if receipt["stream"] is None:
        return
    with (ROOT / receipt["stream"]["path"]).open("rb") as stream:
        for line in stream:
            if not line.endswith(b"\n"):
                assert receipt["watchdog_capped"], "truncated completed stream"
                break
            row = json.loads(line)
            if row["seconds"] <= cap:
                yield row["witness"]


def key_tuple(witness):
    return tuple(witness["q"] + list(itertools.chain.from_iterable(witness["T"])))


def flat(witness):
    return bytes(itertools.chain.from_iterable(witness["plaintext"]))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def scores(texts, packet, order):
    if not len(texts):
        return np.array([])
    table = np.memmap(packet["S_path" if order == 5 else "lm_path"], mode="r", dtype="<f8")
    values = np.zeros(len(texts))
    offset = count = 0
    for crib in packet["crib"]:
        code = np.zeros(len(texts), dtype=np.int64)
        for i, known in enumerate(crib):
            code = (code * 27 + texts[:, offset + i]) % 27**order
            if known is None:
                values += table[sum(27**j for j in range(1, min(order, i + 1))) + code]
                count += 1
        offset += len(crib)
    return values / max(1, count)


def matrix(witnesses, packet):
    width = sum(map(len, packet["ciphertext"]))
    return np.frombuffer(b"".join(map(flat, witnesses)), dtype=np.uint8).reshape(-1, width)


def choose(texts, scores5, scores4):
    index = applyrule("R2", texts, scores5, scores4)
    if index is not None:
        return index, "R2"
    index = applyrule("R0", texts, scores5, scores4)
    return (index, "R0") if index is not None else (None, None)


def verify_batch(witnesses, p, allowed):
    """Check every certificate using fixed crib positions and an independent physical push replay."""
    n, a = p["n"], p["a"]
    for w in witnesses:
        assert legal(w, n, a)
        assert all(known < 0 or known == value for known, value in zip(p["q"], w["q"], strict=True))
        for old, new, bank in zip(p["T"], w["T"], allowed, strict=True):
            assert tuple(new) in bank
            assert all(known < 0 or known == value for known, value in zip(old, new, strict=True))
        assert list(map(len, w["plaintext"])) == list(map(len, p["ciphertext"]))
    names = np.array([w["q"] for w in witnesses])
    pushes = np.argsort((np.array([w["T"] for w in witnesses]) + 1) % n, axis=2)
    indices = np.arange(len(witnesses))
    sites = np.array(p["readers"])
    for i, (ct, crib) in enumerate(zip(p["ciphertext"], p["crib"], strict=True)):
        text = np.array([w["plaintext"][i] for w in witnesses])
        assert np.all((text >= 0) & (text < a))
        positions = np.argsort(names, axis=1)
        for j, (symbol, known) in enumerate(zip(ct, crib, strict=True)):
            x = text[:, j]
            assert known is None or np.all(x == known)
            assert np.all(positions[:, symbol] == sites[x])
            positions = np.take_along_axis(pushes[indices, x], positions, axis=1)
    text_matrix = matrix(witnesses, p)
    assert np.max(np.abs(scores(text_matrix, p, 5) -
                         [w["S_unknown_mean"] for w in witnesses])) < 1e-9


def union(receipts, source, cap):
    p = parse_input(source)
    allowed = [set(rows) for rows in bankread(packet_assets(source)[1])]
    pooled = {}
    per_beam = {}
    for receipt in receipts:
        beam = receipt["beam"]
        count = 0
        records = read_records(receipt, cap)
        while batch := list(itertools.islice(records, 256)):
            verify_batch(batch, p, allowed)
            for w in batch:
                k = key_tuple(w)
                if k in pooled:
                    assert flat(pooled[k][0]) == flat(w)
                else:
                    pooled[k] = (w, [])
                if beam not in pooled[k][1]:
                    pooled[k][1].append(beam)
            count += len(batch)
        if not receipt["watchdog_capped"]:
            assert count == receipt["native_snapshot"]["distinct_texts"], (beam, count)
        per_beam[beam] = count
    return p, pooled, per_beam


def evaluate(p, pooled):
    records = list(pooled.values())
    raw = [w for w, _ in records]
    texts = matrix(raw, p)
    score5 = np.array([w["S_unknown_mean"] for w in raw])
    score4 = scores(texts, p, 4)
    ix, selected_rule = choose(texts, score5, score4)
    selected = records[ix] if ix is not None else (None, [])
    return selected, dict(rule=selected_rule, selected_order4=float(score4[ix]) if ix is not None else None,
                          certificates_at_floor=int(np.count_nonzero(score4 >= FLOOR)),
                          max_certificate_order4=float(score4.max()) if len(score4) else None)


def dev_answer(tag):
    if tag == "gate_null":
        return None
    if tag in ("EN_a", "FI0"):
        w = read(ROOT / "generated/br1376/outputs" / f"ROUND_{tag}.json")["certified_best"]
        return dict(key={field: w[field] for field in ("q", "T")}, plaintext=w["plaintext"])
    handoff = read(ROOT / "results/bank2_1358_20261117/FRESH_HANDOFF.json")
    spec = next(row["answer_seal"] for row in handoff["cases"] if row["tag"] == tag)
    return read(check_pin(spec))


def expected_case(tag):
    label = ("CONTROL_" if tag in ("EN_a", "FI0") else "DEV_") + tag
    source = read(BF / ("INPUT_" + label + ".json"))
    sealed = read(BF / ("SEAL_" + label + ".json"))
    actual = {name: check_pin(spec) for name, spec in {
        "input": source["input"], "domains": source["domains"], "bank": sealed["bank"]}.items()}
    lm, bank, score5 = packet_assets(actual["input"])
    assert bank == actual["bank"]
    actual.update(lm=lm, score5=score5)
    return {name: pin(path) for name, path in actual.items()}


def brute_force_toy(source):
    """Enumerate all toy bank keys independently, retaining key-to-text identity."""
    p = parse_input(source)
    n, a = p["n"], p["a"]
    banks = bankread(packet_assets(source)[1])
    unknown = [i for i, value in enumerate(p["q"]) if value < 0]
    slots = sorted(set(range(n)) - set(p["q"]))
    combinations = list(itertools.product(*banks))
    candidates = {}
    tried = 0
    lookup = np.full(n, -1)
    lookup[p["readers"]] = np.arange(a)
    for names in itertools.permutations(slots):
        q = p["q"][:]
        for i, value in zip(unknown, names, strict=True):
            q[i] = value
        for start in range(0, len(combinations), 4096):
            rows = combinations[start:start + 4096]
            t = np.array(rows)
            indices = np.arange(len(rows))
            valid = np.ones(len(rows), dtype=bool)
            all_text = []
            tried += len(rows)
            for ct, crib in zip(p["ciphertext"], p["crib"], strict=True):
                deck = np.tile(q, (len(rows), 1))
                for symbol, known in zip(ct, crib, strict=True):
                    char = lookup[np.argmax(deck == symbol, axis=1)]
                    valid &= char >= 0
                    if known is not None:
                        valid &= char == known
                    all_text.append(char)
                    deck = np.take_along_axis(deck, (t[indices, np.maximum(char, 0)] + 1) % n, axis=1)
            for j in np.flatnonzero(valid):
                k = tuple(q) + tuple(itertools.chain.from_iterable(rows[j]))
                candidates[k] = bytes(int(column[j]) for column in all_text)
    return tried, candidates


def preflight():
    clock("stage 0 start")
    old = read(RB / "DEPENDENCIES.json")
    new = read(BF / "SEARCH_FREEZE.json")
    selector = read(BF / "STAGE3.json")
    assert selector["chosen"] == "R2R0"
    assert selector["thresholds"] == dict(order4_floor=FLOOR, R0_gap_strict=MARGIN,
                                          R2_medoid_top=20, R2_cluster_fraction=.02)
    native_pins = {
        "original": dict(source=old["decoder_source"], binary=next(
            spec for spec in old["pins"] if ROOT / spec["path"] == BIN["original"])),
        "wider": dict(source=new["source"], binary=read(BF / "STAGE2_FINITE.json")["binary"]),
    }
    for row in native_pins.values():
        for spec in row.values():
            check_pin(spec)
    for spec in [selector["selection_source"], selector["frozen_rule_source"],
                 *selector["tables"].values()]:
        check_pin(spec)
    cases = {tag: expected_case(tag) for tag in ORDER}
    for assets in cases.values():
        for field, name in (("lm", "lm_"), ("score5", "S_")):
            observed = assets[field]
            expected = next(row for row in old["pins"] if row["path"].endswith(
                "/" + name + ("fi" if observed["path"].endswith("_fi.bin") else "en") + ".bin"))
            assert (observed["sha256"], observed["bytes"]) == (expected["sha256"], expected["bytes"])
    checkpoint("PINS", beams=native_pins, cases=cases, floor=FLOOR, selector=pin(BF / "STAGE3.json"),
               manifests=[pin(path) for path in (RB / "BULK_MANIFEST.json", BF / "BULK_MANIFEST.json",
                   ROOT / "results/nogoodbank_1381_20261117/FINAL_FREEZE.json")])
    toy = OLD / "inputs/TOY7_FINAL.txt"
    dom = check_pin(read(BF / "STAGE2_FINITE.json")["domains"])
    receipts = run_pair("TOY", toy, dom, 30, width=0)
    assert all(row["native_snapshot"]["status"] == "ALL" and
               row["native_snapshot"]["beam_pruned"] == 0 for row in receipts)
    p, pooled, counts = union(receipts, toy, 30)
    tried, brute = brute_force_toy(ROOT / "generated/ng1381/inputs/TOY7_N0P0.txt")
    assert tried == 102966 and len(brute) == len(set(brute.values())) == 15
    assert brute == {k: flat(w) for k, (w, _) in pooled.items()}
    assert set(counts.values()) == {15} and all(beams == list(BEAMS) for _, beams in pooled.values())
    (selected, _), decision = evaluate(p, pooled)
    ordered_brute = list(brute)
    texts = np.frombuffer(b"".join(brute.values()), dtype=np.uint8).reshape(15, -1)
    ix, rule = choose(texts, scores(texts, p, 5), scores(texts, p, 4))
    assert rule == decision["rule"]
    assert (key_tuple(selected) if selected else None) == (ordered_brute[ix] if ix is not None else None)

    known = dev_answer("FI0")
    case = parse_input(ROOT / cases["FI0"]["input"]["path"])
    assert certificate(case, known["key"], known["plaintext"])
    assert physical(known["plaintext"], known["key"], 29) == case["ciphertext"]
    assert len(case["ciphertext"]) == 9 and len(flat(known)) == 1027

    width_source = check_pin(native_pins["wider"]["source"])
    rebuilt = G / "wider_prefix_refill"
    timed(["clang++", "-std=c++17", "-O3", "-DNDEBUG", width_source, "-o", rebuilt],
          "BUILD_WIDER_PREFIX", 75)
    source = ROOT / cases["FI0"]["input"]["path"]
    domains = ROOT / cases["FI0"]["domains"]["path"]
    measured = run_pair("PREFIX", source, domains, 120, nodes=10000)
    reference = run_beam("wider", "PREFIX_WIDER_REBUILT", source, domains, 120,
                         nodes=10000, binary=rebuilt)
    historical = read(BF / "TRACE_FI0.json")["counters"]
    originals = measured[0]["native_snapshot"]
    assert originals["status"] == "NODE_SLICE" and originals["nodes"] == 10000
    assert all(originals[field] == value for field, value in historical.items())
    wider = measured[1]["native_snapshot"]
    assert wider["status"] == "NODE_SLICE" and wider["nodes"] == 10000
    assert all(wider[field] == reference["native_snapshot"][field] for field in historical)
    assert clock("stage 0 done") < 1200
    checkpoint("STAGE0", status="PASS", toy=dict(trials=tried, keys=15, texts=15, counts=counts,
               key_and_text_sets_match=True, selection_matches=True, selected=bool(selected),
               decision=decision, runs=receipts),
               known_key=dict(tag="FI0", messages=9, characters=1027, exact=True),
               prefix=dict(nodes=10000, original_hash=originals["expansion_hash"],
                           wider_hash=wider["expansion_hash"], wider_source_rebuild_match=True,
                           original_historical_match=True))


def freeze():
    assert read(R / "STAGE0.json")["status"] == "PASS"
    path = R / "PORTFOLIO_FREEZE.json"
    assert not path.exists()
    checkpoint("PORTFOLIO_FREEZE", status="FROZEN", model="L1249 / 29 cards / names unknown / readers supplied / first 3/8",
               input_order=list(ORDER), source_and_input_pins=pin(R / "PINS.json"), runner=pin(Path(__file__)),
               beam_order=list(BEAMS), widths=WIDTH, workers=2, threads_per_beam=1, concurrent=True,
               wall_cap_each_seconds=DECODE_CAP, beam_args=["--freq-order", "--domains", "same sealed domains"],
               beam_inputs="Same bank, domains, models and packet. Only the frozen beam width differs.",
               cap_rule="Include complete native certificate records stamped at or before the cap. Kill and reap at the watchdog cap.",
               pooling="Verify every emitted certificate independently. Original stream then wider stream in emission order. Deduplicate by complete key, retaining both origins.",
               selection="Apply the frozen R2R0 once to the pooled certificates in stable order. R2 medoid of top 20 and cluster radius .02; if R2 abstains use R0 with the frozen strict gap. No return fails a plant.",
               readability_floor=FLOOR, R0_strict_gap=MARGIN, min_correct=MIN_CORRECT,
               equivalence="Returned and planted legal keys independently re-encrypt their texts to all nine identical ciphertexts.",
               controls="EN_a and FI0 must match exact historical text hashes. Null passes if no selected text reaches the floor.",
               success="EN_b, FI_c and FI_b all pass; both controls reproduce; null passes.")


def verify_freeze():
    frozen = R / "PORTFOLIO_FREEZE.json"
    blob = subprocess.check_output(["git", "show", "HEAD:" + str(frozen.relative_to(ROOT))],
                                   cwd=ROOT, timeout=10)
    assert frozen.read_bytes() == blob, "freeze is not committed"
    settings = read(frozen)
    check_pin(settings["runner"])
    return read(check_pin(settings["source_and_input_pins"]))


def decode_case(tag, source, domains, answer_loader, *, control_hash=None):
    clock("case " + tag, duration=DECODE_CAP + 90)
    receipts = run_pair(tag, source, domains, DECODE_CAP)
    p, pooled, per_beam = union(receipts, source, DECODE_CAP)
    (selected, origins), stats = evaluate(p, pooled)
    selected_pin = None
    if selected:
        assert certificate(p, selected, selected["plaintext"])
        assert physical(selected["plaintext"], selected, p["n"]) == p["ciphertext"]
        dest = G / "outputs" / (tag + "_RETURNED.json")
        write(dest, selected)
        selected_pin = pin(dest)
    checkpoint("SEAL_" + tag, runs=receipts, unique_certificate_keys=len(pooled), counts=per_beam,
               returned=selected_pin, origins=origins, **stats)
    if answer_loader is None:
        return None
    answer = answer_loader()
    returned_hash = sha(flat(selected)) if selected else None
    residuals = None
    best = None
    correct = None
    if answer:
        assert certificate(p, answer["key"], answer["plaintext"])
        assert physical(answer["plaintext"], answer["key"], p["n"]) == p["ciphertext"]
        truth = flat(answer)
        best = max((sum(x == y for x, y in zip(flat(w), truth, strict=True))
                    for w, _ in pooled.values()), default=None)
        if selected:
            residuals = [i for i, (x, y) in enumerate(zip(flat(selected), truth, strict=True)) if x != y]
            correct = len(truth) - len(residuals)
    clean = (not selected or stats["selected_order4"] < FLOOR) if answer is None else None
    row = dict(tag=tag, returned=selected is not None, correct=correct, best_candidate_correct=best,
               origins=origins, returned_text_sha256=returned_hash, counts=per_beam,
               unique_certificate_keys=len(pooled), clean_null=clean,
               pass98=correct is not None and correct >= MIN_CORRECT,
               reproduces=returned_hash == control_hash if control_hash else None,
               residual_positions=residuals, residuals_equivalent=residuals is not None,
               independent_all_nine_round_trip=bool(selected), **stats)
    checkpoint("GRADE_" + tag, **row)
    return row


def stage1():
    clock("stage 1 start")
    pins = verify_freeze()
    for beam in BEAMS:
        check_pin(pins["beams"][beam]["binary"])
    rows = []
    for tag in ORDER:
        grade = R / f"GRADE_{tag}.json"
        if grade.exists():
            rows.append(read(grade))
            continue
        assets = {name: check_pin(spec) for name, spec in pins["cases"][tag].items()}
        expected = (read(BF / f"GRADE_CONTROL_{tag}.json")["rules"]["R2R0"]["text_sha256"]
                    if tag in ("EN_a", "FI0") else None)
        rows.append(decode_case(tag, assets["input"], assets["domains"], lambda: dev_answer(tag),
                                control_hash=expected))
        print(json.dumps(rows[-1]), flush=True)
    success = (rows[0]["clean_null"] and all(row["pass98"] for row in rows[1:4]) and
               all(row["pass98"] and row["reproduces"] for row in rows[4:]))
    checkpoint("STAGE1", status="PASS" if success else "FAIL", development_success=success, rows=rows)


if __name__ == "__main__":
    {"preflight": preflight, "freeze": freeze, "stage1": stage1}[sys.argv[1]]()
