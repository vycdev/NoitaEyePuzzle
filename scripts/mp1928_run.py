"""Run frozen moved-set pool trials on opened synthetic card puzzles."""
from collections import Counter
from itertools import permutations, product
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from time import sleep

from dw1923_run import brute, encode_toy, projected_key
from ls1925_run import audit_nogoods, expanded
from mp1928_intake import (
    CASES, CONTROLS, DECK, LEARN, ROOT, SEALED, WORK, audit, awake, begin, checkpoint,
    environment, pin, read, read_spec, receipt, support, verify, write,
)

SOURCE = WORK / "mp1928-v1.cpp"
BINARY = WORK / "mp1928-v1"
PATCH = ROOT / "scripts/mp1928_search.patch"
RULE = WORK / "mp1928-v1.rule.json"
BUILD = ("clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror")
PILOT_CPU = 300
PANEL_CPU = 1200
RELEASE_ROUNDS = 4
RELEASE_PER_ROUND = 4
FREE_LIMIT = 10
RULE_CONTENT = dict(
    version="mp1928-v1",
    domain="Full step 1896 union projected to distinct moved sets plus identity. "
           "Sets are ordered by size then lexicographically. Every legal W4 rearrangement is allowed.",
    supply="Starting deck withheld and ordered reader sites supplied. Use packet crib and fixed identity row.",
    trigger="Only exact keylessness in the current domain. Discard learned clauses after expanding pools.",
    core="Use learned nonempty clauses containing moved-set choices only, with at least one pooled row. "
         "Choose fewest distinct rows, then lexicographically smallest ordered vector of (known crib "
         "occurrences, row ID). Release still-pooled rows in that order.",
    max_release_rounds=RELEASE_ROUNDS, max_rows_per_release=RELEASE_PER_ROUND,
    max_free_rows=FREE_LIMIT, pilot_cpu_s=PILOT_CPU, panel_cpu_s=PANEL_CPU,
    budget="A shared process CPU allowance for round 0 and all releases per case. "
           "Stop on first legal replay, cap, no eligible core or exhaustion of release limits.",
    grade="A passing read has at least 98 percent correct planted letters and exactly re-encrypts all nine. "
          "Any legal key on a shuffle fails the control.",
)


def build(deadline):
    old = read(LEARN / "ls1925_FREEZE.json")["source"]
    base = ROOT / verify(old)["path"]
    tmp = WORK / "tmp"
    source = tmp / SOURCE.name
    binary = tmp / BINARY.name
    subprocess.run(["patch", "-s", "-o", str(source), str(base), str(PATCH)], check=True,
                   timeout=max(1, deadline - awake()))
    subprocess.run([*BUILD, str(source), "-o", str(binary)], check=True,
                   timeout=max(1, deadline - awake()))
    source.replace(SOURCE)
    binary.replace(BINARY)
    write(RULE, RULE_CONTENT)


def wire(path, packet, pools):
    n, a = packet["n"], packet["a"]
    fixed = dict(packet["moves"])
    fixed.setdefault(0, list(range(n)))
    pieces = [[n, a, len(packet["ciphertext"])], packet["sites"], [-1] * n]
    for x, pool in enumerate(pools):
        if x in fixed:
            assert pool is None or support(fixed[x]) in pool
            pieces.append([1, *fixed[x]])
        elif pool is None:
            pieces.append([-1])
        else:
            assert pool
            pieces.append([2, len(pool), *(v for item in pool for v in (len(item), *item))])
    for observed, cipher in zip(packet["crib"], packet["ciphertext"], strict=True):
        pieces.append([len(cipher)])
        pieces.extend([-1 if x is None else x, glyph] for x, glyph in zip(observed, cipher, strict=True))
    path.write_text("".join(" ".join(map(str, part)) + "\n" for part in pieces))


def launch(label, packet, pools, cap, deadline, *, exhaustive=False):
    folder = WORK / "runs" / label
    folder.mkdir(parents=True)
    input_path, keys, stats, pilot, log = [folder / f for f in
        ("puzzle.txt", "keys.jsonl", "stats.json", "unused-pilot.json", "nogoods.jsonl")]
    wire(input_path, packet, pools)
    args = [str(BINARY), "all" if exhaustive else "first", str(input_path), str(keys), str(stats),
            repr(cap), "0", repr(deadline), str(pilot), str(log), "-1"]
    if awake() >= deadline:
        raise TimeoutError(label)
    with (folder / "native.log").open("x") as output:
        proc = subprocess.Popen(args, stdout=output, stderr=output)
    return proc, folder


