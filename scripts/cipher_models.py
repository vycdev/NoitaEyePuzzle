"""Finite, explicit cipher-family tests; exact rejections are narrowly scoped."""
from __future__ import annotations

import itertools
import json
import random
from collections import Counter

from corpus import ROOT, load
from structure import stats

MOD = 83


def circular_cover(values: list[int], modulus: int = MOD) -> int:
    """Fewest consecutive residues in a cyclic interval containing all values."""
    v = sorted(set(values))
    if len(v) <= 1:
        return len(v)
    gaps = [b - a for a, b in zip(v, v[1:])] + [v[0] + modulus - v[-1]]
    return modulus - max(gaps) + 1


def feedback(sequences: list[list[int]], start: int = 0) -> list[dict]:
    results = []
    for direction in ("forward", "reverse"):
        seqs = sequences if direction == "forward" else [s[::-1] for s in sequences]
        for lag in range(1, 9):
            for coefficient in range(MOD):
                decoded = [(s[i] - coefficient * s[i - lag]) % MOD for s in seqs for i in range(max(start, lag + 1), len(s))]
                summary = stats(decoded)
                results.append({"direction": direction, "lag": lag, "coefficient": coefficient,
                                "distinct": summary["distinct"], "normalized_ioc": summary["normalized_ioc"],
                                "entropy_bits": summary["entropy_bits"]})
    return sorted(results, key=lambda r: (r["distinct"], -r["normalized_ioc"], r["direction"], r["lag"], r["coefficient"]))


def position_key_bounds(sequences: list[list[int]]) -> dict:
    """c_i=a*p_i+b*c_(i-d)+k_i, arbitrary shared k_i, straight contiguous plaintext codes.

    Multiplying by inverse a leaves an unknown shift at every position. A
    necessary condition is that the adjusted observations at each position
    fit within a cyclic interval of K residues. This allows a much more
    general keystream than Vigenere. It does NOT allow a mixed ciphertext wheel.
    """
    rows = []
    for lag in (0, 1, 2, 3, 4):
        coefficients = [0] if lag == 0 else range(MOD)
        best = None
        for b in coefficients:
            columns = [(i, [(s[i] - b * s[i - lag]) % MOD if lag else s[i] for s in sequences if i < len(s)])
                       for i in range(max(1, lag + 1), max(map(len, sequences)))]
            for inverse_a in range(1, MOD):
                worst = 0
                witness = None
                for i, values in columns:
                    transformed = [(inverse_a * v) % MOD for v in values]
                    bound = circular_cover(transformed)
                    if bound > worst:
                        worst = bound
                        witness = {"position": i, "adjusted_residues": transformed}
                    if best and worst > best["required_contiguous_alphabet_at_least"]:
                        break
                row = {"lag": lag, "b": b, "inverse_a": inverse_a,
                       "required_contiguous_alphabet_at_least": worst, "witness": witness}
                if best is None or worst < best["required_contiguous_alphabet_at_least"]:
                    best = row
        rows.append(best)
    return {"best_by_lag": rows, "a_b_settings": 82 * (1 + 4 * 83),
            "conclusion_scope": "straight numeric mod83 ciphertext; shared arbitrary additive position key; plaintext consecutive codes. Unknown mixed wheels, per-message keys and homophony are not excluded."}


def progressive(sequences: list[list[int]]) -> dict:
    results = []
    for slope in range(MOD):
        values = [(s[i] - slope * i) % MOD for s in sequences for i in range(1, len(s))]
        results.append({"slope": slope, "distinct": len(set(values)), "normalized_ioc": stats(values)["normalized_ioc"]})
    return {"models": results, "minimum_plaintext_symbols": min(r["distinct"] for r in results),
            "scope": "c_i=a*p_i+slope*i+offset mod83; a!=0; offset shared across messages; position0 discarded. a and offset cannot change distinct counts."}


