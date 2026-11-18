"""Run and certify the frozen two-beam OPENROW38 development portfolio."""

from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import hashlib
import itertools
import json
import os
import signal
import subprocess
import sys

from op1410_common import (
    BUILD, G, OLD, R, ROOT, ROW_EXTRA_CAP, awake, bankread, bankwrite, check_pin,
    certificate, checkpoint, encrypt, extract, known_prefixes, legal, physical, pin,
    read, readers, run, serialize, study_inputs, verified_answer, write,
)
from op1410_support import catalogue, legal_rows

import numpy as np

WIDTHS = {"original": 20000, "wider": 60000}
STOCK = {
    "original": ROOT / "generated/rb1388/refill",
    "wider": ROOT / "generated/bf1396/refill",
}
PANEL = ("EN_a", "EN_b", "EN_c", "FI0", "FI_b", "FI_c", "gate_null", "Q25_EN", "Q25_FI")
STAGE3 = ("EN_c", "EN_a", "gate_null")
PORT_FREEZE = ROOT / "results/bankport3_1400_20261118/PORTFOLIO_FREEZE.json"
GUARD = ROOT / "results/guard38_1404_20261118/GUARD_THRESHOLDS.json"
FLOOR = -2.46
MARGIN = .00533242767891994
MIN_CORRECT = 1007
DECODE_CAP = 1200
PROBE_CAP = 120
ALPHABET = 27
CANDIDATES = ("worst_message",)

extract("mc1383_run.py", {"applyrule"}, globals())
extract("fb1385_run.py", {"parse_input"}, globals())
extract("bp1400_run.py", {"key_tuple", "flat", "scores", "matrix", "verify_batch"}, globals())
extract("gd1404_guard.py", {"table", "gram_indices", "features", "allows"}, globals())


@lru_cache
def panel_inputs():
    saved = read(BUILD / "SAVED_INPUTS.json")["cases"]
    outlook = study_inputs()
    result = {}
    for tag in PANEL:
        build = BUILD / f"BUILD_{tag}.json"
        result[tag] = dict(packet=outlook[tag]["packet"] if tag in outlook else saved[tag]["packet"],
                           bridge=read(build)["variants"]["bridge"]["bank"], build=pin(build))
    return result


def flag_row(eligible):
    return sorted((j for j, count in enumerate(eligible) if j and count > ROW_EXTRA_CAP),
                  key=lambda j: (-eligible[j], j))[:2]


def define():
    assert read(R / "STAGE1.json")["status"] == "GO"
    checkpoint("STAGE2_BEGIN", status="RUNNING")
    paper = read(PORT_FREEZE)
    assert paper["cap_rule"] and paper["widths"] == WIDTHS
    assert paper["wall_cap_each_seconds"] == DECODE_CAP
    assert paper["R0_strict_gap"] == MARGIN and paper["readability_floor"] == FLOOR
    sources = ("op1410_common.py", "op1410_support.py", "op1410_open.inc", "op1410_compile.py",
               "op1410_portfolio.py", "op1410_quarter.py", "fb1385_refill.cpp",
               "bf1396_refill.cpp", "tt1298_search.cpp", "ng1381_support.h", "bp1400_run.py",
               "bp1400_build.py", "mc1383_run.py", "sl1403_rule.py", "gd1404_guard.py",
               "fg1389_run.py", "bb1406_run.py", "bb1406_expand.cpp", "bb1406_probe.cpp",
               "tt1298_child.py", "rx1254_soft.py", "nh1266_soft.py")
    runtime = [*STOCK.values(), *(ROOT / "generated/rb1388" / name for name in
                                  ("search", "lm_en.bin", "lm_fi.bin", "S_en.bin", "S_fi.bin"))]
    cutoffs = read(GUARD)["cutoffs"]["worst_message"]
    panel = panel_inputs()
    for batch in panel.values():
        for spec in batch.values():
            check_pin(spec)
    checkpoint("DESIGN_FREEZE", status="FROZEN_BEFORE_DECODING",
               flags="Zero-based nonzero letter with more than 16,384 Bridge eligible additions. "
                     "Take at most two, ordered by descending eligibility then ascending letter.",
               variant="One delayed open-row variant in both beams. Keep all Bridge rows; expose the "
                       "full legal catalogue for each flagged row and use it in exact domain propagation.",
               branch="Keep the original closed-row and naming priority. With those prefix cells fixed, "
                      "resolve still-open crib rows by ascending letter. Use the trace's needed cell "
                      "for suffix-only work. Filter all rows by current domains and exact replay of "
                      "every known prefix position when reset names and other prefix moves are fixed. "
                      "For up to 256 supported rows per node, enqueue Bridge rows first, then additions "
                      "in inherited catalogue order. Over 256, use the original binary cell split "
                      "without dropping rows. Beam score and frontier eviction are unchanged.",
               preprocessing="Apply the same 120 s crib-only Bridge singleton filter to both beams, "
                             "passing its sound domains and using the original bank with OPEN supplements.",
               no_flags="Use the unmodified 1400 binaries with the Bridge bank.",
               selection=dict(rule="R0", gap=MARGIN, floor=FLOOR, guard="worst_message", cutoffs=cutoffs,
                              pool="All verified certificates in original then wider emission order. "
                                   "Deduplicate by complete key."),
               success=dict(required_correct=MIN_CORRECT, all_messages_reencrypted=9,
                            null="Both beams have an unpruned, completed endpoint and the guard abstains."),
               beams=WIDTHS, budget_per_beam_seconds=DECODE_CAP, workers=2,
               stage3=STAGE3, quarter=dict(cases=["Q25_EN", "Q25_FI", "Q25_null"],
                   minimum_remaining_seconds=3600, null_parent="Q25_EN", null_seed=14102500,
                   pool_seeds=list(range(14102510, 14102516)), pool_caps=[1200]*3 + [600]*3,
                   null_method="1404 matched ciphertext-suffix shuffle with unchanged prefixes, "
                               "per-message suffix multiset and no adjacent equality."),
               panel=panel, prior=pin(PORT_FREEZE), guard=pin(GUARD), support=pin(R / "STAGE1.json"),
               sources=[pin(ROOT / "scripts" / name) for name in sources],
               runtime=[pin(path) for path in runtime], binaries=pin(R / "BINARIES.json"))


