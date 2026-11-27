"""Exercise the site-hit puzzle reader, then advance the opened ladder by rung."""

from itertools import combinations, permutations
from math import ceil
from random import Random
from time import sleep
import json
import subprocess
import sys

from cd1917_intake import encode
from fm1577_common import decrypt
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from nj1775_model import bank, separated
from ra1941_model import derangement
from ra1941_practice import CASES, packet, wire, witness
from sh1950_intake import OUT, WORK, clock, seed


SOURCE = ROOT / "scripts/sh1950_v1.cpp"
BINARY = WORK / "sh1950-v1"
COMPILE = ("clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror")
RUNG = {
    "A": dict(labelled_sites=True, separator_move=True, letters=0),
    "B": dict(labelled_sites=False, separator_move=True, letters=0),
    "C": dict(labelled_sites=False, separator_move=False, letters=120),
    "D": dict(labelled_sites=False, separator_move=False, letters=0),
}
DEV = ("EN1", "FI1")
KINDS = ("plant", "W4", "L1249", "shuffle")
CAP = 600
TOYS = 32


def read_case(path, expected_pin):
    verify(expected_pin, path)
    return read(path)


def build():
    subprocess.run([*COMPILE, str(SOURCE.relative_to(ROOT)), "-o", str(BINARY)],
                   cwd=ROOT, check=True, timeout=90)


def native_paths(group, label):
    base = WORK / group / label
    base.mkdir(exist_ok=True, parents=True)
    return {name: base / filename for name, filename in (
        ("input", "input.json"), ("wire", "input.txt"),
        ("keys", "keys.jsonl"), ("receipt", "status.json"), ("progress", "progress.jsonl"),
        ("errors", "stderr.txt"),
    )}


def prepare(group, label, case, ranks):
    paths = native_paths(group, label)
    write(paths["input"], case)
    wire(paths["wire"], case, ranks)
    return paths


def call(paths, cap, deadline, limit=0):
    return [str(BINARY), *(str(paths[name]) for name in ("wire", "keys", "receipt", "progress")),
            str(cap), repr(deadline), str(limit)]


def confirm(paths, case):
    status = read(paths["receipt"])
    keys = [json.loads(row) for row in paths["keys"].read_text().splitlines()]
    assert status["saved_witnesses"] == len(keys)
    assert not status["mechanical_keys"] or keys
    for found in keys:
        assert witness(case, found) == sum(map(len, case["ciphertext"]))
    return status, keys


def exhaustive(case, first_only=False):
    """Enumerate physical keys without using trie, mask, motion, or matching code."""
    n, a, size = (case[k] for k in ("n", "a", "width"))
    positions = list(range(n))
    named = case.get("sites", [-1] * a).copy()
    row_hint = case.get("separator_row", [-1] * n)
    reset_hint = case.get("q", [-1] * n)
    if all(x < 0 for x in [*named, *row_hint, *reset_hint]):
        named[-1] = 0

    def completions(hint):
        used = {p for p in hint if p >= 0}
        partial = hint.copy()
        holes = [i for i, p in enumerate(hint) if p < 0]
        for order in permutations(p for p in positions if p not in used):
            for i, p in zip(holes, order, strict=True):
                partial[i] = p
            yield tuple(partial)

    if all(p < 0 for p in row_hint):
        moves = []
        for support in combinations(positions, size):
            for images in permutations(support):
                if any(p == x for p, x in zip(support, images, strict=True)):
                    continue
                move = positions.copy()
                for p, x in zip(support, images, strict=True):
                    move[p] = x
                moves.append(tuple(move))
    else:
        moves = [row for row in completions(row_hint)
                 if sum(i != p for i, p in enumerate(row)) == size]
    fixed_sites = {p for p in named if p >= 0}
    banks = [subset for subset in combinations(positions, a)
             if fixed_sites.issubset(subset) and separated(subset, n)]
    texts = set()
    key_count = 0
    for q in completions(reset_hint):
        for row in moves:
            normal_push = [(p - 1) % n for p in positions]
            space_push = [row.index(p) for p in normal_push]
            for subset in banks:
                choices = (named[-1],) if named[-1] >= 0 else set(subset) - fixed_sites
                readers = set(subset)
                for space in choices:
                    labels = {p: x for x, p in enumerate(named) if p >= 0}
                    labels[space] = a - 1
                    char_sites, admissible = [], True
                    for line, hints in zip(case["ciphertext"], case["crib"], strict=True):
                        positions_now = [q.index(g) for g in positions]
                        for g, clue in zip(line, hints, strict=True):
                            site = positions_now[g]
                            if site not in readers:
                                admissible = False
                                break
                            if clue is not None:
                                occupant = labels.get(site)
                                if occupant is None and clue not in labels.values():
                                    labels[site] = clue
                                elif occupant != clue:
                                    admissible = False
                                    break
                            char_sites.append(site)
                            route = space_push if site == space else normal_push
                            positions_now = [route[p] for p in positions_now]
                        if not admissible:
                            break
                    if not admissible:
                        continue
                    if first_only:
                        return 1, None
                    unbound = sorted(readers - labels.keys())
                    for spelling in permutations(sorted(set(range(a)) - set(labels.values()))):
                        table = labels | dict(zip(unbound, spelling, strict=True))
                        key_count += 1
                        texts.add(tuple(table[p] for p in char_sites))
    return key_count, len(texts)