def collect(proc, folder):
    if proc.returncode:
        raise subprocess.CalledProcessError(proc.returncode, proc.args)
    input_path, keys, stats, log = [folder / f for f in
        ("puzzle.txt", "keys.jsonl", "stats.json", "nogoods.jsonl")]
    result = read(stats)
    checked = [json.loads(line) for line in keys.read_text().splitlines()]
    assert len(checked) == result["keys"]
    seal = dict(native=result, wire=pin(input_path), witnesses=pin(keys), nogoods=pin(log))
    write(folder / "seal.json", seal)
    return seal, checked, log


def wait_native(job, deadline):
    proc, _ = job
    try:
        proc.wait(timeout=max(1, deadline - awake() + 3))
        return collect(*job)
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()


def choose_release(clauses, free, occurrences):
    ranks = []
    for clause in clauses:
        if not clause or any(rank != -1 for _, _, rank in clause):
            continue
        ranked = tuple(sorted({(occurrences[x], x) for x, _, _ in clause}))
        if all(x in free for _, x in ranked):
            continue
        ranks.append((len(ranked), ranked))
    if not ranks:
        return []
    return [x for _, x in min(ranks)[1] if x not in free][:min(RELEASE_PER_ROUND, FREE_LIMIT - len(free))]


def grade(packet, pool, key, truth, *, control, archived_case=None):
    evidence = audit(packet, key)
    for row, allowed in zip(key["T"], pool, strict=True):
        assert allowed is None or support(row) in allowed
    result = dict(messages_replayed=evidence["messages"], correct_letters=None,
                  starting_card_matches=None, total_letters=evidence["letters"])
    if control:
        return result | {"status": "CONTROL_KEY"}
    if truth is None:
        status = "REPLAY_UNGRADED"
        if archived_case is not None:
            from mp1928_source_audit import certify, reset_anchors
            letters, certificate = certify(archived_case, packet)
            lower = sum(x == y for left, right in zip(key["plaintext"], letters, strict=True)
                        for x, y in zip(left, right, strict=True))
            upper = lower + certificate["unknown_letters"]
            if lower * 100 >= evidence["letters"] * 98:
                status = "READ"
            elif upper * 100 < evidence["letters"] * 98:
                status = "BELOW_98"
            anchors = reset_anchors(archived_case, packet, letters)
            cards_lower = sum(key["q"][p] == glyph for p, glyph in anchors.items())
            cards_upper = cards_lower + packet["n"] - len(anchors)
            result.update(source_letter_certificate=certificate,
                          correct_letters=lower if lower == upper else None,
                          correct_letters_bounds=[lower, upper],
                          starting_card_matches=cards_lower if cards_lower == cards_upper else None,
                          starting_card_match_bounds=[cards_lower, cards_upper])
        return result | {"status": status}
    different = [[m, p] for m, (left, right) in
                 enumerate(zip(key["plaintext"], truth["plaintext"], strict=True))
                 for p, (x, y) in enumerate(zip(left, right, strict=True)) if x != y]
    correct = evidence["letters"] - len(different)
    return result | dict(status="READ" if correct * 100 >= evidence["letters"] * 98 else "BELOW_98",
                         correct_letters=correct, equivalent_differences=different,
                         starting_card_matches=sum(x == y for x, y in zip(key["q"], truth["q"], strict=True)))


