"""Frozen one-worker practice and certificate replay for Noita edge capacities."""

from collections import Counter
from datetime import UTC, datetime
from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path
import json
import shutil
import signal
import sys
import time

from ct1616_experiment import FRAMING
from ct1616_proof import canonical, digest, require
from etl1643_paths import (MAX_DEPTH, MAX_NODES, Paths, check_deadline, from_trie,
                          prune_conflict, reconstruct, solve, verify, witness)
from fm1612_filter import layout
from fm1612_practice import encode_arm, material, replay_support
from tr1611_packets import (CUTOFF, LANGUAGES, N, READERS, books, check_geometry, encrypt,
                            physical_and_decode, shuffle)

OUT = Path("results/edgetouchlimit_1643_20261122")
WORK = Path("generated/edgetouchlimit1643")
PREVIOUS = Path("results/compacttouch83_1616_20261122")
PUBLIC = PREVIOUS / "EYE_PROOF.json"
WIDTH = 4
ARMS = ("W4", "C0nd", "PURE", "SHUFFLE")
SEEDS = {"PILOT": 1643000000, "CONFIRM": 1643100000}
PAIRS = {"PILOT": 4, "CONFIRM": 8}
WINS = {"PILOT": 3, "CONFIRM": 6}
CAPS = {"PRECHECK": 100, "PILOT": 300, "CONFIRM": 650, "EYE": 180}
ARM_SOLVE = 4
CORE_SECONDS = 90
DISK_FLOOR = 6 * 2**30
HARD = 7200


def now():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def read(path):
    return json.loads(path.read_bytes())


def write(name, data):
    target = OUT / (name + ".json")
    scratch = WORK / (name + ".writing")
    body = canonical(data) + b"\n"
    require(len(body) <= 2**20, "Receipt exceeds staged blob limit")
    require(not target.exists(), f"Refusing to overwrite {target}")
    scratch.write_bytes(body)
    scratch.replace(target)


def pin(path):
    body = Path(path).read_bytes()
    return dict(path=str(path), bytes=len(body), sha256=sha256(body).hexdigest())


def stamp():
    return dict(utc=datetime.now(UTC).isoformat(),
                awake_seconds=round(now() - read(OUT / "START.json")["awake_origin_seconds"], 6),
                disk_free_bytes=shutil.disk_usage(WORK).free)


def verify_pair(paths, independent, candidate, width, check):
    outcomes = {}
    for arm, cap in (("uncapped", None), ("capped", width)):
        check()
        stop = now() + ARM_SOLVE
        result = solve(paths, cap, candidate, lambda: check_deadline(now, stop))
        if now() > stop:
            result = {"status": "UNKNOWN", "reason": "arm solve cap"}
        stable = json.loads(canonical(result))
        checks = verify(independent, cap, stable, check)
        outcomes[arm] = dict(**stable, checked=checks)
    return outcomes


def audit_physical(cipher, text, reset, pulls, readers, trie, independent, width):
    n = len(reset)
    require(sorted(reset) == list(range(n)) and len(set(readers)) == len(readers) == len(pulls),
            "Malformed reset or reader bank")
    require(all(sorted(row) == list(range(n)) and all(row[r] != reader for r in readers)
                for row, reader in zip(pulls, readers, strict=True)), "Illegal planted pull")
    require(all(a != b for row in cipher for a, b in zip(row, row[1:])), "Adjacent repeat")
    tree = layout(cipher)
    literal = replay_support(cipher, text, reset, pulls, readers, tree)
    _, inverse = physical_and_decode(cipher, text, reset, pulls, readers, trie)
    require(literal == inverse and set(literal) == set(range(1, len(trie["parents"]))),
            "Planted inverse and deck replays disagree")
    full = frozenset((e, g) for e, gs in literal.items() for g in gs)
    scoped = [list(row) for row in sorted(full & independent.literals)]
    witness(independent, scoped, width)
    peak = max(map(len, literal.values()), default=0)
    require(width is None or peak <= width, "Full planted mask exceeds its limit")
    return dict(characters=sum(map(len, text)), width=peak, total_touches=len(full),
                touch_sha256=digest(sorted(full)), scope_touches=len(scoped))


