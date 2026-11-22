"""Stage, supervise and record the frozen Noita touch-bound experiment."""
import ctypes
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys
import time

from fm1612_practice import material
from tb1614_bound import MAX_PROOF_BYTES, MAX_PROOF_NODES, verify
from tb1614_practice import FORK_RECEIPT, LINE_RECEIPT, calculate, check_toys, packet
from tr1611_clauses import export, scan
from tr1611_packets import CUTOFF, LANGUAGES, L, N, NAMES, READERS, books, read

WORK = Path("generated/tb1614")
OUT = Path("results/touchbudget83_1614_20261122")
PYTHON = Path.home() / "eyeloop/venv/bin/python"
PUBLIC = Path("data/derived/messages.json")
PRIOR = Path("results/forkmask83_1612_20261122/PROTOCOL.json")
DISK, RSS = 6 * 2**30, 2 * 2**30
CAPS = dict(TOYS=120, PILOT=250, CONFIRM=1300, EYE=20)
PACKET_SECONDS = 10
SEEDS = dict(PILOT=1614000000, CONFIRM=1614100000)
ARMS = ("W4", "C0nd", "PURE")
CLOSEOUT_RESERVE = 60


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def stamp():
    start = read(OUT / "START.json")
    return dict(utc=datetime.now(timezone.utc).isoformat(),
                awake_seconds=round(awake() - start["start_uptime_seconds"], 6),
                free_bytes=shutil.disk_usage(WORK).free)


def write(name, data):
    scratch = WORK / "tmp" / f"{name}.writing"
    scratch.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")
    scratch.replace(OUT / f"{name}.json")


def serialize(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return sha256(serialize(value).encode()).hexdigest()


def pin(path):
    data = Path(path).read_bytes()
    return dict(path=str(path), bytes=len(data), sha256=sha256(data).hexdigest())


def source_pins():
    pinned = read(PRIOR)
    assert pinned["deck"]["cutoff"] == CUTOFF and tuple(pinned["deck"]["readers"]) == READERS
    assert all(pin(row["path"]) == row for row in pinned["pins"])
    return [pin(PRIOR), *pinned["pins"], pin(LINE_RECEIPT), pin(FORK_RECEIPT)]


def code_pins():
    return [pin(f"scripts/tb1614_{name}.py") for name in ("bound", "practice", "run")]


def freeze():
    assert not (OUT / "PROTOCOL.json").exists()
    assert reaped_pass("TOYS")
    pins = source_pins() + code_pins()
    assert read(OUT / "TOYS_WORKER.json")["own_code"] == code_pins()
    write("PROTOCOL", dict(
        **stamp(), pins=pins, toy_receipt_pin=pin(OUT / "TOYS.json"),
        framing=dict(n=N, readers=READERS, cutoff=CUTOFF, order=NAMES, lengths=L,
                     practice="Pinned Step 1612 repaired S3/T(q=.75); alternated opened books"),
        statistic=dict(
            clauses="All phase-incompatible pairs on at most 32 trie edges, including comparable cross-body observations",
            reduction="Per glyph, deduplicate and discard strict edge-set supersets",
            total="Sum exact per-glyph hitting minima on the union of contributing edge/glyph literals",
            condition="Deterministic shared update, common reset, fixed injective floor readers and pure +1 advance reference",
            proof="Feasible edge set plus disjoint-path packing or branch refutation at one fewer; independent set verifier",
        ),
        seeds=dict(**SEEDS, rule="Base + 1000*language_index (EN 0, FI 1) + pair index; pinned 1612 offsets"),
        pilot=dict(pairs_per_language=4, arms=ARMS, strict_C0nd_wins_total=7, strict_C0nd_wins_each=3),
        confirm=dict(pairs_per_language=16, arms=[*ARMS, "SHUFFLE"], strict_C0nd_wins_each=12),
        controls=dict(
            paired="Same source and reset for W4, C0nd and pure",
            pure="All zero; both physical replays, all clauses and contributing and total touch checks required",
            shuffle="Pinned opening-preserving W4 suffix shuffle; descriptive, no planted support",
            all="Every packet needs an exact certificate. No retries or replacement packets. Stop on first mismatch or cap.",
            ties="A tie is not a free-move win",
        ),
        public=dict(
            path=str(PUBLIC), attempts=1, framing="Take values[1:] for each body in pinned order",
            prerequisite="Toy receipts and complete pilot and confirmation gates, reaped below limits",
            operation="One read and one frozen key-free statistic with verified certificate",
            ranks="Per language and arm against confirmation, add-one inclusive lower and upper ranks",
            fact="Positive bound strictly outside both full C0nd ranges on the same side",
        ),
        runtime=dict(packet_awake_seconds=PACKET_SECONDS, packet_proof_bytes=MAX_PROOF_BYTES,
                     packet_search_nodes=MAX_PROOF_NODES, child_stage_caps=CAPS, hard_awake_seconds=7200,
                     disk_floor_bytes=DISK, child_rss_bytes=RSS, children_at_once=1, threads_per_child=1),
    ))


def check_freeze():
    plan = read(OUT / "PROTOCOL.json")
    assert source_pins() + code_pins() == plan["pins"]
    assert pin(OUT / "TOYS.json") == plan["toy_receipt_pin"]


def packet_alarm(action):
    started = awake()

    def timed_out(_signum, _frame):
        raise TimeoutError("Frozen 10-second packet limit")

    previous = signal.signal(signal.SIGALRM, timed_out)
    signal.setitimer(signal.ITIMER_REAL, PACKET_SECONDS)
    try:
        result = action()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)
    elapsed = awake() - started
    if elapsed > PACKET_SECONDS:
        raise TimeoutError("Frozen 10-second packet limit")
    return result, elapsed


