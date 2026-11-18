"""Check the published fresh puzzle witnesses with an independent physical replay."""
import argparse
import hashlib
import shutil
from pathlib import Path

from lb1394_common import ROOT, load, pin, rows, select_r2, verify_pin, write
from pt1436_watch import WORK, checkpoint, children, setup

REL = Path("results/freshgate716c_1412_20261118")
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
PUBLISHED = ROOT / REL
REPLAY_CASE = "fi0"


def need(ok, explanation):
    if not ok:
        raise ValueError(explanation)


def verified(spec, root=ROOT):
    path = root / spec["path"]
    verify_pin(spec, path)
    return path


def unpack(source):
    """Read framing and key declarations without using the published grader."""
    words = iter(source.read_text().split())

    def ints(count):
        return [int(next(words)) for _ in range(count)]

    n, a, degree = ints(3)
    need((n, a, degree) == (29, 27, 4), "Wrong puzzle dimensions")
    next(words)
    ints(3)
    key = ints(n * (a + 1))
    states, edges, observations = ints(3)
    graph_edges = [ints(3) for _ in range(edges)]
    graph_reads = [ints(3) for _ in range(observations)]
    blocked, = ints(1)
    ints(blocked)
    messages, = ints(1)
    ciphertext, crib = [], []
    for _ in range(messages):
        length, = ints(1)
        ciphertext.append(ints(length))
        crib.append(ints(length))
    return dict(ciphertext=ciphertext, crib=crib, declarations=key,
                graph=(states, graph_edges, graph_reads), options=list(words))