def case_rounds(label, packet, menu, truth, cpu_cap, deadline, *, initial_free=(),
                may_release=True, control=False, archived_case=None):
    if awake() >= deadline:
        raise TimeoutError(label)
    free = set(initial_free)
    assert len(free) <= FREE_LIMIT and 0 not in free
    occurrences = Counter(x for line in packet["crib"] for x in line if x is not None)
    uncovered = ({i for i, row in enumerate(truth["T"]) if support(row) not in menu[i]}
                 if truth is not None else None)
    if uncovered is None and archived_case is not None:
        coverage = read(receipt("COVERAGE")) or read(receipt("STAGE0"))
        missing = coverage["exact_audits"].get(archived_case)
        if missing is not None:
            uncovered = set(missing)
    rounds = []
    spent = 0.0
    for index in range(RELEASE_ROUNDS + 1):
        pool = [None if x in free else row for x, row in enumerate(menu)]
        seal, keys, clauses = yield launch(f"{label}/round{index}", packet, pool,
                                         cpu_cap - spent, deadline)
        stats = seal["native"]
        spent += stats["solver_cpu_seconds"]
        applicable = truth if uncovered is not None and uncovered <= free else None
        learned = audit_nogoods(clauses, stats, applicable)
        round_result = dict(seal=seal, nogood_audit=learned, free_rows=sorted(free), released=[])
        rounds.append(round_result)
        if keys:
            key, = keys
            result = grade(packet, pool, key, truth, control=control, archived_case=archived_case)
            stop = "legal replay"
            break
        result = dict(status=stats["status"], messages_replayed=0,
                      correct_letters=None, starting_card_matches=None)
        if stats["status"] == "CAPPED" or spent >= cpu_cap or awake() >= deadline:
            stop = ("awake limit" if stats["cap_cause"] == "AWAKE" or awake() >= deadline
                    else "CPU budget")
            if stats["status"] != "CAPPED":
                result["status"] = "CAPPED"
            break
        assert stats["status"] == "KEYLESS"
        if not may_release or index == RELEASE_ROUNDS or len(free) == FREE_LIMIT:
            stop = "release limit"
            break
        with clauses.open() as stream:
            selected = choose_release((json.loads(line) for line in stream), free, occurrences)
        if not selected:
            stop = "no moved-set core with pooled rows"
            break
        round_result["released"] = selected
        free.update(selected)
    if uncovered is not None:
        for row in rounds:
            row["released_uncovered"] = [x for x in row["released"] if x in uncovered]
    return result | dict(cpu_seconds=round(spent, 6), budget_cpu_seconds=cpu_cap, rounds=rounds,
                         initial_free=list(initial_free), free_rows=rounds[-1]["free_rows"],
                         uncovered_rows=sorted(uncovered) if uncovered is not None else None, stop=stop)


def run_case(label, packet, menu, truth, cpu_cap, deadline, **options):
    rounds = case_rounds(label, packet, menu, truth, cpu_cap, deadline, **options)
    job = next(rounds)
    while True:
        try:
            job = rounds.send(wait_native(job, deadline))
        except StopIteration as done:
            return done.value


def toy_suite(deadline):
    rng = Random(192801)
    records = []
    for index in range(72):
        n, a = 3 + index % 3, 2 + int(index % 4 == 0 or index >= 60)
        identity = list(range(n))
        catalog = [list(row) for row in permutations(range(n))
                   if sum(x != y for x, y in enumerate(row)) <= 4]
        sets = sorted({tuple(support(row)) for row in catalog})
        planted = [identity, *[rng.choice(catalog) for _ in range(a - 1)]]
        sites, reset = rng.sample(range(n), a), rng.sample(range(n), n)
        words = [rng.choices(range(a), k=1 if index % 12 == 0 else rng.randrange(2, 7)) for _ in range(3)]
        cipher = encode_toy(reset, planted, sites, words)
        seen = [[x if rng.random() < .7 else None for x in line] for line in words]
        menu = [[[]]]
        for x in range(1, a):
            support_true = tuple(support(planted[x]))
            options = {support_true} if index % 3 != 1 else set()
            other = sorted(set(sets) - {support_true})
            options.update(rng.sample(other, rng.randrange(1, min(3, len(other)) + 1)))
            menu.append(list(map(list, sorted(options))))
        if index >= 60:
            menu[1] = None
        supplied = [-1] * n
        packet = dict(n=n, a=a, sites=sites, moves=[[0, identity]], ciphertext=cipher, crib=seen)
        candidates = product(*[([(-1, [])] if row is None else [(0, option) for option in row])
                               for row in menu[1:]])
        expected, tuples = set(), 0
        for policy in candidates:
            fits, count = brute(packet, supplied, [(1, identity), *policy])
            expected.update(fits)
            tuples += count
        job = launch(f"toys/{index:02}", packet, menu, 10, deadline, exhaustive=True)
        seal, keys, clauses = wait_native(job, deadline)
        native_stats = seal["native"]
        assert native_stats["status"] == ("ENUMERATED" if expected else "KEYLESS"), index
        observed = set()
        for key in keys:
            grade(packet, menu, key, None, control=False)
            observed.add(projected_key(key["q_partial"], key["T"], key["plaintext"]))
        assert observed == expected and len(observed) == len(keys), index
        learned = audit_nogoods(clauses, native_stats, toy_keys=expected)
        includes = all(menu[x] is None or support(row) in menu[x] for x, row in enumerate(planted))
        if includes:
            audit_nogoods(clauses, native_stats, dict(T=planted))
        records.append(dict(index=index, planted_in_pool=includes, free_rows=menu.count(None),
                            complete_tables=tuples,
                            complete_keys=len(set(expanded(expected, n))), nogood_audit=learned,
                            wire=seal["wire"], witnesses=seal["witnesses"]))
    totals = dict(toys=len(records), mixed_free_and_pooled=sum(row["free_rows"] > 0 for row in records),
                  planted_in_pool=sum(row["planted_in_pool"] for row in records),
                  keyless=sum(row["complete_keys"] == 0 for row in records),
                  ambiguous=sum(row["complete_keys"] > 1 for row in records),
                  candidate_tables=sum(row["complete_tables"] for row in records),
                  nogoods=sum(row["nogood_audit"]["clauses_checked"] for row in records))
    assert totals["keyless"] and totals["ambiguous"] and 0 < totals["planted_in_pool"] < len(records)
    assert choose_release([[[3, [0, 1], -1]], [[2, [], -1]], [[1, [], 0]], [[4, [], -1], [5, [], -1]]],
                          set(), Counter({2: 3, 3: 2})) == [3]
    assert choose_release([[[3, [], -1]]], {3}, Counter()) == []
    checkpoint("TOYS", status="PASS", seed=192801, totals=totals, cases=records)


