"""Exact synthetic demo: an iid-unigram key prior can help or mislead."""
from __future__ import annotations

from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
CHANNEL_REVIEW = ROOT / "results/recency_channel_likelihood_review_v1/RESULT.json"
CHANNEL_SUMMARY = ROOT / "results/recency_channel_diagnostic_audit_v1/SCORE_SUMMARY.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fmt(value: Fraction) -> str:
    return f"{value.numerator}/{value.denominator}"


def exact_control(p_a: Fraction) -> dict:
    p_b = 1 - p_a
    cipher_bodies = [[0, 2], [1, 2]]
    candidates = {
        "generator_truth": [0, 0, 1],  # labels 0,1 -> A; label 2 -> B
        "distractor": [1, 1, 0],       # labels 0,1 -> B; label 2 -> A
    }
    # Declared key prior: independent label assignments with training-unigram
    # probabilities, conditioned on both symbols being represented by the key.
    key_space = list(itertools.product((0, 1), repeat=3))
    conditioned = [m for m in key_space if len(set(m)) == 2]
    raw_prior = {tuple(m): (p_a ** m.count(0)) * (p_b ** m.count(1)) for m in conditioned}
    prior_z = sum(raw_prior.values(), Fraction(0))

    # Target-independent language model: iid letters at the training unigram rates.
    # Both candidate decodes have exactly two A and two B, hence equal P_L.
    # Fixed-key emission likelihood under the explicitly stated uniform recency rule.
    def channel_probability(mapping: list[int]) -> Fraction:
        prob = Fraction(1)
        pool_sizes = [mapping.count(symbol) for symbol in (0, 1)]
        for body in cipher_bodies:
            previous: dict[int, int] = {}
            for label in body:
                symbol = mapping[label]
                m = pool_sizes[symbol]
                if m == 0 or (symbol in previous and previous[symbol] == label):
                    return Fraction(0)
                choices = m if symbol not in previous else m - 1
                if choices <= 0:
                    return Fraction(0)
                prob /= choices
                previous[symbol] = label
        return prob

    rows = []
    for name, mapping in candidates.items():
        decoded = [[mapping[x] for x in body] for body in cipher_bodies]
        counts = {symbol: sum(row.count(symbol) for row in decoded) for symbol in (0, 1)}
        language = (p_a ** counts[0]) * (p_b ** counts[1])
        key = tuple(mapping)
        prior = raw_prior[key] / prior_z
        channel = channel_probability(mapping)
        posterior = language * channel * prior
        rows.append({
            "candidate": name, "map": mapping, "decoded_bodies": decoded,
            "language_probability": fmt(language), "channel_probability": fmt(channel),
            "conditional_key_prior": fmt(prior), "unnormalized_joint_posterior": fmt(posterior),
        })
    return {
        "training_unigrams": {"A": fmt(p_a), "B": fmt(p_b)},
        "condition": "Key map uses both A and B at least once.",
        "cipher_bodies": cipher_bodies,
        "candidate_rows": rows,
        "truth_to_distractor_posterior_odds": fmt(Fraction(rows[0]["unnormalized_joint_posterior"]) / Fraction(rows[1]["unnormalized_joint_posterior"])),
        "winner": rows[0]["candidate"] if Fraction(rows[0]["unnormalized_joint_posterior"]) > Fraction(rows[1]["unnormalized_joint_posterior"]) else rows[1]["candidate"],
    }


def main() -> None:
    started_path = OUT / "STARTED_03.json"
    if not started_path.exists():
        started = {
            "status": "STARTED",
            "utc": datetime.now(timezone.utc).isoformat(),
            "scope": "Fresh exact toy only; no ciphertext, plaintext or candidate from prior recency calibration is input.",
            "question": "Can a declared iid-unigram key prior help when aligned with the generator, and hurt when the same assumption is contradicted?",
            "plaintext_model": "iid P(A),P(B) from a declared training unigram; both candidate decodes have 2 A and 2 B, so this factor ties.",
            "key_prior": "Three label assignments are iid from the same training unigram, conditioned on both symbols appearing at least once in the map.",
            "channel": "Uniform first pick from a symbol's pool, then uniform pick excluding its immediately previous label; reset each body.",
            "fixed_ciphertext_bodies": [[0, 2], [1, 2]],
            "candidates": {"generator_truth": [0, 0, 1], "distractor": [1, 1, 0]},
            "controls": ["training P(A)=4/5", "training P(A)=1/5"],
            "selection": "Compare exact P_L(P)*P(C|P,K)*P(K); no fitting and no truth-based candidate selection.",
            "pins": {
                "results/recency_language_selection_gate_v1/key_prior_control.py": digest(Path(__file__)),
                "results/recency_channel_likelihood_review_v1/RESULT.json": digest(CHANNEL_REVIEW),
                "results/recency_channel_diagnostic_audit_v1/SCORE_SUMMARY.json": digest(CHANNEL_SUMMARY),
            },
        }
        with started_path.open("x", encoding="utf-8", newline="\n") as f:
            json.dump(started, f, indent=2)
            f.write("\n")
    started = json.loads(started_path.read_text(encoding="utf-8"))
    if any(digest(ROOT / name) != expected for name, expected in started["pins"].items()):
        raise RuntimeError("pinned source changed")
    with (OUT / "EXECUTION_03.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump({"status": "EXECUTED", "utc": datetime.now(timezone.utc).isoformat(), "pins_verified": True}, f, indent=2)
        f.write("\n")

    controls = [exact_control(Fraction(4, 5)), exact_control(Fraction(1, 5))]
    for row, expected in zip(controls, ("generator_truth", "distractor")):
        if row["winner"] != expected:
            raise AssertionError("exact synthetic control failed")
    result = {
        "status": "COMPLETE_EXACT_SYNTHETIC_CONTROLS",
        "formula": "P(map, plaintext, ciphertext)=P_L(plaintext|training)*P(C|plaintext,map)*P(map|training); candidates are compared by exact rational arithmetic.",
        "controls": controls,
        "interpretation": "The key prior changes the ranking 4:1 in either direction while the iid plaintext and channel likelihoods tie exactly. Aligned training unigram favors the constructed truth; reversed training unigram favors the distractor. Therefore this prior has no principled direction until the actual key-generation mechanism and its conditioning rule are independently justified.",
        "source_audit_addendum": {
            "prior_channel_work_exists": True,
            "existing_channel_result": "Uniform and coverage-first emission-channel likelihoods were already scored over 40 frozen records; case 01 wrong English legal map remains above truth by 6.721698 and 6.316233 nats, respectively. Case 03 corrected candidate falls below truth under both channels.",
            "existing_key_map_prior": "No map prior or fitted coefficient was used in those channel scores; likelihood review explicitly says comparing maps requires an explicit prior.",
            "scope_correction": "The earlier phrase 'no key/encoder prior' described the original context reranker and omitted later channel diagnostics. It must not be read as a whole-workspace audit. This addendum accounts for those diagnostics; they add an emission channel, not a key prior.",
        },
        "limits": [
            "The toy's uniform emission law and iid key prior are assumptions, not a recovered cipher rule.",
            "This demonstrates both benefit and failure of the proposed prior form, not that either prior matches the unknown mechanism.",
            "No old calibration target, heldout truth, corpus text, Eye data, raw input, private fixture, or ninth message was read by this script.",
        ],
    }
    with (OUT / "KEY_PRIOR_RESULT_03.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
    print(json.dumps(controls, indent=2))


if __name__ == "__main__":
    main()
