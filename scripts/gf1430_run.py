"""Run and record the exact GAPFILL practice checks and frozen screen."""
import hashlib
from itertools import islice, product
from math import log2
import struct
import subprocess
import sys

import bl1427_run as watchdog
from gf1430_build import materialize
from gf1430_inputs import (CASES, NULL, OUT, PORT, ROOT, WORK, all_toy_rows,
                           blocked_runs, flat_key, intake, packet_native, toy)
from lb1394_common import load, pin, rows, verify_pin

HIST = ROOT / "results/valuefirst_1428_20261118"
PREV = ROOT / "generated/vf1428"
NARROW = ("--gf-l1249",)
K = 2000

watchdog.WORK = WORK
watchdog.OUT = OUT
before = watchdog.before
checkpoint = watchdog.checkpoint


def answer_file(tag, text):
    path = WORK / "inputs" / f"{tag}.letters"
    path.write_text("".join(" ".join(map(str, row)) + "\n" for row in text))
    return path


def job(tag, binary, packet, cap, *flags, narrow=True):
    return tag, [binary, packet, watchdog.result(tag), "--w4", "--w4-index",
                 *(NARROW if narrow else ()), *flags], cap


def check_gap_algorithm(binary, packet, text):
    stem = "toy_gaps"
    seconds = 30
    native = packet_native(stem, packet, seconds, n=7, a=2)
    letters = answer_file(stem, text)
    watchdog.run([job(stem, binary, native, seconds + 5, "--gf-screen", "gaps", letters)])
    model = (PORT / "lm_en.bin").read_bytes()
    records = [line.split("\t") for line in watchdog.result(stem).read_text().splitlines()]
    planted, candidates = 0, 0
    for run in blocked_runs(packet["crib"]):
        b, start, end = (run[key] for key in ("body", "start", "end"))
        assert run["bounded"]
        seen = [record for record in records if tuple(map(int, record[:3])) == (b, start, end)]
        crib = packet["crib"][b]
        left, right = start, end
        while left > 0 and start - left < 3 and crib[left - 1] >= 0:
            left -= 1
        while right < len(crib) and right - end < 3 and crib[right] >= 0:
            right += 1

        def score(filling):
            context = crib[left:start]
            total = 0.
            for x in (*filling, *crib[end:right]):
                code = 0
                for letter in context[-3:] + [x]:
                    code = 27 * code + letter
                offset = sum(27 ** i for i in range(1, min(4, len(context) + 1)))
                total += struct.unpack_from("<d", model, 8 * (offset + code))[0]
                context = context + [x]
            return total

        expected = sorted(product(range(2), repeat=end - start), key=lambda row: (-score(row), row))
        actual = [tuple(ord(x) - ord("a") for x in record[-1]) for record in seen]
        assert expected == actual
        truth = tuple(text[b][start:end])
        for rank, (record, filling) in enumerate(zip(seen, actual, strict=True), 1):
            assert int(record[3]) == rank and abs(float(record[5]) - score(filling)) < 1e-10
            if filling == truth:
                assert int(record[4]) > 0
                planted += 1
        candidates += len(actual)
    assert candidates == len(records)
    return dict(bounded_runs=planted, scored_fillings=candidates, independently_ranked=True,
                planted_fillings_survived=planted, output=pin(watchdog.result(stem)))


