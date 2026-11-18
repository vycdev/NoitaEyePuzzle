"""Repository-local operations for the step 1414 Noita practice puzzles."""
import ctypes
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

from lb1394_common import LENGTHS, ROOT, awake, free_disk, load, pin, utc, verify_pin, write

WORK = ROOT / "generated/w4x1414"
OUT = ROOT / "results/w4exact_1414_20261118"
HW = ROOT.parent / "NoitaEyePuzzle-lane2/generated/hw1321"
OLD = ROOT / "generated/wr1377"
TABLES = WORK / "tables"
BINARY = WORK / "refill"
HARD = 4 * 3600

for folder in (WORK, OUT, TABLES, WORK / "inputs", WORK / "outputs", WORK / "tmp", WORK / "cache"):
    folder.mkdir(parents=True, exist_ok=True)
(WORK / ".gitignore").write_text("*\n")
for variable in ("TMPDIR", "TMP", "TEMP"):
    os.environ[variable] = str(WORK / "tmp")
os.environ["XDG_CACHE_HOME"] = str(WORK / "cache")
os.environ["CLANG_MODULE_CACHE_PATH"] = str(WORK / "cache/clang")
for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"
ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def elapsed():
    return awake() - load(OUT / "START.json")["start_awake"]


def checkpoint(name, **fields):
    data = dict(utc=utc(), awake_seconds=elapsed(), free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{name}.json", data)
    return data


def before(name, duration=0, deadline=HARD):
    data = checkpoint(name)
    if data["awake_seconds"] + duration >= deadline:
        raise TimeoutError(f"Insufficient awake time for {name} within {deadline:.1f}s")
    free_disk()
    return data


def run_children(jobs, deadline=HARD):
    """Run at most two timed native children with a single controller."""
    assert 1 <= len(jobs) <= 2
    active = []
    reaped = []
    try:
        for tag, argv, cap in jobs:
            before(f"LAUNCH_{tag}", cap, deadline)
            with (WORK / "tmp" / f"{tag}.log").open("w") as stream:
                start = awake()
                proc = subprocess.Popen(list(map(str, argv)), cwd=ROOT, stdout=stream,
                                        stderr=subprocess.STDOUT, start_new_session=True)
            active.append((tag, proc, start, cap))
        while active:
            low_disk = shutil.disk_usage(ROOT).free < 6 * 2**30
            for tag, proc, start, cap in active[:]:
                remaining = min(cap - (awake() - start), deadline - elapsed())
                killed = proc.poll() is None and (low_disk or remaining <= 0)
                if killed:
                    os.killpg(proc.pid, signal.SIGKILL)
                if proc.poll() is None and not killed:
                    try:
                        proc.wait(timeout=max(.01, min(2, remaining)))
                    except subprocess.TimeoutExpired:
                        continue
                proc.wait()
                reaped.append(dict(tag=tag, pid=proc.pid, returncode=proc.returncode,
                                   seconds=awake() - start, watchdog=killed, low_disk=low_disk))
                active.remove((tag, proc, start, cap))
    finally:
        for tag, proc, start, cap in active:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
            reaped.append(dict(tag=tag, pid=proc.pid, returncode=proc.returncode,
                               seconds=awake() - start, cleanup=True))
        for result in reaped:
            checkpoint(f"CHILD_{result['tag']}", **result)
    for result in reaped:
        if result["returncode"]:
            tag = result["tag"]
            raise RuntimeError(f"{result}: {(WORK / 'tmp' / f'{tag}.log').read_text()[-3000:]}")
    return reaped


def physical(witness, packet):
    """Check W4 and replay using both decks and card positions."""
    text, deck, moves = (witness[k] for k in ("plaintext", "q", "T"))
    n, a = packet["n"], packet["a"]
    identity = list(range(n))
    readers = [n * x // a for x in range(a)]
    assert len(moves) == a and moves[0] == identity and sorted(deck) == identity
    pulls, pushes = [], []
    for x, row in enumerate(moves):
        assert sorted(row) == identity and sum(r != v for r, v in enumerate(row)) <= 4
        pull = [(r + 1) % n for r in row]
        assert all(pull[r] != readers[x] for r in readers)
        pulls.append(pull)
        pushes.append([pull.index(r) for r in identity])
    for body, ct, crib in zip(text, packet["ciphertext"], packet["crib"], strict=True):
        cards = deck[:]
        positions = [deck.index(g) for g in identity]
        for x, card, known in zip(body, ct, crib, strict=True):
            assert 0 <= x < a and (known is None or known == x)
            r = readers[x]
            assert cards[r] == card and positions[card] == r
            cards = [cards[p] for p in pulls[x]]
            positions = [pushes[x][p] for p in positions]
    return bytes(x for body in text for x in body)


def planted(tag):
    source = "shuffle" if tag == "null" else f"w4_{tag}"
    receipt = load(ROOT / "results/heavymove_1321_20261111/PLANTS.json")
    row = next(row for row in receipt["plants"] if row["tag"] == source)
    spec = row["answer"]
    path = HW / "answers" / f"{source}.json"
    verify_pin(spec, path)
    answer = load(path)
    return dict(plaintext=answer["plaintext"], **answer["key"]), pin(path)


def practice(tag, pct):
    stem = tag if tag == "null" else f"w4_{tag}"
    path = OLD / "inputs" / f"{stem}_p{pct}.json"
    spec = next(item for item in load(ROOT / "results/widerefill_1377_20261117/INPUTS.json")["pins"]
                if item["path"] == str(path.relative_to(ROOT)))
    verify_pin(spec, path)
    packet = load(path)
    assert (packet["n"], packet["a"]) == (29, 27)
    assert tuple(map(len, packet["ciphertext"])) == LENGTHS
    assert [sum(x is not None for x in body) for body in packet["crib"]] == [
        length * pct // 100 for length in LENGTHS
    ]
    return packet, pin(path)


def write_packet(path, packet, seconds, *, witness=None, tracker="-", limit=0,
                 beam=20000, keepall=False):
    n, a = packet["n"], packet["a"]
    readers = [n * x // a for x in range(a)]
    graph = {(): 0}
    edges, observations = [], []
    for ct, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
        prefix = ()
        for i, x in enumerate(crib):
            if x is None:
                break
            observations.append((graph[prefix], readers[x], ct[i]))
            if i + 1 < len(crib) and crib[i + 1] is not None:
                next_prefix = (*prefix, x)
                if next_prefix not in graph:
                    graph[next_prefix] = len(graph)
                    edges.append((graph[prefix], graph[next_prefix], x))
                prefix = next_prefix
    key = witness or dict(q=[-1] * n, T=[[-1] * n for _ in range(a)])
    lines = [(n, a, 4, seconds, 0, 1377001, 0), key["q"], *key["T"],
             (len(graph), len(edges), len(observations)), *edges, *observations, (0,),
             (len(packet["ciphertext"]),)]
    for ct, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
        lines.append((len(ct), *ct, *(x if x is not None else -1 for x in crib)))
    lang = packet["language"]
    lines.extend([(TABLES / f"lm_{lang}.bin",), (int(keepall),), ("-",),
                  (TABLES / f"S_{lang}.bin",), (beam,), (tracker, limit, "frequent")])
    path.write_text("\n".join(" ".join(map(str, line)) for line in lines) + "\n")
    return path
