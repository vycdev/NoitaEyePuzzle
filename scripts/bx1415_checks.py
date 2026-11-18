"""Exact per-letter domain controls for the Noita practice decoder."""

import itertools
from pathlib import Path
import sys

from bx1415_run import (
    BASE, FLOOR, MARGIN, MIN_CORRECT, MIN_DEPTH_GAIN, OPEN, PLANTS, PREFIX_RECORDS,
    RESULTS, ROOT, STOCK, VARIANT, WORK, answer_for, bankread, build, certificate,
    checkpoint, compare, configure, decrypt, encrypt, inputs, load, native, out, pin,
    prefix, prefix_trial, readers, require, timed, verified,
)

PATCH = ROOT / "scripts/bx1415_domains.patch"
GUARD_PINS = ROOT / "results/guard38_1404_20261118/GUARD_THRESHOLDS.json"
RULE_PINS = ROOT / "results/multicert_1383_20261117/RULE_FREEZE.json"
RUNS = {
    "PILOT": [("EN_c", "banked", 600), ("EN_c", "unrestricted", 600)],
    "QUARTER_EN": [("Q25_EN", "banked", 2400), ("Q25_EN", "unrestricted", 2400)],
    "QUARTER_FI": [("Q25_FI", "banked", 2400), ("Q25_FI", "unrestricted", 2400)],
    "SANITY": [("EN_a", "banked", 900)],
    "NULL": [("Q25_null", "banked", 1200)],
}
LOG_ALL = ("--log-all-texts",)


def line(values):
    return " ".join(map(str, values))


def bank_file(tag, domains, n):
    """None denotes the full legal list for that letter."""
    path = WORK / f"inputs/{tag}.domains"
    with path.open("w") as stream:
        stream.write(f"{n} {len(domains)}\n")
        for rows in domains:
            if rows is None:
                stream.write("-1\n")
            else:
                stream.write(f"{len(rows)}\n")
                for row in rows:
                    stream.write(line(row) + "\n")
    return path


def packet_file(tag, packet, cap, bank=None, *, track=None, width=20000):
    n, a = packet["n"], packet["a"]
    for known in packet["crib"]:
        first_unknown = next((i for i, x in enumerate(known) if x is None), len(known))
        require(all(x is None for x in known[first_unknown:]), f"{tag}: non-prefix crib")
    states, edges, observations = prefix(packet)
    lines = [f"{n} {a} 4 {cap} 0 1350 0", *([line([-1] * n)] * (a + 1)),
             f"{states} {len(edges)} {len(observations)}", *map(line, edges + observations),
             "0", str(len(packet["ciphertext"]))]
    for ct, known in zip(packet["ciphertext"], packet["crib"], strict=True):
        require(len(ct) == len(known), f"{tag}: malformed message")
        lines.append(line([len(ct), *ct, *(-1 if x is None else x for x in known)]))
    lang = packet["language"]
    lines.extend([str(WORK / f"assets/lm_{lang}.bin"), "0", str(bank or "-"),
                  str(WORK / f"assets/S_{lang}.bin"), str(width), f"{track or '-'} 0 frequent"])
    path = WORK / f"inputs/{tag}.txt"
    path.write_text("\n".join(lines) + "\n")
    return path


def full_prefix():
    stock_packet = WORK / "inputs/prefix.txt"
    rows = stock_packet.read_text().splitlines()
    all_open = bank_file("full_prefix", [None] * 27, 29)
    require(rows[-4] == "-", "stock prefix already uses a row bank")
    rows[-4] = str(all_open)
    variant_packet = WORK / "inputs/prefix_full_domains.txt"
    variant_packet.write_text("\n".join(rows) + "\n")
    stock, receipt = prefix_trial("stage1_full_domains", VARIANT, variant_packet)
    with out("stage0_rebuilt", ".expansions.jsonl").open("rb") as stream:
        historical = [stream.readline() for _ in range(PREFIX_RECORDS)]
    compare(historical, stock)
    require(receipt["prefix_sha256"] == load(RESULTS / "STAGE0.json")["rebuilt"]["prefix_sha256"],
            "stage 1 stock receipt differs")
    return receipt


