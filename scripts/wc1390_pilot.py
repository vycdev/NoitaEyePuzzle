"""Seal source-free guesses, then measure root contradictions on development cases."""
from collections import Counter
import gzip
import io
import json

from wc1390_packet import ALPHABET, read_packet, truth, verify
from wc1390_run import BULK, RECEIPTS, digest, load, save, stamp
from wc1390_score import BEAM, MAX_ADDED, MAX_TESTED, beam, completion, score_lines
from wc1390_stage0 import probe

PILOT_CASES = ("en1", "en0", "fi0")
CANDIDATES = BULK / "pilot_candidates.jsonl.gz"


def generate():
    with CANDIDATES.open("wb") as stream:
        compressed = gzip.GzipFile(fileobj=stream, filename="", mode="wb", mtime=0)
        with io.TextIOWrapper(compressed, encoding="ascii") as target:
            for case in PILOT_CASES:
                packet = read_packet(case)
                for b, (prefix, ct) in enumerate(zip(packet.prefixes(), packet.cipher, strict=True)):
                    candidates = beam(prefix, packet.language, len(ct) - len(prefix))
                    # Candidate words are kept in ignored bulk along with exact scores.
                    row = {"case": case, "boundary": b+1, "prefix_length": len(prefix),
                           "ranked": [["".join(ALPHABET[x] for x in word), score]
                                      for word, score in candidates]}
                    target.write(json.dumps(row, separators=(",", ":")) + "\n")
    seal = {"seal": digest(CANDIDATES), "oracle_access_by_generator": False,
            "beam_width_per_depth_and_space_count": BEAM, "max_characters": MAX_ADDED,
            "score": "Frozen order-5 S mean over added characters including SPACE",
            "boundary_rule": "Complete the word in progress, if any, then the next "
                             "nonempty word through its trailing SPACE",
            "stage1_call_cap_seconds": 10, "max_wrong_per_boundary": MAX_TESTED,
            "condition": "en1 wrong UNSAT >= 90/180 and true in beam top 20 at >= 5/9 boundaries; no true UNSAT",
            "sort": "S descending; alphabet-order deterministic tie breaks",
            **stamp("stage1_candidates_sealed")}
    save(RECEIPTS / "CANDIDATES.json", seal)
    return seal


def case_summary(rows):
    result = Counter()
    for r in rows:
        result.update(r["wrong"])
    return {"wrong": dict(result), "wrong_tested": sum(result.values()),
            "true_not_refuted": sum(r["true_status"] in ("ROOT_CONSISTENT", "CAPPED") for r in rows),
            "true_tested": sum(r["true_status"] != "NO_TERMINAL_SPACE" for r in rows),
            "true_rank_top20": sum(r["true_rank"] is not None and r["true_rank"] <= 20 for r in rows),
            "boundaries": rows}


def stage1():
    assert load(RECEIPTS / "STAGE0.json")["status"] == "PASS"
    stamp("stage1_start")
    seal = generate()
    assert digest(CANDIDATES) == seal["seal"]
    all_rows = {case: [] for case in PILOT_CASES}
    packets = {case: read_packet(case) for case in PILOT_CASES}
    answers = {case: truth(case) for case in PILOT_CASES}
    for case in PILOT_CASES:
        verify(answers[case], packets[case])
    log = BULK / "pilot_trials.jsonl"
    sound = True
    with gzip.open(CANDIDATES, "rt", encoding="ascii") as source, log.open("w") as trace:
        for line in source:
            entry = json.loads(line)
            case, boundary = entry["case"], entry["boundary"]
            packet = packets[case]
            b = boundary - 1
            prefix = packet.prefixes()[b]
            body = answers[case]["plaintext"][b]
            true_word = completion(prefix, body)
            candidates = [(bytes(ALPHABET.index(x) for x in word), s)
                          for word, s in entry["ranked"]]
            assert len(prefix) == entry["prefix_length"]
            rank = next((i for i, (word, _) in enumerate(candidates, 1) if word == true_word), None)
            tag = f"pilot_{case}_{boundary}"
            row = {"boundary": boundary, "beam_completions": len(candidates),
                   "true_rank": rank, "true_status": "NO_TERMINAL_SPACE", "true_s": None,
                   "wrong": {}}
            if true_word is not None:
                trial = packet.extended(b, true_word)
                verify(answers[case], trial)
                new_text = prefix + tuple(true_word)
                row["true_s"] = score_lines(packet.language, [new_text],
                                             [prefix + (-1,) * len(true_word)], 5)
                status, run = probe(trial, tag + "_true")
                row["true_status"] = status
                trace.write(json.dumps({"case": case, "boundary": boundary, "oracle": True,
                                        "candidate": list(true_word), "status": status, "run": run}) + "\n")
                if status == "UNSAT":
                    all_rows[case].append(row)
                    sound = False
                    break
            wrong = Counter()
            top_wrong = [(i, word) for i, (word, _) in enumerate(candidates, 1)
                         if word != true_word][:MAX_TESTED]
            assert len(top_wrong) == MAX_TESTED
            for i, word in top_wrong:
                status, run = probe(packet.extended(b, word), f"{tag}_rank{i:02d}")
                wrong[status] += 1
                trace.write(json.dumps({"case": case, "boundary": boundary, "rank": i,
                                        "status": status, "run": run}) + "\n")
            row["wrong"] = dict(wrong)
            all_rows[case].append(row)
            trace.flush()
            print(case, boundary, "true rank", rank, "wrong", dict(wrong), flush=True)
            save(BULK / "PILOT_PROGRESS.json", all_rows)

    results = {case: case_summary(rows) for case, rows in all_rows.items()}
    target = results["en1"]
    gate = (sound and target["wrong_tested"] == 180 and target["wrong"].get("UNSAT", 0) >= 90
            and target["true_rank_top20"] >= 5 and target["true_not_refuted"] == 9)
    state = "PASS" if gate else "STOP_THRESHOLD" if sound else "STOP_UNSOUND"
    receipt = {"cases": results, "stage2_authorized": gate, "status": state,
               "trial_log": digest(log), "candidate_seal": seal["seal"],
               **stamp("stage1_checkpoint")}
    save(RECEIPTS / "STAGE1.json", receipt)
    print(state, flush=True)


if __name__ == "__main__":
    stage1()