def physical(witness, packet):
    """Replay each sequence with the deck stored directly in reader order."""
    q, moves, bodies = (witness[k] for k in ("q", "T", "plaintext"))
    identity = list(range(29))
    readers = [29 * x // 27 for x in range(27)]
    need(sorted(q) == identity and len(moves) == len(readers) and moves[0] == identity,
         "Illegal initial deck or first move")
    for letter, move in enumerate(moves):
        need(sorted(move) == identity, "Illegal row permutation")
        active = [i for i in identity if move[i] != i]
        need(len(active) in (0, 3, 4) and
             (len(active) != 4 or all(move[move[i]] == i for i in active)),
             "Illegal L1249 row support")
        need(all((move[i] + 1) % 29 != readers[letter] for i in readers), "Illegal reader collision")
    need(len(bodies) == len(packet["ciphertext"]) == len(packet["crib"]) == 9, "Wrong reset count")
    for body, expected, known in zip(bodies, packet["ciphertext"], packet["crib"], strict=True):
        deck = q[:]
        found = []
        for x, clue in zip(body, known, strict=True):
            need(0 <= x < 27 and (clue == -1 or clue == x), "Wrong letter or prefix")
            found.append(deck[readers[x]])
            deck = [deck[(s + 1) % 29] for s in moves[x]]
        need(found == expected, "Key does not re-encrypt the complete message")
    text = bytes(x for body in bodies for x in body)
    need(len(text) == 1027, "Wrong character count")
    return text


def gate_files():
    freeze = load(PUBLISHED / "RUN_FREEZE.json")
    sealed = load(PUBLISHED / "JOB_SEALED_OUTPUTS.json")
    verified(sealed["run_freeze"])
    intake = load(verified(sealed["input_seal"]))
    need(intake["run_freeze"] == sealed["run_freeze"], "Input freeze differs")
    grade = load(PUBLISHED / "JOB_GRADE.json")
    verified(grade["output_seal"])
    verified(grade["witness_replays"])
    for spec in freeze["code"] + [freeze["stage0"]]:
        verified(spec)
    assets = {}
    for spec in freeze["assets"]:
        source = verified(spec, LANE3)
        target = WORK / "assets" / source.name
        if not target.exists():
            shutil.copy2(source, target)
        verify_pin(spec, target)
        assets[source.name] = target
    case_specs = {}
    for source, endpoint in zip(intake["rows"], sealed["case_seals"], strict=True):
        tag = source["case"]
        need(tag == endpoint["case"], "Case order differs")
        attempt = load(verified(endpoint["file"], LANE3))
        need(attempt["case"] == tag and attempt["native_status"] == endpoint["endpoint"],
             "Case endpoint differs from seal")
        files = {Path(p["path"]).name: p for p in attempt["files"]}
        case_specs[tag] = (source, attempt, files)
    return freeze, assets, grade, case_specs


def verify_gate(grade, cases):
    reports = {}
    for tag, (source, attempt, files) in cases.items():
        packet = unpack(verified(source["input"], LANE3))
        native = load(verified(files["native.json"], LANE3))
        need(native["status"] == attempt["native_status"] and
             native["distinct_texts"] == attempt["certificates"], "Native endpoint differs")
        prefix = [sum(x >= 0 for x in row) for row in packet["crib"]]
        need(all(all(x >= 0 for x in row[:p]) and all(x == -1 for x in row[p:])
                 for row, p in zip(packet["crib"], prefix, strict=True)), "Non-prefix gate mask")
        meta = list(rows(verified(files["native.json.certificates.jsonl"], LANE3))) if (
            "native.json.certificates.jsonl" in files) else []
        need(len(meta) == attempt["certificates"], "Native and sealed counts differ")
        truth = physical(load(verified(source["answer"], LANE3)), packet) if source.get("answer") else None
        checks = []
        for selected, published in zip(attempt["evaluations"], grade["cases"][tag], strict=True):
            cutoff = selected["seconds"]
            eligible = [row for row in meta if row["seconds"] <= cutoff]
            readable = sum(row["old4"] >= -2.46 for row in eligible)
            count = len(eligible)
            need(count == selected["certificates"] == published["certificates"] and
                 readable == selected["readable_certificates"] == published["readable_certificates"],
                 f"{tag} certificate count mismatch at {cutoff}")
            if truth is None:
                need(count == readable == 0 and "witness" not in selected and
                     selected["r2"] == published["r2"] == "abstain" and published["null_clean"]
                     and attempt["native_status"] == "UNSAT", "Null disagreement")
                if "native.json.texts.jsonl" in files:
                    need(not list(rows(verified(files["native.json.texts.jsonl"], LANE3))),
                         "Null contains retained witnesses")
                checks.append(dict(cutoff=cutoff, certificates=0, r2="abstain"))
                continue
            result = physical(load(verified(selected["witness"], LANE3)), packet)
            need(hashlib.sha256(result).hexdigest() == selected["selected"]["text_sha256"],
                 f"{tag} witness digest differs")
            correct = sum(x == y for x, y in zip(result, truth, strict=True))
            need(correct == published["correct"] == 1027 and
                 selected["r2"] == published["r2"] == "return" and
                 published["passes"] and published["returned_all_nine_exact"] and
                 published["ciphertext_equivalent"] and not published["residual_positions"],
                 f"{tag} plaintext or equivalence disagrees at {cutoff}")
            checks.append(dict(cutoff=cutoff, certificates=count, correct=correct, replayed=9,
                               r2="return"))
        reports[tag] = dict(prefixes=prefix, endpoint=attempt["native_status"], checks=checks)
    need(grade["status"] == "PASS" and grade["decision_cutoff"] == 14400, "Published grade differs")
    return reports


def replay(assets, cases):
    source, attempt, _ = cases[REPLAY_CASE]
    fixed = verified(source["input"], LANE3)
    packet = WORK / "inputs" / "gate_replay.txt"
    lines = fixed.read_text().splitlines()
    lines[-6] = str(assets["lm_fi.bin"])
    lines[-3] = str(assets["S_fi.bin"])
    packet.write_text("\n".join(lines) + "\n")
    native = WORK / "runs" / "gate_replay.json"
    timing = children([("gate_replay", [assets["refill"], packet, native], 1218)])["gate_replay"]
    expected = attempt["evaluations"][0]
    summary = load(native)
    meta = [row for row in rows(Path(str(native) + ".certificates.jsonl")) if row["seconds"] <= 1200]
    top = sorted(meta, key=lambda row: (-row["S"], row["rank"]))[:20]
    retained = {row["rank"]: row["witness"] for row in rows(Path(str(native) + ".texts.jsonl"))}
    case = unpack(fixed)
    chosen = select_r2([(row, physical(retained[row["rank"]], case)) for row in top])
    need(chosen is not None and expected["r2"] == "return" and
         len(meta) == expected["certificates"] and
         [row["rank"] for row in top] == expected["top_ranks"], "Gate R2 replay differs")
    for field in ("rank", "S", "old4", "text_sha256"):
        need(chosen[field] == expected["selected"][field], f"Replay {field} disagrees")
    target = WORK / "runs" / "gate_replay_R2_1200.json"
    write(target, retained[chosen["rank"]])
    verify_pin(expected["witness"], target)
    return dict(case=REPLAY_CASE, cutoff=1200, certificate=pin(target),
                selected_rank=chosen["rank"], r2="return", certificate_bytes_match=True,
                native_status=summary["status"], timing=timing)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("audit", "replay"))
    args = parser.parse_args()
    setup()
    checkpoint("STAGE0_" + args.action.upper() + "_START")
    try:
        freeze, assets, grade, cases = gate_files()
        detail = (verify_gate(grade, cases) if args.action == "audit" else replay(assets, cases))
    except (ValueError, OSError, KeyError, IndexError) as error:
        checkpoint("STAGE0_" + args.action.upper(), status="ERROR", detail=str(error))
        raise
    checkpoint("STAGE0_" + args.action.upper(), status="PASS", detail=detail)
