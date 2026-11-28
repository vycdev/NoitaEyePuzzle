"""Shrink native Separator16 refutations into verified support-only rules."""

import argparse
from collections import Counter
from itertools import combinations
import json
from math import comb
from random import Random
import resource
import shutil
from statistics import median
import time

from bc1958_run import postfork_shuffle
from cc1976_run import check_witness
from cl1985_run import (BINARY, DECKS, LAUNCHER, OUT, ROOT, SB, SH, WORK, begin,
                        checkpoint, input_ref, launch, native_check, practice)
from ft1578_runtime import environment, pin, read, verify, write
from sb1982_opening import coordinates
from sb1982_run import make_packet, prepare_branch
from sb1982_toys import make_toy, oracle
from su1981_run import case_paths, move_support

FREEZE = OUT / "PILOT_FREEZE.json"
COHORTS = (*DECKS, "EN1-W4", "EN1-shuffle")
FULL_CAP = 10
PROBE_CAP = 0.045
VERIFY_CAP = 3
PASS_CPU = 2.15
SHUFFLE_SEED = 198501284
SAMPLE_COUNT = 65536
SAMPLE_SEED = "cl1985-v1/exact-width-sample"
TOY_COUNT = 12


def clock_cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + children.ru_utime + children.ru_stime


def support_relative(pull, origin):
    return tuple(sorted((p - origin) % len(pull) for p in move_support(pull)))


def deck(label, k=24):
    family, _, kind = label.partition("-")
    case, answer = practice(family, "W4" if kind == "W4" else "plant")
    reference = support_relative(answer["separator_row"], answer["sites"][-1])
    extra = {}
    if kind == "shuffle":
        case["ciphertext"], attempts = postfork_shuffle(case, k, SHUFFLE_SEED)
        extra["shuffle_attempts"] = attempts
    packet, truth = make_packet(case["ciphertext"], answer["plaintext"],
                                case["n"], case["a"], 16, k, "pattern")
    packet["sites"][-1] = 0
    return packet, reference, truth if not kind else None, extra


def proposal_samples(label, n, support):
    outside = tuple(sorted(set(range(n)) - set(support)))
    rng = Random(f"cl1985-v1/{label}/near")
    seen = set()
    for distance in (1, 2):
        for ordinal in range(1, 6):
            while True:
                proposed = tuple(sorted(set(support) - set(rng.sample(support, distance)) |
                                        set(rng.sample(outside, distance))))
                if proposed not in seen:
                    seen.add(proposed)
                    break
            yield f"near{distance}-{ordinal:02}", proposed
    rng = Random(f"cl1985-v1/{label}/random")
    for ordinal in range(1, 11):
        while True:
            proposed = tuple(sorted(rng.sample(range(n), len(support))))
            if proposed not in seen and proposed != support:
                seen.add(proposed)
                break
        yield f"random-{ordinal:02}", proposed


def full_assignment(n, support):
    inside = set(support)
    return frozenset(p + 1 if p in inside else -(p + 1) for p in range(n))


def mask(cards):
    return sum(1 << p for p in cards)


def excluded_probability(core, n, width):
    inside = sum(x > 0 for x in core)
    return comb(n - len(core), width - inside) / comb(n, width)


def sample_supports(n, width):
    rng = Random(SAMPLE_SEED)
    return [mask(rng.sample(range(n), width)) for _ in range(SAMPLE_COUNT)]


def excluded_count(core, samples):
    inside = mask(x - 1 for x in core if x > 0)
    outside = mask(-x - 1 for x in core if x < 0)
    return sum(s & inside == inside and not s & outside for s in samples)


def refuted(receipt):
    return (receipt["status"] == "KEYLESS" and receipt["exhausted"] and
            receipt["mechanical_keys"] == 0)


