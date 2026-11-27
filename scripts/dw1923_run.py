"""Reproduce the frozen synthetic W4 starting-deck feasibility ladder."""

from collections import Counter
from datetime import datetime, timezone
from itertools import permutations, product
from math import prod
import json
import os
from pathlib import Path
from random import Random
import subprocess
import sys

from cd1917_intake import ROOT, audit, awake, matched, pin, read, support, write
from cd1917_run import wire

OUT = ROOT / "results/deckwithheld_1923_20261127"
WORK = ROOT / "generated/deckwithheld_1923"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
BASE = ROOT / "results/clampdfs_1917_20261127"
MENU = ROOT / "results/menuseed_1921_20261127"
RESET = ROOT / "results/resetfirst_1913_20261127"
PATCH = ROOT / "scripts/dw1923_search.patch"
SOURCE = WORK / "dw1923_search.cpp"
BINARY = WORK / "dw1923_search"
PLANTS = ("FA-480", "FA-360", "FB-360")
PILOT_SLOTS = (83, 40, 10, 0)
SLOT_SEED = 192301
TOY_SEED = 192302
CPU_PILOT = 120
CPU_MAIN = 1200
BUILD = ("clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror")
os.environ.update(TMPDIR=str(WORK / "dw1923_tmp"), OPENBLAS_NUM_THREADS="1",
                  OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1")


def receipt(label):
    return OUT / f"dw1923_{label}.json"


def record(label, **fields):
    path = receipt(label)
    if path.exists():
        raise FileExistsError(path)
    elapsed = awake() - read(receipt("START"))["awake_origin"]
    result = dict(utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                  awake_seconds=round(elapsed, 3), **fields)
    write(path, result)
    print(label, result.get("status"), result["awake_seconds"], flush=True)
    return result


def begin(label, allowance):
    now = awake()
    start = read(receipt("START"))["awake_origin"]
    deadline = min(now + allowance, start + 10800 - 120)
    if label == "STAGE0":
        deadline = min(deadline, start + allowance)
    if now >= deadline:
        raise TimeoutError(label)
    record(label + "_START", status="RUNNING", awake_deadline=deadline)
    return deadline


def verified(spec, path=None):
    path = path or ROOT / spec["path"]
    measured = pin(path)
    for field in ("sha256", "bytes"):
        if measured[field] != spec[field]:
            raise ValueError(f"Digest or size mismatch: {path}")
    return path


def archives():
    cd = read(BASE / "cd1917_STAGE0.json")["inputs"]
    old = read(RESET / "rf1913_STAGE0.json")["inputs"]
    sources = {}
    for case in PLANTS:
        sources[case] = {}
        for field in ("packet", "mask", "truth"):
            assert cd[case][field] == old[case][field]
            spec = cd[case][field]
            if case == "FA-480":
                path = LANE2 / spec["path"]
                assert path.parent == LANE2 / "generated/jointmenu_1896/inputs"
            else:
                path = Path(spec["path"])
                filename = (f"jm1896_{case}-frozen.{field}.json" if field != "truth"
                            else f"jm1896_{case[:2]}.answer.json")
                directory = "evaluator" if field == "truth" else "inputs"
                assert path == LANE3 / "generated/wide360_1909" / directory / filename
            sources[case][field] = verified(spec, path)
    spec = cd["FA-480-shuffle"]["packet"]
    path = LANE2 / "generated/clampdfs_1917/FA-480-shuffle.packet.json"
    assert LANE2 / spec["path"] == path
    sources["FA-480-shuffle"] = {"packet": verified(spec, path)}
    return sources


def materials():
    data = {}
    for case, fields in archives().items():
        data[case] = {}
        for field, path in fields.items():
            # Keep exact bytes as local replay inputs, independent of other lanes.
            local = WORK / f"dw1923_{case}_{field}.json"
            if not local.exists():
                local.write_bytes(path.read_bytes())
            verified(pin(path), local)
            data[case][field] = read(local)
    return data


def named(case, field):
    return read(WORK / f"dw1923_{case}_{field}.json")


def policies(packet, planted, selected):
    return [(0, support(planted["T"][x])) if x in selected else (-1, [])
            for x in range(packet["a"])]


def frequency(case, packet):
    counts = Counter(x for line in packet["crib"] for x in line if x is not None)
    order = sorted(range(1, packet["a"]), key=lambda x: (-counts[x], x))
    if case.endswith("-360"):
        prior = read(MENU / f"ms1921_{case}-20_DECISION.json")
        assert sorted(order[:20]) == prior["supplied_rows"]
    return order


def run_native(label, packet, reset, policy, cap, deadline, *, engine=BINARY,
               all_keys=False, frozen_input=False, solver_receipt=True):
    directory = WORK / f"dw1923_{label}"
    directory.mkdir(exist_ok=frozen_input)
    puzzle, keys, stats, pilot = (directory / name for name in
                                ("puzzle.txt", "keys.jsonl", "search.json", "pilot.json"))
    if frozen_input:
        assert puzzle.is_file()
    else:
        wire(puzzle, packet, reset, policy)
    assert not keys.exists() and not stats.exists()
    timeout = deadline - awake()
    if timeout <= 0:
        raise TimeoutError(label)
    command = [str(engine), "all" if all_keys else "first", str(puzzle), str(keys), str(stats),
               str(cap), "0", repr(deadline), str(pilot)]
    with (directory / "native.log").open("x") as log:
        subprocess.run(command, cwd=ROOT, stdout=log, stderr=log, check=True,
                       timeout=timeout + 2)
    native = read(stats)
    seal = dict(native=native, wire=pin(puzzle), witnesses=pin(keys), cpu_cap_seconds=cap)
    if solver_receipt:
        record(label + "_DECISION", status=native["status"], **seal)
    witnesses = [json.loads(line) for line in keys.read_text().splitlines()]
    assert native["keys"] == len(witnesses)
    return seal, witnesses


def score(packet, originals, seal, witnesses, supplied, policy, *, control=False):
    native = seal["native"]
    result = dict(status=native["status"], correct_letters=None, messages_replayed=0,
                  cpu_seconds=native["solver_cpu_seconds"], arc_trials=native["nodes"],
                  supplied_slots=sum(g >= 0 for g in supplied),
                  bound_slots=native.get("witness_bound_slots"),
                  unbound_slots=native.get("witness_unbound_slots"),
                  peak_bound_slots=native.get("peak_bound_slots"), equivalent_differences=None)
    if result["peak_bound_slots"] is not None:
        result["unbound_at_peak"] = packet["n"] - result["peak_bound_slots"]
    if not witnesses:
        assert native["status"] in ("KEYLESS", "CAPPED")
        return result
    key, = witnesses
    assert native["status"] == "KEY"
    assert all(found == given for found, given in zip(key["q"], supplied, strict=True) if given >= 0)
    assert all(mode == -1 or (support(key["T"][x]) == values if mode == 0 else key["T"][x] == values)
               for x, (mode, values) in enumerate(policy))
    replay = audit(packet, key)
    if "q_partial" in key:
        read_slots = set(replay["replay_starting_slots"])
        expected = read_slots | {p for p, g in enumerate(supplied) if g >= 0}
        assert {p for p, g in enumerate(key["q_partial"]) if g >= 0} == expected
        assert all(g == key["q"][p] for p, g in enumerate(key["q_partial"]) if g >= 0)
    result.update(messages_replayed=replay["messages"], replay_slots=replay["replay_starting_slots"])
    if control:
        result["status"] = "CONTROL_KEY"
        return result
    residual = [[b, t] for b, (actual, planted) in enumerate(zip(key["plaintext"], originals["plaintext"], strict=True))
                for t, (x, y) in enumerate(zip(actual, planted, strict=True)) if x != y]
    correct = replay["letters"] - len(residual)
    matching_read_slots = sum(key["q"][p] == originals["q"][p] for p in replay["replay_starting_slots"])
    result.update(status="READ" if correct * 100 >= 98 * replay["letters"] else "BELOW_98",
                  correct_letters=correct, total_letters=replay["letters"],
                  equivalent_differences=residual, matching_planted_read_slots=matching_read_slots)
    return result


def intake():
    deadline = begin("STAGE0", 1200)
    pinfile = BASE / "cd1917_FREEZE.json"
    freeze = read(pinfile)
    assert freeze["engine_version"] == "cd1917-v1"
    for spec in (*freeze["sources"], freeze["checks"], freeze["intake"]):
        verified(spec)
    binary = LANE2 / "generated/clampdfs_1917/cd1917_search"
    verified(freeze["binary"], binary)
    cases = materials()
    counts = {}
    for case in PLANTS:
        packet, truth, mask = (cases[case][field] for field in ("packet", "truth", "mask"))
        assert not packet.get("names")
        assert sum(code == 1 for line in mask["mask"] for code in line) == int(case[-3:])
        counts[case] = audit(packet, truth)["replay_starting_slots"]
    changes = matched(cases["FA-480"]["packet"], cases["FA-480-shuffle"]["packet"])
    assert changes == read(BASE / "cd1917_STAGE0.json")["shuffle480"]["changed"]
    results = {}
    for case, baseline, label in (
        ("FA-480", BASE / "cd1917_P_FA-480_DECISION.json", "baseline_P"),
        ("FA-360", MENU / "ms1921_FA-360-20_DECISION.json", "baseline_20"),
    ):
        packet, truth = (cases[case][field] for field in ("packet", "truth"))
        old = read(baseline)
        selected = range(packet["a"]) if case == "FA-480" else frequency(case, packet)[:20]
        policy = policies(packet, truth, selected)
        seal, keys = run_native(label, packet, truth["q"], policy, CPU_PILOT, deadline, engine=binary)
        if case == "FA-480":
            verified(old["input"], LANE2 / old["input"]["path"])
        verified(old["input"], ROOT / seal["wire"]["path"])
        verified(old.get("key") or old["witness"], ROOT / seal["witnesses"]["path"])
        grade = score(packet, truth, seal, keys, truth["q"], policy)
        assert grade["status"] == "READ" and grade["messages_replayed"] == 9
        assert grade["arc_trials"] == old["engine"]["nodes"]
        results[case] = grade
    record("STAGE0", status="PASS", baseline_freeze=pin(pinfile), cd1917_binary=pin(binary),
           plant_true_read_slots=counts, byte_identical_wires_and_witnesses=True, baseline=results,
           shuffle_changed_glyphs=changes,
           inputs={case: {field: pin(path) for field, path in fields.items()}
                   for case, fields in archives().items()})


def starting_slots(reset, slots):
    return [glyph if p in slots else -1 for p, glyph in enumerate(reset)]


def compile_engine(deadline):
    base = ROOT / "scripts/cd1917_search.cpp"
    rebuilt = WORK / "dw1923_search_rebuilt.cpp"
    if rebuilt.exists():
        rebuilt.unlink()
    with PATCH.open("rb") as delta:
        subprocess.run(["patch", "-s", "-o", str(rebuilt), str(base)], stdin=delta,
                       cwd=ROOT, check=True, timeout=min(60, deadline - awake()))
    rebuilt.replace(SOURCE)
    subprocess.run([*BUILD, str(SOURCE), "-o", str(BINARY)], cwd=ROOT, check=True,
                   timeout=min(60, deadline - awake()))


def row_catalogue(n, mode, values):
    for row in permutations(range(n)):
        if mode == 1:
            legal = list(row) == values
        else:
            changed = support(row)
            legal = changed == values if mode == 0 else len(changed) <= 4
        if legal:
            yield row


def push_map(row):
    n = len(row)
    after = [None] * n
    for destination, shifted_source in enumerate(row):
        after[(shifted_source + 1) % n] = destination
    return tuple(after)


def encode_toy(reset, rows, sites, plaintext):
    moves = [push_map(row) for row in rows]
    result = []
    for word in plaintext:
        deck = reset[:]
        glyphs = []
        for x in word:
            glyphs.append(deck[sites[x]])
            following = [None] * len(deck)
            for old, new in enumerate(moves[x]):
                following[new] = deck[old]
            deck = following
        result.append(glyphs)
    return result


def projected_key(reset, rows, words):
    return tuple(reset), tuple(map(tuple, rows)), tuple(map(tuple, words))


def brute(packet, supplied, policy):
    """Enumerate complete starting orders and rows. Compare only observed bindings."""
    n = packet["n"]
    glyphs = set(range(n)) - set(supplied)
    holes = [p for p, glyph in enumerate(supplied) if glyph < 0]
    resets = []
    for ordering in permutations(sorted(glyphs)):
        reset = supplied[:]
        for p, glyph in zip(holes, ordering, strict=True):
            reset[p] = glyph
        resets.append(reset)
    sites = {site: x for x, site in enumerate(packet["sites"])}
    options = [list(row_catalogue(n, *restriction)) for restriction in policy]
    keys = set()
    for rows in product(*options):
        moves = [push_map(row) for row in rows]
        for reset in resets:
            origins = {g: p for p, g in enumerate(reset)}
            partial = supplied[:]
            words = []
            for line, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
                deck = reset[:]
                word = []
                for glyph, given in zip(line, crib, strict=True):
                    x = sites.get(deck.index(glyph))
                    if x is None or (given is not None and given != x):
                        break
                    word.append(x)
                    partial[origins[glyph]] = glyph
                    following = [None] * n
                    for old, new in enumerate(moves[x]):
                        following[new] = deck[old]
                    deck = following
                else:
                    words.append(word)
                    continue
                break
            else:
                keys.add(projected_key(partial, rows, words))
    return keys, len(resets) * prod(map(len, options))


def toy(rng, index):
    n = 3 + index % 3
    a = 2 + int(index % 4 == 0)
    identity = list(range(n))
    sites = rng.sample(range(n), a)
    reset = rng.sample(range(n), n)
    policy = [(1, identity)]
    rows = [identity]
    catalog = list(row_catalogue(n, -1, []))
    for x in range(1, a):
        move = list(rng.choice(catalog))
        rows.append(move)
        if (index + x) % 4 == 0:
            policy.append((1, move))
        elif a == 3 or (index + x) % 3:
            policy.append((0, support(move)))
        else:
            policy.append((-1, []))
    first = rng.randrange(a)
    words = [[first], [first]] if index % 8 == 0 else [
        [first, *rng.choices(range(a), k=rng.randrange(2, 6))],
        rng.choices(range(a), k=rng.randrange(1, 5)),
        [first, *rng.choices(range(a), k=3)],
    ]
    if index % 8 == 1:
        # Equal known prefixes and letters cannot emit different final glyphs.
        words[1] = words[0][:]
    ciphertext = encode_toy(reset, rows, sites, words)
    crib = [[x if rng.random() < 0.58 else None for x in word] for word in words]
    if index % 8 in (1, 2):
        b = 1 if index % 8 == 1 else 2
        ciphertext[b][-1] = (ciphertext[b][-1] + 1) % n
        if index % 8 == 1:
            crib[0], crib[b] = words[0][:], words[b][:]
    k = (0, 0, n // 2, n - 1, n)[index % 5]
    supplied = starting_slots(reset, rng.sample(range(n), k))
    packet = dict(n=n, a=a, sites=sites, moves=[[0, identity]], ciphertext=ciphertext, crib=crib)
    return packet, supplied, policy


def finite_checks(deadline):
    rng = Random(TOY_SEED)
    results = []
    for index in range(48):
        packet, reset, policy = toy(rng, index)
        expected, trials = brute(packet, reset, policy)
        label = f"toy_{index:02d}"
        seal, witnesses = run_native(label, packet, reset, policy, 5, deadline, all_keys=True,
                                     solver_receipt=False)
        assert seal["native"]["status"] == ("ENUMERATED" if expected else "KEYLESS"), label
        found = set()
        for witness in witnesses:
            replay = audit(packet, witness)
            bound = set(replay["replay_starting_slots"]) | {p for p, g in enumerate(reset) if g >= 0}
            assert {p for p, g in enumerate(witness["q_partial"]) if g >= 0} == bound
            assert all(g == witness["q"][p] for p, g in enumerate(witness["q_partial"]) if g >= 0)
            found.add(projected_key(witness["q_partial"], witness["T"], witness["plaintext"]))
        assert found == expected and len(witnesses) == len(found), label
        results.append(dict(case=label, trials=trials, keys=len(found),
                            has_unbound=any(-1 in q for q, _, _ in found),
                            supplied=sum(g >= 0 for g in reset), wire=seal["wire"],
                            arc_trials=seal["native"]["nodes"]))
    assert len(results) >= 30
    assert any(item["keys"] == 0 for item in results)
    assert any(item["supplied"] == 0 and item["has_unbound"] for item in results)
    return results


def check_full_size(deadline):
    packet = named("FA-480", "packet")
    truth = named("FA-480", "truth")
    policy = policies(packet, truth, range(packet["a"]))
    reset = truth["q"]
    seal, keys = run_native("full_arm_P", packet, reset, policy, CPU_PILOT, deadline)
    grade = score(packet, truth, seal, keys, reset, policy)
    original = (WORK / "dw1923_baseline_P/keys.jsonl").read_text()
    pure = dict(keys[0])
    pure.pop("q_partial")
    assert pure == json.loads(original)
    assert grade["arc_trials"] == read(receipt("STAGE0"))["baseline"]["FA-480"]["arc_trials"]
    assert grade["correct_letters"] == 1027 and grade["messages_replayed"] == 9

    first_known = next(line[0] for line in packet["crib"] if line[0] is not None)
    first = packet["sites"][first_known]
    read_slots = read(receipt("STAGE0"))["plant_true_read_slots"]["FA-480"]
    other = next(p for p in read_slots if p != first)
    wrong = reset[:]
    wrong[first], wrong[other] = wrong[other], wrong[first]
    bad_seal, bad_keys = run_native("swapped_read_slots", packet, wrong, policy, CPU_PILOT, deadline)
    bad = score(packet, truth, bad_seal, bad_keys, wrong, policy, control=True)
    assert bad["status"] == "KEYLESS" and not bad_keys
    return grade, dict(swapped_slots=[first, other], **bad)


def checks():
    deadline = read(receipt("STAGE1_START"))["awake_deadline"]
    compile_engine(deadline)
    toys = finite_checks(deadline)
    full, wrong = check_full_size(deadline)
    record("STAGE1", status="PASS", toys=toys, toy_seed=TOY_SEED,
           brute_complete_tuples=sum(item["trials"] for item in toys),
           projected_toy_keys=sum(item["keys"] for item in toys),
           keyless_toys=sum(item["keys"] == 0 for item in toys),
           partially_identified_toys=sum(item["has_unbound"] for item in toys),
           full_arm_P=full, swapped_read_slots=wrong)


def wrong_support(packet, truth):
    """Select a legal swap which would force equality at an unequal known pair."""
    row = frequency("FA-480", packet)[0]
    shifted_source = (packet["sites"][row] - 1) % packet["n"]
    for b, (crib, cipher) in enumerate(zip(packet["crib"], packet["ciphertext"], strict=True)):
        for t, x in enumerate(crib[:-1]):
            after = crib[t + 1]
            if x != row or after is None or cipher[t] == cipher[t + 1]:
                continue
            destination = packet["sites"][after]
            if destination != shifted_source:
                changed = sorted([destination, shifted_source])
                planted = support(truth["T"][row])
                assert changed != planted
                return dict(row=row, support=changed, true_support=planted, message=b,
                            clock=t, next_row=after, observed_pair=cipher[t:t+2])
    raise ValueError("No known unequal adjacency for the frequent-row control.")


def plan():
    cases = {}
    fa = named("FA-480", "packet")
    truth_fa = named("FA-480", "truth")
    wrong = wrong_support(fa, truth_fa)
    order = Random(SLOT_SEED).sample(range(fa["n"]), fa["n"])
    for slots in PILOT_SLOTS:
        cases[f"pilot_k{slots}"] = dict(case="FA-480", slots=sorted(order[:slots]),
                                       rows=list(range(fa["a"])), budget=CPU_PILOT)
    for case in PLANTS:
        packet = named(case, "packet")
        cases[f"{case}_all"] = dict(case=case, slots=[], rows=list(range(packet["a"])),
                                    budget=CPU_MAIN)
    for case in PLANTS[1:]:
        packet = named(case, "packet")
        cases[f"{case}_20"] = dict(case=case, slots=[], rows=frequency(case, packet)[:20],
                                   budget=CPU_MAIN)
    for label, case in (("glyph_shuffle", "FA-480-shuffle"), ("wrong_support", "FA-480")):
        cases[label] = dict(case=case, slots=[], rows=list(range(fa["a"])),
                           budget=CPU_MAIN, control=True)
    cases["wrong_support"]["wrong_support"] = wrong
    return cases, order


def case_fields(spec):
    case = spec["case"]
    packet = named(case, "packet")
    truth = named("FA-480" if case.endswith("shuffle") else case, "truth")
    reset = starting_slots(truth["q"], spec["slots"])
    policy = policies(packet, truth, spec["rows"])
    if "wrong_support" in spec:
        wrong = spec["wrong_support"]
        policy[wrong["row"]] = (0, wrong["support"])
    return packet, truth, reset, policy


def freeze():
    if awake() >= read(receipt("STAGE1_START"))["awake_deadline"]:
        raise TimeoutError("STAGE1 freeze")
    checks_spec = pin(receipt("STAGE1"))
    assert read(receipt("STAGE1"))["status"] == "PASS"
    cases, slots = plan()
    for label, spec in cases.items():
        packet, _, reset, policy = case_fields(spec)
        directory = WORK / f"dw1923_{label}"
        directory.mkdir()
        puzzle = directory / "puzzle.txt"
        wire(puzzle, packet, reset, policy)
        spec["wire"] = pin(puzzle)
    materials = {
        case: {field: pin(WORK / f"dw1923_{case}_{field}.json") for field in fields}
        for case, fields in read(receipt("STAGE0"))["inputs"].items()
    }
    compiler = subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0]
    record("FREEZE", status="FROZEN", version="dw1923-v1", compiler=compiler,
           build=["patch -s -o " + str(SOURCE.relative_to(ROOT)) + " scripts/cd1917_search.cpp"
                  + " < scripts/dw1923_search.patch",
                  " ".join((*BUILD, str(SOURCE), "-o", str(BINARY)))],
           source=pin(SOURCE), binary=pin(BINARY), patch=pin(PATCH), driver=pin(Path(__file__).resolve()),
           inherited_sources=read(BASE / "cd1917_FREEZE.json")["sources"],
           intake=pin(receipt("STAGE0")), checks=checks_spec, local_input_materials=materials,
           slot_seed=SLOT_SEED, slot_sample_order=slots, cases=cases,
           stage2_gate="FA-480 k=40 must read at 120 solver CPU seconds; finish all four rungs.",
           stage3_gate="Only run both 20-row cases if both all-row 360 cases read.",
           control_rule="Any legal exact replay on either control fails that control. Caps remain unresolved.",
           verdict="Select first legal witness, seal, independently verify physical replay of all nine "
                   "messages, then score against the opened plant. Require at least 98% letters correct "
                   "and certify all residual differences by full exact replay under that legal key.",
           scope="Synthetic known-sites and known-support feasibility. No owner-gate credit.",
           bounds="One solver process. CLOCK_UPTIME_RAW total and process CPU case caps.")


def confirm_push():
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--",
                                      str(receipt("FREEZE").relative_to(ROOT))], cwd=ROOT, text=True).strip()
    assert commit
    origin = subprocess.check_output(["git", "rev-parse", "origin/main"], cwd=ROOT, text=True).strip()
    subprocess.run(["git", "merge-base", "--is-ancestor", commit, origin], cwd=ROOT, check=True)
    record("FREEZE_PUSHED", status="PUBLISHED", freeze_commit=commit, origin_main=origin,
           freeze=pin(receipt("FREEZE")))