def evaluate_arm(arm, text, reset, seed, parent, check):
    cpu = time.process_time()
    cipher, support, stats, records = packet(arm, text, reset, seed, parent, check)
    stats["ciphertext_sha256"] = digest(cipher)
    stats["proof_sha256"] = digest(records)
    if support is not None:
        stats["true_mask_sha256"] = digest(support)
    if arm == "PURE":
        assert stats["bound"] == stats["true_total_touches"] == stats["raw_pairs"] == 0
    assert len(serialize(records)) <= MAX_PROOF_BYTES, "Frozen certificate byte limit"
    stats["cpu_seconds"] = time.process_time() - cpu
    return cipher, stats, records


def panel(stage, check):
    pilot = stage == "PILOT"
    if not pilot:
        assert reaped_pass("PILOT")
    source_hashes = ({r["text_sha256"] for r in read(OUT / "PILOT.json")["rows"]}
                     if not pilot else set())
    corpus = books()
    arms = ARMS if pilot else (*ARMS, "SHUFFLE")
    rows, counts = [], {}
    for language in LANGUAGES:
        for index in range(4 if pilot else 16):
            check()
            row, text, reset = material(corpus, language, index, SEEDS[stage])
            text_hash = digest(text)
            assert text_hash not in source_hashes
            source_hashes.add(text_hash)
            row.update(text_sha256=text_hash, reset_sha256=digest(reset), arms={})
            parent = None
            for arm in arms:
                check()
                (cipher, stats, proof), elapsed = packet_alarm(
                    lambda: evaluate_arm(arm, text, reset, row["seed"], parent, check))
                if arm == "W4":
                    parent = cipher
                stats["awake_seconds"] = elapsed
                row["arms"][arm] = stats
                record = dict(language=language, index=index, arm=arm, seed=row["seed"],
                              ciphertext_sha256=stats["ciphertext_sha256"], bound=stats["bound"], proof=proof)
                with (OUT / f"{stage}_PROOFS_{language.upper()}.jsonl").open("a") as file:
                    file.write(serialize(record) + "\n")
            row["free_minus_W4"] = row["arms"]["C0nd"]["bound"] - row["arms"]["W4"]["bound"]
            rows.append(row)
        deltas = [row["free_minus_W4"] for row in rows if row["language"] == language]
        counts[language] = dict(higher=sum(d > 0 for d in deltas), ties=deltas.count(0),
                                lower=sum(d < 0 for d in deltas), pairs=len(deltas))
    wins = [v["higher"] for v in counts.values()]
    passed = (sum(wins) >= 7 and min(wins) >= 3) if pilot else min(wins) >= 12
    return dict(status="PASS" if passed else "STOP", wins=counts, rows=rows,
                pure_zeros=len(rows), true_masks=3 * len(rows), arms_per_pair=arms)


