"""Benchmark the 1283 letter-model search on 1668 synthetic practice packets."""

from datetime import datetime, timezone
from itertools import permutations, product
import json
import os
from pathlib import Path
from random import Random
import subprocess
import sys
from time import sleep

from fm1577_common import LENGTHS, encrypt, legal
from ft1578_runtime import Child, ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from nj1606_common import decode, grade, replay

WORK = ROOT / "generated/anneal37_1680"
OUT = ROOT / "results/anneal37_1680_20261123"
SOURCE = ROOT / "scripts/an1680_search.cpp"
BIN = WORK / "annealer"
ARCHIVE = ROOT / "results/sealed37_1668_20261123/PACKETS.json"
V2 = ROOT / "results/tcladder_1283_20261110/v2"
PILOTS = ("fi0-960", "pilot-en-960")
OPENED = (*PILOTS, "fi1-960", "fi0-960-shuffle", "fi1-960-shuffle", "pilot-en-960-shuffle")
PLANTS = ("en0-960", "en1-960")
SEED = 1283
PILOT_CAP = 900


def clock(label, **fields):
    now = awake()
    start = read(OUT / "START.json")
    elapsed = now - start["start_awake"]
    if elapsed >= start["operator_awake_cap_s"]:
        raise TimeoutError("Step 1680 reached its four-hour awake limit")
    row = dict(utc=utc(), awake_seconds=round(elapsed, 6),
               remaining_awake_seconds=round(start["operator_awake_cap_s"] - elapsed, 6),
               disk_free_bytes=free_disk(), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status"), row["awake_seconds"], flush=True)
    return row


class Command(Child):
    """Use the existing Mac RSS, thread and wait4 watchdog for a direct child."""

    def __init__(self, command, log, cap):
        self.free = free_disk()
        self.started = awake()
        self.launched_utc = utc()
        self.cap = cap
        self.command = list(map(str, command(self.started) if callable(command) else command))
        self.peak = self.rss = self.peak_threads = 0
        self.cpu = self.result = None
        self.log = log
        with log.open("w") as stream:
            self.proc = subprocess.Popen(self.command, cwd=WORK, stdout=stream, stderr=subprocess.STDOUT)


def dispatch(specs):
    assert 0 < len(specs) <= 2
    active, timings = {}, {}
    try:
        for tag, command, cap in specs:
            active[tag] = Command(command, WORK / f"{tag}.log", cap)
        while active:
            for tag, child in tuple(active.items()):
                result = child.poll("threads" if child.peak_threads > 1 else None)
                if result is not None:
                    del active[tag]
                    timings[tag] = result
            if active:
                sleep(.1)
    finally:
        for child in active.values():
            child.poll("interrupted")
    return timings


def native_packet(packet, path):
    n, a, sites = (packet[key] for key in ("n", "a", "sites"))
    assert packet["names"] == [] and dict(packet["moves"]) == {0: list(range(n))}
    assert (n, a, sites) == (37, 27, [37*x//27 for x in range(27)])
    assert all(tuple(map(len, packet[k])) == LENGTHS for k in ("ciphertext", "crib"))
    assert all(type(g) is int and 0 <= g < n for body in packet["ciphertext"] for g in body)
    assert all(type(x) is int and 0 <= x < a for body in packet["crib"] for x in body if x is not None)
    assert sum(x is not None for body in packet["crib"] for x in body) == 960
    assert all(None not in body[:body.index(None)] and set(body[body.index(None):]) == {None}
               for body in packet["crib"])
    lines = [[n, a, len(LENGTHS)], sites]
    for cipher, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
        lines.extend(([len(cipher)], cipher, [-1 if x is None else x for x in crib]))
    path.write_text("\n".join(" ".join(map(str, line)) for line in lines) + "\n")
    return pin(path)


def verified(spec):
    return ROOT / verify(spec)["path"]


def load_input(tag, manifest):
    return read(verified(manifest["inputs"][tag]["packet"]))


def lm_models():
    return {spec["language"]: verified(spec["native_table"]) for spec in read(V2 / "LM.json")["models"]}


def key_from(values, n, a):
    assert len(values) == n * (a + 1)
    return dict(q=values[:n], T=[values[(j+1)*n:(j+2)*n] for j in range(a)])


def read_native(path):
    fields = path.read_text().splitlines()
    assert fields[0] == "TQ1283 1"
    n, a, m = map(int, fields[1].split())
    elapsed, found_at, proposals, accepted, restarts, score, lm, readers, cribs = fields[2].split()
    key = key_from([int(x) for line in fields[3:4+a] for x in line.split()], n, a)
    text = []
    for line in fields[4+a:]:
        length, *body = map(int, line.split())
        assert length == len(body)
        text.append(body)
    assert len(text) == m
    return dict(key=key, text=text, elapsed=float(elapsed), found_at=float(found_at), proposals=int(proposals),
                accepted=int(accepted), restarts=int(restarts), score=float(score), lm=float(lm),
                reader_hits=int(readers), crib_hits=int(cribs))


def key_legal(packet, key):
    n, a, sites = (packet[k] for k in ("n", "a", "sites"))
    q, rows = key["q"], key["T"]
    return (len(q) == n and sorted(q) == list(range(n)) and len(rows) == a
            and all(legal(row, x, sites, "L1249", n) for x, row in enumerate(rows))
            and all(q[i] == g for i, g in packet["names"])
            and all(rows[x] == row for x, row in packet["moves"]))


def accept(packet, key):
    if not key_legal(packet, key):
        return None
    text = decode(packet, key)
    if text is None or any(x is not None and x != y
                           for crib, line in zip(packet["crib"], text, strict=True)
                           for x, y in zip(crib, line, strict=True)):
        return None
    if encrypt(text, key["q"], key["T"], packet["sites"]) != packet["ciphertext"]:
        return None
    witness = dict(key, plaintext=text)
    if tuple(map(len, packet["ciphertext"])) == LENGTHS:
        replay(packet, witness, "L1249")
    return witness


def forced_hits(packet, key):
    """Replay only contiguous supplied letters, independently of the native score."""
    text = [[x for x in line if x is not None] for line in packet["crib"]]
    cipher = encrypt(text, key["q"], key["T"], packet.get("sites", packet.get("readers")))
    return sum(x == y for line, target in zip(cipher, packet["ciphertext"], strict=True)
               for x, y in zip(line, target))


def history():
    paths = read(V2 / "BULK_MANIFEST.json")
    records = next(v for v in paths.values() if isinstance(v, list) and v and "path" in v[0])
    files = {Path(p["path"]).name: p for p in records}
    stem = "p29_en_known75"
    warm_path = verified(files[f"{stem}.warm"])
    output_path = verified(files[f"{stem}.native_output"])
    packet_path = verified(next(i["input"] for i in map(json.loads, (V2 / "INPUTS.jsonl").read_text().splitlines())
                                if i["tag"] == stem))
    packet = read(packet_path)
    warm = key_from(list(map(int, warm_path.read_text().split())), packet["n"], packet["a"])
    result = read_native(output_path)
    packet["sites"] = packet["readers"]
    packet.update(names=[], moves=[[0, list(range(packet["n"]))]])
    assert key_legal(packet, warm) and accept(packet, warm) is None
    assert accept(packet, result["key"])["plaintext"] == result["text"]
    assert forced_hits(packet, warm) == 706 and result["crib_hits"] == 766
    assert result["found_at"] > 0 and result["reader_hits"] == 1027
    return dict(conclusion="The 1283 annealer completed the key from the 1266 smoother proposal",
                warm_forced_hits=706, warm_full_decode=decode(packet, warm) is not None,
                warm_same_rows=sum(x == y for x, y in zip(warm["T"], result["key"]["T"], strict=True)),
                annealer_crib_hits=766, annealer_selected_at_native_s=result["found_at"],
                annealer_physical_reads=result["reader_hits"], files=list(map(pin, (warm_path, output_path, packet_path))))


def stage0(manifest):
    start = read(OUT / "START.json")
    cap = start["stage0_awake_cap_s"] - (awake() - start["start_awake"])
    clock("STAGE0_START", status="RUNNING", remaining_stage_seconds=cap)
    if cap < 15:
        raise TimeoutError("Stage 0 has less than 15 seconds left")
    models = lm_models()
    proof = history()
    adapted = {tag: native_packet(load_input(tag, manifest), WORK / f"{tag}.input") for tag in OPENED}
    timing = dispatch([("compile", ("clang++", "-std=c++17", "-O3", SOURCE, "-o", BIN), min(60, cap-10))])["compile"]
    assert timing["returncode"] == 0 and timing["watchdog"] is None, timing
    tests = []
    for tag in PILOTS:
        entry = manifest["inputs"][tag]
        truth = read(verified(manifest["answers"][tag.removesuffix("-960")]))
        keyfile = WORK / f"{tag}.known.key"
        keyfile.write_text(" ".join(str(x) for row in [truth["q"], *truth["T"]] for x in row) + "\n")
        target = WORK / f"{tag}.known.native"
        tests.append((f"keyed-{tag}", (BIN, "keyed", WORK / f"{tag}.input", models[entry["language"]],
                                      target, keyfile, "unused"), 10))
    timings = dispatch(tests)
    controls = {}
    for tag in PILOTS:
        timing_row = timings[f"keyed-{tag}"]
        assert timing_row["returncode"] == 0 and timing_row["watchdog"] is None, timing_row
        packet = load_input(tag, manifest)
        native = read_native(WORK / f"{tag}.known.native")
        truth = read(verified(manifest["answers"][tag.removesuffix("-960")]))
        witness = accept(packet, native["key"])
        assert witness and witness["plaintext"] == truth["plaintext"] == native["text"]
        assert native["reader_hits"] == 1027 and native["crib_hits"] == forced_hits(packet, native["key"]) == 960
        controls[tag] = dict(**replay(packet, witness, "L1249"), supplied=native["crib_hits"], timing=timing_row)
    assert awake() - start["start_awake"] < start["stage0_awake_cap_s"]
    clock("STAGE0", status="PASS", origin=proof, adapted=adapted, controls=controls, compiler=timing,
          alphabet="abcdefghijklmnopqrstuvwxyz ", binary=pin(BIN), models={k: pin(v) for k, v in models.items()})


def literal_banks(n, sites):
    banks = [[] for _ in sites]
    for row in permutations(range(n)):
        unseen = set(range(n))
        cycles = []
        while unseen:
            here = min(unseen)
            size = 0
            while here in unseen:
                unseen.remove(here)
                size += 1
                here = row[here]
            if size > 1:
                cycles.append(size)
        for x, site in enumerate(sites):
            if (not cycles or x and sorted(cycles) in ([3], [2, 2])) and (site-1) % n not in [row[r] for r in sites]:
                banks[x].append(list(row))
    return banks


def literal_text(packet, key, crop=False):
    output = []
    n, sites = packet["n"], packet["sites"]
    for cipher, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
        deck = key["q"][:]
        letters = []
        for glyph, known in zip(cipher, crib, strict=True):
            if crop and known is None:
                break
            slot = deck.index(glyph)
            if slot not in sites:
                return None
            letter = sites.index(slot)
            if known is not None and known != letter:
                return None
            letters.append(letter)
            advanced = deck[1:] + deck[:1]
            deck = [advanced[src] for src in key["T"][letter]]
        output.append(letters)
    return output


def shuffled_tail(line, rng):
    for _ in range(3000):
        shuffled = line[:4] + rng.sample(line[4:], len(line)-4)
        if all(x != y for x, y in zip(shuffled, shuffled[1:])):
            return shuffled
    raise AssertionError("No adjacency-preserving suffix permutation")


def stage1():
    clock("STAGE1_START", status="RUNNING")
    rng = Random(168037)
    cases = []
    faults = 0
    for n in (5, 6, 7):
        a = 2 if n < 7 else 3
        sites = [n*x//a for x in range(a)]
        banks = literal_banks(n, sites)
        q = rng.sample(range(n), n)
        rows = [rng.choice(bank) for bank in banks]
        text = [[rng.randrange(a) for _ in range(13)] for _ in range(3)]
        cipher = encrypt(text, q, rows, sites)
        names = [[i, q[i]] for i in range(n-3)]
        moves = [[0, rows[0]], *([[2, rows[2]]] if a == 3 else [])]
        packet = dict(n=n, a=a, sites=sites, ciphertext=cipher, names=names, moves=moves,
                      crib=[line[:4] + [None]*9 for line in text])
        fixed = dict(moves)
        choices = [[fixed[x]] if x in fixed else bank for x, bank in enumerate(banks)]
        keys = [dict(q=q[:n-3] + list(tail), T=list(v))
                for tail, v in product(permutations(q[n-3:]), product(*choices))]
        for _ in range(300):
            shuffled = [shuffled_tail(line, rng) for line in cipher]
            if shuffled != cipher:
                null = dict(packet, ciphertext=shuffled)
                if all(literal_text(null, key) is None for key in keys):
                    break
        else:
            raise AssertionError(f"No impossible suffix shuffle at {n} cards")
        for case, control in ((packet, False), (null, True)):
            prefix_count = valid_count = 0
            for key in keys:
                prefix_count += literal_text(case, key, crop=True) is not None
                expected = literal_text(case, key)
                candidate = accept(case, key)
                assert (candidate["plaintext"] if candidate else None) == expected
                valid_count += candidate is not None
            assert prefix_count > 0 and (valid_count == 0) == control
            cases.append(dict(cards=n, alphabet=a, shuffle=control, literal_keys=len(keys),
                              legal_prefix_keys=prefix_count, legal_replays=valid_count))
        transposition = list(range(n))
        transposition[:2] = [1, 0]
        odd_rows = rows[:]
        odd_rows[1] = transposition
        bad_identity = rows[:]
        bad_identity[0] = next(row for row in banks[1] if row != list(range(n)))
        for illegal in (dict(q=[q[1], *q[1:]], T=rows), dict(q=q, T=odd_rows), dict(q=q, T=bad_identity)):
            assert accept(packet, illegal) is None
            faults += 1
    clock("STAGE1", status="PASS", tiny_seed=168037, cases=cases, literal_keys=sum(r["literal_keys"] for r in cases),
          legal_replays=sum(r["legal_replays"] for r in cases), impossible_shuffles=3, rejected_illegal_keys=faults)


def anneal_spec(tag, manifest, cap, prefix=""):
    entry = manifest["inputs"][tag]
    name = f"{prefix}{tag}"
    command = (BIN, "search", WORK / f"{tag}.input", lm_models()[entry["language"]], WORK / f"{name}.native",
               cap-1, SEED)
    return name, command, cap


def progress(tag, packet, truth=None, prefix=""):
    path = WORK / f"{prefix}{tag}.native.trace"
    rows = []
    for line in path.read_text().splitlines():
        at, proposals, misses, readers, score_hits, selected_at, *key = line.split()
        sample = key_from(list(map(int, key)), packet["n"], packet["a"])
        assert key_legal(packet, sample) and forced_hits(packet, sample) == 960 - int(misses)
        row = dict(seconds=round(float(at), 6), proposals=int(proposals), violated=int(misses), reader_hits=int(readers),
                   score_leader_violated=960-int(score_hits), selected_at_s=round(float(selected_at), 6))
        if truth:
            row.update(correct_rows=sum(x == y for x, y in zip(sample["T"], truth["T"], strict=True)),
                       correct_reset_names=sum(x == y for x, y in zip(sample["q"], truth["q"], strict=True)))
        rows.append(row)
    assert all(x["violated"] >= y["violated"] for x, y in zip(rows, rows[1:]))
    return rows


def anneal_decision(tag, manifest, timing, prefix="", opened=False):
    path = WORK / f"{prefix}{tag}.native"
    if timing["returncode"] != 0 or timing["watchdog"] is not None or not path.exists():
        return dict(status="ERROR", timing=timing, log=pin(WORK / f"{prefix}{tag}.log"))
    native = read_native(path)
    packet = load_input(tag, manifest)
    truth = read(verified(manifest["answers"][tag.removesuffix("-960")])) if opened else None
    trace = progress(tag, packet, truth, prefix)
    assert native["crib_hits"] == 960 - trace[-1]["violated"]
    witness = accept(packet, native["key"])
    assert (witness is not None) == (native["reader_hits"] == 1027 and native["crib_hits"] == 960)
    if witness:
        assert witness["plaintext"] == native["text"]
    key_path = WORK / f"{prefix}{tag}.best.json"
    write(key_path, witness or native["key"])
    row = dict(status="REPLAY" if witness else "TIME_CAP", timing=timing, best_key=pin(key_path),
               native=pin(path), native_trace=pin(WORK / f"{prefix}{tag}.native.trace"),
               progress=trace, best_violated=trace[-1]["violated"], proposals=native["proposals"],
               witness_awake_s=native["found_at"] if witness else None)
    if opened and witness:
        row["grade"] = compact_grade(packet, truth, witness)
    return row


def compact_grade(packet, truth, witness):
    result = grade(packet, truth, witness, "L1249")
    for name in ("reset_edits", "move_edits"):
        result.pop(name)
    return result


def stage2(manifest):
    clock("STAGE2_START", status="RUNNING", seeds={tag: SEED for tag in PILOTS},
          cap_per_child_s=PILOT_CAP, initialization="1283 random legal key; no 1266 smoother or SAT")
    timings = dispatch([anneal_spec(tag, manifest, PILOT_CAP) for tag in PILOTS])
    # Opened answers are loaded in this process only after both workers are reaped.
    rows = {tag: anneal_decision(tag, manifest, timings[tag], opened=True) for tag in PILOTS}
    english, finnish = (rows[tag] for tag in ("pilot-en-960", "fi0-960"))
    continued = (finnish["status"] == "REPLAY" or english.get("best_violated", 960) <= 19)
    status = "PASS" if continued else "ERROR" if any(r["status"] == "ERROR" for r in rows.values()) else "STOP"
    return clock("STAGE2", status=status, continue_to_hybrid=continued and english["status"] != "REPLAY",
                 exact_english_replay=english["status"] == "REPLAY", cases=rows)


def main():
    environment(WORK / "tmp")
    interruptible()
    if not (OUT / "START.json").exists():
        write(OUT / "START.json", dict(utc=datetime.now(timezone.utc).isoformat(), start_awake=awake(),
                                       checked_disk_bytes=free_disk(), operator_awake_cap_s=14400,
                                       stage0_awake_cap_s=1800, workers=2, child_rss_cap_bytes=5*2**30))
    manifest = read(ARCHIVE)
    if not (OUT / "STAGE0.json").exists():
        stage0(manifest)
    if not (OUT / "STAGE1.json").exists():
        stage1()
    if not (OUT / "STAGE2.json").exists():
        stage2(manifest)


if __name__ == "__main__":
    main()
