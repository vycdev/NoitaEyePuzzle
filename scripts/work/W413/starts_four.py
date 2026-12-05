"""Verify every exactly-four-origin certificate through a bounded streaming relay."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from math import comb
import os
from pathlib import Path
from random import Random
from runpy import run_path
import subprocess
from time import perf_counter

D = run_path(str(Path(__file__).with_name("starts_extend.py")))
BULK, NOTE, RESULTS, WIDTHS = (D[key] for key in ("BULK", "NOTE", "RESULTS", "WIDTHS"))
carriers, check_freeze, digest, now, save = (D[key] for key in ("carriers", "check_freeze", "digest", "now", "save"))
json_payload, csv_payload, FLAGS = (D[key] for key in ("json_payload", "csv_payload", "FLAGS"))
from controls import protocol, replay
from feasibility import START_OFFSET, PERIOD, SIZE, starts

HERE = Path(__file__).resolve().parent
CAP = 900
GROUPS = comb(PERIOD - 1, 3)
VECTORS = 4**8 - 3 * 3**8 + 3 * 2**8 - 1


def build(work):
    env = dict(os.environ, TMPDIR=str(work))
    source = str(HERE / "starts_four.cpp")
    binaries = work / "four_producer", work / "four_verifier"
    for binary, mode in zip(binaries, ("PRODUCER", "VERIFIER")):
        subprocess.run(["clang++", *FLAGS, "-D" + mode, source, "-o", str(binary)], env=env, check=True)
    return binaries


def indexing_preflight():
    first = [digits for digits in product(range(4), repeat=8) if {1, 2, 3}.issubset(digits)]
    second = []
    for value in range(1 << 16):
        digits = tuple((value >> shift) & 3 for shift in range(14, -1, -2))
        if {1, 2, 3}.issubset(digits):
            second.append(digits)
    assert first == second and len(first) == VECTORS
    for kind in (0, 1, 3):
        for a in range(PERIOD):
            for b in range(PERIOD):
                for c in (0, PERIOD - 1):
                    encoded = (kind | (a << 2) | (b << 8) | (c << 14)).to_bytes(3, "little")
                    raw = int.from_bytes(encoded, "little")
                    assert (raw & 3, (raw >> 2) & 63, (raw >> 8) & 63, (raw >> 14) & 63) == (kind, a, b, c)
    return first


def generate_patterns(digits):
    cases = []
    for index in range(8):
        for attempt in range(1, 257):
            rng = Random(f"W413|four-origins|{index}|{attempt}")
            chosen = [0, *sorted(rng.sample(range(1, PERIOD), 3))]
            phases = [0, *(chosen[d] for d in rng.choice(digits))]
            chart = rng.sample(range(SIZE), SIZE)
            if index % 2:
                shifts = rng.sample(range(SIZE), PERIOD)
                mode = "distinct"
            else:
                shifts = rng.sample(range(SIZE), PERIOD // 2) * 2
                rng.shuffle(shifts)
                mode = "paired"
            wire, source = [], []
            for framed, offset in zip(protocol.LENGTHS, phases):
                glyphs, ranks = [66], []
                for i in range(framed - 1):
                    shift = shifts[(i + offset) % PERIOD]
                    allowed = [r for r in range(28)
                               if (not ranks or r != ranks[-1]) and chart[(shift + r) % SIZE] != glyphs[-1]]
                    rank = rng.choice(allowed)
                    ranks.append(rank)
                    glyphs.append(chart[(shift + rank) % SIZE])
                assert len(set(ranks)) > 1
                source.append(ranks)
                wire.append(glyphs)
            if {g for row in wire for g in row[1:]} == set(range(SIZE)):
                break
        else:
            raise TimeoutError("four-origin control proposal cap")
        assert len(set(phases)) == 4 and len(phases) == 9
        assert set(Counter(shifts).values()) == ({2} if mode == "paired" else {1})
        wheel = replay.deck_rows(shifts, chart)
        for row, original, offset in zip(wire, source, phases):
            columns = [wheel[(offset + i) % PERIOD] for i in range(len(original))]
            assert row == [66, *(bank[r] for bank, r in zip(columns, original))]
            assert original == [bank.index(glyph) for bank, glyph in zip(columns, row[1:])]
            assert all(a != b for a, b in zip(original, original[1:]))
            assert all(a != b for a, b in zip(row, row[1:]))
        cases.append({"index": index, "attempt": attempt, "mode": mode, "wire": wire, "starts": phases})
    return cases


def single_route(binary, formatter, channel, trials):
    lines = [str(len(trials))]
    for trial in trials:
        lines.extend((formatter(trial[channel]).rstrip(), " ".join(map(str, (28, *trial[2])))))
    completed = subprocess.run([str(binary), "single"], input="\n".join(lines) + "\n", text=True,
                               stdout=subprocess.PIPE, check=True)
    observed = [int(x) for x in completed.stdout.split()]
    assert len(observed) == len(trials)
    assert observed == [trial[3] for trial in trials]


def preflight(first, second, earlier_binaries):
    digits = indexing_preflight()
    controls = generate_patterns(digits)
    prior = json.loads((RESULTS / "circle.json").read_text())["eyes"]["9"]["28"]["masks"]
    trials = [(first, second, starts(mask, 9), {"one_phase": 1, "three_phases": 3}[record["0"]["reason"]])
              for mask, record in enumerate(prior)]
    trials.extend((case["wire"], case["wire"], case["starts"], 0) for case in controls)
    single_route(earlier_binaries[0], json_payload, 0, trials)
    single_route(earlier_binaries[1], csv_payload, 1, trials)
    return {"preflight_binary_origin_masks": len(prior), "fresh_four_origin_controls": len(controls),
            "controls_proposals": sum(case["attempt"] for case in controls), "groups": GROUPS,
            "vectors_per_group": len(digits), "records_encoded_in_preflight": 3 * PERIOD * PERIOD * 2}


def parse_log(path, rc):
    if rc not in (0, -13):
        raise RuntimeError(f"Four-origin certifier exit {rc}. See {path}")
    if rc != 0:
        return {"return_code": rc, "cap": True}
    header, types = path.read_text().splitlines()
    fields = dict(zip(header.split()[::2], header.split()[1::2]))
    return {"return_code": rc, "groups": int(fields["groups"]), "vectors": int(fields["vectors"]),
            "cap": bool(int(fields["cap"])), "cpu_seconds": float(fields["cpu"]),
            "record_counts": list(map(int, types.split()))}


def run_relay(binaries, inputs, work):
    start_time = perf_counter()
    log_a, log_b = work / "producer.log", work / "verifier.log"
    digest_stream, bytes_copied = sha256(), 0
    chunk_size = 512 * 1024
    with log_a.open("x") as first, log_b.open("x") as second:
        producer = [str(binaries[0]), str(inputs[0]), str(CAP)]
        verifier = [str(binaries[1]), str(inputs[1]), str(CAP)]
        with subprocess.Popen(producer, stdout=subprocess.PIPE, stderr=first) as left, \
                subprocess.Popen(verifier, stdin=subprocess.PIPE, stderr=second) as right:
            try:
                while data := left.stdout.read(chunk_size):
                    right.stdin.write(data)
                    digest_stream.update(data)
                    bytes_copied += len(data)
            except BrokenPipeError:
                pass
            finally:
                left.stdout.close()
                try:
                    right.stdin.close()
                except BrokenPipeError:
                    pass
            alpha, beta = left.wait(), right.wait()
    emitted, verified = parse_log(log_a, alpha), parse_log(log_b, beta)
    full = GROUPS * VECTORS
    assert verified.get("vectors", 0) <= full
    if not emitted["cap"] and not verified["cap"]:
        assert emitted["groups"] == verified["groups"] == GROUPS
        assert emitted["vectors"] == verified["vectors"] == full
        assert emitted["record_counts"] == verified["record_counts"]
        assert bytes_copied == 3 * full
    final = not verified["cap"] and verified["vectors"] == full and verified["record_counts"][0] == 0
    return {"producer": emitted, "verifier": verified, "groups": GROUPS, "vectors_per_group": VECTORS,
            "declared": full, "sha256": digest_stream.hexdigest(), "stream_bytes": bytes_copied,
            "fully_excluded": final, "wall_seconds": perf_counter() - start_time}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rebuild", action="store_true", help="use a separate ignored rebuild directory")
    args = parser.parse_args()
    check_freeze()
    prior = BULK / "starts_extension"
    upstream = json.loads((RESULTS / "starts_extension_freeze.json").read_text())
    old_binaries = [prior / n for n in ("starts_menu", "starts_replay")]
    assert all(digest(binpath) == upstream["binaries"][binpath.name] for binpath in old_binaries)
    work = BULK / ("starts_four_rebuild" if args.rebuild else "starts_four")
    receipts = work if args.rebuild else RESULTS
    work.mkdir(parents=True, exist_ok=True)
    binaries = build(work)
    code = [Path(__file__), *(HERE / name for name in ("starts_four.cpp", "starts_menu.cpp", "starts_replay.cpp"))]
    fixed = NOTE.read_text().split("### Follow-up K", 1)[1].split("\n## ", 1)[0].strip()
    save(receipts / "starts_four_freeze.json", {"utc": now(), "protocol": "### Follow-up K" + fixed,
         "source_sha256": {p.name: digest(p) for p in code}, "binaries_sha256": {p.name: digest(p) for p in binaries},
         "compile_flags": FLAGS, "cpu_cap": CAP, "origin_groups": GROUPS, "vectors_per_group": VECTORS,
         "prior_origin_checks_sha256": digest(RESULTS / "starts_extension_replay.json")})
    first, second, _ = carriers()
    audit = preflight(first, second, old_binaries)
    inputs = work / "panel_json.txt", work / "phase_csv.txt"
    for path, formatted in zip(inputs, (json_payload(first), csv_payload(second))):
        with path.open("x", encoding="utf-8") as file:
            file.write(formatted)
    audit["inputs_sha256"] = {p.name: digest(p) for p in inputs}
    print(audit, flush=True)
    outcome = run_relay(binaries, inputs, work)
    save(receipts / "starts_four.json", {"preflight": audit, "result": outcome})
    print(outcome, flush=True)


if __name__ == "__main__":
    main()
