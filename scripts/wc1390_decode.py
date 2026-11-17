"""Conditional input-only beam and shuffled-control decodes."""
import hashlib
import random

from wc1390_packet import CASES, packed, read_packet, truth, verify
from wc1390_run import BULK, RECEIPTS, ROOT, available, digest, load, native, save, stamp
from wc1390_score import BEAM, DOMINANCE, MAX_ADDED, MAX_TESTED, beam, select_r2
from wc1390_stage0 import probe, witnesses

ARMS = ("ranked", "shuffled")
SHUFFLE_SEED = 139020261117
BASELINE = {"en0": 1022, "fi0": 1027, "fi1": 1021}


def candidate_order(packet, b, generator):
    prefix = packet.prefixes()[b]
    ranked = beam(prefix, packet.language, len(packet.cipher[b]) - len(prefix))[:MAX_TESTED]
    if generator is None or len(ranked) < 2:
        return ranked
    scores = [score for _, score in ranked]
    words = [word for word, _ in ranked]
    generator.shuffle(words)
    return list(zip(words, scores, strict=True))


def extend_case(case, arm):
    generator = random.Random(f"{SHUFFLE_SEED}:{case}") if arm == "shuffled" else None
    packet = read_packet(case)
    audit = []
    for b in range(len(packet.crib)):
        for step in range(1, 4):
            tag = f"{arm}_{case}_b{b+1}_w{step}"
            ranked = candidate_order(packet, b, generator)
            proposal = BULK / f"{tag}_candidates.json"
            save(proposal, [{"candidate": list(word), "priority": score} for word, score in ranked])
            row = {"boundary": b + 1, "step": step, "proposals": digest(proposal),
                   "probes": [], "chosen": None, "characters_added": 0}
            survivors = []
            for i, (word, score) in enumerate(ranked, 1):
                trial = packet.extended(b, word)
                status, seal = probe(trial, f"{tag}_{i:02d}")
                row["probes"].append({"rank": i, "status": status, "seal": seal})
                if status != "UNSAT":
                    survivors.append((trial, word, score))
            audit.append(row)
            if not survivors:
                break
            gap = None if len(survivors) == 1 else survivors[0][2] - survivors[1][2]
            row["priority_margin"] = gap
            if gap is not None and gap < DOMINANCE:
                break
            packet, word, _ = survivors[0]
            row["chosen"] = list(word)
            row["characters_added"] = len(word)
    save(BULK / f"{arm}_{case}_extensions.json", audit)
    return packet, audit


def any_wrong_crib(initial, extended, plant):
    return any(old < 0 and new >= 0 and new != true
               for cr0, cr1, body in zip(initial.crib, extended.crib, plant["plaintext"], strict=True)
               for old, new, true in zip(cr0, cr1, body, strict=True))


