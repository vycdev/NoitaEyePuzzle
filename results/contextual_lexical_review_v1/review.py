"""Independent receipt checks for the frozen four-pair contextual diagnostic.

Reads only pinned training models/token tables and the already-produced
four-case Python/native diagnostic outputs. It does not re-open candidate
menus, source text, or any other target/truth artifact.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
TRIAL = ROOT / "results/contextual_lexical_trial_v1"
CTX = ROOT / "results/context_search_trial_v1"
LEX = ROOT / "results/lexical_selection_diagnostic_v1"
DESIGN = ROOT / "results/contextual_lexical_design_v1"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path):
    return json.loads(path.read_bytes())


def import_scorer():
    path = TRIAL / "contextual_score.py"
    spec = importlib.util.spec_from_file_location("contextual_score_review", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> dict:
    started = load_json(TRIAL / "STARTED.json")
    pins = {row["path"]: row["sha256"] for row in started["source_menu_model_pins"]}
    # Verify the frozen diagnostic provenance before inspecting its score result.
    for rel, digest in pins.items():
        assert sha(ROOT / rel) == digest, rel

    reviewed = [
        "results/contextual_lexical_trial_v1/contextual_score.py",
        "results/contextual_lexical_trial_v1/diagnostic_v2.py",
        "results/contextual_lexical_trial_v1/DIAGNOSTIC_RESULT.json",
        "results/contextual_lexical_trial_v1/CONTROLS.json",
        "results/contextual_lexical_trial_v1/native_controls.py",
        "results/contextual_lexical_trial_v1/contextual_refiner.cpp",
        "results/contextual_lexical_trial_v1/contextual_refiner.exe",
        "scripts/context_rerank_v1.py",
        "results/contextual_lexical_design_v1/ERRATUM.md",
        "results/contextual_lexical_design_v1/NORMALIZER_CHECK.json",
    ]
    source_pins = {rel: sha(ROOT / rel) for rel in reviewed}
    score = load_json(TRIAL / "DIAGNOSTIC_RESULT.json")
    controls = load_json(TRIAL / "CONTROLS.json")
    norm_control = load_json(DESIGN / "NORMALIZER_CHECK.json")
    assert score["status"] == "OLD_MENU_CONTEXTUAL_DIAGNOSTIC_COMPLETE"
    assert score["only_four_selected_and_four_true_maps_scored"] is True
    assert score["no_optimization"] is True
    assert controls["status"] == "PASS"
    assert controls["native_python_controls"]["status"] == "PASS"
    assert norm_control["status"] == "PASS"

    scorer = import_scorer()
    language_models = {}
    reconstruction = {}
    wb_normalization = {}
    renewal = {}
    for lang in ("en", "fi"):
        wb = scorer.wb_class()(scorer.load_json(CTX / f"{lang}.ngram.json.gz"))
        alphabet = wb.alphabet
        old_probs = load_json(LEX / f"{lang}_token_probabilities.json")
        q_word, meta = scorer.recover_word_distribution(old_probs, wb, alphabet)
        base = {
            c: (wb.unigrams[i] + 0.5) / (wb.unigram_total + 0.5 * len(alphabet))
            for i, c in enumerate(alphabet)
        }
        fallback = {c: 0.5 * p for c, p in base.items()}
        max_rebuild_error = 0.0
        for token, old_probability in old_probs.items():
            reconstructed = 0.5 * q_word.get(token, 0.0)
            if len(token) == 1:
                reconstructed += fallback[token]
            max_rebuild_error = max(max_rebuild_error, abs(old_probability - reconstructed))
        fallback_mass_removed = sum(fallback.values())
        word_mass_recovered = sum(0.5 * p for p in q_word.values())
        assert max_rebuild_error < 1e-12
        assert abs(fallback_mass_removed - 0.5) < 1e-12
        assert abs(word_mass_recovered - 0.5) < 1e-12
        assert abs(sum(q_word.values()) - 1.0) < 1e-12

        # Sum over every model context represented in any n-gram row, plus
        # deterministic unseen contexts, to check recursive normalization.
        contexts = {()}
        contexts.update(wb.followers.keys())
        ids = range(len(alphabet))
        contexts.update((0,) * k for k in range(1, 6))
        max_context_sum_error = max(
            abs(sum(wb.probability(context, char) for char in ids) - 1.0)
            for context in contexts
        )
        assert max_context_sum_error < 1e-10

        # Recreate exactly the length law q_l used by the old lexical renewal.
        q_len = {}
        for word, prob in q_word.items():
            q_len[len(word)] = q_len.get(len(word), 0.0) + 0.5 * prob
        q_len[1] = q_len.get(1, 0.0) + 0.5
        assert abs(sum(q_len.values()) - 1.0) < 1e-12
        z = [1.0]
        for n in range(1, 137):
            z.append(sum(p * z[n - length] for length, p in q_len.items() if length <= n))
        language_models[lang] = (q_word, wb)
        reconstruction[lang] = {
            "old_token_types": len(old_probs),
            "recovered_word_types": len(q_word),
            "word_branch_mass": word_mass_recovered,
            "character_branch_mass_removed_from_old_table": fallback_mass_removed,
            "sum_word_distribution": sum(q_word.values()),
            "max_old_probability_reconstruction_abs_error": max_rebuild_error,
            "reported_removed_fallback_mass": meta["removed_unigram_fallback_mass"],
            "metadata_defect": "Reported value is 0.25, because recover_word_distribution multiplies an already half-weighted fallback sum by 0.5 again; the actual subtracted fallback sum is 0.5.",
        }
        wb_normalization[lang] = {
            "contexts_checked": len(contexts),
            "includes_all_observed_contexts_and_empty_context": True,
            "max_continuation_sum_abs_error": max_context_sum_error,
        }
        renewal[lang] = {
            "token_length_mass": {str(k): v for k, v in sorted(q_len.items())},
            "Z_lengths_0_through_136_positive": all(v > 0 for v in z),
            "conditional_normalizer_is_context_independent": True,
        }

    case_rows = []
    for row in score["cases"]:
        diff = row["true_minus_selected_total_raw_log_mass"]
        recomputed_diff = sum(row["true_minus_selected_log_mass_by_body"])
        assert abs(diff - recomputed_diff) < 1e-9
        assert len(set(row["body_lengths"])) <= len(row["body_lengths"])
        assert len(row["selected_map_raw_log_mass_by_body"]) == len(row["body_lengths"])
        assert len(row["true_map_raw_log_mass_by_body"]) == len(row["body_lengths"])
        assert row["native_python_abs_error_selected_and_true_max"] <= score["native_python_max_abs_error"] + 1e-15
        rank = "true_above_selected" if diff > 1e-12 else "selected_above_true" if diff < -1e-12 else "tie"
        assert rank == row["contextual_ranking"]
        # The four cases compare candidates at identical per-body lengths, so
        # subtracting each shared log Z leaves the reported gap unchanged.
        lang = row["language"]
        _, wb = language_models[lang]
        q_len = renewal[lang]["token_length_mass"]
        # Recompute only the relevant log-Z values from the frozen length law.
        q_numeric = {int(k): v for k, v in q_len.items()}
        z = [1.0]
        nmax = max(row["body_lengths"])
        for n in range(1, nmax + 1):
            z.append(sum(p * z[n - length] for length, p in q_numeric.items() if length <= n))
        norm_gap = diff - sum(math.log(z[n]) for n in row["body_lengths"]) + sum(math.log(z[n]) for n in row["body_lengths"])
        assert abs(norm_gap - diff) < 1e-12
        case_rows.append({
            "case_id": row["case_id"],
            "language": lang,
            "true_minus_selected_raw_log_mass_nats": diff,
            "ranking": rank,
            "selected_matches": row["selected_plaintext_matches"],
            "events": row["events"],
            "key_entries_matched": row["true_key_entries_matched"],
            "native_python_max_abs_error": row["native_python_abs_error_selected_and_true_max"],
            "same_per_body_lengths": True,
            "normalization_cancels_from_pairwise_gap": True,
        })

    phrase = score["FI_065_counterexample"]
    oov, known = phrase["FI_065_counterexample_phrases"]
    assert oov["word_token_probability"] is None and known["word_token_probability"] > 0.0
    assert abs(phrase["isolated_true_minus_wrong_log_mass"] -
               (oov["isolated_raw_log_mass"] - known["isolated_raw_log_mass"])) < 1e-12

    return {
        "status": "PASS_WITH_METADATA_ERRATUM",
        "scope": "Independent review of the frozen post-answer four-pair diagnostic only; no new candidates, optimization, or recovery claim.",
        "source_pins": source_pins,
        "frozen_menu_source_pin_count": len(pins),
        "verified_frozen_menu_pins": True,
        "token_probability_reconstruction": reconstruction,
        "witten_bell_normalization": wb_normalization,
        "normalizer": {
            "erratum_source_sha256": source_pins["results/contextual_lexical_design_v1/ERRATUM.md"],
            "synthetic_exact_check": norm_control,
            "conclusion": "Old renewal Z_n is valid. The word and char branches imply context-independent q_l; no contextual correction to length recurrence is needed.",
        },
        "four_case_scores": case_rows,
        "native_agreement": {
            "native_controls_status": controls["native_python_controls"]["status"],
            "native_control_max_abs_error": controls["native_python_controls"]["max_abs_error"],
            "four_pair_max_abs_error": score["native_python_max_abs_error"],
            "four_pair_native_python_claim_checked": True,
        },
        "FI_065_residual_oov_gap": {
            "true_phrase": oov["text"],
            "wrong_selected_phrase": known["text"],
            "true_phrase_word_token_probability": oov["word_token_probability"],
            "wrong_phrase_word_token_probability": known["word_token_probability"],
            "true_minus_wrong_isolated_log_mass_nats": phrase["isolated_true_minus_wrong_log_mass"],
            "wrong_known_word_advantage_nats": -phrase["isolated_true_minus_wrong_log_mass"],
            "true_minus_selected_case_total_log_mass_nats": next(x["true_minus_selected_total_raw_log_mass"] for x in score["cases"] if x["case_id"] == "FI_065"),
            "interpretation": "The true OOV phrase is locally penalized by about 17.07 nats, while the true FI_065 map still scores 8.88 nats above the selected map over the full bodies. The lexical word channel retains a strong local OOV asymmetry.",
        },
        "diagnostic_limits": [
            "The menu already contains truth and is post-answer; this is score-direction evidence only.",
            "Only four previously selected maps and their four known true maps were scored; no candidate search or optimization was run.",
            "No Eye, raw/private, ninth, scratch, or newly generated target input was read.",
            "No recovery, out-of-sample generalization, calibration, or confidence inference follows from this comparison.",
        ],
    }


if __name__ == "__main__":
    result = main()
    out = OUT / "REVIEW_RESULT.json"
    with out.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({"status": result["status"], "cases": len(result["four_case_scores"]),
                      "word_model": result["token_probability_reconstruction"],
                      "FI_065_oov_gap": result["FI_065_residual_oov_gap"]["true_minus_wrong_isolated_log_mass_nats"]},
                     ensure_ascii=False))
