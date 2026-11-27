"""Build, check, freeze, and run the bounded synthetic W4 search ladder."""

from collections import Counter
from itertools import combinations, permutations, product
import json
import os
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
from shutil import disk_usage
import subprocess
import sys
from time import process_time

from cd1917_intake import (LIMIT, OUT, PLANTS, ROOT, WORK, audit, awake, begin, checkpoint,
                          encode, load_field, pin, read, receipt, remaining, support, write)

SOURCE = ROOT / "scripts/cd1917_search.cpp"
ENGINE = WORK / "cd1917_search"
BUILD = ["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror",
         str(SOURCE.relative_to(ROOT)), "-o", str(ENGINE.relative_to(ROOT))]
CASE_CAP = {"P": 300, "D": 1200, "shuffle": 480, "random": 10}
PILOT_CPU = 60
RANDOM_SEEDS = {"FA-480": 191701, "FA-360": 191702}
READ_MIN = 1007
CPU_LIMIT = 5000


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def build():
    command = subprocess.run(BUILD, cwd=ROOT, check=True, timeout=60, capture_output=True, text=True)
    assert not command.stderr
    return subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0]


def wire(path, packet, reset, policy):
    n, a, sites = (packet[k] for k in ("n", "a", "sites"))
    fixed = dict(packet.get("moves", []))
    fixed.setdefault(0, list(range(n)))
    parts = [[n, a, len(packet["ciphertext"])], sites, reset]
    for x, (mode, values) in enumerate(policy):
        if x in fixed:
            assert (mode != 1 or values == fixed[x]) and (mode != 0 or values == support(fixed[x]))
            mode, values = 1, fixed[x]
        parts.append([mode, len(values), *values] if mode == 0 else [mode, *values])
    for letters, glyphs in zip(packet["crib"], packet["ciphertext"], strict=True):
        parts.append([len(glyphs)])
        parts.extend([-1 if letter is None else letter, glyph]
                     for letter, glyph in zip(letters, glyphs, strict=True))
    path.write_text("\n".join(" ".join(map(str, part)) for part in parts) + "\n")


def run_engine(label, packet, reset, policy, cap, *, all_keys=False, pilot=0):
    work = WORK / label
    work.mkdir(exist_ok=True)
    data = work / "puzzle.txt"
    wire(data, packet, reset, policy)
    keys, result, timing = (work / filename for filename in ("keys.jsonl", "search.json", "pilot.json"))
    assert not any(path.exists() for path in (keys, result, timing))
    hard_deadline = awake() + remaining() - 100
    args = [str(ENGINE), "all" if all_keys else "first", str(data), str(keys), str(result),
            str(cap), str(pilot), str(hard_deadline), str(timing)]
    with (work / "native.log").open("x") as log:
        subprocess.run(args, check=True, stdout=log, stderr=log, timeout=max(1, hard_deadline - awake() + 3))
    evidence = read(result)
    records = [json.loads(line) for line in keys.read_text().splitlines()]
    assert len(records) == evidence["keys"]
    return evidence, records, pin(data), (read(timing) if timing.exists() else None)


def catalogue(n):
    original = tuple(range(n))
    yield original
    for width in (2, 3, 4):
        for moved in combinations(original, width):
            for values in permutations(moved):
                if any(p == q for p, q in zip(moved, values, strict=True)):
                    continue
                move = list(original)
                for p, q in zip(moved, values, strict=True):
                    move[p] = q
                yield tuple(move)


def canonical(rows, words):
    return tuple(map(tuple, rows)), tuple(map(tuple, words))


def brute(packet, reset, menus):
    """Independent forward oracle. Move cards with inverse pushes."""
    keys = set()
    n, sites = packet["n"], packet["sites"]
    by_site = dict(zip(sites, range(len(sites))))
    inverses = [{row: tuple(row.index(p) for p in range(n)) for row in menu} for menu in menus]
    for rows in product(*menus):
        words = []
        for ciphertext, knowns in zip(packet["ciphertext"], packet["crib"], strict=True):
            deck, word = reset[:], []
            for glyph, known in zip(ciphertext, knowns, strict=True):
                x = by_site.get(deck.index(glyph))
                if x is None or (known is not None and known != x):
                    break
                word.append(x)
                new = [None] * n
                inverse = inverses[x][rows[x]]
                for source, card in enumerate(deck):
                    new[inverse[(source - 1) % n]] = card
                deck = new
            if len(word) != len(ciphertext):
                break
            words.append(word)
        if len(words) == len(packet["ciphertext"]):
            keys.add(canonical(rows, words))
    return keys