def stage0():
    before("STAGE0_START")
    inputs = intake()
    models = {name: pin(PORT / name) for name in ("lm_en.bin", "lm_fi.bin", "S_en.bin", "S_fi.bin")}
    checkpoint("INPUTS", cases=inputs, models=models)
    previous = load(HIST / "WALK_RULE.json")
    pinned_raw = verify_pin(previous["source"], PREV / "value.cpp")
    source = WORK / "gapfill.cpp"
    source.write_text(materialize((PREV / "value.cpp").read_text()))
    binary = watchdog.compile_native("gapfill", source, "-lcompression")

    # Unchanged W4 mode must reproduce the beginning of an actual value-first walk.
    old_packet = PREV / "inputs/value_en1.txt"
    native = WORK / "inputs/replay.native"
    lines = old_packet.read_text().splitlines()
    limits = lines[0].split()
    limits[3] = "120"
    lines[0] = " ".join(limits)
    native.write_text("\n".join(lines) + "\n")
    watchdog.run([job("replay", binary, native, 125, "--bl-walk", "--ro-diagnose", "--vf", narrow=False)])
    prefix_size = 5000

    def prefix(path):
        with path.open("rb") as stream:
            data = list(islice(stream, prefix_size))
        assert len(data) == prefix_size
        return hashlib.sha256(b"".join(data)).hexdigest()

    reference = PREV / "outputs/value_en1.json.order.tsv"
    observed = watchdog.result("replay", "order.tsv")
    assert prefix(observed) == prefix(reference)

    packet, key, expected, tried = toy()
    from cr1413_common import physical
    text = [[0, 1, 0, 1, 1, 0, 0, 1], [1, 1, 0, 0, 1]]
    assert physical(text, key, n=7, a=2) == packet["ciphertext"]
    census = packet_native("toy", packet, 30, n=7, a=2, keep=True)
    wrong_row = next(row for row in all_toy_rows()
                     if flat_key(dict(q=key["q"], T=[key["T"][0], row]), 7) not in expected)
    wrong = dict(q=key["q"], T=[key["T"][0], wrong_row])
    wrong_native = packet_native("wrong_row", packet, 30, n=7, a=2, key=wrong, keep=True)
    flags = ("--all-keys", "--gf-key-only")
    watchdog.run([job("toy", binary, census, 35, *flags),
                  job("wrong_row", binary, wrong_native, 35, *flags)])
    actual = load(watchdog.result("toy"))
    solutions = [tuple(key) for key in actual["solutions"]]
    assert actual["status"] == "ALL" and set(solutions) == expected and len(solutions) == len(expected)
    wrong_result = load(watchdog.result("wrong_row"))
    assert wrong_result["status"] == "UNSAT" and wrong_result["certified_completions"] == 0

    witnesses = {}
    for tags in (CASES[:2], CASES[2:]):
        calls = []
        for tag in tags:
            target = f"round_{tag}"
            p = load(WORK / "inputs" / f"{tag}.json")
            key = load(WORK / "inputs" / f"{tag}.witness.json")
            native = packet_native(target, p, 30, key=key, keep=True)
            calls.append(job(target, binary, native, 35, *flags))
        watchdog.run(calls)
        for tag in tags:
            target = f"round_{tag}"
            from cr1413_common import physical
            p = load(WORK / "inputs" / f"{tag}.json")
            expected_text = load(WORK / "inputs" / f"{tag}.witness.json")["plaintext"]
            native = load(watchdog.result(target))
            record, = rows(watchdog.result(target, "alltexts.jsonl"))
            witness = record["witness"]
            count = sum(len(row) for row in witness["plaintext"])
            assert native["status"] == "ALL" and native["certified_completions"] == 1 and count == 1027
            assert witness["plaintext"] == expected_text and physical(witness["plaintext"], witness) == p["ciphertext"]
            witnesses[tag] = dict(correct=count, messages=9, output=pin(watchdog.result(target)),
                                  certificate=pin(watchdog.result(target, "alltexts.jsonl")))
    checkpoint("STAGE0", status="PASS", propagator="1428 indexed solver with full L1249 catalogue",
               prior_source=pinned_raw, source=pin(source), binary=pin(binary),
               toy=dict(deck=7, compared_keys_after_first_emissions=tried, solution_count=len(expected),
                        status=actual["status"], wrong_legal_row=wrong_result["status"],
                        gap_check=check_gap_algorithm(binary, packet, text)),
               replay=dict(records=prefix_size, sha256=prefix(observed), case="1428 value-first en1",
                           reference=pin(reference), reference_packet=pin(old_packet),
                           packet=pin(WORK / "inputs/replay.native")),
               supplied_keys=witnesses)


def freeze():
    before("STAGE1_FREEZE_START")
    prerequisite = load(OUT / "STAGE0.json")
    assert prerequisite["status"] == "PASS"
    checkpoint(
        "SCREEN_FREEZE", status="FROZEN_BEFORE_SCREEN", stage0=pin(OUT / "STAGE0.json"),
        inputs=pin(OUT / "INPUTS.json"),
        code=[pin(ROOT / "scripts" / f"gf1430_{name}")
              for name in ("build.py", "screen.h", "inputs.py", "run.py")],
        cases=CASES, k=K, native_seconds_per_child=565,
        eligible="Maximal hidden runs immediately flanked by two supplied letters in the unchanged 385-position crib.",
        gap_score="Frozen bp1400 lm_en.bin or lm_fi.bin, the order-4 R2 model. Score the filling "
                  "and up to three consecutive supplied letters to its right, conditioned on up to "
                  "three consecutive supplied letters to its left. Deterministic lexical ties.",
        exact_filter="From the root, constrain the inverse deck cell and attach its letter's "
                     "transition for each candidate emission; propagate, then restore root.",
        control="Step 1428 left-only S (order 5), increasing packet body and hidden offset along "
                "the planted path, with exact propagation and automatic prefix closure. Forced "
                "letters have rank one and cost zero. Report full-tail costs separately. Compare "
                "only positions belonging to the same eligible bounded runs.",
        cost="Sum log2 of one-based surviving ranks. Rankings outside k or incomplete comparisons "
             "do not get manufactured ranks. Coverage is on all eligible runs; a missing rank "
             "cannot establish a finite cost gain. A packet with zero eligible runs has undefined "
             "recall and gain, and cannot qualify.",
        continuation="At least 3 of 4 plants must have a measured planted rank in the raw k-best "
                     "list for at least 95% of eligible runs and at least 7 bits lower cost than "
                     "the 1428 control on matching positions. Otherwise stop before Stage 2.",
        null="The untouched step 1400 shuffle is reserved for the conditional full panel.")