class NativeDeck:
    def __init__(self, packet, folder, end):
        self.packet = packet
        self.end = end
        self.folder = folder
        self.base = prepare_branch(folder / "packet", packet)
        rows = self.base["wire"].read_text().splitlines(keepends=True)
        self.header = "".join(rows[:4])
        self.suffix = "".join(rows[6:])
        self.scratch = case_paths(folder / "probe")

    def check(self, literals, cap, paths=None):
        if paths is None:
            paths = self.scratch
        inside = sorted(lit - 1 for lit in literals if lit > 0)
        outside = sorted(-lit - 1 for lit in literals if lit < 0)
        paths["wire"].write_text(
            self.header + coordinates(inside) + coordinates(outside) + self.suffix)
        status = native_check(BINARY, paths, cap, self.end)
        if refuted(status):
            assert paths["keys"].stat().st_size == 0
        return status

    def check_witness(self, paths, support):
        witness = json.loads(paths["keys"].read_text())
        assert move_support(witness["separator_row"]) == list(support)
        check_witness(self.packet, witness, set())
        return pin(paths["keys"])


def delete_groups(deck, core, order, deadline, outcomes, cache):
    """Try dropping a whole group, bisecting any group that cannot be dropped."""
    if not order or clock_cpu() >= deadline:
        return core
    smaller = core.difference(order)
    if smaller not in cache:
        status = deck.check(smaller, PROBE_CAP)
        outcomes[status["status"]] += 1
        cache[smaller] = refuted(status)
    if cache[smaller]:
        return smaller
    if len(order) == 1:
        return core
    mid = len(order) // 2
    core = delete_groups(deck, core, order[:mid], deadline, outcomes, cache)
    return delete_groups(deck, core, order[mid:], deadline, outcomes, cache)


def shrink(deck, support, tag, proof_paths):
    """Use exactly-width equivalences to start three deletion sweeps."""
    start = clock_cpu()
    n, width = deck.packet["n"], deck.packet["width"]
    full = full_assignment(n, support)
    positive = frozenset(x for x in full if x > 0)
    negative = full - positive
    # Either half alone fixes the original support by the exact width.
    cache = {full: True, positive: True, negative: True}
    best = positive
    outcomes = Counter()
    for mode, original in (("in", positive), ("out", negative), ("mixed", full)):
        deadline = clock_cpu() + PASS_CPU
        order = sorted(original)
        Random(f"cl1985-v1/{tag}/{mode}").shuffle(order)
        core = delete_groups(deck, original, order, deadline, outcomes, cache)
        if (len(core), -excluded_probability(core, n, width), sorted(core)) < (
                len(best), -excluded_probability(best, n, width), sorted(best)):
            best = core
        if not best:
            break
    # A fresh process receives only the final literals and frozen base packet.
    proof = deck.check(best, VERIFY_CAP, proof_paths)
    if not refuted(proof):
        raise AssertionError(f"{tag}: final core failed independent verification: {proof['status']}")
    return dict(core=sorted(best), shrink_cpu_seconds=round(clock_cpu() - start, 6),
                probes=dict(sorted(outcomes.items())), verification_nodes=proof["nodes"],
                verification_cpu_seconds=proof["cpu_seconds"],
                verification_wire=pin(proof_paths["wire"]))


def try_support(deck, support, tag):
    full = full_assignment(deck.packet["n"], support)
    folder = deck.folder / "cases" / tag
    initial = case_paths(folder / "full")
    status = deck.check(full, FULL_CAP, initial)
    row = dict(tag=tag, support=list(support), full_status=status["status"],
               full_nodes=status["nodes"], full_cpu_seconds=status["cpu_seconds"])
    if refuted(status):
        row.update(shrink(deck, support, tag, case_paths(folder / "proof")))
    elif status["status"] == "KEY_LIMIT":
        row["witness"] = deck.check_witness(initial, support)
    elif status["status"] != "CAPPED":
        raise AssertionError((tag, status))
    return row


