"""Run and record the reset-supplied W4 split on named practice decks."""

from collections import Counter
from datetime import datetime
from importlib.metadata import version
from math import floor
import json
from random import Random
from resource import RUSAGE_CHILDREN, RUSAGE_SELF, getrusage
from shutil import disk_usage
import subprocess
import sys
from time import process_time

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from lw1780_layout import physical
from rf1913_intake import exact_bytes
from rf1913_solver import Circuit, Deadline, new_solver, opening_conflict, replay


WORK = ROOT / "generated/resetsite_1916"
OUT = ROOT / "results/resetsite_1916_20261127"
BASE = ROOT / "results/resetfirst_1913_20261127"
BRIDGE = WORK / "rs1916_deadline.dylib"
BRIDGE_SOURCE = ROOT / "scripts/cq1882_deadline.cpp"
LANE3 = ROOT.parent / "NoitaEyePuzzle-lane3/generated/wide360_1909"
FA480 = ROOT / "generated/jointmenu_1896/inputs"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PLANTS = ("FA-480", "FA-360", "FB-360")
CONTROLS = ("random-reset", "FA-360-shuffle")
AWAKE_CAP = 10800
CPU_CAP = 6000
FINAL_MARGIN = 120
TIMER_MARGIN = 1
PILOT = 60
P_CPU = 300
H_CPU = 600
RUN_CPU = 1200
RANDOM_SEED = 191302
START_UTC = "2026-11-27T10:24:41+00:00"


def receipt(label):
    return OUT / f"rs1916_{label}.json"


def start_clock():
    now = datetime.fromisoformat(utc())
    elapsed = (now - datetime.fromisoformat(START_UTC)).total_seconds()
    write(receipt("START"), dict(utc=START_UTC, start_awake=awake() - elapsed,
          clock="macOS CLOCK_UPTIME_RAW, anchored to first recorded UTC before any code",
          clock_anchor_utc=now.isoformat(), awake_limit=AWAKE_CAP, cpu_limit=CPU_CAP,
          free_disk_bytes=disk_usage(ROOT).free))


def elapsed():
    return awake() - read(receipt("START"))["start_awake"]


def checkpoint(label, **fields):
    path = receipt(label)
    if path.exists():
        raise RuntimeError(f"Preserve existing checkpoint {path.name}")
    record = dict(utc=utc(), awake_seconds=round(elapsed(), 3), **fields)
    write(path, record)
    print(label, record.get("status"), record["awake_seconds"], flush=True)
    return record


def begin(stage):
    if elapsed() >= AWAKE_CAP - FINAL_MARGIN:
        raise TimeoutError(f"Awake limit before {stage}")
    checkpoint(stage + "_START", status="RUNNING", free_disk_bytes=disk_usage(ROOT).free)


def read_verified(spec, path=None):
    return json.loads(exact_bytes(ROOT / spec["path"] if path is None else path, spec))


def input_spec(name, field):
    return read(receipt("STAGE0"))["inputs"][name][field]


def packet_for(name):
    return read_verified(input_spec("FA-360" if name == "random-reset" else name, "packet"))


def truth_for(name):
    return read_verified(input_spec(name, "truth"))