def summarize_control(tag, eligible, known_count):
    path = watchdog.result(f"left_{tag}")
    candidates = [list(map(int, line.split("\t"))) for line in path.read_text().splitlines()]
    assert all(1 <= post <= raw <= total and post <= kept
               for _, _, raw, post, total, kept in candidates)
    assert len({(body, offset) for body, offset, *_ in candidates}) == len(candidates)
    assert len(candidates) <= 1027 - known_count
    return dict(output=pin(path), decisions=len(candidates), forced=1027 - known_count - len(candidates),
                raw_cost_bits=sum(log2(row[2]) for row in candidates),
                cost_bits=sum(log2(row[3]) for row in candidates),
                top_counts={limit: sum(row[3] <= limit for row in candidates)
                            for limit in (1, 10, 100)},
                matching_position_cost_bits=(sum(log2(post) for b, t, _, post, *_ in candidates
                                                 if (b, t) in eligible) if eligible else None))


def screen():
    rule_path = OUT / "SCREEN_FREEZE.json"
    # A local commit does not suffice. Confirm the pinned bytes are reachable at origin/main.
    tracked = str(rule_path.relative_to(ROOT))
    on_remote = subprocess.check_output(["git", "show", f"origin/main:{tracked}"], cwd=ROOT, timeout=30)
    assert on_remote == rule_path.read_bytes()
    rule = load(rule_path)
    for spec in [rule["stage0"], rule["inputs"], *rule["code"]]:
        verify_pin(spec)
    before("STAGE1_START", 2300)
    binary = ROOT / verify_pin(load(OUT / "STAGE0.json")["binary"])["path"]
    by_case = {}
    for tags in (CASES[:2], CASES[2:]):
        jobs = []
        for tag in tags:
            packet = load(WORK / "inputs" / f"{tag}.json")
            spans = blocked_runs(packet["crib"])
            target = [r for r in spans if r["bounded"]]
            truth = load(WORK / "inputs" / f"{tag}.witness.json")["plaintext"]
            letters = answer_file(tag, truth)
            cap = rule["native_seconds_per_child"]
            native = packet_native(tag, packet, cap)
            by_case[tag] = (packet, spans, target, truth)
            jobs.append(job(f"left_{tag}", binary, native, cap + 10, "--gf-screen", "left", letters))
            if target:
                watchdog.run([job(f"gaps_{tag}", binary, native, cap + 10, "--gf-screen", "gaps", letters)])
        watchdog.run(jobs)
    result = {}
    for tag, (packet, spans, target, truth) in by_case.items():
        known_count = sum(x >= 0 for row in packet["crib"] for x in row)
        ranks = []
        if target:
            groups = {}
            for line in watchdog.result(f"gaps_{tag}").read_text().splitlines():
                b, start, end, raw, post, _, letters = line.split("\t")
                key = int(b), int(start), int(end)
                groups.setdefault(key, []).append((int(raw), int(post), letters))
            for r in target:
                b, start, end = (r[key] for key in ("body", "start", "end"))
                planted = "".join(chr(x+97) for x in truth[b][start:end])
                matches = [(raw, post) for raw, post, letters in groups[b, start, end] if letters == planted]
                rank, post = matches[0] if matches else (None, None)
                if rank and not post:
                    raise RuntimeError(f"{tag}: true gap lost by propagation")
                ranks.append(dict(**r, raw=rank, surviving=post))
        eligible = {(r["body"], t) for r in target for t in range(r["start"], r["end"])}
        left = summarize_control(tag, eligible, known_count)
        gap_cost = sum(log2(r["surviving"]) for r in ranks) if ranks and all(r["surviving"] for r in ranks) else None
        recall = sum(r["raw"] is not None for r in ranks)/len(ranks) if ranks else None
        gain = None if gap_cost is None else left["matching_position_cost_bits"] - gap_cost
        top = {name: {limit: sum(r[name] is not None and r[name] <= limit for r in ranks)/len(ranks)
                      for limit in (1, 10, 100)} if ranks else None for name in ("raw", "surviving")}
        result[tag] = dict(known_characters=known_count, bounded_runs=len(target),
                           unbounded_runs=[r for r in spans if not r["bounded"]],
                           ranks=ranks, top_shares=top, k_recall=recall, gap_cost_bits=gap_cost,
                           left_control=left, gain_bits=gain,
                           passes=bool(recall is not None and recall >= .95 and gain is not None and gain >= 7))
    passed = sum(row["passes"] for row in result.values())
    checkpoint("STAGE1", status="CONTINUE" if passed >= 3 else "STOP_SCREEN_RULE",
               cases=result, passing=passed, required=3, rule=pin(rule_path))


if __name__ == "__main__":
    watchdog.initialize()
    commands = {"stage0": stage0, "freeze": freeze, "screen": screen}
    commands[sys.argv[1]]()