def verify_design():
    path = R / "DESIGN_FREEZE.json"
    relative = path.relative_to(ROOT)
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", relative],
                                     cwd=ROOT, text=True).strip()
    assert commit and subprocess.check_output(["git", "show", f"{commit}:{relative}"],
                                                cwd=ROOT) == path.read_bytes()
    design = read(path)
    for spec in [*design["sources"], *design["runtime"], design["prior"], design["guard"],
                 design["binaries"], design["support"]]:
        check_pin(spec)
    return design, commit


def panel_flags():
    design, commit = verify_design()
    rows = {}
    for tag, inputs in design["panel"].items():
        build = read(check_pin(inputs["build"]))
        eligible = build["variants"]["bridge"]["eligible_additions"]
        flags = flag_row(eligible)
        missing = [14] if tag in study_inputs() else ([] if tag != "gate_null" else None)
        rows[tag] = dict(flags=flags, flag_count=len(flags), eligible=[eligible[j] for j in flags],
                         missing=missing, covered=None if missing is None else set(missing) <= set(flags))
    checkpoint("STAGE2", status="FROZEN", freeze_commit=commit, cases=rows)
    return rows


def prepare_case(tag, packet, bridge, flags):
    bank = bankread(bridge)
    active = bank.copy()
    if flags:
        all_rows = catalogue(packet["n"])
        for letter in flags:
            rows = legal_rows(all_rows, letter, packet["readers"])
            active[letter] = [tuple(map(int, row)) for row in rows]
            assert set(bank[letter]) <= set(active[letter])
    bank_path = G / "banks" / f"{tag}_decoder.bank"
    bankwrite(bank_path, active, packet["n"])
    known = known_prefixes(packet)
    probe = dict(packet, crib=[text for text, _ in known], ciphertext=[ct for _, ct in known])
    label = tag + "_decoder_probe"
    source = serialize(probe, label, PROBE_CAP, bank_path)
    out = G / "outputs" / (label + ".json")
    seconds = run([OLD / "condition", source, out, "bridge"], label, PROBE_CAP + 15)
    stats = read(out)
    assert stats["status"] in {"ROUND_DONE", "UNSAT", "CAPPED"}
    domains = out.with_suffix(".json.domains")
    return bank_path, domains, dict(receipt=pin(out), bank=pin(bank_path), domains=pin(domains),
                                    status=stats["status"], seconds=seconds)


def timed(args, label, cap, *, cap_is_result=False):
    start = awake()
    remaining = read(R / "START.json")["start_awake"] + 14400 - start
    if remaining < cap + 30:
        raise TimeoutError(f"Insufficient awake time for {label} at its frozen cap")
    with (G / "tmp" / (label + ".log")).open("w") as out:
        proc = subprocess.Popen(args, cwd=ROOT, stdout=out, stderr=subprocess.STDOUT,
                                start_new_session=True)
        capped = False
        try:
            proc.wait(timeout=cap)
        except subprocess.TimeoutExpired:
            capped = True
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
    stats = dict(awake_seconds=awake() - start, watchdog_capped=capped,
                 returncode=proc.returncode, pid=proc.pid, child_reaped=True)
    if (capped and not cap_is_result) or (not capped and proc.returncode):
        raise RuntimeError((label, stats, (G / "tmp" / (label + ".log")).read_text()[-3000:]))
    return stats