def geometry(incoming, candidate):
    degree = Counter(parent for parent, _ in incoming)
    peak = max(degree.values(), default=0)
    for edge, glyph in candidate:
        require([edge, glyph] in incoming, "Candidate incidence must name an outgoing glyph of the edge's child")
    return peak


def evaluate(cipher, n, readers, cutoff, check, plant=None):
    check()
    trie, model, candidate = from_trie(cipher, n, readers, cutoff)
    independent, incoming = reconstruct(cipher, n, readers, cutoff, trie, model)
    peak = geometry(incoming, candidate)
    outcomes = verify_pair(model, independent, candidate, WIDTH, check)
    truth = None if plant is None else audit_physical(
        cipher, *plant[:3], readers, trie, independent, plant[3])
    return dict(glyph_sha256=digest(cipher), raw_pairs=len(trie["pairs"]),
                clauses=len(model.clauses), clause_sha256=digest(model.clauses),
                variables=len(model.literals), trie_edges=len(incoming), max_outdegree=peak,
                structural_width=max(Counter(e for e, _ in candidate).values(), default=0),
                truth=truth, **outcomes), model, independent


def exhaustive(edges, glyphs, family_codes, cap, check):
    """Independent oracle enumerates all truth masks, then compares each clause family."""
    edge_sets = [frozenset(p) for size in range(1, edges + 1)
                 for p in combinations(range(1, edges + 1), size)]
    masks = [frozenset(e for e in range(1, edges + 1) if bits & (1 << (e - 1)))
             for bits in range(1 << edges)]
    families = {f: tuple(p for i, p in enumerate(edge_sets) if f & (1 << i)) for f in family_codes}
    acceptable = {f: [m for m in masks if all(m & p for p in paths)] for f, paths in families.items()}
    totals = Counter()
    for indexes in product(family_codes, repeat=glyphs):
        check()
        direct = any(all(sum(e in m for m in assignment) <= cap for e in range(1, edges + 1))
                     for assignment in product(*(acceptable[f] for f in indexes)))
        problem = Paths.build((g, p) for g, f in enumerate(indexes) for p in families[f])
        for width, expected in ((None, True), (cap, direct)):
            result = solve(problem, width)
            require(result["status"] == ("SAT" if expected else "UNSAT"), "Exhaustive truth masks disagree")
            info = verify(problem, width, json.loads(canonical(result)), check)
            totals[f"{width}:{result['status']}"] += 1
            if "proof_nodes" in info and info["proof_nodes"] > 1:
                totals["nontrivial_refutations"] += 1
    return dict(totals)


def small_physical(check):
    n, readers = 4, (0, 2)
    moves = [[p for p in permutations(range(n)) if all(p[r] != old for r in readers)] for old in readers]
    counts = Counter()
    for pulls, reset, word in product(product(*moves), (list(range(n)), list(reversed(range(n)))),
                                      product(range(len(readers)), repeat=4)):
        check()
        text = [word, (word[0], 1 - word[1], *word[2:])]
        cipher = encrypt(text, reset, pulls, readers)
        record, _, _ = evaluate(cipher, n, readers, 4, check, (text, reset, pulls, WIDTH))
        require(record["uncapped"]["status"] == record["capped"]["status"] == "SAT",
                "Width-four physical control rejected")
        counts["packets"] += 1
        counts["characters"] += record["truth"]["characters"]
        counts["checked_paths"] += record["raw_pairs"]
    require(counts["checked_paths"] > 0, "Physical control needs nonzero clauses")
    return dict(counts)


