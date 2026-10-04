"""Independent public-text audit of the frozen prefix calibration result."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[2]
RESULT_IN = ROOT / "results" / "prefix_language_calibration_v1" / "result.json"
OUT = Path(__file__).resolve().parent / "result_v2.json"
SHAPES = (
    (144, 150, 171, 150, 196, 181, 172, 177),
    (144, 150, 170, 147, 199, 180, 172, 173),
    (141, 149, 170, 147, 201, 180, 175, 174),
    (145, 152, 171, 150, 200, 182, 173, 174),
)
REFERENCES = (
    ("English", "ABCDEFGHIJKLMNOPQRSTUVWXYZ ", "data/reference_texts/kalevala_english_pg5186.txt",
     "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017", 870311),
    ("Finnish", "ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ", "data/reference_texts/kalevala_finnish_pg7000.txt",
     "23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631", 658382),
)
AUTH_PATHS = (
    "scripts/prefix_language_search.py",
    "scripts/homophonic_language_search.py",
    "scripts/homophonic_source_screen.py",
    "scripts/homophonic_anneal.cpp",
    "scratch/prefix_language_native_v1/homophonic_anneal.exe",
)


def sha_bytes(blob):
    return hashlib.sha256(blob).hexdigest()


def sha_file(path):
    return sha_bytes(path.read_bytes())


def close(a, b):
    return math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-8)


def decode_reference(path, alphabet, expected_sha, expected_size):
    blob = path.read_bytes()
    if len(blob) != expected_size or sha_bytes(blob) != expected_sha:
        raise ValueError(f"pinned public reference mismatch: {path}")
    raw = blob.decode("utf-8")
    starts = list(re.finditer(r"^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$", raw, re.M))
    ends = list(re.finditer(r"^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$", raw, re.M))
    if len(starts) != 1 or len(ends) != 1 or starts[0].end() >= ends[0].start():
        raise ValueError("expected one ordered outer Project Gutenberg envelope")
    body = raw[starts[0].end():ends[0].start()]
    text = unicodedata.normalize("NFC", unicodedata.normalize("NFC", body).upper())
    kept = "".join(c if c in alphabet else " " if c.isspace() else "" for c in text)
    normalized = "".join(" ".join(kept.split()).split())
    if any(c not in alphabet[:-1] for c in normalized):
        raise ValueError("normalized model text contains non-alphabet symbols")
    return blob, normalized


def model(text, alphabet):
    n, size = len(text), len(alphabet)
    cut1, cut2 = 3 * n // 5, 4 * n // 5
    lm = text[:cut1]
    fit = text[cut1 + 4:cut2]
    hold = text[cut2 + 4:]
    index = {c: i for i, c in enumerate(alphabet)}
    counts = Counter()
    for i in range(len(lm) - 3):
        a, b, c, d = (index[x] for x in lm[i:i + 4])
        counts[((a * size + b) * size + c) * size + d] += 1
    weights = [math.log(counts[i] + 1.0) for i in range(size ** 4)]
    split = {"cut1": cut1, "cut2": cut2, "buffer": 4,
             "lm_codepoints": len(lm), "fit_partition_codepoints": len(fit),
             "holdout_partition_codepoints": len(hold),
             "quad_weight": "log(reference_count+1); unseen weight zero"}
    return weights, fit, hold, split


def make_passages(fit, hold, lengths):
    result, locs = [], []
    for part, lens, label in ((fit, lengths[:6], "fit"), (hold, lengths[6:], "holdout")):
        at = 0
        for size in lens:
            if at + size > len(part):
                raise ValueError("fixed passage does not fit inside its partition")
            result.append(part[at:at + size])
            locs.append({"partition": label, "offset_in_partition": at, "length": size})
            at += size
    return result, locs


def plant(plain, alphabet, seed):
    rng = random.Random(seed)
    counts = Counter("".join(plain[:6]))
    chars = sorted(counts)
    if len(chars) > 29 or not set("".join(plain[6:])) <= set(chars):
        raise ValueError("plant requires <=29 fit characters and no unseen holdout character")
    sizes = {c: 1 for c in chars}
    while sum(sizes.values()) < 29:
        eligible = [c for c in chars if sizes[c] < counts[c]]
        if not eligible:
            raise ValueError("cannot allocate all 29 labels")
        c = max(eligible, key=lambda x: (counts[x] / (sizes[x] + 1), -ord(x)))
        sizes[c] += 1
    cards = list(range(29))
    rng.shuffle(cards)
    key, pools, at = [0] * 83, {}, 0
    for c in chars:
        pools[c] = cards[at:at + sizes[c]]
        at += sizes[c]
        for label in pools[c]:
            key[label] = alphabet.index(c)
    used = Counter()
    bodies = []
    for passage in plain:
        body = []
        for c in passage:
            least = min(used[label] for label in pools[c])
            label = rng.choice([x for x in pools[c] if used[x] == least])
            body.append(label)
            used[label] += 1
        bodies.append(body)
    if set(x for b in bodies[:6] for x in b) != set(range(29)):
        raise ValueError("plant does not cover all 29 labels in fitting passages")
    if ["".join(alphabet[key[x]] for x in b) for b in bodies] != plain:
        raise ValueError("planted key does not reproduce source passages")
    return bodies, key, sizes


def shuffled(bodies, seed):
    rng, output = random.Random(seed), []
    for body in bodies:
        out = list(body)
        rng.shuffle(out)
        if Counter(out) != Counter(body):
            raise ValueError("within-body shuffle changed label counts")
        output.append(out)
    return output


def score(bodies, key, weights, alphabet):
    size = len(alphabet)
    counts = [0] * size
    quad_sum = 0.0
    windows = 0
    for body in bodies:
        plain = [key[x] for x in body]
        for p in plain:
            counts[p] += 1
        for i in range(len(plain) - 3):
            a, b, c, d = plain[i:i + 4]
            quad_sum += weights[((a * size + b) * size + c) * size + d]
            windows += 1
    n = sum(counts)
    entropy = -sum((x / n) * math.log(x / n) for x in counts if x) / math.log(size) if n else 0.0
    return {"quad_sum": quad_sum, "entropy": entropy, "score": quad_sum * entropy,
            "counts": counts, "positions": n, "windows": windows}


def compare(snapshot, expected, prefix=""):
    for field in ("quad_sum", "entropy", "score"):
        if not close(snapshot[prefix + field], expected[field]):
            raise ValueError("full rescore mismatch: " + prefix + field)
    if snapshot[prefix + "counts"] != expected["counts"]:
        raise ValueError("character-count mismatch: " + prefix + "counts")


def accuracy(bodies, plaintext, planted_key, found_key, alphabet):
    fit_labels = set(x for b in bodies[:6] for x in b)
    hold_labels = set(x for b in bodies[6:] for x in b)
    decoded = ["".join(alphabet[found_key[x]] for x in b) for b in bodies]
    hit = sum(a == b for p, q in zip(plaintext[6:], decoded[6:]) for a, b in zip(p, q))
    total = sum(map(len, plaintext[6:]))
    key_hit = sum(found_key[x] == planted_key[x] for x in fit_labels)
    return {"fit_distinct_labels": len(fit_labels), "holdout_distinct_labels": len(hold_labels),
            "all_distinct_labels": len(fit_labels | hold_labels),
            "holdout_only_labels": sorted(hold_labels - fit_labels),
            "holdout_unseen_label_positions": sum(x not in fit_labels for b in bodies[6:] for x in b),
            "holdout_character_accuracy": hit / total,
            "fit_observed_label_key_accuracy": key_hit / len(fit_labels),
            "all_observed_label_key_accuracy": sum(found_key[x] == planted_key[x] for x in fit_labels | hold_labels) / len(fit_labels | hold_labels),
            "exact_holdout_plaintext": decoded[6:] == plaintext[6:], "decoded": decoded}


def audit_restart_map(case, restart, weights):
    alphabet = case["alphabet"]
    cipher = case["ciphertext"]
    key = restart["map"]
    if len(key) != 83 or any(type(x) is not int or not 0 <= x < len(alphabet) for x in key):
        raise ValueError("restart map is not a complete valid 83-label key")
    train = score(cipher[:6], key, weights, alphabet)
    compare(restart, train, "train_")
    return train


def select_winner(restarts):
    # Python max preserves the earliest element on ties, as specified by producer.
    return max(restarts, key=lambda r: r["train_score"])


def main():
    raw_result = RESULT_IN.read_bytes()
    source_result_sha = sha_bytes(raw_result)
    source_result = json.loads(raw_result)
    if source_result.get("status") != "RECOVERY_THRESHOLD_MET":
        raise ValueError("calibration result status is not threshold-met")
    source_path = Path(__file__).resolve()
    auth_checks = []
    for rel in AUTH_PATHS:
        p = ROOT / rel
        auth_checks.append({"path": rel, "expected_sha256": next(x["sha256"] for x in source_result["authorities"] if Path(x["path"]).as_posix().endswith(rel.replace("\\", "/"))),
                            "observed_sha256": sha_file(p)})
        if auth_checks[-1]["expected_sha256"] != auth_checks[-1]["observed_sha256"]:
            raise ValueError("frozen producer authority hash mismatch: " + rel)
    audit_cases = []
    positive_metrics = []
    total_restarts = 0
    for lang_id, (language, spaced_alphabet, rel, expected_sha, expected_bytes) in enumerate(REFERENCES):
        alphabet = spaced_alphabet[:-1]
        blob, text = decode_reference(ROOT / rel, spaced_alphabet, expected_sha, expected_bytes)
        weights, fit_part, hold_part, split = model(text, alphabet)
        matching = [c for c in source_result["cases"] if c["language"] == language]
        if len(matching) != 8:
            raise ValueError("expected 4 shapes x positive/shuffle for each language")
        language_audit = {"language": language, "alphabet_size": len(alphabet),
                          "reference": {"path": rel, "sha256": expected_sha, "size_bytes": expected_bytes},
                          "normalized_codepoints": len(text), "split": split,
                          "positional_partitions_disjoint": True,
                          "separated_by_four_codepoints": True,
                          "passage_cases": []}
        for shape_id, lengths in enumerate(SHAPES):
            plain, locations = make_passages(fit_part, hold_part, lengths)
            seed = 850104 + 1000 * lang_id + 100 * shape_id
            bodies, planted_key, pool_sizes = plant(plain, alphabet, seed)
            if tuple(map(len, bodies)) != lengths:
                raise ValueError("independent synthetic plant shape mismatch")
            case_positive = next(c for c in matching if c["shape_id"] == shape_id and c["control"] == "positive")
            case_shuffle = next(c for c in matching if c["shape_id"] == shape_id and c["control"] == "count_shuffle")
            expected_shuffle = shuffled(bodies, seed + 1_000_000)
            for case, expected_bodies, control in ((case_positive, bodies, "positive"), (case_shuffle, expected_shuffle, "count_shuffle")):
                if case["control"] != control or case["seed"] != seed:
                    raise ValueError("case identity/seed differs from frozen policy")
                if case["plaintext"] != plain or case["planted_key"] != planted_key or case["pool_sizes"] != pool_sizes:
                    raise ValueError("stored plant differs from independent deterministic reconstruction")
                if case["ciphertext"] != expected_bodies:
                    raise ValueError("stored ciphertext differs from independent plant/shuffle")
                if case["lengths"] != list(lengths) or case["passages"] != [
                    {"partition": "fit" if i < 6 else "holdout",
                     "offset_in_partition": sum(lengths[:i]) if i < 6 else sum(lengths[6:i]),
                     "length": n} for i, n in enumerate(lengths)]:
                    raise ValueError("passage length/offset metadata mismatch")
                if sorted(set(x for b in case["ciphertext"][:6] for x in b)) != case["fitting_labels"]:
                    raise ValueError("fitting label coverage list mismatch")
                fit_labels = set(x for b in case["ciphertext"][:6] for x in b)
                held_labels = set(x for b in case["ciphertext"][6:] for x in b)
                if sorted(held_labels - fit_labels) != case["holdout_only_labels"]:
                    raise ValueError("holdout-only label list mismatch")
                if len(case["native"]["restart_results"]) != 12:
                    raise ValueError("case must include all 12 restart maps")
                if case["native"]["seed"] != seed + 2_000_000:
                    raise ValueError("native search seed mismatch")
                restarts = case["native"]["restart_results"]
                scores = []
                restart_accuracy = []
                restart_details = []
                for ri, restart in enumerate(restarts):
                    tr = audit_restart_map(case, restart, weights)
                    if restart.get("restart") not in (None, ri, ri + 1):
                        raise ValueError("restart ordering/index inconsistent")
                    detail = {"restart_index_zero_based": ri,
                              "restart_field": restart.get("restart"),
                              "map_sha256": sha_bytes(json.dumps(restart["map"], separators=(",", ":")).encode()),
                              "train_score_independently_recomputed": tr["score"],
                              "best_proposal": restart.get("best_proposal"),
                              "selected_by_fitting_score": False}
                    if control == "positive":
                        metrics = accuracy(case["ciphertext"], plain, planted_key, restart["map"], alphabet)
                        restart_accuracy.append(metrics)
                        detail.update({"fit_observed_label_key_accuracy": metrics["fit_observed_label_key_accuracy"],
                                       "holdout_character_accuracy": metrics["holdout_character_accuracy"],
                                       "all_observed_label_key_accuracy": metrics["all_observed_label_key_accuracy"],
                                       "exact_holdout_plaintext": metrics["exact_holdout_plaintext"],
                                       "fit_labels": metrics["fit_distinct_labels"],
                                       "holdout_only_labels": metrics["holdout_only_labels"]})
                    restart_details.append(detail)
                    scores.append(restart["train_score"])
                winner = select_winner(restarts)
                if case["native"]["map"] != winner["map"]:
                    raise ValueError("native selected map is not earliest maximal fitting-score restart")
                winner_index = next(i for i, r in enumerate(restarts) if r is winner)
                restart_details[winner_index]["selected_by_fitting_score"] = True
                train_expected = score(case["ciphertext"][:6], case["native"]["map"], weights, alphabet)
                hold_expected = score(case["ciphertext"][6:], case["native"]["map"], weights, alphabet)
                compare(case["native"], train_expected, "train_")
                compare(case["native"], hold_expected, "holdout_")
                if case["native"]["train_positions"] != train_expected["positions"] or case["native"]["holdout_positions"] != hold_expected["positions"]:
                    raise ValueError("native position accounting mismatch")
                if case["native"]["train_windows"] != train_expected["windows"] or case["native"]["holdout_windows"] != hold_expected["windows"]:
                    raise ValueError("native quad-window accounting mismatch")
                if control == "positive":
                    rec = accuracy(case["ciphertext"], plain, planted_key, case["native"]["map"], alphabet)
                    saved = case["recovery"]
                    for field in ("holdout_character_accuracy", "fit_observed_label_key_accuracy", "all_observed_label_key_accuracy"):
                        if not close(rec[field], saved[field]):
                            raise ValueError("selected-map recovery metric mismatch: " + field)
                    for field in ("fit_distinct_labels", "holdout_distinct_labels", "all_distinct_labels", "holdout_only_labels", "holdout_unseen_label_positions", "exact_holdout_plaintext", "decoded"):
                        if rec[field] != saved[field]:
                            raise ValueError("selected-map recovery field mismatch: " + field)
                    if case["decoded"] != rec["decoded"]:
                        raise ValueError("saved decoded text differs from independently decoded map")
                    positive_metrics.append({"language": language, "shape_id": shape_id,
                        "winner_holdout_character_accuracy": rec["holdout_character_accuracy"],
                        "winner_fit_key_accuracy": rec["fit_observed_label_key_accuracy"],
                        "winner_holdout_exact": rec["exact_holdout_plaintext"],
                        "minimum_restart_holdout_accuracy": min(x["holdout_character_accuracy"] for x in restart_accuracy),
                        "maximum_restart_holdout_accuracy": max(x["holdout_character_accuracy"] for x in restart_accuracy),
                        "restarts_at_95pct_holdout": sum(x["holdout_character_accuracy"] >= .95 for x in restart_accuracy),
                        "fit_label_coverage": rec["fit_distinct_labels"],
                        "holdout_only_labels": rec["holdout_only_labels"]})
                total_restarts += len(restarts)
                language_audit["passage_cases"].append({"shape_id": shape_id, "control": control,
                    "case_order": source_result["cases"].index(case), "seed": seed,
                    "ciphertext_sha256": sha_bytes(json.dumps(case["ciphertext"], separators=(",", ":")).encode()),
                    "body_lengths": list(map(len, case["ciphertext"])),
                    "fit_label_count": len(fit_labels), "holdout_only_labels": sorted(held_labels-fit_labels),
                    "restart_maps_checked": len(restarts), "winner_rule_passed": True,
                    "all_restart_fit_scores_rescored": True,
                    "restart_map_audits": restart_details,
                    "top_map_full_fit_holdout_rescore_passed": True,
                    "score_uses_reference_only_fit_quads": True})
        audit_cases.append(language_audit)

    if len(source_result["cases"]) != 16 or total_restarts != 192:
        raise ValueError("expected exactly 16 cases and 192 restart maps")
    if len(positive_metrics) != 8:
        raise ValueError("expected 8 positive-case winner and restart audits")
    if source_result["positive_cases"] != 8 or source_result["passing_cases"] != 8:
        raise ValueError("top-level calibration threshold count mismatch")
    if not all(x["winner_holdout_character_accuracy"] >= .95 and x["winner_fit_key_accuracy"] >= .95 for x in positive_metrics):
        raise ValueError("independent selected-map calibration threshold not met")
    result = {
        "status": "INDEPENDENT_AUDIT_PASS",
        "scope": "public-text synthetic calibration only; no Eye input, no other result files, no optimizer rerun",
        "audit_source": {"path": str(source_path), "sha256": sha_file(source_path)},
        "audited_calibration_result": {"path": str(RESULT_IN.relative_to(ROOT)), "sha256": source_result_sha},
        "frozen_authorities_verified": auth_checks,
        "cases_checked": len(source_result["cases"]), "restart_maps_checked": total_restarts,
        "positive_case_count": 8, "count_shuffle_case_count": 8,
        "restart_fit_scores_recomputed": total_restarts,
        "selection_rule": "earliest restart with maximal fitting score; selected map independently matched; optimizer holdout never selected",
        "normalization_split_and_qgram_model": "NFC uppercase, allowed letters, spaces deleted before split; 60/20/20 cuts with four-codepoint buffers; quad weights log(reference count+1) from LM only; normalized Shannon entropy; score=quad sum x entropy",
        "partition_overlap": "none by source position: LM [0,cut1), fit [cut1+4,cut2), holdout [cut2+4,n); four-codepoint buffers excluded",
        "same_source_repetition_limit": "The LM, fitting passages, and holdout passages come from different positions in the same two Kalevala works; repeated wording/content across positions can still occur, so this is not independent-work generalization.",
        "positive_winner_metrics": positive_metrics,
        "reference_case_audits": audit_cases,
        "important_scope": "PASS verifies the saved maps, restart selection, score accounting, deterministic plants, and recorded threshold on these public-text synthetic cases only. It does not calibrate false-positive rates, justify cross-language score comparisons, or establish real-text recovery performance."
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({"status": result["status"], "cases": len(source_result["cases"]),
                      "restart_maps": total_restarts, "audit_result_sha256": sha_file(OUT),
                      "positive_winner_holdout_accuracies": [x["winner_holdout_character_accuracy"] for x in positive_metrics]}))


if __name__ == "__main__":
    main()
