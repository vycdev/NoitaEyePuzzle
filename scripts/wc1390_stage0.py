"""Correctness controls for the word-crib puzzle pilot."""
import hashlib
from itertools import permutations, product
from pathlib import Path
import subprocess

from wc1390_packet import (
    EL_RECEIPTS, checked, packed, read_packet, records, row_legal, tables, truth, verify,
)
from wc1390_run import (
    BULK, FG_RECEIPTS, LANE1, RECEIPTS, ROOT, available, binary, digest, load, native, save, stamp,
)
from wc1390_score import select_r2

PROPAGATOR = BULK / "propagate"


def check_pins():
    freeze_path = FG_RECEIPTS / "GATE_FREEZE.json"
    freeze = load(freeze_path)
    replay_path = FG_RECEIPTS / "REPRODUCE.json"
    protocol = FG_RECEIPTS / "PROTOCOL.json"
    rule = load(ROOT / freeze["rule"]["path"])
    assert rule["chosen_rule"] == "R2" and rule["k"] == 20
    assert rule["R2_agreement"] == 0.98 and rule["readability_floor"] == -2.46
    assert rule["settings"]["beam_width"] == 20000 and rule["settings"]["cap_per_call"] == 900
    assert freeze["beam_bytes"] == 268435456 and freeze["flags"] == []
    checks = [digest(p) for p in (freeze_path, replay_path, protocol)]
    paths = tables()
    for item, path in zip(freeze["tables"], paths.values(), strict=True):
        checks.append(checked(item, path))
    for key in ("adapter", "rule", "runner", "source", "source_scope"):
        checks.append(checked(freeze[key]))
    assert rule["solver"]["tables"] == freeze["tables"]
    for item in load(replay_path)["sources"]:
        checks.append(checked(item))
    for item in (*rule["inputs"], rule["calibration"], rule["solver"]["source"]):
        checks.append(checked(item))
    checks.append(checked(rule["solver"]["binary"], LANE1 / rule["solver"]["binary"]["path"]))
    checks.append(checked(freeze["binary"], binary()))
    stage3 = load(EL_RECEIPTS / "STAGE3_FREEZE.json")
    for key in ("source", "binary", "note"):
        checks.append(checked(stage3[key]))
    return list({x["path"]: x for x in checks}.values())


def build_propagator():
    args = ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
            str(ROOT / "scripts/wc1390_propagate.cpp"), "-o", str(PROPAGATOR)]
    with (BULK / "tmp/build.log").open("w") as log:
        subprocess.run(args, stdout=log, stderr=subprocess.STDOUT,
                       timeout=min(120, available()), check=True)
    return {"argv": args, "output": digest(PROPAGATOR)}


def probe(packet, tag):
    packet_path = packet.write(tag, 10)
    out, seal = native(packet_path, tag, 10, executable=PROPAGATOR, allow_timeout=True)
    if seal["watchdog_timeout"]:
        return "CAPPED", seal
    result = load(out)
    status = result["status"]
    assert status in ("UNSAT", "ROOT_CONSISTENT", "CAPPED")
    if seal["seconds"] > 10:
        return "CAPPED", seal
    return status, seal


def witnesses(out):
    return [row["witness"] for row in records(Path(str(out) + ".texts.jsonl"))]


def brute_force(packet):
    n, alphabet, readers = packet.cards, packet.alphabet, packet.readers
    assert not packet.blocked
    bank = []
    for x in range(alphabet):
        bank.append([tuple((r + 1) % n for r in row)
                     for row in permutations(range(n))
                     if row_legal(list(row), x, packet)
                     and all(value < 0 or value == r
                             for value, r in zip(packet.rows[x], row, strict=True))])
    texts = set()
    trials = 0
    reader_to_letter = {r: x for x, r in enumerate(readers)}
    for q in permutations(range(n)):
        if any(g >= 0 and g != card for g, card in zip(packet.names, q, strict=True)):
            continue
        for pulls in product(*bank):
            trials += 1
            whole = []
            for ct, cr in zip(packet.cipher, packet.crib, strict=True):
                deck = q
                body = []
                for g, known in zip(ct, cr, strict=True):
                    letter = reader_to_letter.get(deck.index(g), -1)
                    if letter < 0 or (known >= 0 and letter != known):
                        break
                    body.append(letter)
                    deck = tuple(deck[r] for r in pulls[letter])
                else:
                    whole.append(tuple(body))
                    continue
                break
            else:
                texts.add(tuple(whole))
    return texts, trials