def eye_streams(message: dict) -> dict[str, list[int]]:
    rows = message["rows"]
    return {"rows": [v for r in rows for v in r],
            "snake_rows": [v for i, r in enumerate(rows) for v in (r if i % 2 == 0 else r[::-1])],
            "columns": [rows[r][c] for c in range(max(map(len, rows))) for r in range(len(rows)) if c < len(rows[r])],
            "triangle_digits": [v for t in message["trigrams"] for v in t["digits"]]}


def binary_ascii(messages: dict) -> dict:
    """Exhaust binary partitions, packing, offsets and direction under four traversals."""
    streams = {n: eye_streams(m) for n, m in messages.items()}
    checked = 0
    all_printable = []
    best = []
    printable = set(range(32, 127)) | {9, 10, 13}
    for traversal in next(iter(streams.values())):
        for mask in range(1, 31):  # exclude constant all-zero/all-one mappings
            for reverse in (False, True):
                binary = {n: [(mask >> v) & 1 for v in (m[traversal][::-1] if reverse else m[traversal])] for n, m in streams.items()}
                for width in (7, 8):
                    for offset in range(width):
                        for bit_order in ("msb", "lsb"):
                            checked += 1
                            fractions = []
                            previews = []
                            for n, bits in binary.items():
                                chars = []
                                for i in range(offset, len(bits) - width + 1, width):
                                    chunk = bits[i:i + width]
                                    if bit_order == "lsb":
                                        chunk = chunk[::-1]
                                    value = 0
                                    for bit in chunk:
                                        value = value * 2 + bit
                                    chars.append(value)
                                fractions.append(sum(c in printable for c in chars) / len(chars))
                                previews.append("".join(chr(c) if c in printable else "." for c in chars[:60]))
                            row = {"traversal": traversal, "orientation_mask": mask, "reverse": reverse,
                                   "bits_per_char": width, "offset": offset, "bit_order": bit_order,
                                   "worst_message_printable_fraction": min(fractions), "previews": previews}
                            if min(fractions) == 1:
                                all_printable.append(row)
                            best.append(row)
    best.sort(key=lambda r: -r["worst_message_printable_fraction"])
    return {"settings_tested": checked, "all_messages_printable": all_printable, "best": best[:8],
            "scope": "direct nonconstant binary orientation partition -> contiguous 7/8-bit ASCII; no keys, compression, further transformations, row padding or inter-message mixing"}


def second_order(sequences: list[list[int]]) -> dict:
    best = None
    for b1, b2 in itertools.product(range(MOD), repeat=2):
        values = {(s[i] - b1 * s[i - 1] - b2 * s[i - 2]) % MOD for s in sequences for i in range(3, len(s))}
        if best is None or len(values) < best["distinct"]:
            best = {"b1": b1, "b2": b2, "distinct": len(values), "used": sorted(values)}
    return {"models_tested": MOD ** 2, "best": best,
            "scope": "c_i=a*p_i+b1*c_(i-1)+b2*c_(i-2)+k mod83 with a!=0 and shared constant k; no position-dependent key or mixed ciphertext wheel"}


def plaintext_memory(sequences: list[list[int]]) -> dict:
    """Bound straight affine adjacent-plaintext models without assuming English.

    q_i=c_i+beta*q_(i-1)+delta mod83 after invertible plaintext scaling.
    For beta!=1, a constant q shift absorbs delta; enumerate the initial q.
    For beta==1, initial q only shifts all outputs; enumerate delta instead.
    Each message may optimize its own initial state (even its delta at beta1):
    this generous relaxation gives a valid necessary lower bound.
    """
    rows = []
    for beta in range(MOD):
        minima = []
        witnesses = []
        for seq in sequences:
            best = MOD + 1
            witness = None
            for parameter in range(MOD):
                q = 0 if beta == 1 else parameter
                delta = parameter if beta == 1 else 0
                values = set()
                for c in seq[1:]:  # allow the initial marker to be outside the body cipher
                    q = (c + beta * q + delta) % MOD
                    values.add(q)
                if len(values) < best:
                    best = len(values)
                    witness = parameter
            minima.append(best)
            witnesses.append(witness)
        rows.append({"beta": beta, "per_message_minimum_support": minima,
                     "per_message_best_parameter": witnesses, "minimum_required_alphabet": max(minima)})
    return {"settings_per_message": MOD * MOD, "best": min(rows, key=lambda r: r["minimum_required_alphabet"]),
            "all_beta_bounds": rows,
            "scope": "c_i=a*p_i+b*p_(i-1)+k mod83 with a!=0; initial marker excluded; per-message state optimized separately; affine plaintext scaling does not change support. Mixed ciphertext lookup pi(c_i), syllable alphabets of sufficient size, and nonlinear F(p_i,p_prev) remain open."}