def toys():
    rng = Random(191703)
    trials = []
    for case in range(36):
        n = 6 + case % 7
        a = 3
        sites = rng.sample(range(n), a)
        reset = rng.sample(range(n), n)
        legal = list(catalogue(n))
        truth = [tuple(range(n)), rng.choice(legal), rng.choice(legal)]
        if case == 0:
            # Row 1's transposition changes neither its own read nor the
            # following read. Its first effect arrives at the third letter.
            sites, reset = [0, 2, 4], list(range(n))
            truth = [tuple(range(n)), (0, 4, 2, 3, 1, 5), tuple(range(n))]
            words = [[1, 0, 0]]
        else:
            words = [[rng.randrange(a) for _ in range(3 + case % 4)] for _ in range(2 + case % 3)]
            if case % 5 == 0:
                words[1][:2] = words[0][:2]
        ciphertext = encode(sites, reset, truth, words)
        zero = tuple(range(n))
        if case == 0:
            unchanged = encode(sites, reset, [zero]*a, words)
            assert unchanged[0][:2] == ciphertext[0][:2] and unchanged[0][2] != ciphertext[0][2]
        crib = [[x if case % 4 == 1 or rng.randrange(3) else None for x in body] for body in words]
        if case in (0, 4):
            crib[0][2] = None
        if case % 9 == 8:
            # Force a known opening to disagree with the unique clamped name.
            crib[0][0] = words[0][0]
            ciphertext[0][0] = (ciphertext[0][0] + 1) % n
        if case in (7, 14, 28):
            # An impossible late cell under pinned rows exercises exact refutation
            # after multiple genuine reads have been represented.
            crib[-1] = words[-1][:]
            ciphertext[-1][-1] = (ciphertext[-1][-1] + 1) % n
        packet = dict(n=n, a=a, sites=sites, crib=crib, ciphertext=ciphertext)
        policy = [(1, list(truth[0])), (-1, []), (1, list(truth[2]))]
        menus = [[truth[0]], legal, [truth[2]]]
        if case % 3 == 1:
            which = support(truth[1])
            policy[1] = (0, which)
            menus[1] = [row for row in legal if support(row) == which]
        if case % 7 == 0 and case != 0:
            policy[2], menus[2] = (-1, []), legal
        if case in (7, 14, 28):
            policy = [(1, list(row)) for row in truth]
            menus = [[row] for row in truth]
        expected = brute(packet, reset, menus)
        result, returned, _, _ = run_engine(f"checked-toy-{case:02}-all", packet, reset, policy, 20, all_keys=True)
        actual = {canonical(key["T"], key["plaintext"]) for key in returned}
        assert expected == actual and len(actual) == len(returned) and result["status"] != "CAPPED", case
        for key in returned:
            audit(packet, key)
        first, witness, _, _ = run_engine(f"checked-toy-{case:02}-first", packet, reset, policy, 20)
        assert first["status"] == ("KEY" if expected else "KEYLESS"), case
        if witness:
            assert canonical(witness[0]["T"], witness[0]["plaintext"]) in expected
            audit(packet, witness[0])
        trials.append(dict(id=case, cards=n, status=result["status"],
                           unknown_letters=sum(x is None for line in crib for x in line),
                           delayed_effect=case == 0, keys=len(actual), cpu_seconds=result["solver_cpu_seconds"],
                           first_cpu_seconds=first["solver_cpu_seconds"],
                           brute_key_tuples=len(menus[0]) * len(menus[1]) * len(menus[2])))
    assert sum(t["keys"] == 0 for t in trials) >= 2
    assert any(t["keys"] and t["unknown_letters"] for t in trials)
    return trials


