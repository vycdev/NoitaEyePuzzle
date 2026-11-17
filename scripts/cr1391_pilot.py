"""Truth-free character and dictionary proposals with a separate sealed-list grader."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
from itertools import product
import json
import math
import random
import select
import shutil
import statistics
import subprocess

from cr1391_common import BULK, RECEIPTS, ROOT, available, awake, check, digest, load, save, stamp
from wc1390_packet import packet_path, read_packet, truth, verify
from wc1390_run import native
from wc1390_score import MAX_ADDED, OFFSETS, code_of, completion, ending_count, table
import wc1390_stage0 as baseline
from cr1391_words import ABC, ALPHA, WordModel, build, word_model

CASES = ("en1", "en0", "fi0")
PREFIX_BIN = BULK / "prefix_probe"
CAPS = (0.5, 1.0, 2.0)
SEED = 139120261117
MIN_BUDGET = 80
MAX_BUDGET = 256
PILOT_PLAN_SECONDS = 5400
MAX_PER_DEPTH = 48
WIDTH = 8
STATUS = {"UNSAT", "ROOT_CONSISTENT", "CAPPED"}
OLD = ROOT / "results/wordcrib_1390_20261117"


def chars(values, alphabet=ABC):
    return "".join(alphabet[value] for value in values)


def codes(word, alphabet=ABC):
    return tuple(alphabet.index(x) for x in word)


def builds():
    historical = load(OLD / "STAGE0.json")["propagator_build"]["output"]
    source = check(ROOT / historical["path"], historical)
    shutil.copy2(source, baseline.PROPAGATOR)
    check(baseline.PROPAGATOR, historical)
    clang = ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
             str(ROOT / "scripts/cr1391_prefix.cpp"), "-o", str(PREFIX_BIN)]
    with (BULK / "tmp/prefix_build.log").open("w") as log:
        subprocess.run(clang, check=True, stdout=log, stderr=subprocess.STDOUT,
                       timeout=min(120, available()))
    return {"commands": [clang], "1390": digest(baseline.PROPAGATOR),
            "incremental_1391": digest(PREFIX_BIN)}


class PrefixClient:
    def __init__(self, child, alphabet):
        self.child = child
        self.alphabet = alphabet

    def read_line(self, seconds):
        assert self.child.stdout is not None
        ready, _, _ = select.select([self.child.stdout], [], [], min(seconds, available()))
        if not ready:
            raise TimeoutError("Incremental propagation did not return before watchdog")
        result = self.child.stdout.readline().strip()
        if not result:
            raise RuntimeError(f"Incremental propagation exited with {self.child.poll()}")
        return result

    def probe(self, word, cap):
        assert word and self.child.stdin is not None
        encoded = chars(codes(word, self.alphabet), ALPHA)
        self.child.stdin.write(f"{cap} {encoded}\n")
        self.child.stdin.flush()
        status, seconds = self.read_line(cap + 1).split()
        assert status in STATUS
        return status, float(seconds)


@contextmanager
def prefix_worker(packet, boundary, tag, alphabet=ABC):
    path = packet.write(tag + "_base", 10)
    out = BULK / f"{tag}_inc.json"
    with (BULK / "tmp" / f"{tag}_inc.log").open("w") as log:
        with subprocess.Popen([PREFIX_BIN, path, out, str(boundary)],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log,
                              text=True, bufsize=1) as child:
            try:
                client = PrefixClient(child, alphabet)
                assert client.read_line(12) == "READY"
                yield client.probe
            finally:
                assert child.stdin is not None
                child.stdin.close()
                try:
                    child.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()


def original_probe(packet, boundary, suffix, tag, alphabet=ABC):
    trial = packet.extended(boundary, codes(suffix, alphabet))
    status, seal = baseline.probe(trial, tag)
    return status, seal["seconds"]


def char_score(language, prefix_length, depth, prev_code, letter):
    index = OFFSETS[min(5, prefix_length + depth)] + 27 * prev_code + letter
    return float(table(language, 5)[index])


def char_beam(prefix, available_chars, max_calls, propagate, score_letter, *,
              alphabet=ABC, force_one=False, rng=None):
    # Beam slots are separate for paths still waiting for one or two spaces.
    full_prefix = chars(prefix, alphabet)
    before = ending_count(prefix) if not force_one else 1
    active = [(b"", 0.0, code_of(prefix[-4:]), before, 0.0)]
    log = []
    ended = []
    space = len(alphabet) - 1
    for depth in range(1, min(available_chars, MAX_ADDED) + 1):
        pool = []
        for word, total, ctx, remaining, priority_total in active:
            last_is_space = (word[-1] if word else prefix[-1] if prefix else space) == space
            for letter in range(space + (not last_is_space)):
                next_word = word + bytes([letter])
                left = remaining - (letter == space)
                score = total + score_letter(depth, ctx, letter)
                # Prevent a nonterminating path from taking a slot at the last depth.
                if left and depth == min(available_chars, MAX_ADDED):
                    continue
                jitter = rng.random() if rng is not None else 0
                pool.append((next_word, score, (27 * ctx + letter) % 27**4, left,
                             priority_total + jitter))
        pool.sort(key=(lambda row: (-row[4], row[0])) if rng else
                  (lambda row: (-row[1], row[0])))
        active = []
        kept = Counter()
        calls_this_depth = 0
        for word, score, ctx, left, priority in pool:
            if len(log) >= max_calls or calls_this_depth >= MAX_PER_DEPTH:
                break
            if left and kept[left] >= WIDTH:
                continue
            suffix = chars(word, alphabet)
            status, seconds = propagate(suffix)
            log.append((suffix, depth, status, seconds))
            calls_this_depth += 1
            if not left:
                ended.append({"word": suffix, "score": score / depth, "status": status,
                              "priority": priority / depth if rng else score / depth})
            elif status != "UNSAT":
                active.append((word, score, ctx, left, priority))
                kept[left] += 1
        if not active or len(log) >= max_calls:
            break
    return ended, log


def dictionary_run(model, prefix, limit, available_chars, propagate, *, rng=None, finish_only=False):
    candidates = model.suggest(prefix, limit, min(available_chars, MAX_ADDED), finish_only=finish_only)
    if rng:
        rng.shuffle(candidates)
    ended = []
    log = []
    for i, (word, score) in enumerate(candidates):
        status, seconds = propagate(word)
        ended.append({"word": word, "score": score, "status": status,
                      "priority": -i if rng else score})
        log.append((word, len(word), status, seconds))
    return ended, log


def toy_proposers():
    packet = read_packet("toy")
    planted = truth("toy")
    possible, keys = baseline.brute_force(packet)
    assert keys == 102966 and tuple(map(tuple, planted["plaintext"])) in possible
    alphabet = "ab "
    # Use a complete small vocabulary so this checks pruning independently of corpus coverage.
    toy_words = ["".join(word) for size in range(1, 5) for word in product("ab", repeat=size)]
    model = WordModel.from_books([toy_words])
    result = []
    for b, prefix in enumerate(packet.prefixes()):
        end = planted["plaintext"][b].index(packet.alphabet - 1, len(prefix))
        target = chars(planted["plaintext"][b][len(prefix):end+1], alphabet)
        capacity = len(packet.cipher[b]) - len(prefix)
        n = 0

        def original(word):
            nonlocal n
            n += 1
            return original_probe(packet, b, word, f"newtoy_d{b}_{n}", alphabet)

        def valid(word):
            suffix = codes(word, alphabet)
            return any(text[b][len(prefix):len(prefix)+len(suffix)] == suffix for text in possible)

        with prefix_worker(packet, b, f"newtoy_c{b}", alphabet) as fast:
            c_ended, c_calls = char_beam(prefix, capacity, 1000, lambda word: fast(word, 2),
                                         lambda depth, ctx, letter: -letter / 10,
                                         alphabet=alphabet, force_one=True)
            exhaustive_words = [chars((*letters, alphabet.index(" ")), alphabet)
                                for length in range(capacity)
                                for letters in product(range(2), repeat=length)]
            # Interleave branches and shorter prefixes to exercise trail restoration.
            random.Random(SEED + b).shuffle(exhaustive_words)
            cross_checks = []
            for word in exhaustive_words:
                status, _ = fast(word, 2)
                expected, _ = original(word)
                assert status == expected and status != "CAPPED"
                assert status != "UNSAT" or not valid(word)
                cross_checks.append((word, status))
        d_ended, d_calls = dictionary_run(model, chars(prefix, alphabet), 100, capacity,
                                           original, finish_only=True)
        for ended, log in ((c_ended, c_calls), (d_ended, d_calls)):
            assert any(r["word"] == target and r["status"] == "ROOT_CONSISTENT" for r in ended)
            for word, _, status, _ in log:
                assert status != "CAPPED"
                assert status != "UNSAT" or not valid(word), (b, word)
        result.append({"boundary": b + 1, "true_in_both": True, "C_calls": len(c_calls),
                       "D_calls": len(d_calls), "C_pruned": sum(r[2] == "UNSAT" for r in c_calls),
                       "D_pruned": sum(r[2] == "UNSAT" for r in d_calls),
                       "paired_exhaustive_roots": cross_checks})
    return result


def correctness():
    stamp("B0_start")
    build_info = builds()
    pins = baseline.check_pins()
    packet = read_packet("en1")
    key = truth("en1")
    verify(key, packet)
    packet.names, packet.rows = key["q"], key["T"]
    path = packet.write("B0_en1_full_key", 15, width=0)
    out, seal = native(path, "B0_en1_full_key", 17)
    witnesses = baseline.witnesses(out)
    assert len(witnesses) == 1 and witnesses[0]["plaintext"] == key["plaintext"]
    verify(witnesses[0], packet)
    toy = baseline.toy()
    receipt = {"status": "PASS", "builds": build_info, "pinned_dependencies": pins,
               "en1": {"exact_characters": 1027, "messages": 9, "seal": seal},
               "original_toy": toy, "new_proposer_toy": toy_proposers(),
               "checkpoint": stamp("B0_checkpoint")}
    save(RECEIPTS / "CORRECTNESS.json", receipt)


def timed_boundary(case, boundary, candidates):
    packet = read_packet(case)
    rows = []
    # Draw short/intermediate prefix lengths from task 1390's sealed, input-only list.
    with prefix_worker(packet, boundary, f"timing_{case}_{boundary}") as quick:
        for i, (word, _) in enumerate(candidates[:5]):
            length = min(len(word), 1 + 2 * i)
            partial = word[:length]
            d_status, d_time = original_probe(packet, boundary, partial, f"timing_{case}_{boundary}_{i}")
            timing = []
            for cap in CAPS:
                status, seconds = quick(partial, cap)
                assert status == d_status or status == "CAPPED" or d_status == "CAPPED"
                timing.append({"cap": cap, "status": status, "seconds": seconds})
                # Force rollback so each cap measures an independent first/prefix test.
                quick(ABC[(ABC.index(partial[0]) + 1) % 26], 2)
            rows.append({"case": case, "boundary": boundary + 1, "candidate_length": length,
                         "D_status": d_status, "D_seconds": d_time, "C": timing})
    return rows


def timing():
    assert load(RECEIPTS / "CORRECTNESS.json")["status"] == "PASS"
    stamp("B1_timing_start")
    build()
    import gzip
    jobs = []
    candidate_path = ROOT / "generated/wc1390/pilot_candidates.jsonl.gz"
    check(candidate_path, load(OLD / "CANDIDATES.json")["seal"])
    with gzip.open(candidate_path, "rt") as stream:
        for line in stream:
            entry = json.loads(line)
            if entry["boundary"] in (1, 3, 7):
                jobs.append((entry["case"], entry["boundary"] - 1, entry["ranked"][:5]))
    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = [r for part in pool.map(lambda job: timed_boundary(*job), jobs) for r in part]
    by_cap = {cap: [r["C"][i] for r in rows] for i, cap in enumerate(CAPS)}
    cap = next((c for c in CAPS if sum(r["status"] == "CAPPED" for r in by_cap[c]) <= len(rows) * .05), 2.0)

    def profile(values):
        return {"median": statistics.median(values), "mean": statistics.mean(values),
                "p90": statistics.quantiles(values, n=10)[8], "max": max(values)}

    d = profile([r["D_seconds"] for r in rows])
    c = profile([r["seconds"] for r in by_cap[cap]])
    # Charge for a second C beam and two workers. D's shuffled queue can reuse
    # deterministic uncapped decisions for its identical words.
    worker_cost = 2 * max(.05, c["mean"], .70 * c["p90"]) + max(d["mean"], .85 * d["p90"])
    weighted = worker_cost / 2
    count = min(MAX_BUDGET, math.floor(0.90 * PILOT_PLAN_SECONDS / (27 * weighted)))
    count = max(MIN_BUDGET, count)
    save(RECEIPTS / "TIMING.json", {
        "checks": rows, "D_seconds": d, "C_seconds_at_selected_cap": c,
        "cap_counts": {str(k): dict(Counter(row["status"] for row in vals)) for k, vals in by_cap.items()},
        "C_cap": cap, "D_cap": 10, "calls_per_boundary_per_schedule": count,
        "two_worker_predicted_seconds": 27 * count * weighted,
        "cost_model": "Two C passes, one uncapped D decision per unique word, two workers.",
        "drop_order": ["fi0", "en0"], "required_case": "en1",
        "checkpoint": stamp("B1_timing_checkpoint"),
    })
    print(f"Timing selected C cap {cap}s and {count} calls per boundary per schedule", flush=True)


def run_boundary(case, boundary, counts, cap, stop_at):
    packet = read_packet(case)
    prefix = packet.prefixes()[boundary]
    available_chars = len(packet.cipher[boundary]) - len(prefix)
    tag = f"B1_{case}_{boundary+1}"
    proposals = {"case": case, "boundary": boundary + 1, "prefix_length": len(prefix),
                 "packet": digest(packet_path(case))}

    def ensure_time():
        if awake() >= stop_at or available() < 60:
            raise TimeoutError("B1 boundary passed its measured awake-time allocation")

    def score_letter(depth, ctx, letter):
        return char_score(packet.language, len(prefix), depth, ctx, letter)

    with prefix_worker(packet, boundary, tag) as fast:
        def cheap(word):
            ensure_time()
            return fast(word, cap)

        for order in ("ranked", "shuffled"):
            rng = None if order == "ranked" else random.Random(f"{SEED}:C:{case}:{boundary}")
            completed, trace = char_beam(prefix, available_chars, counts, cheap, score_letter, rng=rng)
            proposals[f"C_{order}"] = {"completed": completed, "calls": trace}

    completed, _ = char_beam(prefix, available_chars, counts,
                             lambda _: ("ROOT_CONSISTENT", 0.0), score_letter)
    proposals["C_lm_search"] = completed

    call_id = 0
    original_calls = {}
    for order in ("ranked", "shuffled"):
        def slow(word):
            nonlocal call_id
            ensure_time()
            cached = original_calls.get(word)
            if cached is not None and cached[0] != "CAPPED":
                return cached[0], 0.0
            call_id += 1
            result = original_probe(packet, boundary, word, f"{tag}_D_{order}_{call_id}")
            original_calls[word] = result
            return result

        model = word_model(packet.language)
        # Both schedules apply the 1390 decisions to the same set of words.
        rng = None if order == "ranked" else random.Random(f"{SEED}:D:{case}:{boundary}")
        completed, trace = dictionary_run(model, chars(prefix), counts, available_chars, slow, rng=rng)
        proposals[f"D_{order}"] = {"completed": completed, "calls": trace}
    proposals["D_native_calls"] = call_id
    path = BULK / f"{tag}_candidates.json"
    save(path, proposals)
    print(f"{case} b{boundary+1}: " +
          ", ".join(f"{arm} {len(proposals[arm]['calls'])}" for arm in
                    ("C_ranked", "C_shuffled", "D_ranked", "D_shuffled")), flush=True)
    return digest(path)


def freeze_pilot():
    timing_data = load(RECEIPTS / "TIMING.json")
    begin = stamp("B1_freeze")
    freeze = {
        **begin, "cases": CASES, "ordered_boundaries": list(range(1, 10)),
        "timing": digest(RECEIPTS / "TIMING.json"), "word_sources": digest(RECEIPTS / "WORD_SOURCES.json"),
        "sources": [digest(ROOT / "scripts" / name) for name in
                    ("cr1391_pilot.py", "cr1391_words.py", "cr1391_prefix.cpp", "cr1391_common.py")],
        "budget": timing_data["calls_per_boundary_per_schedule"], "C_cap": timing_data["C_cap"], "D_cap": 10,
        "two_worker_target_seconds": PILOT_PLAN_SECONDS, "drop_order": ["fi0", "en0"],
        "width_per_depth_and_space_count": WIDTH, "max_calls_per_C_depth": MAX_PER_DEPTH,
        "max_continuation_characters": MAX_ADDED, "shuffle_seed": SEED,
        "framing": "1390: finish the current word if mid-word, then one whole word through its trailing space",
        "C": "Frozen S character log probabilities. Cap after each prefix extension. "
             "Beam expansion scores sum; rank terminal survivors by mean added-character score.",
        "D": "Work-separated unigram and interpolated word bigram (concentration 10). "
             "At a mid-word cut rank product of current completion and subsequent word probabilities.",
        "plain_control": "Within the same ranked proposal pool, retain all tested terminal guesses and rank by LM. "
                         "Also run a width- and budget-matched C search with the propagator disabled.",
        "shuffle_control": "C rebuilds each beam with seeded random character priorities, using the same "
                           "rules and ceiling. D replays verified uncapped root decisions on its shuffled "
                           "menu and rechecks capped words at 10 s.",
        "cap_policy": "CAPPED remains unrefuted. Oracle soundness after candidate seal: true C prefixes "
                      "and D whole extensions, plus all their earlier checks; any false refutation stops.",
        "gate": "At least 5/9 en1 true top-20 for C or D and 100% true survival in both.",
        "staged_answers": "No pilot comparisons until all candidate files are sealed. Known-key and toy "
                          "controls access only their own established witnesses. Procedural separation.",
    }
    save(RECEIPTS / "B1_FREEZE.json", freeze)
    return freeze


def generate():
    assert load(RECEIPTS / "CORRECTNESS.json")["status"] == "PASS"
    stamp("B1_search_start")
    freeze = load(RECEIPTS / "B1_FREEZE.json")
    for pin in freeze["sources"]:
        check(ROOT / pin["path"], pin)
    search_start = awake()
    deadline = search_start + min(available() - 120, max(PILOT_PLAN_SECONDS, 6600))
    collected = []
    dropped = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        for case in CASES:
            elapsed = awake() - search_start
            predicted = load(RECEIPTS / "TIMING.json")["two_worker_predicted_seconds"] / 3
            estimate = max(predicted, elapsed / max(1, len(collected) / 9))
            if case != "en1" and awake() + max(45, 0.85 * estimate) >= deadline:
                dropped.extend(CASES[CASES.index(case):])
                break
            futures = [pool.submit(run_boundary, case, b, freeze["budget"], freeze["C_cap"], deadline)
                       for b in range(9)]
            group = []
            for future in as_completed(futures):
                try:
                    group.append(future.result())
                except TimeoutError:
                    if case == "en1":
                        raise
                save(BULK / "B1_PROGRESS.json", {"completed": collected + group})
            if len(group) < 9:
                dropped.extend(CASES[CASES.index(case):])
                break
            collected.extend(group)
    seal = {"files": sorted(collected, key=lambda row: row["path"]), "dropped_cases": dropped,
            "procedural_no_pilot_truth_comparison": True,
            "freeze": digest(RECEIPTS / "B1_FREEZE.json"),
            "checkpoint": stamp("B1_candidate_seal_checkpoint")}
    save(RECEIPTS / "B1_CANDIDATE_SEAL.json", seal)


def rank(ordered, target):
    return next((i for i, row in enumerate(ordered, 1) if row["word"] == target), None)


def stats(path, freeze):
    row = load(path)
    case, b = row["case"], row["boundary"] - 1
    packet = read_packet(case)
    answer = truth(case)
    verify(answer, packet)
    word = completion(packet.prefixes()[b], answer["plaintext"][b])
    assert word is not None
    trial = packet.extended(b, word)
    verify(answer, trial)
    target = chars(word)
    true_d, d_time = original_probe(packet, b, target, f"B1_oracle_D_{case}_{b}")
    with prefix_worker(packet, b, f"B1_oracle_C_{case}_{b}") as fast:
        true_c = [fast(target[:i], freeze["C_cap"]) for i in range(1, len(target) + 1)]
    survived_c = all(status != "UNSAT" for status, _ in true_c) and all(
        status != "UNSAT" for arm in ("C_ranked", "C_shuffled")
        for suffix, _, status, _ in row[arm]["calls"] if target.startswith(suffix)
    )
    survived_d = true_d != "UNSAT" and all(
        status != "UNSAT" for arm in ("D_ranked", "D_shuffled")
        for suffix, _, status, _ in row[arm]["calls"] if suffix == target
    )
    result = {"case": case, "boundary": b + 1, "true_length": len(target),
              "C_oracle_prefix_statuses": [status for status, _ in true_c],
              "D_oracle_status": true_d, "D_oracle_seconds": d_time,
              "C_survival": survived_c, "D_survival": survived_d,
              "C_independent_lm_rank": rank(sorted(row["C_lm_search"],
                                                   key=lambda r: (-r["score"], r["word"])), target),
              "D_native_calls": row["D_native_calls"], "arms": {}}
    for key in ("C_ranked", "C_shuffled", "D_ranked", "D_shuffled"):
        arms = row[key]
        complete = arms["completed"]
        survivors = sorted((r for r in complete if r["status"] != "UNSAT"),
                           key=lambda r: (-r["priority"], r["word"]))
        without = sorted(complete, key=lambda r: (-r["score"], r["word"]))
        result["arms"][key] = {
            "true_rank": rank(survivors, target), "unfiltered_rank": rank(without, target),
            "terminal_guesses": len(complete), "terminal_survivors": len(survivors),
            "calls": len(arms["calls"]), "outcomes": dict(Counter(c[2] for c in arms["calls"])),
            "worker_seconds": sum(c[3] for c in arms["calls"]),
        }
    return result


def grade():
    stamp("B1_grade_start")
    seal_path = RECEIPTS / "B1_CANDIDATE_SEAL.json"
    seal = load(seal_path)
    freeze = load(check(RECEIPTS / "B1_FREEZE.json", seal["freeze"]))
    paths = [check(ROOT / pin["path"], pin) for pin in seal["files"]]
    graded = {}
    unsound = False
    for case in CASES:
        if case in seal["dropped_cases"]:
            continue
        rows = []
        for path in paths:
            if not path.name.startswith(f"B1_{case}_"):
                continue
            row = stats(path, freeze)
            rows.append(row)
            if not row["C_survival"] or not row["D_survival"]:
                unsound = True
                break
        graded[case] = {"boundaries": rows}
        if unsound:
            break
    for case, group in graded.items():
        rows = group["boundaries"]
        for arm in ("C", "D"):
            group[arm] = {
                "surviving": sum(row[f"{arm}_survival"] for row in rows),
                "tested": len(rows),
                "ranked_top20": sum((row["arms"][arm + "_ranked"]["true_rank"] or math.inf) <= 20 for row in rows),
                "unfiltered_top20": sum((row["arms"][arm + "_ranked"]["unfiltered_rank"] or math.inf) <= 20 for row in rows),
                "shuffled_top20": sum((row["arms"][arm + "_shuffled"]["true_rank"] or math.inf) <= 20 for row in rows),
                "survivor_ranks": [row["arms"][arm + "_ranked"]["true_rank"] for row in rows],
            }
        group["C"]["independent_lm_top20"] = sum(
            (row["C_independent_lm_rank"] or math.inf) <= 20 for row in rows)
    winners = [arm for arm in ("C", "D") if graded["en1"][arm]["ranked_top20"] >= 5]
    state = "STOP_UNSOUND" if unsound else "PASS" if winners else "STOP_THRESHOLD"
    save(RECEIPTS / "B1_RESULTS.json", {
        "status": state, "cases": graded, "dropped": seal["dropped_cases"],
        "winners": winners if not unsound else [], "seal": digest(seal_path),
        "checkpoint": stamp("B1_grade_checkpoint"),
    })
    print(state, {case: {arm: value[arm] for arm in ("C", "D")} for case, value in graded.items()},
          flush=True)


if __name__ == "__main__":
    commands = {"correctness": correctness, "timing": timing, "freeze": freeze_pilot,
                "generate": generate, "grade": grade}
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=commands)
    commands[parser.parse_args().stage]()