def intake():
    if not receipt("START").exists():
        start_clock()
    begin("STAGE0")
    started = process_time()
    previous_path = BASE / "rf1913_STAGE0.json"
    previous = read(previous_path)
    frozen = read(BASE / "rf1913_FREEZE.json")
    assert previous["status"] == "PASS"
    verify(frozen["intake"], previous_path)
    for spec in frozen["sources"]:
        verify(spec)
    sources = {}
    packets = {}
    truths = {}
    counts = {}
    for name in (*PLANTS, "FA-360-shuffle"):
        base = FA480 if name == "FA-480" else LANE3 / "inputs"
        stem = f"jm1896_{name}-frozen"
        if name == "FA-360-shuffle":
            stem = "jm1896_shuffle-360"
        mask_stem = "jm1896_FA-360-frozen" if name == "FA-360-shuffle" else stem
        paths = dict(packet=base / (stem + ".packet.json"), mask=base / (mask_stem + ".mask.json"))
        if name in PLANTS:
            truth_dir = FA480 if name == "FA-480" else LANE3 / "evaluator"
            paths["truth"] = truth_dir / f"jm1896_{name[:2]}.answer.json"
        specs = previous["inputs"][name]
        packet = packets[name] = read_verified(specs["packet"], paths["packet"])
        mask = read_verified(specs["mask"], paths["mask"])["mask"]
        if "truth" in paths:
            if name in ("FA-480", "FA-360"):
                truths[name] = read_verified(specs["truth"], paths["truth"])
            else:
                exact_bytes(paths["truth"], specs["truth"])
        assert tuple(map(len, packet["ciphertext"])) == tuple(map(len, packet["crib"])) == tuple(map(len, mask)) == LENGTHS
        assert all((x is not None) == (code in (1, 2))
                   for line, codes in zip(packet["crib"], mask, strict=True)
                   for x, code in zip(line, codes, strict=True))
        supplied = sum(code == 1 for line in mask for code in line)
        covered = sum(code in (1, 2) for line in mask for code in line)
        assert supplied == int(name.split("-")[1]) and covered == previous["copy_counts"][name]
        counts[name] = dict(original=supplied, effective=covered)
        sources[name] = specs

    a, b = packets["FA-360"], packets["FA-360-shuffle"]
    assert all(b[field] == value for field, value in a.items() if field != "ciphertext")
    changes = 0
    for line, shuffled, crib in zip(a["ciphertext"], b["ciphertext"], a["crib"], strict=True):
        assert Counter(line) == Counter(shuffled)
        assert all(left != right for left, right in zip(shuffled, shuffled[1:]))
        assert all(x == y or known is None for x, y, known in zip(line, shuffled, crib, strict=True))
        changes += sum(x != y for x, y in zip(line, shuffled, strict=True))
    assert changes == previous["shuffled_glyphs"]

    from rf1913_toys import encode
    rng = Random(191600)
    n, sites = a["n"], a["sites"]
    reset = rng.sample(range(n), n)
    rows = [list(range(n)) for _ in sites]
    for row in rows[1:]:
        moved = rng.sample(range(n), rng.choice((0, 2, 3, 4)))
        for dest, source in zip(moved, moved[1:] + moved[:1], strict=True):
            row[dest] = source
    words = [[rng.randrange(len(sites)) for _ in range(length)] for length in LENGTHS]
    fresh = a | dict(crib=words, ciphertext=encode(words, reset, rows, n, sites), names=[], moves=[])
    round_trip = physical(fresh, dict(q=reset, T=rows, plaintext=words), frozen_law=False)
    replays = {name: physical(packets[name], key, frozen_law=False) for name, key in truths.items()}
    for name, key in truths.items():
        assert replay(packets[name], key["q"], key["T"]) == (key["plaintext"], [])
    assert all(all(item[check] for check in ("forward", "reverse", "decoded"))
               for item in (round_trip, *replays.values()))
    return checkpoint("STAGE0", status="PASS", cpu_seconds=round(process_time() - started, 6),
                      inputs=sources, source_commitment=pin(previous_path), counts=counts,
                      known_key_round_trip=round_trip | dict(seed=191600, lengths=LENGTHS),
                      planted_key_replay=replays, shuffled_glyphs=changes,
                      historical_sources_verified=len(frozen["sources"]),
                      free_disk_bytes=disk_usage(ROOT).free)


def build_bridge():
    args = ("clang++", "-std=c++17", "-O2", "-dynamiclib", str(BRIDGE_SOURCE), "-o", str(BRIDGE))
    subprocess.run(args, check=True, timeout=60)
    return args