def wide_physical(check):
    reset = list(range(N))
    advance = [(e + 1) % N for e in range(N)]
    pulls = [advance[:] for _ in READERS]
    # Swap five disjoint post-advance pairs. Letter 1 sends five other reader cards
    # back to their reader sites, while its own emitted card stays outside the bank.
    for i in range(2, 7):
        reader = READERS[i]
        pulls[1][reader], pulls[1][reader - 1] = pulls[1][reader - 1], pulls[1][reader]
    text = [[i] for i in range(2, 7)] + [[1, i] for i in range(2, 7)]
    cipher = encrypt(text, reset, pulls, READERS)
    record, paths, independent = evaluate(cipher, N, READERS, CUTOFF, check, (text, reset, pulls, 10))
    require(record["truth"]["width"] == 10 and record["uncapped"]["status"] == "SAT"
            and record["capped"]["status"] == "UNSAT", "Wider physical positive control did not separate")
    best, certificate, minimal = prune_conflict(paths, WIDTH, record["capped"], 5, now,
                                               lambda p, w, r: verify(p, w, r, check))
    require(set(best.clauses) <= set(independent.clauses) and minimal and len(best.clauses) == 5,
            "Wider-move control should give five necessary paths")
    return dict(ciphertext=cipher, reset=reset, readers=list(READERS), wide_row=1, pull=pulls[1],
                synthetic_letters=text, conflict=best.clauses,
                conflict_proof=certificate, deletion_minimal=minimal, **record)


def precheck(check):
    parity = [
        exhaustive(3, 2, tuple(range(128)), 1, check),
        exhaustive(2, 5, (0, 1, 2, 4), WIDTH, check),
    ]
    # Nine glyphs need one of two edges. One more requires a third edge.
    # The independent minimum is ten versus twelve total slots, but only eight
    # of the slots serve the first nine glyphs.
    paths = Paths.build([(g, (1, 2)) for g in range(9)] + [(9, (3,))])
    results = verify_pair(paths, paths, None, WIDTH, check)
    require(results["uncapped"]["status"] == "SAT" and results["capped"]["status"] == "UNSAT",
            "Aggregate counterexample not separated")
    mins = [min(len(s) for s in ((), (1,), (2,), (3,), (1, 2), (1, 3), (2, 3), (1, 2, 3))
                if all(g != h or set(s).intersection(p) for h, p in paths.clauses)) for g in range(10)]
    require(sum(mins) == results["uncapped"]["checked"]["chosen"] == 10 and 10 <= 3 * WIDTH,
            "Aggregate oracle disagrees")
    corrupted = json.loads(canonical(results["capped"]))
    corrupted["proof"][1].pop()
    failures = []
    for label, result, cap in (
            ("missing proof branch", corrupted, WIDTH),
            ("missing positive touch", {"status": "SAT", "witness": []}, None),
            ("overfull witness", results["uncapped"], WIDTH),
            ("out-of-scope touch", {"status": "SAT", "witness": [[4, 0]]}, WIDTH)):
        try:
            verify(paths, cap, result, check)
        except ValueError:
            failures.append(label)
        else:
            raise ValueError("Verifier accepted " + label)
    return dict(tiny_parity=parity, aggregate=dict(clauses=paths.clauses, minimum=sum(mins),
                capacity=3 * WIDTH, **results), tamper_rejections=failures,
                tiny_physical=small_physical(check), wider_physical=wide_physical(check))


def boundary_check(check):
    results = {}
    for gap in (31, 32, 33):
        cipher = [list(range(gap)) + [80]]
        cipher[0][0] = 80
        record, _, _ = evaluate(cipher, N, (0,), CUTOFF, check)
        results[str(gap)] = record["raw_pairs"]
    require(results == {"31": 1, "32": 1, "33": 0}, "Incorrect cutoff at 32 edges")
    return results