def fixed_key_checks():
    packet = load_field("FA-480", "packet")
    truth = load_field("FA-480", "truth")
    reset, rows = truth["q"], truth["T"]
    policy = [(1, row) for row in rows]
    valid, keys, _, _ = run_engine("checked-fixed-true", packet, reset, policy, 1)
    assert valid["status"] == "KEY" and len(keys) == 1 and valid["solver_cpu_seconds"] < 1
    assert valid["awake_seconds"] < 1 and keys[0] == truth
    good = valid | {"replay": audit(packet, keys[0])}

    x = next(x for x in range(1, len(rows)) if len(support(rows[x])) == 4)
    p = support(rows[x])[0]
    wrong = [row[:] for row in rows]
    wrong[x][p] = p
    bad, keys, _, _ = run_engine("checked-fixed-wrong-arc", packet, reset, [(1, row) for row in wrong], 1)
    assert bad["status"] == "KEYLESS" and not keys
    bad.update(injected=dict(row=x, destination=p, source=p, correct_source=rows[x][p]))

    # A wrong but legal row guards against a checker that only validates the
    # row bijection. Until the first differing emission, injective readers
    # force the same decoded text. Pick that first difference at a supplied read.
    other = None
    for x in range(1, len(rows)):
        for p, q in combinations(support(rows[x]), 2):
            wrong = [row[:] for row in rows]
            wrong[x][p], wrong[x][q] = wrong[x][q], wrong[x][p]
            emissions = encode(packet["sites"], reset, wrong, truth["plaintext"])
            first_differences = [next((t for t, pair in enumerate(zip(old, new, strict=True))
                                       if pair[0] != pair[1]), None)
                                 for old, new in zip(packet["ciphertext"], emissions, strict=True)]
            if any(t is not None and packet["crib"][b][t] is not None
                   for b, t in enumerate(first_differences)):
                other = (x, p, q, wrong)
                break
        if other:
            break
    assert other
    x, p, q, wrong = other
    wrong_key, keys, _, _ = run_engine("checked-fixed-wrong-legal-row", packet, reset, [(1, row) for row in wrong], 1)
    assert wrong_key["status"] == "KEYLESS" and not keys
    wrong_key.update(swapped_destinations=[x, p, q])
    return dict(true_key=good, wrong_arc=bad, wrong_legal_row=wrong_key)


def freeze():
    begin("STAGE1_CHECKED")
    started = cpu()
    compiler = build()
    toy_results = toys()
    fixed = fixed_key_checks()
    checks = checkpoint("STAGE1", status="PASS", cpu_seconds=round(cpu() - started, 6), toys=toy_results,
                        toy_counts=dict(cases=len(toy_results), keys=sum(t["keys"] for t in toy_results),
                                        keyless=sum(t["keys"] == 0 for t in toy_results),
                                        brute_key_tuples=sum(t["brute_key_tuples"] for t in toy_results)),
                        fixed=fixed)
    assert checks["cpu_seconds"] < 70
    checkpoint("FREEZE", status="FROZEN", engine_version="cd1917-v1", build=BUILD, compiler=compiler,
               binary=pin(ENGINE), sources=[pin(path) for path in (
                   SOURCE, ROOT / "scripts/cd1917_run.py", ROOT / "scripts/cd1917_intake.py")],
               intake=pin(receipt("STAGE0")), checks=pin(receipt("STAGE1")),
               clock="Single native worker; process CPU per case; CLOCK_UPTIME_RAW total.",
               cap_seconds=CASE_CAP, pilot_seconds=PILOT_CPU, random_seeds=RANDOM_SEEDS,
               is_owner_gate=False, cpu_total=CPU_LIMIT, awake_total=LIMIT, workers=1,
               search_order="Merge shared glyph prefixes. Impose known-action routes from the reset or "
               "between known sightings of the same glyph, ordered by corridor width score, path "
               "length, reset anchoring first, and input discovery order. Then use all unique reads by "
               "clock, supplied first, and original body order. For unknown reads test rows 0 to 26. "
               "For move arcs try the stationary source first and then remaining sources by slot.",
               prune="Settle only arc cells reached by traces; check row injectivity, W4 support, "
               "anchored glyph routes and endpoint touches. Static relaxed reachability and watched "
               "routes can refute arcs early. Backjump only across choices absent from the explanation.",
               decision="Use the first legal leaf. Persist native receipt and complete witness hash "
               "before independent physical replay or grading. The known reset is disclosed in all "
               "arms except random controls; P also receives each exact changed set, not its permutation.",
               gate=f"D on FA-480 needs independent exact nine-message replay and at least {READ_MIN}/1027 "
               "planted letters. Every residual must be witnessed by the legal replay key. "
               "Run Stage 2 controls even if either plant arm caps. Open Stage 3 only on a D plant read; "
               "360 pass requires both 360 reads and both 360 controls proved keyless.",
               controls="The shuffle uses the plant reset and a 480 CPU-second cap. Caps remain "
               "unresolved. A returned exact key fails the control. The random reset is a single "
               "seeded uniform permutation with a 10 CPU-second cap, against the unshuffled plant.",
               pilot_rule="At 60 CPU s in D FA-480, snapshot throughput, linear projected nodes and "
               "max depth, continuing the identical search under the same 1200 CPU s allowance.",
               resource="Native cases are sequential. Total nominal solver allowance 4880 CPU seconds. "
               "Use no additional cases if measured aggregate CPU could breach 5000 seconds.",
               slot_receipt="Zero-based starting slots consulted across prep and search, with separate "
               "trace and preprocessing lists. Independent replay also lists witness-only starting slots.")