def run_beam(tag, beam, packet, bank, domains, bridge, flags, cap=DECODE_CAP):
    label = tag + "_" + beam
    source = serialize(packet, label, cap, bank)
    lines = source.read_text().splitlines()
    lines[-1] = str(WIDTHS[beam])
    source.write_text("\n".join(lines) + "\n")
    output = G / "outputs" / (label + ".json")
    stream = output.with_suffix(".json.texts.jsonl")
    assert not output.exists() and not stream.exists()
    if flags:
        binary = check_pin(read(R / "BINARIES.json")["beams"][beam]["binary"])
        extra = ["--open-mask", str(sum(1 << letter for letter in flags)), "--bridge-bank", bridge]
    else:
        binary, extra = STOCK[beam], []
    args = [binary, source, output, "--freq-order", "--domains", domains, *extra]
    timing = timed(args, label, cap, cap_is_result=True)
    fields = ("status", "elapsed_seconds", "nodes", "beam_pruned", "distinct_texts",
              "frontier_cap", "invalid_suffixes", "root_fixed", "best_search_fixed",
              "first_certificate_seconds", "open_row_branches", "open_row_fills",
              "open_replay_rejects", "open_cell_splits")
    native = read(output) if output.is_file() else {}
    return dict(beam=beam, input=pin(source), output=pin(output) if native else None,
                stream=pin(stream) if stream.exists() else None, **timing,
                native={key: native[key] for key in fields if key in native})


def witnesses(receipt, cap):
    if receipt["stream"] is None:
        return
    with check_pin(receipt["stream"]).open("rb") as stream:
        for line in stream:
            if not line.endswith(b"\n"):
                assert receipt["watchdog_capped"]
                break
            record = json.loads(line)
            if record["seconds"] <= cap:
                yield record["witness"]


def evaluate(tag, packet, bank, receipts, cap=DECODE_CAP):
    allowed = [set(rows) for rows in bankread(bank)]
    p = parse_input(check_pin(receipts[0]["input"]))
    pooled = {}
    counts = {}
    for receipt in receipts:
        beam = receipt["beam"]
        count = 0
        rows = witnesses(receipt, cap)
        while batch := list(itertools.islice(rows, 256)):
            verify_batch(batch, p, allowed)
            for candidate in batch:
                key = key_tuple(candidate)
                if key not in pooled:
                    pooled[key] = (candidate, [])
                else:
                    assert flat(pooled[key][0]) == flat(candidate)
                if beam not in pooled[key][1]:
                    pooled[key][1].append(beam)
            count += len(batch)
        if not receipt["watchdog_capped"]:
            assert count == receipt["native"]["distinct_texts"]
        counts[beam] = count
    records = list(pooled.values())
    raw = [w for w, _ in records]
    texts = matrix(raw, p)
    lm5 = np.array([w["S_unknown_mean"] for w in raw])
    if len(raw):
        assert np.max(np.abs(lm5 - scores(texts, p, 5))) < 1e-9
    lm4 = scores(texts, p, 4)
    selected = applyrule("R0", texts, lm5, lm4)
    known = [[x is not None for x in message] for message in packet["crib"]]
    guarded = False
    selected_data = None
    if selected is not None:
        language = packet["language"]
        cutoffs = read(GUARD)["cutoffs"]["worst_message"]
        quality = features(texts[selected], known, language, ("worst_message",))
        guarded = allows("worst_message", cutoffs, quality, language, known)
        selected_data = dict(order4=float(lm4[selected]), order5=float(lm5[selected]),
                             worst_message=quality["worst_message"], threshold=cutoffs[language],
                             beams=records[selected][1],
                             text_sha256=hashlib.sha256(texts[selected].tobytes()).hexdigest())
    seal = G / "outputs" / f"{tag}_selection.json"
    write(seal, dict(returned=guarded, selected=None if selected is None else raw[selected]))
    outcome = dict(certificates=counts, pooled_keys=len(records), certificates_verified=sum(counts.values()),
                   complete=all(not item["watchdog_capped"] and
                                item["native"].get("status") in {"UNSAT", "ALL"} and
                                item["native"].get("beam_pruned", 0) == 0 for item in receipts),
                   r0_selected=selected_data, guarded_return=guarded, selection=pin(seal))
    return outcome, texts, selected


def reference(tag, packet):
    if tag in {"gate_null", "Q25_null"}:
        return None, None
    if tag in study_inputs():
        spec = study_inputs()[tag]["answer"]
        return verified_answer(packet, spec), spec
    assert tag == "EN_a"
    path = ROOT / "generated/sl1403/opened_EN_a.json"
    witness = read(path)
    assert legal(witness, packet["n"], packet["a"])
    return dict(key={name: witness[name] for name in ("q", "T")},
                plaintext=witness["plaintext"]), pin(path)


