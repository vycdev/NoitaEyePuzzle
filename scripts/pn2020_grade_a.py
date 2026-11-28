"""Apply the archived join legality check and certify unused-reader completion."""

import argparse
from itertools import chain

from pn2020_runtime import LANE1, OUT, ROOT, SB, WORK, awake, checkpoint, co, hard_deadline
from pn2020_runtime import pin, read, verify, write
import pn2020_run as runner
from pn2020_sheets import ORDER, frozen
from dr2012_model import SPACE, encrypt, legal, make_key, replay, trace
from jl1966_cases import at_zero, score
from jc1962_cases import replay as replay_join
from sz1996_practice import digest


def separate_unused(key, text):
    """Complete a nonadjacent reader bank without changing any emitted cell."""
    sites, row = key["sites"], key["row"]
    used = set(chain.from_iterable(text)) | {SPACE}
    fixed = {sites[a] for a in used}
    n = len(row)
    assert sites[SPACE] == 0
    if any((p + 1) % n in fixed or (row[p] + 1) % n == sites[SPACE] for p in fixed):
        return None
    candidates = []
    for p in range(1, n):
        if (p in fixed or (p - 1) % n in fixed or (p + 1) % n in fixed or
                (row[p] + 1) % n == sites[SPACE] or (candidates and p == candidates[-1] + 1)):
            continue
        candidates.append(p)
    unused = sorted(set(range(SPACE)) - used)
    if len(unused) > len(candidates):
        return None
    bank = sites[:]
    for name, p in zip(unused, candidates):
        bank[name] = p
    result = {**key, "sites": bank}
    assert legal(result)
    return result


def physical_check(key, text, glyphs):
    """The normalized SAT witness obeys its own geometry and observed replay."""
    assert encrypt(key, text) == glyphs
    assert trace(key, glyphs) == text
    return len(glyphs)


def pattern_grade(case, tag, path, process, evaluator, cap):
    grade = runner.join_receipt(path, process, cap)
    first = read(path.with_name("first_key_cpu.json"))
    grade.update(role=case["role"], first_key_cpu_seconds=first, legal_keys=grade["witness_count"],
                 read=False, planted_size=16 if case["role"] == "plant" else None)
    if grade["witness_count"]:
        assert grade["witness_count"] == 1
        found = read(ROOT / grade["witnesses"]["path"])[0]
        recovered = make_key(found["q"], 1, found["sites"], found["separator_row"])
        physical_check(recovered, found["plaintext"], case["glyphs"])
        grade["recovered_size"] = 16
    if case["role"] != "plant":
        grade["control"] = {k: v for k, v in case["control"].items() if k != "generator_rows"}
        return grade

    truth = case["answer"]
    replay(make_key(truth["q"], 1, truth["sites"], truth["separator_row"]),
           truth["plaintext"], case["glyphs"])
    score(grade, tag, evaluator, threshold=98)
    grade["read"] = bool(grade["read"] and grade["status"] in {"KEY", "CAPPED"} and
                         first is not None and first <= cap)
    if grade["witness_count"]:
        names = grade["naming_map"]
        plain = [[names[a] for a in line] for line in found["plaintext"]]
        sites = recovered["sites"][:]
        for a, b in names.items():
            sites[b] = recovered["sites"][a]
        named_key = {**recovered, "sites": sites}
        physical_check(named_key, plain, case["glyphs"])
        correct, differences = co.agreement(plain, truth["plaintext"])
        assert correct == grade["correct_characters"] and len(differences) == grade["certified_differences"]
        grade["difference_positions"] = differences
        completion = separate_unused(named_key, plain)
        grade["raw_bank_universally_zero_double"] = legal(named_key)
        grade["completed_bank_universally_zero_double"] = completion is not None
        if completion is not None:
            replay(completion, plain, case["glyphs"])
            named_key = completion
        selected = evaluator / f"{tag}-replay-selected.json"
        runner.write_once(selected, dict(key=named_key, plaintext=plain))
        grade["selected"] = pin(selected)
    return grade


def archive_check():
    rows = read(SB / "STAGE3_K30.json")["cases"]
    details = {}
    for tag in ("EN1", "EN2", "FI1", "FI2"):
        row = rows[f"js2005-v1/{tag}"]
        packet_path = LANE1 / row["input"]["path"]
        witness_path = LANE1 / row["witnesses"]["path"]
        verify(row["input"], packet_path)
        archived_witness = verify(row["witnesses"], witness_path)
        packet, witness = read(packet_path), read(witness_path)[0]
        assert replay_join(at_zero(packet), witness) == 9
        key = make_key(witness["q"], 1, witness["sites"], witness["separator_row"])
        assert physical_check(key, witness["plaintext"], packet["ciphertext"]) == 9
        completion = separate_unused(key, witness["plaintext"])
        if completion is not None:
            assert len(replay(completion, witness["plaintext"], packet["ciphertext"])) == 9
        details[tag] = dict(archived_witness=archived_witness,
                            raw_universal_bank=legal(key), completed_universal_bank=completion is not None,
                            exact_body_replays=9)
    checkpoint("A_GRADER_ARCHIVE", "PASS", cases=details)


def reopen(label, plan, commit):
    grade = OUT / f"{label}.json"
    certificate = OUT / f"{label}_REPLAY_CERTIFICATE.json"
    if certificate.exists():
        verify(read(certificate)["grade"], grade)
        return read(grade)
    packets = read(OUT / f"{label}_PACKETS.json")["cases"]
    seal = runner.load_seal(label, packets)
    cases = {tag: read(WORK / "evaluator" / label / f"{tag}-full.json") for tag in ORDER}
    paths = {tag: ROOT / case["input"]["path"] for tag, case in seal.items()}
    for tag, case in cases.items():
        assert digest(case) == seal[tag]["answer_commitment_sha256"]
    initial = OUT / f"{label}_INITIAL_GRADE.json"
    if not initial.exists():
        runner.write_once(initial, read(grade))
    runner.a_grade = pattern_grade
    depth = plan["A"]["pattern_cells_per_body"] if label == "A" else plan["optional"]["pattern_cells_per_body"]
    result = runner.grade(label, cases, paths, seal, plan["A"]["cpu_seconds"], depth, commit)
    write(certificate, dict(initial_grade=pin(initial), grade=pin(grade),
                            sealed_outputs=pin(OUT / f"{label}_SEAL.json")))
    return result


def finish():
    plan, commit = frozen()
    if not (OUT / "A_SEAL.json").exists():
        return
    a = reopen("A", plan, commit)
    optional = read(OUT / "A27.json")
    if (OUT / "A27_SEAL.json").exists():
        reopen("A27", plan, commit)
        return
    if (a["status"] == "PASS" and hard_deadline() - awake() >= 2400 and
            (optional is None or optional["status"] == "GATED")):
        if optional is not None:
            (OUT / "A27.json").replace(OUT / "A27_INITIAL_GATE.json")
        runner.a_grade = pattern_grade
        runner.panel("A27", plan, commit)
    elif a["status"] == "PASS" and optional and optional["status"] == "GATED":
        runner.write_once(OUT / "A27_INITIAL_GATE.json", optional)
        checkpoint("A27", "GATED", reason="Under 40 awake minutes remained at verified 30-cell grading")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("archive-check", "finish"))
    args = parser.parse_args()
    runner.runtime.interruptible()
    {"archive-check": archive_check, "finish": finish}[args.action]()