def prove_frozen_on_origin():
    frozen = read(receipt("FREEZE"))
    for spec in (*frozen["sources"], frozen["intake"], frozen["checks"], frozen["binary"]):
        path = ROOT / spec["path"]
        assert pin(path) == spec
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    ref = subprocess.check_output(["git", "ls-remote", "origin", "refs/heads/main"],
                                  cwd=ROOT, text=True, timeout=60).split()[0]
    known = subprocess.run(["git", "merge-base", "--is-ancestor", head, ref], cwd=ROOT,
                           capture_output=True).returncode == 0
    if not known:
        subprocess.run(["git", "fetch", "origin", "main"], cwd=ROOT, check=True, timeout=60)
        subprocess.run(["git", "merge-base", "--is-ancestor", head, "origin/main"],
                       cwd=ROOT, check=True)
    subprocess.run(["git", "diff", "--exit-code", head, "--",
                    *(spec["path"] for spec in (*frozen["sources"], frozen["intake"], frozen["checks"])),
                    receipt("FREEZE").relative_to(ROOT)], cwd=ROOT, check=True)
    return head, ref


def grade(arm, name, packet, key, result):
    if key is None:
        return dict(status="KEYLESS" if result["status"] == "KEYLESS" else "CAPPED",
                    replayed=False, correct=None)
    verification = audit(packet, key)
    if arm in ("shuffle", "random"):
        return dict(status="CONTROL_KEY", replayed=True, verification=verification, correct=None)
    truth = load_field(name, "truth")
    audit(packet, truth)
    if arm == "P":
        assert list(map(support, key["T"])) == list(map(support, truth["T"]))
    residual = [[b, t] for b, (guess, target) in enumerate(zip(key["plaintext"], truth["plaintext"], strict=True))
                for t, (left, right) in enumerate(zip(guess, target, strict=True)) if left != right]
    correct = verification["letters"] - len(residual)
    return dict(status="READ" if correct >= READ_MIN else "LEGAL_KEY_BELOW_THRESHOLD",
                correct=correct, replayed=True, verification=verification,
                certified_equivalent_differences=residual)