def read_witnesses(tag):
    path = out(tag, ".alltexts.jsonl")
    if path.exists():
        with path.open() as stream:
            for row in stream:
                import json
                yield json.loads(row)["witness"]


def exact_texts(tag, packet, domains, cap=30, width=0):
    bank = bank_file(tag, domains, packet["n"])
    source = packet_file(tag, packet, cap, bank, width=width)
    timing, summary = native(tag, VARIANT, source, cap, LOG_ALL)
    texts = set()
    keys = 0
    for witness in read_witnesses(tag):
        require(certificate(packet, witness, witness["plaintext"]), f"{tag}: bad certificate")
        require(all(rows is None or tuple(row) in rows
                    for row, rows in zip(witness["T"], domains, strict=True)), f"{tag}: excluded move")
        texts.add(tuple(map(tuple, witness["plaintext"])))
        keys += 1
    require(summary["status"] in {"ALL", "UNSAT"} and summary["beam_pruned"] == 0,
            f"{tag}: search did not exhaust")
    require(summary["distinct_texts"] == keys == len(texts), f"{tag}: missing witness")
    return texts, dict(status=summary["status"], texts=keys, nodes=summary["nodes"],
                       timing=timing, bank=pin(bank), output=pin(out(tag)))


def brute(packet, domains):
    """Try every row tuple and every initial naming, using independent push replay."""
    n, a = packet["n"], packet["a"]
    texts, keys = set(), 0
    for moves in itertools.product(*domains):
        for names in itertools.permutations(range(n)):
            key = dict(q=names, T=moves)
            text = decrypt(packet["ciphertext"], key, n, a)
            if text is None:
                continue
            agrees = all(x is None or x == letter for crib, body in
                         zip(packet["crib"], text, strict=True)
                         for x, letter in zip(crib, body, strict=True))
            if agrees:
                texts.add(tuple(map(tuple, text)))
                keys += 1
    return texts, keys


def toy_controls():
    n, a = 7, 3
    identity = tuple(range(n))
    moves = [identity, (0, 1, 2, 4, 5, 3, 6), (0, 1, 4, 3, 2, 6, 5)]
    text = [[0, 1, 0, 2, 1, 2], [1, 1, 2, 0, 1, 0], [2, 0, 2, 1, 0, 2]]
    key = dict(q=[2, 5, 1, 6, 0, 3, 4], T=list(map(list, moves)))
    packet = dict(n=n, a=a, readers=readers(n, a), language="en",
                  ciphertext=encrypt(text, key, n, a),
                  crib=[row[:2] + [None] * (len(row) - 2) for row in text])
    require(certificate(packet, key, text), "toy plant does not re-encrypt")
    planted = tuple(map(tuple, text))
    cases = {
        "restricted": [[identity], [identity, moves[1]], [identity, moves[2]]],
        "excluded": [[identity], [identity], [identity, moves[2]]],
        "singletons": [[row] for row in moves],
        "wrong_singleton": [[identity], [identity], [moves[2]]],
    }
    result = {}
    for tag, domains in cases.items():
        expected, key_count = brute(packet, domains)
        found, info = exact_texts(f"toy_{tag}", packet, domains)
        require(found == expected, f"toy {tag}: differs from brute force")
        present = planted in found
        require(present == (tag in {"restricted", "singletons"}), f"toy {tag}: planted presence")
        if tag == "wrong_singleton":
            require(info["status"] == "UNSAT", "wrong toy singleton did not give UNSAT")
        result[tag] = dict(**info, exhaustive_keys_checked=5040 * len(list(itertools.product(*domains))),
                           compatible_keys=key_count, planted_text=present)
    return result


