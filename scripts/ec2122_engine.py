"""Proof-first scheduling for the frozen Separator proof and reader engines."""

import ctypes
from functools import cache
from math import floor
from unittest.mock import patch

import sf2097_search as reader
import wp2110_engine as proof
from cp2106_engine import cpu, verify_key
from ec2122_common import BUILD, FROZEN, OUT, ROOT, SIZES, awake, check, toy
from ft1578_runtime import pin, read, task_info, verify, write

VERSION = "cs2122-v1"
SHEET_CPU = 2400
PROOF_WIDTH_CPU = 95
READER_SLICE_CPU = 480
MARGIN = 3


@cache
def mach_scale():
    ratio = (ctypes.c_uint32 * 2)()
    assert ctypes.CDLL(None).mach_timebase_info(ctypes.byref(ratio)) == 0
    return ratio[0] / ratio[1]


def measured_task(pid):
    rss, spent, threads = task_info(pid)
    return rss, None if spent is None else spent * mach_scale(), threads


def configuration(diagnosis):
    native = read(FROZEN / "PREREG.json")["builds"][:2]
    stage0 = read(OUT / "STAGE0.json")
    assert diagnosis["supply_reads"] >= 1
    assert abs(diagnosis["sampler"]["converted_sample_cpu_s"] /
               diagnosis["sampler"]["wait4_cpu_s"] - 1) < .25
    return dict(version=VERSION, cause=diagnosis["cause"], changes="Use checked proof slices first "
                "at each size. Give still-open sizes one longer visit in the frozen exact-size reader. "
                "Prioritize sizes with a satisfiable proof relaxation, then visit in increasing size.",
                accounting="Convert Darwin task ticks to nanoseconds before applying native "
                           "child cutoffs. Leave a three CPU second dispatch margin.",
                sheet_cpu_s=SHEET_CPU, proof_width_cpu_s=PROOF_WIDTH_CPU, reader_slice_cpu_s=READER_SLICE_CPU,
                proof_sizes=SIZES, reader_build=str(BUILD.relative_to(ROOT)),
                builds=native + stage0["build"]["reader"], proof_solver=native[0], proof_checker=native[1],
                acceptance="First independently replayed whole-sheet key. "
                           "For controls, require LRAT-verified UNSAT at all nine sizes.")


def proof_settings(config, deadline):
    return patch.multiple(proof, SAT=ROOT / config["proof_solver"]["path"],
                          CHECKER=ROOT / config["proof_checker"]["path"],
                          task_info=measured_task, remaining=lambda: deadline - awake() + 180)


def wrap_key(directory, case, width, witness):
    body = dict(case, width=width)
    directory.mkdir()
    given = directory / "input.json"
    cert = directory / "witnesses.json"
    write(given, body)
    write(cert, [witness])
    reader.witnessed(cert, body, width)
    return dict(input=pin(given), witness=pin(cert), key_size=width, reencrypted_bodies=len(body["ciphertext"]))


def open_order(covered):
    unproved = [int(width) for width, row in covered.items() if row["status"] == "OPEN"]
    return sorted(unproved, key=lambda width: (not covered[str(width)]["extra_anchors"], width))


def solve_packet(directory, spec, config, deadline):
    started = cpu()
    check(deadline)
    case = read(ROOT / verify(spec)["path"])
    assert case["width"] == 0 and case["n"] == 83 and all(len(crib) == 30 for crib in case["pattern"])
    cap = config["sheet_cpu_s"]
    assert config["version"] == VERSION and cap <= 7135
    stop = started + cap - MARGIN
    covered = {}
    key = None
    with proof_settings(config, deadline):
        for size in config["proof_sizes"]:
            allocation = min(config["proof_width_cpu_s"], stop - cpu())
            if allocation < 1 or awake() >= deadline:
                break
            row = proof.solve(dict(case, width=size), directory / "proof" / str(size), allocation,
                              deadline, keep=False)
            covered[str(size)] = row
            write(directory / "progress.json", dict(phase="proof", cpu_s=cpu() - started,
                                                    proofs={w: r["status"] for w, r in covered.items()}))
            if row["status"] == "WITNESS":
                witness = read(ROOT / verify(row["witness"])["path"])
                key = wrap_key(directory / "proof-key", case, size, witness)
                break
    proof_spent = cpu() - started
    order = open_order(covered)
    visits = []
    if key is None:
        with patch.multiple(reader, BUILD=ROOT / config["reader_build"],
                            time_left=lambda: deadline - awake() + reader.RESERVE,
                            task_info=measured_task):
            for index, width in enumerate(order):
                allocation = min(config["reader_slice_cpu_s"], floor(stop - cpu()))
                if allocation < 1 or awake() >= deadline:
                    break
                row = reader.solve(directory / "reader" / f"slice-{index:03}", spec, width, allocation)
                visits.append(row)
                write(directory / "progress.json", dict(phase="reader", cpu_s=cpu() - started,
                                                        order=order, visits=visits))
                if row["key_size"] is not None:
                    key = row
                    break
    total = cpu() - started
    all_proved = len(covered) == len(config["proof_sizes"]) and all(
        row["status"] == "KEYLESS" for row in covered.values())
    status = "KEY" if key else "KEYLESS" if all_proved else "OPEN"
    if total > cap:
        status, key = "CPU_OVERRUN", None
    elif awake() >= deadline:
        status, key = "STAGE_AWAKE_LIMIT", None
    result = dict(status=status, key=key, reader_order=order, visits=visits, proofs=covered,
                  cpu_s=total, reader_cpu_s=total - proof_spent, proof_cpu_s=proof_spent, cap_cpu_s=cap)
    write(directory / "result.json", result)
    return result


def toy_check(deadline, config, directory):
    """Check the proof-side terminal outcomes and the order of unresolved sizes."""
    case, known = toy(212201)
    validate = dict(case, pattern=known["plaintext"])
    assert verify_key(validate, known)
    bad = dict(case, ciphertext=[case["ciphertext"][0], case["ciphertext"][0]],
               pattern=[case["pattern"][0], [(case["pattern"][0][0] + 1) % 3, *case["pattern"][0][1:]]])
    with proof_settings(config, deadline):
        recovered = proof.solve(validate, directory / "legal", 20, deadline, keep=False)
        impossible = proof.solve(bad, directory / "clash", 20, deadline, keep=False)
    assert recovered["status"] == "WITNESS" and impossible["status"] == "KEYLESS"
    witness = read(ROOT / verify(recovered["witness"])["path"])
    assert verify_key(validate, witness) and witness["plaintext"] == known["plaintext"]
    checker = ROOT / verify(impossible["certificate"]["checker_log"])["path"]
    assert "s VERIFIED" in checker.read_text()
    assert open_order({"8": dict(status="OPEN", extra_anchors=[]),
                       "9": dict(status="KEYLESS", extra_anchors=[]),
                       "10": dict(status="OPEN", extra_anchors=[1])}) == [10, 8]
    return dict(width=3, cells=sum(map(len, known["plaintext"])), known_key_replay=True,
                witness_cpu_s=recovered["cpu_s"], clash_cpu_s=impossible["cpu_s"],
                clash_lrat_verified=True, open_order_checked=True)