def freeze():
    plan_path = PREVIOUS / "PROTOCOL.json"
    previous = read(plan_path)
    require(previous["framing"] == FRAMING, "Step 1616 framing mismatch")
    dependency_names = {
        "scripts/ct1616_experiment.py", "scripts/ct1616_proof.py",
        "scripts/fm1612_filter.py", "scripts/fm1612_practice.py",
        "scripts/tr1611_clauses.py", "scripts/tr1611_packets.py",
        "scripts/eg1279_priors.py", "scripts/eg1279_common.py", "scripts/eg1279_generator.py",
        "results/eyegeom_1279_20261110/SOURCES.json", "results/eyegeom_1279_20261110/EYE_GEOMETRY.json",
        "generated/eg1279/books/fi0.txt", "generated/eg1279/books/fi1.txt",
        "generated/eg1279/books/en0.txt", "generated/eg1279/books/en1.txt",
    }
    dependencies = [p for p in previous["code"] + previous["predecessor_inputs"] if p["path"] in dependency_names]
    require({p["path"] for p in dependencies} == dependency_names, "Missing predecessor pin")
    for entry in dependencies:
        require(pin(entry["path"]) == entry, f"Predecessor input mismatch at {entry['path']}")
    code = [pin(f"scripts/etl1643_{part}.py") for part in ("paths", "run")]
    write("FREEZE", dict(**stamp(), predecessor=pin(plan_path), dependencies=dependencies, code=code,
                         precheck=pin(OUT / "PRECHECK.json"), framing=FRAMING, width=WIDTH,
                         edge_ids="Step 1616 first-encounter child prefix IDs",
                         paths="All distinct step 1616 phase-incompatible same-glyph pair disjunctions",
                         solver="Endpoint witness first, then exact joint branching with checked coverage",
                         seeds=SEEDS, pairs_per_language=PAIRS, certified_minimum_per_language=WINS,
                         recipe="Unchanged step 1616 material, W4/C0nd/PURE arm generators, and W4 suffix shuffle",
                         seed_rule="base + 1000*language index + pair index (EN 0, FI 1)",
                         arms=ARMS, unverifiable="Stop on reconstruction or proof-check error",
                         threshold="All plant masks checked. All W4 and PURE capped and uncapped SAT. "
                         "C0nd counts only when uncapped SAT and capped UNSAT; UNKNOWN never counts. "
                         "Shuffle descriptive. No retries, replacements or sensitivity stages.",
                         public=dict(path=str(PUBLIC), field="ciphertext", after="Both synthetic gates pass",
                                     implication="Uncapped SAT and checked capped UNSAT authorize a conflict handoff",
                                     evaluation_count=1),
                         caps=dict(stages=CAPS, all_solver_and_checker_seconds=sum(CAPS.values()),
                                   per_solve_seconds=ARM_SOLVE, branch_nodes=MAX_NODES, branch_depth=MAX_DEPTH,
                                   conflict_seconds=CORE_SECONDS, hard_awake_seconds=HARD, workers=1)))


def check_frozen():
    protocol = read(OUT / "FREEZE.json")
    for entry in [protocol["predecessor"], *protocol["code"], *protocol["dependencies"], protocol["precheck"]]:
        require(pin(entry["path"]) == entry, f"Frozen input mismatch at {entry['path']}")


def panel(stage, check):
    check_frozen()
    corpora = books()
    seen = set()
    if stage == "CONFIRM":
        pilot = read(OUT / "PILOT.json")
        require(pilot["gate"], "Pilot gate is closed")
        seen.update(r["text_sha256"] for r in pilot["rows"])
    rows, counts = [], {}
    for language in LANGUAGES:
        counts[language] = {arm: Counter() for arm in ARMS}
        for index in range(PAIRS[stage]):
            check()
            source, text, reset = material(corpora, language, index, SEEDS[stage])
            text_sha = digest(text)
            require(text_sha not in seen, "Panels have shared source text")
            seen.add(text_sha)
            record = dict(**source, text_sha256=text_sha, reset_sha256=digest(reset), arms={})
            for arm in ARMS:
                if arm == "SHUFFLE":
                    cipher, attempts = shuffle(w4, source["seed"])
                    plant = None
                else:
                    cipher, pulls, attempts = encode_arm(text, reset, source["seed"], arm)
                    plant = (text, reset, pulls, {"W4": WIDTH, "PURE": 0, "C0nd": None}[arm])
                if arm == "W4":
                    w4 = cipher
                outcome, _, _ = evaluate(cipher, N, READERS, CUTOFF, check, plant)
                if arm == "PURE":
                    require(outcome["truth"]["width"] == outcome["raw_pairs"] == 0, "Pure-advance control failed")
                outcome["generator_attempts"] = attempts
                record["arms"][arm] = outcome
                counts[language][arm][outcome["uncapped"]["status"] + "/" + outcome["capped"]["status"]] += 1
            rows.append(record)
    gate = all(v["W4"]["SAT/SAT"] == v["PURE"]["SAT/SAT"] == PAIRS[stage]
               and v["C0nd"]["SAT/UNSAT"] >= WINS[stage] for v in counts.values())
    return dict(gate=gate, pairs=len(rows), packets=len(ARMS) * len(rows), counts=counts, rows=rows)