def freeze_oracle():
    assert read(receipt("STAGE0"))["status"] == "PASS"
    started = process_time()
    args = build_bridge()
    child = getrusage(RUSAGE_CHILDREN)
    return checkpoint("ORACLE_FREEZE", status="FROZEN", source=pin(__file__),
                      baseline=pin(BASE / "rf1913_FREEZE.json"), intake=pin(receipt("STAGE0")),
                      python=sys.version.split()[0], python_sat=version("python-sat"),
                      build=args, bridge=pin(BRIDGE),
                      cpu_seconds=round(process_time() - started + child.ru_utime + child.ru_stime, 6),
                      P=dict(plants=PLANTS, controls=CONTROLS, cpu_cap=P_CPU, pilot_cpu=PILOT,
                             gate="Run FA-480 first. Proceed past it only if its first exact replay reads.",
                             positions="All true moved sets, with shape width and sorted slot prefix fixed by SAT clauses.",
                             control_rule="No exact replay key from either control. Report a cap as unresolved.",
                             pilot_rule="Continue in the same solver. Project conflict throughput only."),
                      H=dict(case="FA-360", groups=[13, 14], cpu_cap=H_CPU,
                             frequency="Counts in planted plaintext over all nine messages, ties by row index."),
                      random_seed=RANDOM_SEED,
                      shuffle_oracle="FA-360 planted reset and moved sets, also used for random-reset moved sets.",
                      read_rule="First legal exact-replay key with at least 98% of the 1,027 planted letters. "
                                "Replay the candidate and plant independently on all nine messages.")


def support(row):
    return [p for p, source in enumerate(row) if p != source]


def fix_support(circuit, pins):
    for x, points in pins.items():
        move = circuit.moves[x]
        if move.fixed is not None:
            assert support(move.fixed) == points
            continue
        flags = [lit for shape, lit in move.shapes.items() if len(shape) == len(points)]
        circuit.f.add(*flags)
        for group, p in zip(move.slots, points):
            circuit.f.add(group[p])


def oracle_context(arm, name):
    source = name if name in PLANTS else "FA-360"
    truth = truth_for(source)
    reset = truth["q"] if name != "random-reset" else Random(RANDOM_SEED).sample(range(len(truth["q"])), len(truth["q"]))
    rows = range(len(truth["T"]))
    if arm != "P":
        counts = Counter(x for line in truth["plaintext"] for x in line)
        rank = sorted(rows, key=lambda x: (-counts[x], x))
        rows = rank[:13] if arm == "H-frequent" else rank[13:]
    return reset, {x: support(truth["T"][x]) for x in rows}


def case_info(label, status, formula, started, build, cap, candidate=None, **details):
    result = dict(status=status, solver_cpu_seconds=round(process_time() - started, 6),
                  formula=formula, build_cpu_seconds=build, case_cpu_cap=cap, **details)
    if candidate is not None:
        path = WORK / (label + ".witness.json")
        assert not path.exists()
        write(path, candidate)
        result["key"] = pin(path)
    else:
        result["key"] = None
    return result


def run_case(label, packet, reset, cap, *, pins=None, pilot=False, inference=None):
    started = process_time()
    wall_end = awake() + AWAKE_CAP - elapsed() - FINAL_MARGIN
    limit = Deadline(started + cap - TIMER_MARGIN, wall_end)
    reset_map = dict(enumerate(reset))
    conflict = opening_conflict(packet, reset_map)
    if conflict is not None:
        result = case_info(label, "KEYLESS", None, started, None, cap,
                           opening_conflict_message=conflict)
        if pilot:
            checkpoint(label + "_PILOT", **result, projected_conflicts=0, completed=True)
        return checkpoint(label + "_DECISION", **result)

    circuit = None
    installed = False
    build = None
    status, key = "CAPPED", None
    with new_solver() as solver:
        def run(seconds):
            nonlocal circuit, installed, build
            limit.cpu = started + seconds - TIMER_MARGIN
            try:
                limit.check()
                if circuit is None:
                    if inference is None:
                        circuit = Circuit(packet, reset_map, solver, limit.check)
                    else:
                        from rs1916_solver import PositionCircuit
                        circuit = PositionCircuit(packet, reset_map, solver, limit.check, inference)
                    if pins is not None:
                        fix_support(circuit, pins)
                if not installed:
                    circuit.install_crib()
                    build = round(process_time() - started, 6)
                    installed = True
                return circuit.solve((), limit.cpu, limit.wall, BRIDGE)
            except TimeoutError:
                return "CAPPED", None

        if pilot:
            status, key = run(PILOT)
            stats = circuit.statistics() if circuit is not None else None
            preview = case_info(label + "_pilot", status, stats, started, build, PILOT)
            conflicts = (stats or {}).get("sat", {}).get("conflicts", 0)
            throughput = conflicts / max(preview["solver_cpu_seconds"], .001)
            checkpoint(label + "_PILOT", **preview, completed=status != "CAPPED",
                       projected_conflicts=round(throughput * cap),
                       conflicts_per_cpu_second=round(throughput, 3))
        if status == "CAPPED":
            if pilot and circuit is None:
                with new_solver() as replacement:
                    solver = replacement
                    status, key = run(cap)
                    stats = circuit.statistics() if circuit is not None else None
            else:
                status, key = run(cap)
                stats = circuit.statistics() if circuit is not None else None
        else:
            stats = circuit.statistics()
    return checkpoint(label + "_DECISION", **case_info(label, status, stats, started, build, cap, key),
                      peak_rss_bytes=getrusage(RUSAGE_SELF).ru_maxrss)