def configure_case(case):
    entries = read(receipt("INTAKE"))["entries"]
    info = entries[case]
    base = case.removesuffix("-shuffle")
    frozen = read(receipt("FREEZE"))
    if frozen is None:
        menu = info if case in CONTROLS else read(receipt(f"MENU_{base}"))
        pool_pin = menu["pool"]
    else:
        pool_pin = frozen["pool_pins"][base]
        assert frozen["packet_pins"][case] == info["packet"]
    packet = read_spec(info["packet"])
    truth = read_spec(info["truth"]) if "truth" in info else None
    return packet, read_spec(pool_pin), truth


def stage_one():
    deadline = begin(1, 3000)
    build(deadline)
    toy_suite(deadline)
    packet, _, truth = configure_case("FA-480")
    true_pools = [[support(row)] for row in truth["T"]]
    fit = run_case("FA-480-true-pools", packet, true_pools, truth, 120, deadline, may_release=False)
    assert fit["status"] == "READ" and fit["starting_card_matches"] == 83
    assert fit["rounds"][0]["nogood_audit"]["violated_by_reference"] == 0
    checkpoint("STAGE1_CHECKS", status="PASS", true_pool_read=fit)


def freeze():
    deadline = read(receipt("STAGE1_START"))["awake_deadline"]
    if awake() >= deadline:
        raise TimeoutError("Stage 1 freeze")
    assert read(receipt("STAGE1_CHECKS"))["status"] == "PASS"
    entries = read(receipt("INTAKE"))["entries"]
    pool_pins = {case: entries[case]["pool"] for case in CONTROLS}
    pool_pins.update({case: menu["pool"] for case in CASES
                      if (menu := read(receipt(f"MENU_{case}"))) and "pool" in menu})
    history = [DECK / "dw1923_FREEZE.json", LEARN / "ls1925_FREEZE.json",
               *(SEALED / (record + ".json") for record in ("PROTOCOL", "LIFT_FINNISH", "STAGE2"))]
    protocol = read(history[2])
    for spec in protocol["method_pins"]:
        verify(spec)
    checkpoint("STAGE1", status="PASS", checks=pin(receipt("STAGE1_CHECKS")),
               pools=pool_pins)
    checkpoint("FREEZE", status="READY_TO_PUSH", source=pin(SOURCE), binary=pin(BINARY),
               patch=pin(PATCH), rule=pin(RULE), controller=pin(Path(__file__).resolve()),
               intake=pin(ROOT / "scripts/mp1928_intake.py"),
               evaluator=pin(ROOT / "scripts/mp1928_source_audit.py"),
               inherited_receipts=list(map(pin, history)),
               coverage=pin(receipt("COVERAGE") if receipt("COVERAGE").exists() else receipt("STAGE0")),
               build=[*BUILD, str(WORK / "tmp" / SOURCE.name), "-o", str(WORK / "tmp" / BINARY.name)],
               compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
               pool_pins=pool_pins, packet_pins={case: info["packet"] for case, info in entries.items()},
               stage2_selection="Fewest uncovered rows among S1-S4, ties by larger case ID. "
                                "Tight, proven bounds can establish the same ordering.",
               stage3_greenlight="Gate B reads in a pooled pilot, or an oracle read plus selection of a truly uncovered row.")


def ensure_pushed():
    from se1731_panel import confirm_pushed
    pushed = confirm_pushed(receipt("FREEZE"))
    frozen = read(receipt("FREEZE"))
    for name in ("source", "binary", "patch", "rule", "controller", "intake", "evaluator", "coverage"):
        verify(frozen[name])
    for spec in (*frozen["pool_pins"].values(), *frozen["packet_pins"].values(), *frozen["inherited_receipts"]):
        verify(spec)
    assert read_spec(frozen["rule"]) == RULE_CONTENT
    return pushed