def freeze():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    begin(1, 3600)
    assert not FREEZE.exists()
    history = read(SH / "STAGE0.json")["plants"]
    specs = [history[label]["answer"] for label in DECKS]
    specs += [history[label]["packets"][kind]
              for label, kind in (("EN1", "plant"), ("FI1", "plant"), ("EN1", "W4"))]
    for spec in specs:
        input_ref(spec)
    sources = ("cl1985_run.py", "cl1985_pilot.py", "sb1982_v1.cpp", "sb1982_run.py",
               "sb1982_pilot.py", "sb1982_opening.py", "sb1982_toys.py", "su1981_run.py",
               "su1981_toys.py", "ss1981_score.py", "bc1958_run.py", "cc1976_run.py",
               "sf1965_run.py", "jl1966_cases.py", "ra1941_practice.py", "ft1578_runtime.py",
               "jl1966_limit.c", "sh1723_limit.c")
    write(FREEZE, dict(
        solver="cl1985-v1", native=pin(BINARY), launcher=pin(LAUNCHER),
        dependencies=[pin(ROOT / "scripts" / name) for name in sources],
        archived_packets=specs, intake=pin(OUT / "STAGE0.json"),
        old_ladder=pin(SB / "PILOT_FREEZE.json"),
        model="Separator16 with the space reader fixed at relative site zero",
        crib="Equality pattern and space class through K24 in each message",
        packet_policy="Practice decks only. No Eye input. Native packets contain no answers.",
        cohorts=list(COHORTS), shuffle_seed=SHUFFLE_SEED,
        proposal_draw="Five unique one-replacement, five unique two-replacement, ten distinct "
                      "uniform 16-card subsets excluding the reference and earlier draws. "
                      "The controls use EN1's reference support to define proximity.",
        sign="Card p is +(p+1) for required in and -(p+1) for required out. "
             "The learned rule is the disjunction of the signs reversed.",
        shrink_rule="After native exhaustion, try three independently seeded group-deletion "
                    "sweeps from positives only, negatives only, and the full assignment. "
                    "Each single-sign start fixes the proposal by cardinality. Test by dropping "
                    "a group, bisect failed tests, cache outcomes within one proposal, keep "
                    "literals on cap, select shortest verified candidate (exact exclusion "
                    "breaks ties). Recheck it in a fresh native process with every omitted card free.",
        cpu_caps=dict(full=FULL_CAP, probe=PROBE_CAP, verify=VERIFY_CAP, per_sweep=PASS_CPU),
        toys=dict(count=TOY_COUNT, seed_start=19850000,
                  rule="Exhaust all supports and all oracle keys in the space-zero gauge. "
                       "Recheck every learned core and every selected witness."),
        sampling=dict(draws=SAMPLE_COUNT, seed=SAMPLE_SEED, width=16,
                      exact_probability="choose(83-core size,16-positive count)/choose(83,16)"),
        gate="At least one practice deck has a median verified core size at most 12 "
             "and median shrink CPU at most 10. No verified core may match the known legal "
             "support of its packet; all toy and control proof checks must pass.",
        workers=1, launch_floor_bytes=6 << 30, hard_memory_bytes=5 << 30,
        stage_awake_seconds=3600,
    ))


def require_freeze(path, end):
    git = shutil.which("git")
    relative = path.relative_to(ROOT)
    commit = launch([git, "log", "-1", "--format=%H", "--", relative], end, 30,
                    capture_output=True, text=True).stdout.strip()
    assert commit
    launch([git, "diff", "--exit-code", commit, "--", relative], end, 30)
    launch([git, "fetch", "origin", "main"], end, 90)
    launch([git, "merge-base", "--is-ancestor", commit, "FETCH_HEAD"], end, 30)
    return commit


