"""Run the step-1985 Separator16 proposer with verified explanation rules."""
from collections import Counter
from hashlib import sha256
import json
from math import comb, log
from pathlib import Path
from random import Random
import shutil
from statistics import mean
import sys
import time
from unittest.mock import patch
from urllib.request import Request, urlopen

import pysat
from pysat.card import CardEnc, EncType
from pysat.solvers import Minisat22

from bc1958_run import postfork_shuffle
from cd1917_intake import encode
from cl1985_pilot import FULL_CAP, NativeDeck, SAMPLE_COUNT, SAMPLE_SEED, full_assignment, refuted, require_freeze
from cl1985_search import RungLimit, grade_panel, preferences, propose, run_panel
from cz1759_model import prefix_lengths
from cz1760_packets import practice_recipe
from ex1990_oracle import Explain, explain_verified, support_filter
from ex1990_run import EXPLAIN, FAST, OUT, WORK, begin, checkpoint
from fc1987_oracle import RootCheck, local
from fc1987_run import remaining
from fm1577_common import decrypt
from ft1578_runtime import ROOT, awake, environment, pin, read, verify, write
from nj1775_run import parse_body
from ra1941_intake import FRAME
from ra1941_model import A, N, key
from ra1941_practice import adjacent_count, tokens
from sb1982_run import make_packet

from ss1981_score import rank_support
from su1981_run import case_paths, move_support

FREEZE = OUT / "SEARCH_FREEZE.json"
BOOKS = ROOT / "results/recoverafter_1941_20261127/PRACTICE_FREEZE.json"
FAMILIES = {"EN-A": "EN1", "EN-B": "EN1", "FI-A": "FI1", "FI-B": "FI1"}
CONTROLS = ("EN-A-W4", "EN-A-shuffle")
CAP = 1200


def freeze():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    begin(2, 3600)
    assert not FREEZE.exists()
    seeds = {tag: {purpose: int.from_bytes(sha256(
        f"Noita/explainrefute/1990/{tag}/{purpose}/2026-11-28".encode()).digest()[:8], "big")
        for purpose in ("source", "bank", "move", "W4", "shuffle")} for tag in FAMILIES}
    sources = [Path(__file__), ROOT / FRAME, BOOKS, *(ROOT / "scripts" / name for name in (
        "cl1985_search.py", "cl1985_pilot.py", "cz1760_packets.py",
        "eg1279_generator.py", "ra1941_model.py", "cd1917_intake.py", "sb1982_run.py",
        "bc1958_run.py", "ra1941_practice.py", "ss1981_score.py"))]
    write(FREEZE, dict(solver="cl1990-v1", families=FAMILIES, controls=CONTROLS, seeds=seeds,
                       sources=[pin(path) for path in sources], pysat=pysat.__version__,
                       native=[pin(FAST), pin(EXPLAIN)], gate=pin(OUT / "STAGE1.json"),
                       cap_cpu_s=CAP, stage_awake_s=3600, workers=2, memory_bytes=5 << 30,
                       disk_floor_bytes=6 << 30, actual_input=False,
                       source_recipe="Step 1950 EN1 and FI1 public book pins, normalized middle-half "
                                     "prose and step-1760 P tree. Two fresh source, bank and move seeds "
                                     "per recipe. One EN-A same-text W4 and one EN-A K24-preserving shuffle.",
                       proposer="Step 1985 preferences and proposer with the original seed namespace, "
                                "exact-width membership clauses, learned activity, and capped-support skips. "
                                "Only membership is encoded in Minisat22.",
                       learning="Use the frozen step-1990 verified explanation on root rejections. "
                                "On an exhausted search below a surviving root, remember only the "
                                "same full support, represented by the 16 positive facts. A root "
                                "reason that fails replay also falls back to the independently exhausted support.",
                       grading="First mechanical witness, learn no answer information, seal all panel outputs "
                               "then compare after one global renaming and verify nine exact ciphertexts. "
                               "K24 first, then two K24 controls, then K18 iff at least three plants read.",
                       sample="Same 65,536 exactly-16 support draws and seed as step 1985, "
                              "counts at zero, powers of two learned rules, and final. "
                              "An all-cap projection fits log fraction against proposal index "
                              "where at least two positive noninitial samples exist and estimates time to one support."))