def toy():
    packet = read_packet("toy")
    planted = truth("toy")
    verify(planted, packet)
    possible, trials = brute_force(packet)
    assert trials == 102966
    assert tuple(map(tuple, planted["plaintext"])) in possible
    seals = []
    summary = []
    # Exhaust every next-SPACE string on both toy boundaries, including zero
    # pending letters. The final toy symbol stands for SPACE.
    space = packet.alphabet - 1
    for b, prefix in enumerate(packet.prefixes()):
        start = len(prefix)
        body = planted["plaintext"][b]
        end = body.index(space, start) + 1
        true_word = tuple(body[start:end])
        for length in range(len(body) - start):
            for letters in product(range(space), repeat=length):
                word = (*letters, space)
                tag = f"toy_{b+1}_{len(summary):02d}"
                trial = packet.extended(b, word)
                expected = {t for t in possible if t[b][start:start+len(word)] == word}
                status, seal = probe(trial, tag)
                seals.append(seal)
                assert status != "CAPPED"
                assert not expected or status == "ROOT_CONSISTENT"
                got = set()
                if status == "ROOT_CONSISTENT":
                    tag += "_cert"
                    path = trial.write(tag, 20, width=0)
                    out, seal = native(path, tag, 22, flags=("--dfs", "--retain-all"))
                    seals.append(seal)
                    assert load(out)["status"] in ("ALL", "UNSAT")
                    for witness in witnesses(out):
                        verify(witness, trial)
                        got.add(tuple(map(tuple, witness["plaintext"])))
                assert got == expected, (b, word, len(got), len(expected))
                summary.append({"boundary": b+1, "extension": list(word),
                                "true": word == true_word, "root": status,
                                "brute_texts": len(expected), "certified_texts": len(got)})
    assert sum(r["true"] for r in summary) == 2
    return {"cards": packet.cards, "brute_keys": trials, "baseline_texts": len(possible),
            "extensions": summary, "native_seals": seals}


def stage0():
    stamp("stage0_controls_start")
    build = build_propagator()
    pins = check_pins()
    replay = BULK / "en0_replay.json"
    replay_seal = load(BULK / "REPLAY_SEAL.json")
    en0 = read_packet("en0")
    replay_texts = witnesses(replay)
    for w in replay_texts:
        verify(w, en0)
    selected, selection = select_r2(replay_texts, en0)
    plant = truth("en0")
    verify(plant, en0)
    assert selected is not None
    en0_correct = sum(x == y for x, y in zip(packed(plant["plaintext"]),
                                            packed(selected["plaintext"]), strict=True))
    baseline = load(FG_RECEIPTS / "GRADE_DECODE_en0.json")
    text_hash = hashlib.sha256(packed(selected["plaintext"])).hexdigest()
    assert en0_correct == baseline["returned_correct"]
    assert text_hash == baseline["returned_text_sha256"]
    expected = load(FG_RECEIPTS / "OFF_REPLAY.json")
    first = records(Path(str(replay) + ".certificates.jsonl"))[0]["text_sha256"]
    assert first == expected["first_certificate_sha256"]

    en1 = read_packet("en1")
    known = truth("en1")
    verify(known, en1)
    en1.names, en1.rows = known["q"], known["T"]
    path = en1.write("en1_fullkey", 15, width=0)
    out, en1_seal = native(path, "en1_fullkey", 17)
    result = witnesses(out)
    assert len(result) == 1 and result[0]["plaintext"] == known["plaintext"]
    verify(result[0], en1)

    receipt = {"status": "PASS", "pins": pins, "propagator_build": build,
               "en0_replay": {"certificates": len(replay_texts), "selected_correct": en0_correct,
                              "selected_sha256": text_hash, "first_sha256": first,
                              "observed": expected["observation"], "r2": selection,
                              "seal": replay_seal},
               "en1_known_key": {"characters": 1027, "messages": 9, "seal": en1_seal},
               "toy": toy()}
    receipt.update(stamp("stage0_checkpoint"))
    save(RECEIPTS / "STAGE0.json", receipt)
    print("Stage 0 passed", flush=True)


if __name__ == "__main__":
    stage0()