def toy_checks(end):
    results = []
    for i in range(TOY_COUNT):
        seed, width = 19850000 + i, 2 + i % 3
        cipher, words, q, pull, sites = make_toy(seed, width)
        packet, _ = make_packet(cipher, words, 6, 3, width, 2 + i % 6, "pattern")
        packet["sites"][-1] = 0
        keys = oracle(cipher, width, packet["crib"], {"all": (set(), set())}, end)["all"]
        zero = [(q, pull, sites) for q, pull, sites in keys if sites[-1] == 0]
        oracle_supports = {tuple(move_support(move)) for _, move, _ in zero}
        offset = sites[-1]
        planted = support_relative(pull, offset)
        # Compare the complete normalized physical key, then audit every rule against
        # the membership assignment of every oracle key.
        rotated = (tuple(q[(p + offset) % 6] for p in range(6)),
                   tuple((pull[(p + offset) % 6] - offset) % 6 for p in range(6)),
                   tuple((p - offset) % 6 for p in sites))
        assert rotated in zero
        legal = [full_assignment(6, move_support(move)) for _, move, _ in zero]
        single = NativeDeck(packet, WORK / "toys" / f"{i:02}", end)
        rows = []
        for ordinal, support in enumerate(combinations(range(6), width)):
            row = try_support(single, support, f"toy-{i:02}-{ordinal:02}")
            if support in oracle_supports:
                assert row["full_status"] == "KEY_LIMIT"
            else:
                core = set(row["core"])
                assert all(not core <= assignment for assignment in legal)
                assert not core <= full_assignment(6, planted)
            rows.append(row)
        results.append(dict(seed=seed, oracle_keys=len(zero), oracle_supports=len(oracle_supports),
                            checks=len(rows), rules=sum("core" in row for row in rows),
                            core_sizes=dict(Counter(len(row["core"]) for row in rows if "core" in row))))
    checkpoint("TOYS", status="PASS", cases=results,
               oracle_keys=sum(row["oracle_keys"] for row in results),
               checked_supports=sum(row["checks"] for row in results),
               verified_rules=sum(row["rules"] for row in results))


def summarize(rows):
    cores = [row for row in rows if "core" in row]
    if not cores:
        return dict(proposals=len(rows), verified_cores=0)
    size = [len(row["core"]) for row in cores]
    cpu = [row["shrink_cpu_seconds"] for row in cores]
    excluded = [row["sampled_excluded_count"] / SAMPLE_COUNT for row in cores]
    exact = [row["exact_excluded_fraction"] for row in cores]
    return dict(proposals=len(rows), verified_cores=len(cores), median_size=median(size),
                max_size=max(size), min_size=min(size), median_shrink_cpu=median(cpu),
                total_shrink_cpu=sum(cpu), max_shrink_cpu=max(cpu),
                median_sampled_excluded_fraction=median(excluded),
                max_sampled_excluded_fraction=max(excluded),
                median_exact_excluded_fraction=median(exact),
                max_exact_excluded_fraction=max(exact))


def run():
    end = begin(1, 3600)
    spec = read(FREEZE)
    assert spec is not None
    commit = require_freeze(FREEZE, end)
    for item in (*spec["dependencies"], spec["launcher"], spec["native"], spec["intake"],
                 spec["old_ladder"]):
        verify(item)
    for item in spec["archived_packets"]:
        input_ref(item)
    toy_checks(end)
    sample = sample_supports(83, 16)
    cohorts = {}
    for label in COHORTS:
        packet, support, truth, extra = deck(label)
        single = NativeDeck(packet, WORK / "pilot" / label, end)
        rows = []
        try:
            for tag, proposal in proposal_samples(label, packet["n"], support):
                row = try_support(single, proposal, tag)
                if "core" in row:
                    if truth is not None:
                        assert not set(row["core"]) <= full_assignment(83, support)
                    row["sampled_excluded_count"] = excluded_count(row["core"], sample)
                    row["exact_excluded_fraction"] = excluded_probability(row["core"], 83, 16)
                rows.append(row)
                write(single.folder / "cores.json", rows)
        finally:
            cohorts[label] = dict(summary=summarize(rows), cases=rows, **extra,
                                  packet=pin(single.base["wire"]),
                                  near=summarize([r for r in rows if r["tag"].startswith("near")]),
                                  random=summarize([r for r in rows if r["tag"].startswith("random")]))
            checkpoint("PILOT_PROGRESS", status="RUNNING", cohorts=cohorts, freeze_commit=commit)
    gate = [label for label in DECKS if (
        (summary := cohorts[label]["summary"])["verified_cores"] > 0 and
        summary["median_size"] <= 12 and summary["median_shrink_cpu"] <= 10)]
    checkpoint("STAGE1", status="PASS" if gate else "GATE_STOP", gate_decks=gate,
               cohorts=cohorts, freeze_commit=commit, samples=SAMPLE_COUNT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "run"))
    args = parser.parse_args()
    environment(WORK / "cache")
    (freeze if args.action == "freeze" else run)()


if __name__ == "__main__":
    main()