def singleton_full():
    """Use the revealed EN_c move rows, with initial names still unsupplied."""
    checkpoint("SINGLETON_START")
    tag = "EN_c"
    packet = load(verified(inputs()[tag]["packet"]))
    answer = answer_for(tag, packet)
    planted = tuple(map(tuple, answer["plaintext"]))
    rows = [[tuple(row)] for row in answer["key"]["T"]]
    found, correct = exact_texts("singleton_EN_c", packet, rows, 60, 20000)
    require(planted in found, "full-size singletons did not recover the plant")
    wrong_rows = list(rows)
    identity = tuple(range(packet["n"]))
    require(rows[14] != [identity], "wrong singleton must differ from planted row")
    wrong_rows[14] = [identity]
    wrong, rejected = exact_texts("singleton_EN_c_wrong", packet, wrong_rows, 60, 20000)
    require(not wrong and rejected["status"] == "UNSAT", "wrong full-size singleton must be UNSAT")
    checkpoint("SINGLETON", status="PASS", correct=correct, wrong=rejected,
               correct_characters=sum(map(len, planted)), independent_reencryption=True)


def stage1():
    require(load(RESULTS / "STAGE0.json")["status"] == "PASS", "stage 0 must pass first")
    checkpoint("STAGE1_START")
    source = WORK / "bankexact.cpp"
    timed("patch_banked", ["patch", "-s", "-o", source, WORK / "stock.cpp", "-i", PATCH], 20)
    built = build("build_banked", source, VARIANT)
    matched = full_prefix()
    controls = toy_controls()
    checkpoint("STAGE1", status="PASS", records=PREFIX_RECORDS, build=built,
               prefix=matched, restricted_domain_toy=controls, source=pin(source),
               binary=pin(VARIANT))


def freeze():
    stage1 = load(RESULTS / "STAGE1.json")
    require(stage1["status"] == "PASS", "stage 1 checks incomplete")
    rules = load(RULE_PINS)
    require((rules["chosen_rule"], rules["k"], rules["R2_agreement"], rules["readability_floor"])
            == ("R2", 20, .98, FLOOR), "unexpected R2 rules")
    guard = load(GUARD_PINS)["cutoffs"]["worst_message"]
    files = [BASE, PATCH, ROOT / "scripts/nc1393_fast.patch", ROOT / "scripts/nc1393_fast.h",
             ROOT / "scripts/mc1383_eval.h"]
    files.extend(ROOT / "scripts" / name for name in (
        "bx1415_run.py", "bx1415_checks.py", "bx1415_grade.py", "bx1415_experiment.py",
        "lb1394_common.py", "tq1283_common.py", "ln1350_run.py", "lb1370_run.py",
        "op1410_portfolio.py", "mc1383_run.py", "bp1400_run.py", "gd1404_guard.py"))
    checkpoint("FREEZE", status="FROZEN_BEFORE_FULL_SIZE_DECODING",
               sources=[pin(path) for path in files], stage0=pin(RESULTS / "STAGE0.json"),
               stage1=pin(RESULTS / "STAGE1.json"), cases=inputs(), run_plan=RUNS,
               decoder=dict(binary=stage1["binary"], generated_source=stage1["source"],
                            order="frequent", beam_width=20000, beam_bytes=256 << 20,
                            flags=LOG_ALL, threads_per_child=1, workers=2),
               flags=pin(OPEN / "STAGE2.json"),
               grading=dict(r2=pin(RULE_PINS), guard=pin(GUARD_PINS), floor=FLOOR, r0_margin=MARGIN,
                            worst_message=guard, required_correct=MIN_CORRECT, inclusive_cutoff=True,
                            book_plaintext_equivalence="Two legal keys independently re-encrypt every message"),
               pilot_rule=dict(minimum_additional_popped_planted_branch_levels=MIN_DEPTH_GAIN,
                               proceed_on_any_banked_certificate=True,
                               tracking="Observational planted full-key compatibility in both arms"),
               dev_rule={"require": "Either rule returns 1007+ with both legal replays, "
                                    "its unrestricted twin abstains under both rules, and the null "
                                    "abstains under both and has zero certificates above the floor.",
                         "gate_handoff": "Both independent quarter-known development cases pass."},
               drop_order=["EN_a", "Q25_FI unrestricted"], actual_input_runs=0)


if __name__ == "__main__":
    configure()
    stage = sys.argv[1]
    try:
        {"STAGE1": stage1, "FREEZE": freeze}[stage]()
    except Exception as error:
        checkpoint(stage, status="FAIL", reason=str(error))
        raise
