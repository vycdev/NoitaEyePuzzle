"""Build order-one word generators from already-frozen first-60% products only."""
from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
LEX = ROOT / "results/lexical_selection_diagnostic_v1"
CTX = ROOT / "results/context_search_trial_v1"
METADATA = LEX / "RESULT.json"
MAX_LENGTH_RECEIPT = 64


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_gzip_json(path: Path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def import_model_module():
    path = OUT / "model.py"
    spec = importlib.util.spec_from_file_location("generated_word_model", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def recover_counts(lang: str, alphabet: str, ngram_obj: dict,
                   old_probs: dict[str, float], training: dict) -> tuple[dict[str, int], dict]:
    ids = {c: i for i, c in enumerate(alphabet)}
    unigram_counts = {c: 0 for c in alphabet}
    for row in ngram_obj["counts"]:
        tokens = row["tokens"]
        if len(tokens) == 1:
            unigram_counts[alphabet[tokens[0]]] = row["count"]
    total_letters = sum(unigram_counts.values())
    fallback = {
        c: 0.5 * (unigram_counts[c] + 0.5)
           / (total_letters + 0.5 * len(alphabet))
        for c in alphabet
    }
    word_mass = {}
    for token, old_probability in old_probs.items():
        if any(c not in ids for c in token):
            raise ValueError(f"old token outside training alphabet in {lang}")
        mass = old_probability - (fallback[token] if len(token) == 1 else 0.0)
        if mass < -1e-12:
            raise ValueError(f"negative recovered word mass in {lang}: {token!r}")
        mass = max(0.0, mass)
        if mass > 0.0:
            word_mass[token] = mass
    recovered_mass = sum(word_mass.values())
    if abs(recovered_mass - 0.5) > 1e-10:
        raise ValueError(f"recovered word branch mass is {recovered_mass}, not 0.5")
    q = {word: mass / recovered_mass for word, mass in word_mass.items()}
    total_word_tokens = training["word_tokens"]
    counts = {}
    max_integer_error = 0.0
    for word, probability in q.items():
        raw_count = probability * total_word_tokens
        integer_count = int(round(raw_count))
        max_integer_error = max(max_integer_error, abs(raw_count - integer_count))
        if integer_count > 0:
            counts[word] = integer_count
    if max_integer_error > 1e-5 or sum(counts.values()) != total_word_tokens:
        raise ValueError(f"word counts are not recoverable as integers for {lang}")
    if len(counts) != training["word_types"]:
        raise ValueError(f"word type count mismatch for {lang}")
    reconstruction_error = max(
        abs(old_probs[token] - (
            0.5 * counts.get(token, 0) / total_word_tokens
            + (fallback[token] if len(token) == 1 else 0.0)
        ))
        for token in old_probs
    )
    if reconstruction_error > 1e-12:
        raise ValueError(f"old token table reconstruction error for {lang}: {reconstruction_error}")
    return counts, {
        "language": lang,
        "word_tokens": total_word_tokens,
        "word_types": len(counts),
        "word_branch_mass_recovered": recovered_mass,
        "character_fallback_mass_subtracted": sum(fallback.values()),
        "sum_empirical_word_probabilities": sum(q.values()),
        "max_count_rounding_error": max_integer_error,
        "max_old_token_reconstruction_abs_error": reconstruction_error,
        "training_end_normalized_characters": training["training_end"],
        "training_normalized_prefix_sha256": training["training_sha256"],
        "alphabet_size": len(alphabet),
    }


def main() -> dict:
    freeze = json.loads((OUT / "FREEZE.json").read_bytes())
    for rel, digest in freeze["training_input_pins"].items():
        if sha(ROOT / rel) != digest.lower():
            raise ValueError(f"frozen training input changed: {rel}")
    if sha(OUT / "DESIGN.md") != freeze["design_sha256"].lower():
        raise ValueError("design changed after freeze")
    if sha(OUT / "model.py") != freeze["model_source_sha256"].lower():
        raise ValueError("model source changed after freeze")
    if sha(OUT / "build_training_models.py") != freeze["builder_source_sha256"].lower():
        raise ValueError("builder source changed after freeze")

    module = import_model_module()
    metadata = json.loads(METADATA.read_bytes())
    training_by_lang = {row["language"]: row for row in metadata["training"]}
    languages = {}
    summaries = {}
    for lang in ("en", "fi"):
        ngram = read_gzip_json(CTX / f"{lang}.ngram.json.gz")
        if ngram.get("max_context") < 1:
            raise ValueError("training ngram source has no character model")
        alphabet = ngram["alphabet"]
        old_probs = json.loads((LEX / f"{lang}_token_probabilities.json").read_bytes())
        word_counts, recovery = recover_counts(
            lang, alphabet, ngram, old_probs, training_by_lang[lang]
        )
        model = module.train_from_word_counts(alphabet, word_counts)
        empirical = module.empirical_distribution(word_counts)
        gen_lengths, gen_tail = model.length_masses(MAX_LENGTH_RECEIPT)
        token_lengths = module.token_length_masses(empirical, gen_lengths)
        z = module.renewal_z(token_lengths)
        eow_floor = min(model.probability(c, module.EOW) for c in alphabet)
        first = model.first_distribution()
        if eow_floor <= 0 or any(p <= 0 for p in first.values()):
            raise ValueError(f"full-support/termination condition failed for {lang}")
        model_obj = model.to_object()
        model_obj["training_provenance"] = {
            "word_probability_path": f"results/lexical_selection_diagnostic_v1/{lang}_token_probabilities.json",
            "word_probability_sha256": freeze["training_input_pins"][f"results/lexical_selection_diagnostic_v1/{lang}_token_probabilities.json"],
            "word_count_metadata_path": "results/lexical_selection_diagnostic_v1/RESULT.json",
            "word_count_metadata_sha256": freeze["training_input_pins"]["results/lexical_selection_diagnostic_v1/RESULT.json"],
            "unigram_model_path": f"results/context_search_trial_v1/{lang}.ngram.json.gz",
            "unigram_model_sha256": freeze["training_input_pins"][f"results/context_search_trial_v1/{lang}.ngram.json.gz"],
            "training_end_normalized_characters": recovery["training_end_normalized_characters"],
            "training_normalized_prefix_sha256": recovery["training_normalized_prefix_sha256"],
        }
        model_obj["empirical_word_counts"] = dict(sorted(word_counts.items()))
        languages[lang] = model_obj
        summaries[lang] = {
            **recovery,
            "generated_model_order": 1,
            "generated_model_output_symbols": len(model.outputs),
            "minimum_eow_probability_after_letter": eow_floor,
            "expected_generated_length_upper_bound_from_eow_floor": 1.0 / eow_floor,
            "max_generated_word_length_receipt": MAX_LENGTH_RECEIPT,
            "generated_word_mass_through_receipt_length": sum(gen_lengths),
            "generated_word_tail_after_receipt_length": gen_tail,
            "token_length_mass_through_receipt_length": sum(token_lengths),
            "token_length_tail_after_receipt_length": 0.5 * gen_tail,
            "renewal_Z_0_through_receipt_length": z,
            "sum_first_character_distribution": sum(first.values()),
        }
    result = {
        "format": "bilingual-generated-word-model-v1",
        "status": "TRAINING_ONLY_MODELS_BUILT",
        "mixture": {"empirical_word": 0.5, "generated_word": 0.5},
        "generated_word_model": "order-one Witten-Bell with BOW, explicit EOW, no empty word, full support over finite nonempty strings",
        "length_law": "g_l = s T^(l-1) e; q_l = 0.5 * empirical_word_length_mass_l + 0.5 * g_l; Z_0=1, Z_n=sum_{l=1..n}q_l Z_(n-l)",
        "languages": languages,
        "training_only_recovery": summaries,
        "target_scoring_performed": False,
        "target_or_truth_access": False,
    }
    out = OUT / "TRAINED_MODELS.json"
    with out.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
    summary = {k: v for k, v in result.items() if k not in ("languages",)}
    summary["language_summaries"] = summaries
    with (OUT / "BUILD_RESULT.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
    return summary


if __name__ == "__main__":
    import json
    print(json.dumps(main(), ensure_ascii=False, sort_keys=True))