def decode_case(tag, packet, bridge, flags):
    start = awake()
    checkpoint(f"DECODE_{tag}_BEGIN", case=tag, flags=flags, bridge=pin(bridge))
    bank, domains, probe = prepare_case(tag, packet, bridge, flags)
    with ThreadPoolExecutor(max_workers=2) as workers:
        futures = [workers.submit(run_beam, tag, beam, packet, bank, domains, bridge, flags)
                   for beam in WIDTHS]
        receipts = [job.result() for job in futures]
    checkpoint(f"SEALED_{tag}", case=tag, beams=receipts, prefilter=probe)
    outcome, texts, selected = evaluate(tag, packet, bank, receipts)
    checkpoint(f"SELECTED_{tag}", case=tag, **outcome)
    answer, reference_pin = reference(tag, packet)
    outcome["reference"] = reference_pin
    outcome["characters_correct"] = outcome["r0_characters_correct"] = outcome["best_certificate_correct"] = None
    if answer is not None:
        assert legal(answer["key"], packet["n"], packet["a"])
        assert physical(answer["plaintext"], answer["key"], packet["n"]) == packet["ciphertext"]
        wanted = np.array(list(itertools.chain.from_iterable(answer["plaintext"])), dtype=np.uint8)
        correct = np.count_nonzero(texts == wanted, axis=1)
        outcome["best_certificate_correct"] = int(correct.max()) if len(correct) else None
        if selected is not None:
            outcome["r0_characters_correct"] = int(correct[selected])
            if outcome["guarded_return"]:
                outcome["characters_correct"] = int(correct[selected])
    outcome["success"] = ((outcome["characters_correct"] or 0) >= MIN_CORRECT if answer else
                          outcome["complete"] and not outcome["guarded_return"])
    outcome["flags"] = flags
    outcome["seconds"] = awake() - start
    checkpoint(f"CASE_{tag}", case=tag, **outcome)
    return dict(case=tag, **outcome)


def stage3():
    design, commit = verify_design()
    assert read(R / "STAGE2.json")["freeze_commit"] == commit
    checkpoint("STAGE3_BEGIN", status="RUNNING")
    if not (R / "TOY_BEAMS.json").is_file():
        beam_toy()
    flags = read(R / "STAGE2.json")["cases"]
    results = []
    for tag in STAGE3:
        inputs = design["panel"][tag]
        packet = read(check_pin(inputs["packet"]))
        assert sum(len(text) for text, _ in known_prefixes(packet)) == 385
        existing = R / f"CASE_{tag}.json"
        results.append(read(existing) if existing.exists() else decode_case(
            tag, packet, check_pin(inputs["bridge"]), flags[tag]["flags"]))
    checkpoint("STAGE3", status="PASS" if all(row["success"] for row in results) else "FAIL",
               cases=results)


def beam_toy():
    n, a = 7, 3
    sites = readers(n, a)
    identity = tuple(range(n))
    moves = [identity, (0, 1, 2, 4, 5, 3, 6), (0, 1, 4, 3, 2, 6, 5)]
    text = [[0, 1, 0, 2, 1, 2], [1, 1, 2, 0, 1, 0], [2, 0, 2, 1, 0, 2]]
    q = [2, 5, 1, 6, 0, 3, 4]
    packet = dict(n=n, a=a, readers=sites, language="en",
                  ciphertext=encrypt(text, dict(q=q, T=moves), n, a),
                  crib=[row[:2] + [None] * (len(row) - 2) for row in text])
    assert moves[1] != identity
    bridge = G / "banks" / "toy_bridge.bank"
    bankwrite(bridge, [[identity], [identity], [moves[2]]], n)
    bank, domains, _ = prepare_case("toy", packet, bridge, [1])
    results = []
    for beam in WIDTHS:
        expected = run_beam("toy_stock", beam, packet, bank, domains, bridge, [], cap=30)
        actual = run_beam("toy_open", beam, packet, bank, domains, bridge, [1], cap=30)
        lists = []
        for receipt in (expected, actual):
            assert not receipt["watchdog_capped"] and receipt["native"]["status"] == "ALL"
            assert receipt["native"]["beam_pruned"] == 0
            rows = list(witnesses(receipt, 30))
            assert all(certificate(packet, row, row["plaintext"]) for row in rows)
            lists.append({flat(row) for row in rows})
        assert lists[0] == lists[1] and flat({"plaintext": text}) in lists[1]
        results.append(dict(beam=beam, stock=expected, open=actual, exact_text_set=len(lists[1])))
    checkpoint("TOY_BEAMS", status="PASS", cases=results)


if __name__ == "__main__":
    {"define": define, "flags": panel_flags, "stage3": stage3}[sys.argv[1]]()