def stage2():
    assert load(RECEIPTS / "STAGE1.json")["stage2_authorized"]
    freeze = {"dominance_margin": DOMINANCE, "beam": BEAM, "max_added_characters": MAX_ADDED,
              "max_guesses_per_boundary_step": MAX_TESTED, "max_steps_per_boundary": 3,
              "probe_cap_seconds": 10, "decode_cap_seconds": 900,
              "model": "frozen1378 binary with FG1386 flags off, frequent, R2/-2.46",
              "case_order": CASES, "arms": ARMS, "shuffle_seed": SHUFFLE_SEED,
              "shuffle": "Shuffle same top-20 words independently and map them onto original "
                         "score slots for the same dominance rule without S order",
              "cap_policy": "Capped probes remain unrefuted",
              "sources": [digest(ROOT / "scripts" / f"wc1390_{name}")
                          for name in ("decode.py", "packet.py", "score.py", "propagate.cpp")],
              "stage0_pins": digest(RECEIPTS / "STAGE0.json"),
              **stamp("stage2_start")}
    save(RECEIPTS / "STAGE2_FREEZE.json", freeze)
    outputs = {}
    reason = None
    try:
        for arm in ARMS:
            for case in CASES:
                if available() < 945:
                    raise TimeoutError("Remaining awake time cannot cover the frozen 900-second decode")
                packet, audit = extend_case(case, arm)
                if available() < 945:
                    raise TimeoutError("Remaining awake time cannot cover the frozen 900-second decode")
                tag = f"{arm}_{case}_decode"
                path = packet.write(tag, 900)
                out, seal = native(path, tag, 905, allow_timeout=True)
                outputs[arm, case] = (out, seal, packet, audit)
                print(arm, case, "decoder sealed", flush=True)
    except TimeoutError as error:
        reason = str(error)
    raw = {f"{arm}_{case}": seal for (arm, case), (_, seal, _, _) in outputs.items()}
    save(RECEIPTS / "STAGE2_DECODE_SEALS.json", {"outputs": raw, **stamp("stage2_outputs_sealed")})

    # Select every output before consulting any answer in this stage.
    choices = {}
    selections = {}
    for (arm, case), (out, seal, packet, audit) in outputs.items():
        texts = witnesses(out) if out.is_file() else []
        for witness in texts:
            verify(witness, packet)
        choice, meta = select_r2(texts, packet)
        choices[arm, case] = choice
        selected = None
        if choice:
            path = BULK / f"{arm}_{case}_selected.json"
            save(path, choice)
            selected = digest(path)
        selections[f"{arm}_{case}"] = {"selection": selected, "criteria": meta,
                                      "certificates_retained": len(texts),
                                      "added": sum(r["characters_added"] for r in audit),
                                      "decode_status": load(out)["status"] if out.is_file() else "CAPPED"}
    selection_path = RECEIPTS / "STAGE2_SELECTIONS.json"
    save(selection_path, {"choices": selections, **stamp("stage2_r2_sealed")})

    grades = {}
    equivalent = []
    for arm, case in outputs:
        key = f"{arm}_{case}"
        choice = choices[arm, case]
        grade = dict(selections[key], returned=choice is not None,
                     correct=None, exact_reencryption=choice is not None,
                     residual_equivalence=False, accepted_wrong_word=False)
        initial = read_packet(case)
        if case == "null_en0":
            grade["null_clean"] = choice is None
        else:
            answer = truth(case)
            verify(answer, initial)
            trial = outputs[arm, case][2]
            grade["chosen_wrong_crib"] = any_wrong_crib(initial, trial, answer)
            if choice:
                verify(choice, initial)
                grade["correct"] = sum(x == y for x, y in zip(packed(answer["plaintext"]),
                                                              packed(choice["plaintext"]), strict=True))
                grade["residual_equivalence"] = True
                equivalent.append(key)
                grade["accepted_wrong_word"] = grade["chosen_wrong_crib"]
        grades[key] = grade
    soundness_failure = any(row["accepted_wrong_word"] for row in grades.values())
    success = (reason is None and not soundness_failure
               and (grades["ranked_en1"]["correct"] or 0) >= 1007
               and all((grades[f"ranked_{case}"]["correct"] or 0) >= value
                       for case, value in BASELINE.items())
               and grades["ranked_null_en0"]["null_clean"])
    receipt = {"grades": grades, "success": success, "incomplete_reason": reason,
               "soundness_failure": soundness_failure, "selections": digest(selection_path),
               "equivalent": equivalent, **stamp("stage2_checkpoint")}
    save(RECEIPTS / "STAGE2.json", receipt)
    if success:
        save(RECEIPTS / "HANDOFF.json", {
            "proposal": "Freeze and run a fresh sealed 7/16 recovery gate with ranked word cribs",
            "pipeline": digest(RECEIPTS / "STAGE2_FREEZE.json"),
            "rule": "Frozen 98% plus proven equivalence, at least 3/4, with exact all-nine replay and matched null",
            "input_policy": "Two English and two Finnish fresh public-source synthetic cases, matched null",
            "fresh_or_eye_run_here": False,
        })


if __name__ == "__main__":
    stage2()