def stage_two():
    pushed = ensure_pushed()
    deadline = begin(2, 1800)
    fa = run_case("pilot-FA-480", *configure_case("FA-480"), PILOT_CPU, deadline)
    checkpoint("PILOT_FA", status=fa["status"], trial=fa)
    audit = read(receipt("COVERAGE")) or read(receipt("STAGE0"))
    s_case = audit.get("lowest_uncovered_case")
    s_trial = oracle = None
    oracle_blocker = None
    could_name_uncovered = None
    if s_case:
        data = configure_case(s_case)
        s_trial = run_case(f"pilot-{s_case}", *data, PILOT_CPU, deadline, archived_case=s_case)
        checkpoint("PILOT_S", status=s_trial["status"], case=s_case, trial=s_trial)
        uncovered = audit["exact_audits"].get(s_case)
        released = {x for row in s_trial["rounds"] for x in row["released"]}
        could_name_uncovered = bool(released & set(
            uncovered if uncovered is not None else
            read(receipt("INTAKE"))["entries"][s_case]["exact_move_missing_from_verified_opened_receipt"]))
        if uncovered is not None:
            oracle = run_case(f"oracle-{s_case}", *data, PILOT_CPU, deadline,
                              initial_free=uncovered, may_release=False, archived_case=s_case)
        else:
            oracle_blocker = ("The original vault is unreadable, and replay of the menu leaves "
                              "at least one uncovered row undecided.")
    opened = (fa["status"] == "READ" or
              (s_trial is not None and (s_trial["status"] == "READ" or
               (oracle is not None and oracle["status"] == "READ" and could_name_uncovered))))
    unresolved = (s_trial is None or s_trial["status"] == "REPLAY_UNGRADED" or
                  (could_name_uncovered and (oracle is None or oracle["status"] == "REPLAY_UNGRADED")))
    checkpoint("STAGE2", status="GATE_B_PASS" if opened else "GATE_B_UNRESOLVED" if unresolved else "GATE_B_FAIL",
               freeze_commit=pushed, fa=fa, s_case=s_case, s_pilot=s_trial, s_oracle=oracle,
               oracle_blocker=oracle_blocker, could_name_uncovered=could_name_uncovered,
               missing_s_pilot_reason=None if s_case else audit["case_selection_blocker"])


def stage_three():
    pushed = ensure_pushed()
    deadline = begin(3, 3600)
    assert read(receipt("STAGE2"))["status"] == "GATE_B_PASS"
    todo = [case for pair in zip(CASES, (f"{case}-shuffle" for case in CASES)) for case in pair]
    todo.append("FB-480")
    jobs = {}
    try:
        while todo or jobs:
            while todo and len(jobs) < 2 and awake() < deadline:
                case = todo.pop(0)
                menu = receipt(f"MENU_{case.removesuffix('-shuffle')}")
                if case != "FB-480" and (read(menu) or {}).get("status") != "DIGEST_MATCH":
                    checkpoint(f"PANEL_{case}", status="MISSING_MENU")
                    continue
                rounds = case_rounds(f"panel-{case}", *configure_case(case), PANEL_CPU, deadline,
                                     control=case.endswith("-shuffle"),
                                     archived_case=case if case in CASES else None)
                jobs[case] = rounds, next(rounds)
            for case, (rounds, job) in list(jobs.items()):
                proc, _ = job
                if proc.poll() is None:
                    if awake() >= deadline + 3:
                        proc.kill()
                    continue
                del jobs[case]
                try:
                    jobs[case] = rounds, rounds.send(collect(*job))
                except StopIteration as done:
                    trial = done.value
                    checkpoint(f"PANEL_{case}", status=trial["status"], trial=trial)
                except subprocess.CalledProcessError as error:
                    checkpoint(f"PANEL_{case}", status="WORKER_FAILED", returncode=error.returncode)
            if awake() >= deadline and not jobs:
                break
            if jobs:
                sleep(.5)
    finally:
        for _, (proc, _) in jobs.values():
            if proc.poll() is None:
                proc.kill()
            proc.wait()
    results = {case: read(receipt(f"PANEL_{case}")) for case in
               (*CASES, "FB-480", *(f"{case}-shuffle" for case in CASES))}
    complete = all(item and "trial" in item and item["trial"]["stop"] != "awake limit"
                   for item in results.values())
    checkpoint("STAGE3", status="COMPLETE" if complete else "INCOMPLETE",
               freeze_commit=pushed, results=results)


if __name__ == "__main__":
    environment(WORK / "tmp")
    action = sys.argv[1]
    {"check": stage_one, "freeze": freeze, "pilot": stage_two, "panel": stage_three}[action]()