def grade(label, name, packet, *, candidates=None):
    record = read(receipt(label + "_DECISION"))
    result = dict(status=record["status"], solver_cpu_seconds=record["solver_cpu_seconds"],
                  read=False, position_recall=None)
    key = read_verified(record["key"]) if record["key"] else None
    if name in PLANTS:
        truth = truth_for(name)
        result["plant_replay"] = physical(packet, truth, frozen_law=False)
        if candidates is not None:
            recall = [set(support(row)) <= points for row, points in zip(truth["T"], candidates, strict=True)]
            result["position_recall"] = dict(rows=sum(recall), total=len(recall), per_row=recall,
                sites=sum(len(set(support(row)) & points) for row, points in zip(truth["T"], candidates, strict=True)),
                true_sites=sum(len(support(row)) for row in truth["T"]))
        if key is not None:
            certificate = physical(packet, key, frozen_law=False)
            differences = [[m, t] for m, (found, planted) in enumerate(zip(key["plaintext"], truth["plaintext"], strict=True))
                           for t, (x, y) in enumerate(zip(found, planted, strict=True)) if x != y]
            correct = certificate["letters"] - len(differences)
            reads = 100 * correct >= 98 * certificate["letters"]
            result.update(status="READ" if reads else "EXACT_REPLAY_LOW_ACCURACY", read=reads,
                          correct_letters=correct, certified_residual_positions=differences,
                          exact_replay=certificate)
    elif key is not None:
        result.update(status="CONTROL_KEY", exact_replay=physical(packet, key, frozen_law=False))
    return checkpoint(label + "_GRADE", case=name, **result)


def oracle_case(arm, name):
    if elapsed() >= AWAKE_CAP - FINAL_MARGIN:
        raise TimeoutError(f"Awake limit before {arm} {name}")
    label = f"{arm}_{name}"
    packet = packet_for(name)
    reset, pins = oracle_context(arm, name)
    checkpoint(label + "_INPUT", status="PREPARED", case=name, arm=arm, pinned_rows=list(pins),
               pinned_position_sizes=[len(pins[x]) for x in pins], reset_supplied=True,
               position_oracle=True)
    run_case(label, packet, reset, P_CPU if arm == "P" else H_CPU, pins=pins, pilot=arm == "P")
    candidates = [set(pins.get(x, range(packet["n"]))) for x in range(packet["a"])]
    return grade(label, name, packet, candidates=candidates)


def oracle():
    freeze = read(receipt("ORACLE_FREEZE"))
    for name in ("source", "baseline", "intake", "bridge"):
        verify(freeze[name])
    begin("STAGE1")
    started = process_time()
    cases = {"P_FA-480": oracle_case("P", "FA-480")}
    if cases["P_FA-480"]["read"]:
        for name in (*PLANTS[1:], *CONTROLS):
            cases["P_" + name] = oracle_case("P", name)
        for arm in ("H-frequent", "H-rare"):
            cases[arm + "_FA-360"] = oracle_case(arm, "FA-360")
    open_next = cases["P_FA-480"]["read"]
    return checkpoint("STAGE1", status="COMPLETE" if open_next else "STOP",
                      stage2_authorized=open_next, cases=cases,
                      solver_cpu_seconds=round(sum(x["solver_cpu_seconds"] for x in cases.values()), 6),
                      cpu_seconds=round(process_time() - started, 6),
                      reason=None if open_next else "FA-480 position-oracle positive control did not read")


if __name__ == "__main__":
    environment(WORK / "tmp")
    commands = dict(intake=intake, freeze_oracle=freeze_oracle, oracle=oracle)
    commands[sys.argv[1]]()