def measure_public(check):
    data = read(PUBLIC)["messages"]
    cipher = [data[name]["values"][1:] for name in NAMES]
    assert tuple(map(len, cipher)) == L and all(type(g) is int and 0 <= g < N for row in cipher for g in row)
    result = scan(cipher, N, READERS, CUTOFF)
    assert not result["triples"]
    stats, records = calculate(result, check)
    assert len(serialize(records)) <= MAX_PROOF_BYTES, "Frozen certificate byte limit"
    observed = stats["bound"]
    confirmation = read(OUT / "CONFIRM.json")
    ranks = []
    for language in LANGUAGES:
        for arm in confirmation["arms_per_pair"]:
            values = [r["arms"][arm]["bound"] for r in confirmation["rows"] if r["language"] == language]
            assert len(values) == 16
            below = sum(v < observed for v in values)
            tied = values.count(observed)
            above = len(values) - below - tied
            ranks.append(dict(language=language, arm=arm, n=len(values),
                              minimum=min(values), maximum=max(values), below=below, tied=tied,
                              above=above, lower_rank=[1 + below + tied, 1 + len(values)],
                              upper_rank=[1 + above + tied, 1 + len(values)]))
    free = [r for r in ranks if r["arm"] == "C0nd"]
    side = ("above" if all(observed > r["maximum"] for r in free) else
            "below" if all(observed < r["minimum"] for r in free) else None)
    eligible = observed > 0 and side is not None
    fixture = None
    if eligible:
        retained = {(r["glyph"], tuple(path)) for r in records for path in r["paths"]}
        witnesses = {}
        for pair in result["pairs"]:
            clause = export(result, pair)
            key = clause["glyph"], tuple(clause["edges"])
            if key in retained:
                witnesses.setdefault(key, clause["observations"])
        assert set(witnesses) == retained
        fixture = dict(n=N, readers=READERS, cutoff=CUTOFF, parents=result["parents"],
                       incoming_glyphs=result["labels"], references=result["references"],
                       paths_with_observations=[[g, path, witnesses[g, path]] for g, path in sorted(retained)],
                       bound=observed, proof=records)
    return dict(status="PASS", **stats, raw_pairs=len(result["pairs"]), ranks=ranks,
                proof_sha256=digest(records), outside_free_ranges_side=side, fact_eligible=eligible), fixture


def public(check):
    assert all(reaped_pass(stage) for stage in ("TOYS", "PILOT", "CONFIRM"))
    assert not (OUT / "EYE_ATTEMPT.json").exists()
    check()
    write("EYE_ATTEMPT", dict(**stamp(), path=str(PUBLIC), operation="Single frozen key-free touch bound"))
    (result, fixture), seconds = packet_alarm(lambda: measure_public(check))
    if fixture is not None:
        write("EYE_FIXTURE", fixture)
    return dict(**result, packet_awake_seconds=seconds)


def worker(stage, deadline):
    started, cpu = stamp(), time.process_time()

    def check():
        if awake() >= deadline:
            raise TimeoutError(f"Frozen {stage} awake limit")
        if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss >= RSS:
            raise MemoryError("Child reached 2 GiB peak RSS")

    try:
        check()
        if stage == "TOYS":
            source_pins()
            result = dict(status="PASS", **check_toys(check))
        else:
            check_freeze()
            result = public(check) if stage == "EYE" else panel(stage, check)
        check()
    except Exception as exc:
        write(stage, dict(**stamp(), start=started, status="ERROR",
                          error=f"{type(exc).__name__}: {exc}", stage_cpu_seconds=time.process_time() - cpu))
        raise
    write(stage, dict(**stamp(), start=started, stage_cpu_seconds=time.process_time() - cpu, **result))


def reaped_pass(stage):
    return (read(OUT / f"{stage}_WORKER.json")["status"] == "PASS"
            and read(OUT / f"{stage}.json")["status"] == "PASS")