def run_case(arm, name, used_cpu):
    case = f"{arm}_{name}"
    cap = CASE_CAP[arm]
    assert used_cpu + cap + 2 < CPU_LIMIT
    begin(case)
    packet = load_field(name if arm != "shuffle" else f"{name}-shuffle", "packet")
    n, a = packet["n"], packet["a"]
    policy = [(-1, []) for _ in range(a)]
    if arm == "random":
        reset = Random(RANDOM_SEEDS[name]).sample(range(n), n)
    else:
        oracle = load_field(name, "truth")
        reset = oracle["q"]
        if arm == "P":
            policy = [(0, support(row)) for row in oracle["T"]]
        del oracle
    pilot = PILOT_CPU if (arm, name) == ("D", "FA-480") else 0
    result, keys, wire_spec, snapshot = run_engine(case, packet, reset, policy, cap, pilot=pilot)
    keys_path = WORK / case / "keys.jsonl"
    assert len(keys) <= 1 and result["status"] in ("CAPPED", "KEYLESS", "KEY")
    assert (result["status"] == "KEY") == bool(keys)
    if pilot:
        status = ("PROJECTED" if snapshot is not None else "ENDED_BEFORE_PILOT")
        checkpoint(f"{case}_PILOT", status=status, projection=snapshot,
                   convention="Nodes per process CPU second through the in-process snapshot; "
                   "projection is throughput only.")
    decision = checkpoint(f"{case}_DECISION", status=result["status"], engine=result, input=wire_spec,
                          key=pin(keys_path) if keys else None, cap_cpu_seconds=cap,
                          starting_slot_count=len(result["starting_slots_consulted"]),
                          granted_oracle=dict(reset=arm != "random", changed_positions=arm == "P"))
    evaluated = grade(arm, name, packet, keys[0] if keys else None, result)
    return checkpoint(f"{case}_GRADE", decision=pin(receipt(f"{case}_DECISION")),
                      solver_cpu_seconds=result["solver_cpu_seconds"], arm=arm, deck=name,
                      nodes=result["nodes"], starting_slot_count=decision["starting_slot_count"], **evaluated)


def ladder():
    frozen_head, origin = prove_frozen_on_origin()
    checkpoint("FREEZE_PUSHED", status="CONFIRMED", commit=frozen_head, origin_main=origin)
    initial_cpu = cpu()
    prefreeze_cpu = read(receipt("PREFREEZE_CORRECTION"))["prior_check_cpu_upper_bound_seconds"]
    start_cpu = read(receipt("STAGE0"))["cpu_seconds"] + read(receipt("STAGE1"))["cpu_seconds"]

    def case(arm, name):
        return run_case(arm, name, prefreeze_cpu + start_cpu + cpu() - initial_cpu)

    begin("STAGE2")
    stage2 = [case(arm, "FA-480") for arm in ("P", "D", "random", "shuffle")]
    d_read = stage2[1]["status"] == "READ"
    checkpoint("STAGE2", status="D_READ" if d_read else "D_GATE_CLOSED", cases=stage2,
               controls_clean=all(row["status"] == "KEYLESS" for row in stage2[-2:]))
    stage3 = []
    if d_read:
        begin("STAGE3")
        stage3 = [case("D", name) for name in PLANTS[1:]] + [
            case("random", "FA-360"), case("shuffle", "FA-360")]
        passed = all(row["status"] == "READ" for row in stage3[:2]) and all(
            row["status"] == "KEYLESS" for row in stage3[2:])
        checkpoint("STAGE3", status="PASS" if passed else "NOT_PASSED", cases=stage3)
    else:
        checkpoint("STAGE3", status="GATE_CLOSED", reason="D FA-480 did not produce a qualifying exact replay.")
    cases = stage2 + stage3
    result = {str(count): dict(attempts=sum(row["arm"] == "D" and row["deck"].endswith(str(count)) for row in cases),
                               reads=sum(row["arm"] == "D" and row["deck"].endswith(str(count)) and
                                         row["status"] == "READ" for row in cases))
              for count in (360, 480)}
    checkpoint("TRACKED", status="THREE_OF_FOUR_UNESTABLISHED", known_letters_for_3_of_4=None, D=result,
               per_case=[{k: row[k] for k in ("arm", "deck", "status", "solver_cpu_seconds")} for row in cases],
               scope="Opened synthetic W4 with true starting deck and sites given. Feasibility only.",
               owner_gate_credit=0)
    checkpoint("RESEARCH_CLOSE", status="COMPLETE", cpu_seconds=round(start_cpu + cpu() - initial_cpu, 6),
               cpu_upper_bound_seconds=round(prefreeze_cpu + start_cpu + cpu() - initial_cpu, 6),
               solver_cpu_seconds=round(sum(row["solver_cpu_seconds"] for row in cases), 6),
               remaining_awake_seconds=round(remaining(), 3), free_bytes=disk_usage(ROOT).free,
               workers=1, cases=len(cases))


if __name__ == "__main__":
    os.chdir(ROOT)
    os.environ.update({name: str(WORK / "tmp") for name in
                       ("TMPDIR", "TEMP", "TMP", "XDG_CACHE_HOME", "CLANG_MODULE_CACHE_PATH")})
    {"freeze": freeze, "ladder": ladder}[sys.argv[1]]()
