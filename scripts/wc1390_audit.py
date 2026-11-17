"""Audit sealed pilot ranks and verify per-call counts and caps."""
from collections import Counter
import gzip
import json
from statistics import median

from wc1390_packet import ALPHABET
from wc1390_run import BULK, RECEIPTS, digest, load, save, stamp


def main():
    stage = load(RECEIPTS / "STAGE1.json")
    assert stage["status"] != "STOP_UNSOUND"
    candidates = BULK / "pilot_candidates.jsonl.gz"
    trials = BULK / "pilot_trials.jsonl"
    assert digest(candidates) == stage["candidate_seal"]
    assert digest(trials) == stage["trial_log"]
    expected = {(case, row["boundary"]): row for case, result in stage["cases"].items()
                for row in result["boundaries"]}
    grouped = {key: [] for key in expected}
    for line in trials.read_text().splitlines():
        trial = json.loads(line)
        assert trial["status"] == "CAPPED" or trial["run"]["seconds"] <= 10
        grouped[trial["case"], trial["boundary"]].append(trial)

    summary = {}
    with gzip.open(candidates, "rt", encoding="ascii") as source:
        for line in source:
            entry = json.loads(line)
            key = entry["case"], entry["boundary"]
            if key not in expected:
                continue
            row = expected[key]
            runs = grouped[key]
            true = next((run for run in runs if run.get("oracle")), None)
            wrong = [run for run in runs if not run.get("oracle")]
            ranked = entry["ranked"]
            assert len(ranked) == row["beam_completions"]
            assert all(a[1] >= b[1] for a, b in zip(ranked, ranked[1:]))
            assert len(wrong) == 20 and Counter(run["status"] for run in wrong) == row["wrong"]
            ranks = [i for i in range(1, 22) if i != row["true_rank"]][:20]
            assert [run["rank"] for run in wrong] == ranks
            audit = {"boundary": key[1], "rank_in_beam": row["true_rank"],
                     "median_top20_length": median(len(word) for word, _ in ranked[:20])}
            if true:
                word = "".join(ALPHABET[x] for x in true["candidate"])
                assert true["status"] == row["true_status"]
                outranking = sum(score > row["true_s"] + 1e-12 for _, score in ranked)
                audit.update(true_length=len(word), emitted_candidates_strictly_ahead=outranking,
                             insertion_rank_lower_bound=outranking + 1)
                if row["true_rank"] is not None:
                    chosen, score = ranked[row["true_rank"]-1]
                    assert chosen == word and abs(score - row["true_s"]) < 1e-12
            summary.setdefault(key[0], []).append(audit)
    assert sum(map(len, summary.values())) == len(expected)
    save(RECEIPTS / "RANK_AUDIT.json",
         {"cases": summary, "only_sealed_pilot_records": True, **stamp("pilot_rank_audit")})
    if not stage["stage2_authorized"]:
        target = stage["cases"]["en1"]
        save(RECEIPTS / "STAGE2.json", {
            "status": "SKIPPED_PREDECLARED_THRESHOLD", "decode_calls": 0,
            "en1_wrong_refuted": target["wrong"].get("UNSAT", 0),
            "en1_true_top20": target["true_rank_top20"],
            "requirements": {"wrong_refuted": 90, "true_top20": 5},
            "ranked_and_shuffled_decodes_executed": False,
            **stamp("stage2_gate_checkpoint"),
        })


if __name__ == "__main__":
    main()