def public_bytes(spec, end):
    wanted = spec["raw"]
    book = spec["id"]
    sources = WORK / "sources"
    sources.mkdir(exist_ok=True)
    local_copy = sources / f"pg{book}.txt"
    old_copy = ROOT / wanted["path"]
    for path in (local_copy, old_copy):
        if path.is_file():
            verify(wanted, path)
            return path.read_bytes()
    urls = (spec["fetch_url"], f"https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt",
            f"https://www.gutenberg.org/files/{book}/{book}-0.txt")
    errors = []
    for url in urls:
        try:
            with urlopen(Request(url, headers={"User-Agent": "Noita puzzle prose research"}),
                         timeout=min(15, remaining(end))) as stream:
                raw = stream.read(wanted["bytes"] + 1)
        except OSError as error:
            errors.append(f"{url}: {error}")
            continue
        if len(raw) == wanted["bytes"] and sha256(raw).hexdigest() == wanted["sha256"]:
            local_copy.write_bytes(raw)
            return raw
        errors.append(f"{url}: exact edition digest did not match")
    raise RuntimeError(f"Exact public input PG{book} unavailable: {errors}")


def draw(protocol, end):
    frame = read(ROOT / FRAME)["framing"]
    opening = list(map(tuple, frame["opening_pairs"]))
    recipe = practice_recipe(opening, frame["opening_tree"])
    recipe["A"] = A
    books = read(BOOKS)["book_pins"]
    sources = {}
    cases = {}
    for tag, family in FAMILIES.items():
        if family not in sources:
            spec = books[family]
            raw = public_bytes(spec, end)
            body = parse_body(raw.decode("utf-8-sig"))[1]
            assert len(body) == spec["normalized_chars"]
            assert sha256(body.encode()).hexdigest() == spec["normalized_sha256"]
            sources[family] = tokens(body[len(body) // 4:3 * len(body) // 4])
        seed = protocol["seeds"][tag]
        plain, offsets = recipe["tree_source"](sources[family], seed["source"], "P")
        q, rows, sites = key("Separator16", seed["bank"], seed["move"])
        cipher = encode(sites, q, rows, plain)
        assert list(map(len, cipher)) == frame["lengths"]
        assert prefix_lengths(cipher) == prefix_lengths(plain) == opening
        assert decrypt(cipher, q, rows, sites) == plain
        assert not any(map(adjacent_count, cipher))
        support = sorted((p - sites[-1]) % N for p in move_support(rows[-1]))
        cases[tag] = dict(cipher=cipher, plain=plain, support=support, offsets=offsets)
        if tag == "EN-A":
            _, wrong, _ = key("W4", seed["bank"], seed["W4"])
            wrong_cipher = encode(sites, q, wrong, plain)
            assert prefix_lengths(wrong_cipher) == opening
            assert decrypt(wrong_cipher, q, wrong, sites) == plain
            cases[CONTROLS[0]] = dict(cipher=wrong_cipher, plain=plain)
            shuffle, tries = postfork_shuffle(dict(ciphertext=cipher), 24, seed["shuffle"])
            assert prefix_lengths(shuffle) == opening
            cases[CONTROLS[1]] = dict(cipher=shuffle, plain=plain, shuffle_tries=tries)
    return cases


def worker(packet_path, cap, end):
    start = time.process_time()
    folder = packet_path.parent
    packet = read(packet_path)
    n, width = packet["n"], packet["width"]
    assert packet["sites"][-1] == 0 and not (packet["support_in"] or packet["support_out"])
    native = local(FAST, end - 5)
    native.cpu_end = start + cap
    explain, fast = Explain(), RootCheck(FAST)
    base = NativeDeck(packet, folder, native.awake_end)
    proof = case_paths(folder / "proof")
    cores_path = folder / "learned.jsonl"
    cnf = CardEnc.equals(lits=list(range(1, n + 1)), bound=width,
                         encoding=EncType.seqcounter).clauses
    rnd = Random(f"cl1985-v1/search/{folder.name}")
    bias = rank_support(packet)["log_odds"]
    activity = Counter()
    proposals = rule_count = total_size = full_caps = 0
    tree_rules = replay_fallbacks = 0
    proposer_cpu = 0.0
    status = "CAPPED"
    witness = None

    def stats():
        spent = time.process_time() - start
        return dict(cpu_seconds=spent, proposals=proposals, cores=rule_count,
                    mean_core_size=total_size / rule_count if rule_count else None,
                    proposer_cpu_seconds=proposer_cpu, proposer_cpu_share=proposer_cpu / spent,
                    full_support_caps=full_caps, tree_only_or_replay_fallback_rules=tree_rules,
                    replay_fallbacks=replay_fallbacks)

    with Minisat22(bootstrap_with=cnf) as engine, cores_path.open("w", buffering=1) as stream:
        with patch("cl1985_pilot.native_check", native):
            try:
                while time.process_time() < native.cpu_end and awake() < native.awake_end:
                    tick = time.process_time()
                    order = preferences(bias, activity, rnd, proposals)
                    support = propose(engine, order, set(), width)
                    proposer_cpu += time.process_time() - tick
                    if support is None:
                        status = "CAPPED" if full_caps else "KEYLESS"
                        break
                    proposals += 1
                    literals = full_assignment(n, support)
                    result = base.check(literals, FULL_CAP)
                    if result["status"] == "KEY_LIMIT":
                        base.check_witness(base.scratch, support)
                        keys_path = folder / "witness.jsonl"
                        shutil.copy2(base.scratch["keys"], keys_path)
                        witness = pin(keys_path)
                        status = "WITNESS"
                        break
                    if refuted(result):
                        cpu_left = native.cpu_end - time.process_time()
                        if cpu_left <= 0 or awake() >= native.awake_end:
                            break
                        info = explain_verified(base, literals, native.awake_end, explain, fast, proof,
                                                cap=min(FULL_CAP, cpu_left), allow_unreplayed=True)
                        if info is None or "core" not in info:
                            missed = info is not None
                            replay_fallbacks += missed
                            tree_rules += 1
                            info = (info or {}) | dict(core=[p + 1 for p in support],
                                                       proof="fc1987 exhausted this exact support")
                        core = info["core"]
                        assert set(core) <= literals
                        rule_count += 1
                        total_size += len(core)
                        activity.update(core)
                        engine.add_clause([-lit for lit in core])
                        stream.write(json.dumps(info | dict(proposal=proposals, support=support),
                                                sort_keys=True) + "\n")
                    else:
                        assert result["status"] == "CAPPED"
                        full_caps += 1
                        engine.add_clause([-lit for lit in sorted(literals)])
                    if proposals % 128 == 0:
                        write(folder / "progress.json", stats())
            except RungLimit:
                pass
    write(folder / "search.json", stats() | dict(
        status=status, cap_reason=("AWAKE" if awake() >= native.awake_end else "CPU")
        if status == "CAPPED" else "", witness=witness, cores_file=pin(cores_path), packet=pin(packet_path)))


def sample_curve(n, width, paths, planted):
    rng = Random(SAMPLE_SEED)
    incidence = [bytearray(SAMPLE_COUNT // 8) for _ in range(n)]
    for i in range(SAMPLE_COUNT):
        for p in rng.sample(range(n), width):
            incidence[p][i // 8] |= 1 << (i % 8)
    counts = [int.from_bytes(bits, "little") for bits in incidence]
    allowed = (1 << SAMPLE_COUNT) - 1
    curve = [dict(rules=0, proposals=0, allowed=SAMPLE_COUNT, fraction=1.0)]
    i = 0
    row = None
    with paths.open() as stream:
        for i, line in enumerate(stream, 1):
            row = json.loads(line)
            if planted is not None:
                assert not support_filter(planted, row["core"])
            removed = allowed
            for lit in row["core"]:
                removes = counts[abs(lit) - 1]
                removed &= removes if lit > 0 else ~removes
            allowed ^= removed
            if i & (i - 1) == 0:
                curve.append(dict(rules=i, proposals=row["proposal"], allowed=allowed.bit_count(),
                                  fraction=allowed.bit_count() / SAMPLE_COUNT))
    if curve[-1]["rules"] != i:
        curve.append(dict(rules=i, proposals=row["proposal"], allowed=allowed.bit_count(),
                          fraction=allowed.bit_count() / SAMPLE_COUNT))
    return curve


def run_group(name, tags, cases, k, end, commit):
    panel = []
    answers = {}
    for tag in tags:
        case = cases[tag]
        packet, answers[tag] = make_packet(case["cipher"], case["plain"], N, A, 16, k, "pattern")
        packet["sites"][-1] = 0
        path = WORK / name / tag / "case.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        write(path, packet)
        panel.append(dict(tag=tag, packet=pin(path), cap=CAP))
        if tag in CONTROLS:
            answers[tag] = None
    results = {}
    for start in range(0, len(panel), 2):
        # Reuse the archived two-worker launch and deadline management.
        with patch("cl1985_search.__file__", __file__):
            results.update(run_panel(panel[start:start + 2], end))
    sealed = {tag: {field: row.get(field) for field in ("packet", "witness", "cores_file")}
              for tag, row in results.items()}
    checkpoint(f"{name}_SEAL", status="SEALED", freeze_commit=commit, outputs=sealed)
    grade_panel(results, answers)
    for tag, row in results.items():
        if row.get("cores_file"):
            rule_file = ROOT / verify(row["cores_file"])["path"]
            row["curve"] = sample_curve(N, 16, rule_file, cases[tag].get("support"))
            row["allowed_draws"] = SAMPLE_COUNT
    checkpoint(name, status="COMPLETE", freeze_commit=commit, cases=results)
    return results


def project(plants):
    if not all(row["status"] == "CAPPED" and row.get("curve") for row in plants.values()):
        return None
    result = {}
    for tag, row in plants.items():
        points = [(x["proposals"], log(x["fraction"])) for x in row["curve"]
                  if x["proposals"] and x["fraction"]]
        if len(points) < 2:
            result[tag] = dict(estimate=None, reason="Insufficient nonzero samples")
            continue
        xs, ys = zip(*points)
        mx, my = mean(xs), mean(ys)
        slope = sum((x - mx) * (y - my) for x, y in points) / sum((x - mx) ** 2 for x in xs)
        if slope >= 0:
            result[tag] = dict(estimate=None, reason="No declining sampled fraction")
            continue
        estimate = max(row["proposals"], (-log(comb(N, 16)) - my) / slope + mx)
        seconds = estimate * row["cpu_seconds"] / row["proposals"]
        result[tag] = dict(guess_proposals=round(estimate), guess_cpu_seconds=round(seconds),
                           guess_fits_two_workers_48h_aggregate=seconds <= 345600)
    return result


def run():
    end = begin(2, 3600)
    protocol = read(FREEZE)
    commit = require_freeze(FREEZE, end)
    for spec in (*protocol["sources"], *protocol["native"], protocol["gate"]):
        verify(spec)
    assert protocol["pysat"] == pysat.__version__
    cases = draw(protocol, end)
    checkpoint("DRAWS", status="DRAWN", freeze_commit=commit,
               rows={tag: {k: v for k, v in case.items() if k in ("offsets", "shuffle_tries")}
                     for tag, case in cases.items()})
    plants = run_group("K24", list(FAMILIES), cases, 24, end, commit)
    controls = run_group("CONTROLS", CONTROLS, cases, 24, end, commit)
    if sum(row["read"] for row in plants.values()) >= 3:
        k18 = run_group("K18", list(FAMILIES), cases, 18, end, commit)
    else:
        k18 = None
    complete = all(row.get("cap_reason") != "AWAKE" for row in
                   [*plants.values(), *controls.values(), *(k18 or {}).values()])
    checkpoint("STAGE2", status="COMPLETE" if complete else "AWAKE_LIMIT",
               freeze_commit=commit, k24=plants, k18=k18, controls=controls,
               controls_keyless=all(row["status"] == "KEYLESS" for row in controls.values()),
               projection_is_guess=True, projection=project(plants))


if __name__ == "__main__":
    environment(WORK / "cache")
    if sys.argv[1] == "worker":
        worker(Path(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]))
    else:
        {"freeze": freeze, "run": run}[sys.argv[1]]()