def controls() -> dict:
    rng = random.Random(20261001)
    plaintext = [rng.randrange(26) for _ in range(500)]
    ciphertext = [17]
    b = 7
    for p in plaintext:
        ciphertext.append((p + b * ciphertext[-1]) % MOD)
    recovered = [(ciphertext[i] - b * ciphertext[i - 1]) % MOD for i in range(1, len(ciphertext))]
    assert recovered == plaintext
    assert len(set(recovered)) == 26
    # Shared keystream with unrelated message text must permit at most 26 residues.
    texts = [[rng.randrange(26) for _ in range(100)] for _ in range(9)]
    key = [rng.randrange(MOD) for _ in range(100)]
    encrypted = [[(p + k) % MOD for p, k in zip(text, key)] for text in texts]
    cover = max(circular_cover([s[i] for s in encrypted]) for i in range(100))
    assert cover <= 26
    return {"feedback_exact_roundtrip": True, "feedback_distinct_recovered": 26,
            "shared_keystream_max_cover": cover, "seed": 20261001}


def main() -> None:
    messages = load()
    seqs = [m["values"] for m in messages.values()]
    result = {"modulus": MOD, "controls": controls()}
    print("Exhausting progressive, first-order and second-order numeric families...", flush=True)
    result["progressive"] = progressive(seqs)
    result["feedback_full"] = feedback(seqs)
    result["feedback_tails"] = feedback(seqs, 51)
    result["second_order"] = second_order(seqs)
    result["plaintext_memory"] = plaintext_memory(seqs)
    print("Bounding arbitrary shared keystreams with affine feedback...", flush=True)
    result["shared_position_key_bounds"] = position_key_bounds(seqs)
    delta = [(s[i] - s[i - 1]) % MOD for s in seqs for i in range(2, len(s))]
    result["natural_first_difference"] = stats(delta)
    result["exponential_feedback"] = {"nonzero_delta_symbols": len(set(delta) - {0}),
        "zero_delta_count": delta.count(0),
        "scope": "c_i=c_(i-1)+a*g**p_i mod83 with a!=0 and primitive-root g. Discrete log permutes 82 nonzero residues, so it cannot shrink observed support."}
    result["pairwise_arithmetic"] = [{"a": a, "b": b, "operation": op,
        "distinct": len(set((x + sign * y) % MOD for x, y in zip(messages[a]["values"][51:], messages[b]["values"][51:])))}
        for a, b in itertools.combinations(messages, 2) for op, sign in (("sum", 1), ("difference", -1))]
    print("Exhausting direct binary-to-ASCII readings...", flush=True)
    result["binary_ascii"] = binary_ascii(messages)
    path = ROOT / "results" / "cipher_models.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, indent=2) + "\n", "utf-8", newline="\n")
    print(json.dumps({"progressive_min_support": result["progressive"]["minimum_plaintext_symbols"],
                      "feedback_best": result["feedback_full"][0], "second_order_min_support": result["second_order"]["best"]["distinct"],
                      "plaintext_memory_best": result["plaintext_memory"]["best"],
                      "position_key_min_alphabets": [r["required_contiguous_alphabet_at_least"] for r in result["shared_position_key_bounds"]["best_by_lag"]],
                      "binary_printable_candidates": len(result["binary_ascii"]["all_messages_printable"])}, indent=2))


if __name__ == "__main__":
    main()
