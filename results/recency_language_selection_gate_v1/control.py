"""Small synthetic control for rare-letter ambiguity in the frozen scorer."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SCORER = ROOT / "scripts/context_rerank_v1.py"
sys.path.insert(0, str(ROOT))
from scripts.context_rerank_v1 import WittenBellModel, map_score  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def model_for(training: str) -> WittenBellModel:
    alphabet = "ABCD"
    ids = {c: i for i, c in enumerate(alphabet)}
    counts: dict[tuple[int, ...], int] = {}
    for order in range(1, 7):
        for i in range(len(training) - order + 1):
            gram = tuple(ids[c] for c in training[i:i + order])
            counts[gram] = counts.get(gram, 0) + 1
    return WittenBellModel({
        "format": "context-rerank-ngram-v1", "alphabet": alphabet, "max_context": 5,
        "counts": [{"tokens": list(k), "count": v} for k, v in sorted(counts.items())],
    })


def score(cipher: list[int], mapping: dict[int, int], model: WittenBellModel) -> float:
    # Pad unused labels with A; the numeric-label stream uses only labels 0 and 1.
    key = [0] * 83
    key[0], key[1] = mapping[0], mapping[1]
    return map_score([cipher], tuple(key), model)


def main() -> None:
    started_path = OUT / "STARTED_02.json"
    if not started_path.exists():
        started = {
            "status": "STARTED",
            "utc": datetime.now(timezone.utc).isoformat(),
            "scope": "Synthetic-only 4-symbol control; no ciphertext or truth from prior recency trials is an input.",
            "scorer": "Existing context-rerank-v1 Witten-Bell model, alpha=0.5, max context 5; used as-is.",
            "positive_training": "Repeated CD sequence, which supplies independent training evidence for C-D transitions.",
            "negative_training": "Repeated AB sequence; C and D are both unseen and therefore exchangeable under the smoothed model.",
            "ciphertext": "Twenty repetitions of label pair [0,1], fixed before scoring.",
            "candidates": {"declared_generator_map": {"0": "C", "1": "D"},
                           "permuted_decoy_map": {"0": "D", "1": "C"}},
            "selection": "Choose higher frozen model score; report exact tie as unresolved. No truth-based rescoring or threshold change.",
            "pins": {"scripts/context_rerank_v1.py": sha(SCORER), "results/recency_language_selection_gate_v1/control.py": sha(Path(__file__))},
        }
        with started_path.open("x", encoding="utf-8", newline="\n") as f:
            json.dump(started, f, indent=2)
            f.write("\n")

    started = json.loads(started_path.read_text(encoding="utf-8"))
    if any(sha(ROOT / name) != digest for name, digest in started["pins"].items()):
        raise RuntimeError("pinned scorer/control changed")
    execution_path = OUT / "EXECUTION_02.json"
    with execution_path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump({"utc": datetime.now(timezone.utc).isoformat(), "status": "EXECUTED",
                   "pins_verified": True}, f, indent=2)
        f.write("\n")

    cipher = [0, 1] * 20
    truth = {0: 2, 1: 3}  # C,D; used only to label the declared generator in the report.
    decoy = {0: 3, 1: 2}  # D,C.
    rows = []
    for control, training in [("positive", "CD" * 40), ("negative", "AB" * 40)]:
        model = model_for(training)
        truth_score = score(cipher, truth, model)
        decoy_score = score(cipher, decoy, model)
        selected = "declared_generator_map" if truth_score > decoy_score else (
            "permuted_decoy_map" if decoy_score > truth_score else "TIE_UNRESOLVED")
        rows.append({"control": control, "training_length": len(training),
                     "score_generator_map": truth_score, "score_permuted_decoy": decoy_score,
                     "generator_minus_decoy": truth_score - decoy_score,
                     "selected": selected,
                     "comment": ("Training-supported rare-symbol transition separates the maps."
                                 if control == "positive" else
                                 "Both absent symbols have the same smoothed probabilities; the scorer cannot select between maps.")})
    result = {
        "status": "COMPLETE",
        "model": "Existing Witten-Bell character model, no modifications.",
        "result": rows,
        "interpretation": "A language model can resolve a rare-letter assignment only when its training data contain discriminating evidence. Unseen symbols are exchangeable under this model. An independent, target-appropriate corpus or lexicon can add that evidence; more local search on the same objective cannot.",
        "prior_trial_audit": {
            "word_lexicon": False,
            "heldout_ngram": False,
            "bayesian_map_or_encoder_prior": False,
            "existing_context_model": "Counts of orders 1..6 from first floor(3N/5) normalized characters, max context 5, Witten-Bell interpolation, alpha=.5 unigram base.",
            "search_limitation": "Five-pass steepest single-label refinement over frozen seeds; legal filtering enforces recency legality, not linguistic/map posterior confidence."
        },
        "prior_control_limits": [
            "This is a deliberately tiny synthetic mechanism control, not evidence of language-wide recovery.",
            "No old constructed target, heldout answer, Eye input, corpus target segment, or private data was loaded by this script."
        ]
    }
    with (OUT / "RESULT_02.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
