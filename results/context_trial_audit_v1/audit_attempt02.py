#!/usr/bin/env python3
"""Independent context-score and recency-legality audit for saved finalists.

This file intentionally does not import the production reranker. It accepts
only the numeric solver input, train-count model, and saved candidate records.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
EXPECTED_SOLVER_INPUT_SHA256 = "d514f3e9e3d58d7dba8871dc5af5141b6e42518f07a44f71c65bea57c1e7b81f"
EXPECTED_MODELS = {
    "en": "7c54910b78e64f5b106636cea54a89e21500fbf5584729b375d72d7845b5f38d",
    "fi": "c4ea6435a55cf09b3cb9c6e78bebcdebed2eef81a094ebe3623f5e1576da532d",
}
EXPECTED_CANDIDATES = {
    "case_01": "4694487af16b13b57152a7fc36b5d9bfd3b954512e28f9e7a758890a4f0f3536",
    "case_02": "c081c8caa4a0cc657a0a951a21d238c78e6a78cbf4b276b7caa3541a4ac0bb76",
    "case_03": "7b5ee597768514abc6de5973f19689c18259ed4c86dcdd8aae5eb1f1b193782f",
    "case_04": "75193477d360dad3da0b481748595384ab7e4c77707a0120902d9421aa9d213e",
}
MAX_CONTEXT = 5
ALPHA = 0.5


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_json(path: Path):
    op = gzip.open if path.suffix == ".gz" else open
    with op(path, "rt", encoding="utf-8") as f:
        return json.load(f)


class IndependentModel:
    def __init__(self, obj):
        assert obj["format"] == "context-rerank-ngram-v1"
        self.alphabet = obj["alphabet"]
        self.vocab = len(self.alphabet)
        self.count = {}
        for row in obj["counts"]:
            gram = tuple(row["tokens"])
            assert gram not in self.count and 1 <= len(gram) <= MAX_CONTEXT + 1
            self.count[gram] = row["count"]
        self.uni = [self.count.get((x,), 0) for x in range(self.vocab)]
        self.uni_total = sum(self.uni)
        self.next = defaultdict(dict)
        for gram, n in self.count.items():
            if len(gram) > 1 and n:
                self.next[gram[:-1]][gram[-1]] = n
        self.memo = {}

    def p(self, hist, word):
        hist = tuple(hist[-MAX_CONTEXT:])
        k = (hist, word)
        if k in self.memo:
            return self.memo[k]
        if not hist:
            ans = (self.uni[word] + ALPHA) / (self.uni_total + ALPHA * self.vocab)
        else:
            edges = self.next.get(hist, {})
            total = sum(edges.values())
            types = len(edges)
            if total == 0:
                ans = self.p(hist[1:], word)
            else:
                ans = (edges.get(word, 0) + types * self.p(hist[1:], word)) / (total + types)
        self.memo[k] = ans
        return ans

    def score(self, bodies, mapping):
        ans = 0.0
        for body in bodies:
            decoded = [mapping[label] for label in body]
            for i, word in enumerate(decoded):
                ans += math.log(self.p(decoded[max(0, i - MAX_CONTEXT):i], word))
        return ans


def legal(bodies, mapping):
    for body in bodies:
        last = {}
        for label in body:
            plain = mapping[label]
            if last.get(plain) == label:
                return False
            last[plain] = label
    return True


def controls():
    model = IndependentModel({
        "format": "context-rerank-ngram-v1", "alphabet": "ab", "max_context": 5,
        "counts": [{"tokens": [0], "count": 2}, {"tokens": [1], "count": 1},
                   {"tokens": [0, 0], "count": 1}, {"tokens": [0, 1], "count": 1},
                   {"tokens": [1, 0], "count": 1}],
    })
    sums = {}
    for h in [(), (0,), (1, 0), (1, 1)]:
        sums[str(h)] = sum(model.p(h, w) for w in range(2))
        assert abs(sums[str(h)] - 1.0) < 1e-12
    assert abs(model.p((), 0) - 2.5 / 4.0) < 1e-12
    all_a = tuple([0] * 83)
    mixed = list(all_a)
    mixed[2] = 1
    legality = {
        "all_A_010": legal([[0, 1, 0]], all_a),
        "A_for_0_B_for_2_020": legal([[0, 2, 0]], tuple(mixed)),
        "state_resets_between_singletons": legal([[0], [0]], all_a),
    }
    assert legality == {"all_A_010": True, "A_for_0_B_for_2_020": False,
                       "state_resets_between_singletons": True}
    reset_score = model.score([[0], [1]], all_a)
    joined_score = model.score([[0, 1]], all_a)
    assert reset_score != joined_score
    return {"probability_sums": sums, "literal_physics": legality,
            "body_reset_score_control": {"separate": reset_score, "joined": joined_score}}


def main():
    input_path = ROOT / "results/context_search_trial_v1/SOLVER_INPUT.json"
    model_dir = ROOT / "results/context_search_trial_v1"
    candidate_dir = model_dir
    controls_result = controls()
    input_sha = sha256(input_path)
    if input_sha != EXPECTED_SOLVER_INPUT_SHA256:
        raise SystemExit(f"SOLVER_INPUT sha mismatch: {input_sha}")
    raw = load_json(input_path)
    by_case = {c["case_id"]: c for c in raw["cases"]}
    model_objs = {lang: load_json(model_dir / f"{lang}.ngram.json.gz") for lang in ("en", "fi")}
    reports = {"format": "independent-context-audit-v1", "controls": controls_result,
               "solver_input_sha256": input_sha, "models": {}, "cases": []}
    for lang in ("en", "fi"):
        path = model_dir / f"{lang}.ngram.json.gz"
        got = sha256(path)
        if got != EXPECTED_MODELS[lang]:
            raise SystemExit(f"{lang} model sha mismatch: {got}")
        reports["models"][lang] = {"sha256": got}
    for case_no in range(1, 5):
        cid = f"case_{case_no:02d}"
        obj = by_case[cid]
        matches = [lang for lang, mo in model_objs.items() if mo.get("alphabet") == obj.get("alphabet")]
        if len(matches) != 1:
            raise ValueError(f"case alphabet does not identify exactly one model for {cid}")
        model_name = matches[0]
        model = IndependentModel(model_objs[model_name])
        bodies = obj["ciphertext_bodies"]
        candidates_path = candidate_dir / f"context_candidate_{cid}.json"
        candidate_sha = sha256(candidates_path)
        if candidate_sha != EXPECTED_CANDIDATES[cid]:
            raise SystemExit(f"{cid} candidate sha mismatch: {candidate_sha}")
        candidates = load_json(candidates_path)
        finalists = candidates.get("top_candidates", [])
        audited = []
        for entry in finalists:
            mapping = tuple(entry["map"])
            actual_score = model.score(bodies, mapping)
            actual_legal = legal(bodies, mapping)
            audited.append({"seed_id": entry.get("seed_id"), "channel": entry.get("channel"),
                            "map": list(mapping), "saved_score": entry["score"],
                            "independent_score": actual_score,
                            "score_abs_diff": abs(actual_score - entry["score"]),
                            "saved_legal": entry["legal"], "independent_legal": actual_legal,
                            "passes": entry.get("passes")})
        key = lambda c: (-c["independent_score"], tuple(c["map"]), c["seed_id"], c["channel"])
        top = sorted(audited, key=key)
        legal_pool = [x for x in audited if x["independent_legal"]]
        best_legal = min(legal_pool, key=key) if legal_pool else None
        saved_u = candidates.get("best_unconstrained")
        saved_l = candidates.get("best_legal")
        def audit_explicit(record):
            if record is None:
                return None
            match = next((x for x in audited if x["map"] == record["map"]
                          and x["seed_id"] == record.get("seed_id")
                          and x["channel"] == record.get("channel")), None)
            return {"saved_record": record, "matching_audited_finalist": match}
        reports["cases"].append({"case_id": cid, "model": model_name,
                                  "candidate_sha256": candidate_sha,
                                  "finalist_count": len(audited), "finalists": audited,
                                  "reproduced_best_saved_finalist": top[0] if top else None,
                                  "reproduced_best_legal_saved_finalist": best_legal,
                                  "saved_best_unconstrained_audit": audit_explicit(saved_u),
                                  "saved_best_legal_audit": audit_explicit(saved_l),
                                  "scope": "saved finalist pool only; not global search proof"})
    out = OUT / "AUDIT_RESULT_attempt02.json"
    out.write_text(json.dumps(reports, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