def supervise(stage):
    assert not (OUT / f"{stage}_LAUNCH.json").exists()
    assert not (OUT / f"{stage}.json").exists()
    initial, started, cpu = stamp(), awake(), time.process_time()
    if initial["free_bytes"] < DISK:
        raise OSError("Free disk below 6 GiB before child launch")
    if initial["awake_seconds"] + CAPS[stage] + CLOSEOUT_RESERVE > 7200:
        raise TimeoutError("Insufficient remaining hard awake time for frozen stage cap and closeout")
    deadline = started + CAPS[stage]
    write(f"{stage}_LAUNCH", dict(**initial, cap_seconds=CAPS[stage]))
    libproc = ctypes.CDLL("/usr/lib/libproc.dylib")
    buffer = ctypes.create_string_buffer(256)
    peak, stopped = 0, None
    with (WORK / "tmp" / f"{stage.lower()}.log").open("w") as log:
        proc = subprocess.Popen([str(PYTHON), "-B", __file__, "worker", stage, str(deadline)],
                                stdout=log, stderr=subprocess.STDOUT)
        status = None
        try:
            while True:
                pid, code, usage = os.wait4(proc.pid, os.WNOHANG)
                if pid:
                    status = code
                    break
                size = libproc.proc_pidinfo(proc.pid, 4, 0, buffer, len(buffer))
                if size >= 16:
                    peak = max(peak, int.from_bytes(buffer.raw[8:16], "little"))
                if peak >= RSS or awake() >= deadline:
                    stopped = "rss" if peak >= RSS else "awake"
                    proc.kill()
                    _, status, usage = os.wait4(proc.pid, 0)
                    break
                time.sleep(0.05)
        finally:
            if status is None:
                proc.kill()
                proc.wait()
            else:
                proc.returncode = os.waitstatus_to_exitcode(status)
    peak = max(peak, usage.ru_maxrss)
    ok = proc.returncode == 0 and stopped is None and peak < RSS
    write(f"{stage}_WORKER", dict(
        **stamp(), status="PASS" if ok else "ERROR", reaped=True, watchdog=stopped,
        peak_rss_bytes=peak, worker_awake_seconds=awake() - started,
        worker_cpu_seconds=usage.ru_utime + usage.ru_stime,
        supervisor_cpu_seconds=time.process_time() - cpu, returncode=proc.returncode, own_code=code_pins(),
    ))
    if not ok:
        print((WORK / "tmp" / f"{stage.lower()}.log").read_text(), end="")
    return ok


def stop(stage, reason):
    write("STOP", dict(**stamp(), stage=stage, reason=reason,
                       public_attempted=(OUT / "EYE_ATTEMPT.json").exists()))
    print(f"{stage}: {reason}", flush=True)


def run():
    check_freeze()
    for stage in ("PILOT", "CONFIRM", "EYE"):
        try:
            completed = supervise(stage)
        except (OSError, TimeoutError) as exc:
            stop(stage, str(exc))
            return
        if not completed:
            stop(stage, "Worker error or resource ceiling")
            return
        if not reaped_pass(stage):
            stop(stage, "Frozen paired separation gate failed")
            return
        print(f"{stage}: PASS", flush=True)


def verify_file(path):
    with Path(path).open() as file:
        for line in file:
            record = json.loads(line)
            proof = verify(record["proof"])
            assert proof["bound"] == record["bound"]
            print(record["language"], record["index"], record["arm"], proof["bound"])


def configure():
    tmp = str((WORK / "tmp").resolve())
    os.environ.update(TMPDIR=tmp, TMP=tmp, TEMP=tmp, PYTHONDONTWRITEBYTECODE="1",
                      XDG_CACHE_HOME=str((WORK / "cache").resolve()))
    for name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{name}_NUM_THREADS"] = "1"
    os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


if __name__ == "__main__":
    configure()
    args = sys.argv[1:]
    if args == ["toys"]:
        if not supervise("TOYS"):
            stop("TOYS", "Worker error or resource ceiling")
            raise SystemExit(1)
    elif args == ["freeze"]:
        freeze()
    elif args == ["run"]:
        run()
    elif len(args) == 3 and args[0] == "worker":
        worker(args[1], float(args[2]))
    elif len(args) == 2 and args[0] == "verify-file":
        verify_file(args[1])
    else:
        raise SystemExit("Use toys, freeze, run, or verify-file PATH")