def toy(trial):
    random_seed = seed(f"toy/{trial}")
    rng = Random(random_seed)
    n, a, width = 11 + trial % 7, 4 + trial % 3, 3 + trial % 3
    a = min(a, n // 2)
    ident = list(range(n))
    first_only = trial >= 30
    if first_only:
        n, a, width = 11, 4, 3 + trial % 2
        ident = list(range(n))
        q = ident[:]
        sites = [2, 4, 6, 0]
        support = list(range(width))
    else:
        q = rng.sample(ident, n)
        sites = list(bank("no-adjacent", rng.getrandbits(64), n=n, k=a))
        support = rng.sample(ident, width)
    move = ident.copy()
    small = derangement(rng, support)
    for p in support:
        move[p] = small[p]
    common = [rng.randrange(a) for _ in range(2)]
    words = [common + [rng.randrange(a) for _ in range(4 + i)] for i in range(3)]
    glyphs = encode(sites, q, [ident] * (a - 1) + [move], words)
    known = [[None] * len(line) for line in words]
    if not first_only:
        for i, line in enumerate(words):
            for t, letter in enumerate(line):
                if (trial % 4 != 1 and rng.randrange(7) == 0) or (trial % 4 == 0 and t < 2):
                    known[i][t] = letter
        if trial % 8 == 4:
            # An exact tied opening contradiction.
            known[0][0], known[1][0] = 0, 1
        elif trial % 8 in (2, 7):
            # A suffix perturbation whose answer is established by enumeration.
            glyphs[2][4] = rng.choice([g for g in ident if g != glyphs[2][4]])
    if first_only:
        return random_seed, packet(n, a, width, glyphs, known), first_only

    hidden_reset = set(rng.sample(ident, 5 if trial % 4 == 0 else 3 + trial % 2))
    q_hint = [g if p not in hidden_reset else -1 for p, g in enumerate(q)]
    if trial % 4 == 0:
        sites_hint, move_hint = sites, move
    elif trial % 4 == 1:
        hidden = set(rng.sample(range(a), 2))
        sites_hint = [p if x not in hidden else -1 for x, p in enumerate(sites)]
        move_hint = move
    else:
        missing_slots = set(support) | {rng.choice(list(set(ident) - set(support)))}
        move_hint = [p if i not in missing_slots else -1 for i, p in enumerate(move)]
        hidden = set(rng.sample(range(a), 1 if trial % 4 == 2 else 2))
        sites_hint = [p if x not in hidden else -1 for x, p in enumerate(sites)]
    return random_seed, packet(n, a, width, glyphs, known, sites=sites_hint, q=q_hint,
                               separator_row=move_hint), first_only


def stage1():
    deadline = read(OUT / "STAGE1_START.json")["stage_deadline"]
    clock(deadline)
    build()
    results = []
    for trial in range(TOYS):
        clock(deadline)
        random_seed, case, first_only = toy(trial)
        oracle = exhaustive(case, first_only)
        score = [[0] * case["a"]] * (case["a"] + 1)**2
        paths = prepare("toys", f"{trial:02d}", case, score)
        subprocess.run(call(paths, 45, deadline, int(first_only)), check=True, timeout=60)
        status, keys = confirm(paths, case)
        if first_only:
            assert bool(keys) == bool(oracle[0]), (trial, status)
            assert status["status"] == "KEY_LIMIT", (trial, status)
        else:
            assert status["exhausted"], (trial, status)
            assert status["exact_text_count"], (trial, status)
            assert (int(status["labelled_keys"]), int(status["distinct_texts_at_least"])) == oracle, (
                trial, oracle, status)
        results.append(dict(trial=trial, seed=random_seed, n=case["n"], a=case["a"],
                            width=case["width"], oracle_keys=oracle[0], oracle_texts=oracle[1],
                            existence_only=first_only, solver_status=status["status"],
                            canonical_mechanical_keys=status["mechanical_keys"],
                            nodes=status["nodes"], cpu_seconds=status["cpu_seconds"],
                            packet_sha256=pin(paths["input"])["sha256"]))
        write(OUT / "TOYS.json", dict(status="IN_PROGRESS", checked=len(results), toys=results))
        print(f"Toy {trial:02d}: {oracle} in {status['cpu_seconds']:.4f} CPU s", flush=True)
    assert any(x["oracle_keys"] for x in results) and any(not x["oracle_keys"] for x in results)
    write(OUT / "TOYS.json", dict(status="PASS", checked=len(results), toys=results))

    replay = {}
    intake = read(OUT / "STAGE0.json")
    ranks = read(ROOT / intake["rank_table"]["path"])
    for label in CASES:
        clock(deadline)
        info = intake["plants"][label]
        plain = read_case(WORK / f"{label}-answer.json", info["answer"])
        case = read_case(WORK / f"{label}-plant.json", info["packets"]["plant"])
        case.update({k: plain[k] for k in ("q", "sites", "separator_row")})
        case["crib"] = [[None] * len(row) for row in case["ciphertext"]]
        paths = prepare("known", label, case, ranks[label[:2].lower()])
        subprocess.run(call(paths, 45, deadline), check=True, timeout=60)
        status, keys = confirm(paths, case)
        assert status["exhausted"] and status["mechanical_keys"] == 1 and len(keys) == 1
        assert keys[0]["plaintext"] == plain["plaintext"]
        replay[label] = dict(messages=len(case["ciphertext"]), characters=sum(map(len, keys[0]["plaintext"])),
                             exact=status["exact_text_count"], status=status)
    write(OUT / "STAGE1.json", dict(status="PASS", finish=clock(deadline), toy_count=TOYS,
                                   exact_count_toys=TOYS - 2, existence_toys=2,
                                   full_key_replays=replay, binary=pin(BINARY), source=pin(SOURCE),
                                   compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
                                   build=list(COMPILE)))


def score_grade(case, answer, paths, plant):
    status, keys = confirm(paths, case)
    picked = max(keys, key=lambda k: k["language_score"]) if keys else None
    matches = None
    if plant and picked is not None:
        matches = sum(x == y for row, target in zip(picked["plaintext"], answer["plaintext"], strict=True)
                      for x, y in zip(row, target, strict=True))
    n = sum(map(len, case["ciphertext"]))
    passed = matches is not None and matches >= ceil(0.98 * n)
    return dict(cpu_cap_seconds=CAP, solver=status,
                grade="READ" if passed else status["status"], picked_correct=matches,
                read=passed, certified_differences=n - matches if passed else None,
                independently_replayed_witnesses=len(keys),
                pins={name: pin(paths[name]) for name in ("input", "wire", "keys", "receipt", "progress")})


def execute(tasks, deadline, cap):
    active = {}
    queued = list(tasks)
    try:
        while queued or active:
            while queued and len(active) < 2:
                if awake() >= deadline:
                    raise TimeoutError("stage deadline before case could launch")
                clock(deadline)
                spec = queued.pop(0)
                label, paths, _, _ = spec
                print(f"{utc()} launching {label}", flush=True)
                with paths["errors"].open("w") as errs:
                    proc = subprocess.Popen(call(paths, cap, deadline), cwd=ROOT, stderr=errs)
                active[proc] = spec
            done = [(proc, rc) for proc in active if (rc := proc.poll()) is not None]
            for proc, rc in done:
                label, paths, case, answer = active.pop(proc)
                if rc:
                    raise RuntimeError(f"{label} native exit {rc}: {paths['errors'].read_text().strip()}")
                status = read(paths["receipt"])
                print(f"{utc()} {label}: {status['status']} after {status['cpu_seconds']:.3f} CPU s, "
                      f"{status['mechanical_keys']} mechanics", flush=True)
                yield label, paths, case, answer
            if active and not done:
                sleep(1)
    finally:
        for proc in active:
            if proc.poll() is None:
                proc.terminate()
        for proc in active:
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


def stage2():
    start = clock()
    deadline = read(OUT / "START.json")["awake_deadline"] - 150
    clock(deadline)
    stage1_data = read(OUT / "STAGE1.json")
    verify(stage1_data["binary"], BINARY)
    verify(stage1_data["source"], SOURCE)
    intake = read(OUT / "STAGE0.json")
    verify(intake["rank_table"])
    ranks = read(ROOT / intake["rank_table"]["path"])
    write(OUT / "STAGE2_START.json", dict(**start, case_cpu=CAP, deadline=deadline,
        ladder=RUNG, plants=DEV, controls=KINDS[1:], workers=2,
        selection="Highest historic language trigram score, first on ties. Exact legal replay required.",
        enumeration="Exhaustive or cap for every case, including nulls. No witness-count limit.",
        grade="Both plants need 98% plus exact replay. Any legal null fails the rung."))
    rung_receipts = {}
    failed = None
    for rung, settings in RUNG.items():
        clock(deadline)
        tasks = []
        for label in DEV:
            row = intake["plants"][label]
            answer = read_case(WORK / f"{label}-answer.json", row["answer"])
            for kind in KINDS:
                case = read_case(WORK / f"{label}-{kind}.json", row["packets"][kind])
                if settings["labelled_sites"]:
                    case["sites"] = answer["sites"]
                if settings["separator_move"]:
                    case["separator_row"] = answer["separator_row"]
                if not settings["letters"]:
                    case["crib"] = [[None] * len(line) for line in case["ciphertext"]]
                actual_clues = sum(h is not None for line in case["crib"] for h in line)
                assert actual_clues == settings["letters"]
                tag = f"{label}-{kind}"
                paths = prepare(f"rung-{rung}", tag, case, ranks[label[:2].lower()])
                tasks.append((tag, paths, case, answer if kind == "plant" else None))
        tasks.sort(key=lambda spec: KINDS.index(spec[0].split("-", 1)[1]))
        grades = {}
        with_receipts = execute(tasks, deadline, CAP)
        try:
            for label, paths, case, answer in with_receipts:
                grades[label] = score_grade(case, answer, paths, answer is not None)
                write(OUT / f"RUNG_{rung}.json", dict(status="IN_PROGRESS", start=start,
                                                      settings=settings, cases=grades))
        finally:
            with_receipts.close()
        read_count = sum(grades[f"{label}-plant"]["read"] for label in DEV)
        null_keys = sum(grades[f"{label}-{kind}"]["solver"]["mechanical_keys"]
                        for label in DEV for kind in KINDS[1:])
        passed = read_count == len(DEV) and not null_keys
        receipt = dict(status="PASS" if passed else "FAIL", settings=settings, read_count=read_count,
                       null_mechanical_keys=null_keys, cases=grades, finish=clock())
        write(OUT / f"RUNG_{rung}.json", receipt)
        rung_receipts[rung] = dict(passed=passed, reads=read_count, null_keys=null_keys,
                                   receipt=pin(OUT / f"RUNG_{rung}.json"))
        if not passed:
            failed = rung
            break
    write(OUT / "STAGE2.json", dict(status="PASS" if failed is None else "STOPPED_ON_RUNG",
                                   first_failed_rung=failed, rungs=rung_receipts,
                                   finish=clock()))


def main():
    environment(WORK)
    mode = sys.argv[1]
    modes = {"validate": stage1, "ladder": stage2}
    try:
        modes[mode]()
    except Exception as error:
        write(OUT / f"{mode.upper()}_STOP.json", dict(status="STOP", utc=utc(), error=repr(error)))
        raise


if __name__ == "__main__":
    main()