def frozen_spec():
    path = receipt("FREEZE")
    published = read(receipt("FREEZE_PUSHED"))
    assert published["status"] == "PUBLISHED" and pin(path) == published["freeze"]
    frozen = read(path)
    assert frozen["version"] == "dw1923-v1"
    for field in ("source", "binary", "patch", "driver", "intake", "checks"):
        verified(frozen[field])
    for spec in frozen["inherited_sources"]:
        verified(spec)
    for fields in frozen["local_input_materials"].values():
        for spec in fields.values():
            verified(spec)
    return frozen


def run_frozen(label, frozen, deadline):
    spec = frozen["cases"][label]
    verified(spec["wire"])
    packet, truth, reset, policy = case_fields(spec)
    seal, keys = run_native(label, packet, reset, policy, spec["budget"], deadline, frozen_input=True)
    grade = score(packet, truth, seal, keys, reset, policy, control=spec.get("control", False))
    return record(label + "_GRADE", tested=label, **grade)


def pilot():
    deadline = begin("STAGE2", 1800)
    frozen = frozen_spec()
    grades = [run_frozen(f"pilot_k{k}", frozen, deadline) for k in PILOT_SLOTS]
    gate = grades[1]["status"] == "READ"
    record("STAGE2", status="GATE_OPEN" if gate else "GATE_CLOSED", cases=grades,
           gate_k40_passed=gate)


def main_panel():
    deadline = begin("STAGE3", 10800)
    pilot = read(receipt("STAGE2"))
    if not pilot["gate_k40_passed"]:
        record("STAGE3", status="GATE_CLOSED", cases=[],
               reason="The k=40 pilot did not produce a qualifying read.")
        return
    frozen = frozen_spec()
    grades = [run_frozen(f"{case}_all", frozen, deadline) for case in PLANTS]
    top20 = all(result["status"] == "READ" for result in grades[1:])
    if top20:
        grades.extend(run_frozen(f"{case}_20", frozen, deadline) for case in PLANTS[1:])
    grades.extend(run_frozen(label, frozen, deadline) for label in ("glyph_shuffle", "wrong_support"))
    record("STAGE3", status="COMPLETE", cases=grades, top20_gate_open=top20)


if __name__ == "__main__":
    commands = {"intake": intake, "checks": checks, "freeze": freeze, "push-confirm": confirm_push,
                "pilot": pilot, "main": main_panel}
    commands[sys.argv[1]]()