def eye(check):
    check_frozen()
    require(all(read(OUT / f"{phase}.json")["gate"] for phase in ("PILOT", "CONFIRM")),
            "Public gate is closed")
    write("EYE_ATTEMPT", dict(**stamp(), input=str(PUBLIC)))
    framed = read(PUBLIC)
    cipher = framed["ciphertext"]
    require(framed["framing"] == FRAMING and digest(cipher) == framed["ciphertext_sha256"],
            "Framed predecessor glyphs disagree")
    check_geometry(cipher)
    result, paths, independent = evaluate(cipher, N, READERS, CUTOFF, check)
    if result["uncapped"]["status"] == "SAT" and result["capped"]["status"] == "UNSAT":
        best, certificate, minimal = prune_conflict(paths, WIDTH, result["capped"], CORE_SECONDS, now,
                                                   lambda p, w, r: verify(p, w, r, check))
        require(set(best.clauses) <= set(independent.clauses), "Conflict uses an unsupported path")
        verify(Paths.build(c for c in independent.clauses if c in best.clauses), WIDTH, certificate, check)
        write("HANDOFF", dict(recipients=["lane 1", "lane 2"], framing=FRAMING, input=str(PUBLIC),
                              conflict=best.clauses, proof=certificate, deletion_minimal=minimal,
                              matched_results={s: read(OUT / f"{s}.json")["counts"] for s in ("PILOT", "CONFIRM")},
                              assumptions=["Common reset", "Deterministic updates", "Fixed injective floor readers",
                                           "+1 advance reference", "Step 1616 path cutoff of 32"]))
    return result


def stage(name, work):
    start = stamp()
    require(start["disk_free_bytes"] >= DISK_FLOOR, "Insufficient free disk")
    require(start["awake_seconds"] + CAPS[name] < HARD, "Stage exceeds remaining awake budget")
    require(sum(CAPS.values()) <= 1500, "Aggregate solver and checker budget exceeds 25 minutes")
    cpu, deadline = time.process_time(), now() + CAPS[name]

    def expired(_sig, _frame):
        raise TimeoutError(f"{name} stage cap")

    def check():
        if now() >= deadline:
            raise TimeoutError(f"{name} stage cap")

    previous = signal.signal(signal.SIGALRM, expired)
    signal.setitimer(signal.ITIMER_REAL, CAPS[name])
    try:
        data = work(check)
        check()
    except Exception as exc:
        status, data = "ERROR", {"error": f"{type(exc).__name__}: {exc}"}
        raise
    else:
        status = "STOP" if data.get("gate") is False else "PASS"
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)
        finish = stamp()
        timing = dict(start=start, finish=finish, stage_awake_seconds=round(
            finish["awake_seconds"] - start["awake_seconds"], 6),
            worker_cpu_seconds=round(time.process_time() - cpu, 6))
        write(name, dict(**data, status=status, timing=timing))
        print(name, status, timing, flush=True)
    return data


def main():
    start_cpu = time.process_time()
    terminal = "PRECHECK"
    try:
        stage("PRECHECK", lambda check: dict(**precheck(check), cutoff_toy=boundary_check(check)))
        freeze()
        for terminal in ("PILOT", "CONFIRM"):
            if not stage(terminal, lambda check: panel(terminal, check))["gate"]:
                return
        terminal = "EYE"
        stage("EYE", eye)
    finally:
        write("RUN", dict(**stamp(), last_stage=terminal, worker_cpu_seconds=round(
            time.process_time() - start_cpu, 6), public_attempt=(OUT / "EYE_ATTEMPT.json").exists()))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        raise SystemExit("Run once without arguments from the repository root.")
    main()
