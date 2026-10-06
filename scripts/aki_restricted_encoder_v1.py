"""Synthetic-only encoder calibration for the Aki values 0..82."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve()
OUT = ROOT / "results/aki_restricted_encoder_controls_v1"
AKI_PATH = ROOT / "scripts/aki_25cell_source_screen.py"
HELPER_PATH = ROOT / "scripts/aki_substitution_calibration_v3.py"
AKI_SHA = "cb791c618fc17bc35a1134bfdfac26b8cbe84d2b2529dbebb33d8ddf614fe7c5"
HELPER_SHA = "532ac85c06582cfdf6dc63fe549da4de7517170736c504abbf865ee98ce7ef62"
SEED = 2026100628
DOMAIN = tuple(range(83))
LENGTHS = (115, 115, 114, 114, 114, 114, 114, 114)
PHASES = (0, 1, 2, 0, 1, 2, 0, 1)
BEAM_WIDTH = 64
CAP_SECONDS = 60


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def load(path: Path, digest: str, name: str):
    raw = path.read_bytes()
    if sha(raw) != digest:
        raise RuntimeError(f"pinned source changed: {path}")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def encode_body(target: str, key: tuple[str, ...], phase: int, aki,
                deadline: float) -> tuple[list[int], list[int], int]:
    """Beam over reset states, retaining only transitions emitting target[i]."""
    inv = {char: i for i, char in enumerate(key)}
    # state -> selected numeric prefix; states are permutations of label positions.
    beam: dict[tuple[int, ...], tuple[int, ...]] = {tuple(range(25)): ()}
    transitions = 0
    for i, char in enumerate(target):
        if time.monotonic() >= deadline:
            raise TimeoutError("60-second encoder cap")
        wanted = inv[char]
        tap = 18 if (i + phase) % 3 == 1 else 2
        next_beam: dict[tuple[int, ...], tuple[int, ...]] = {}
        for state, path in beam.items():
            for value in DOMAIN:
                a, b, c = aki.digits_of_value(value)
                nxt = state
                nxt = aki.apply_by_permutation(nxt, a)
                nxt = aki.apply_by_permutation(nxt, b)
                nxt = aki.apply_by_permutation(nxt, c)
                transitions += 1
                if nxt[tap] == wanted and nxt not in next_beam:
                    next_beam[nxt] = path + (value,)
            if time.monotonic() >= deadline:
                raise TimeoutError("60-second encoder cap")
        if not next_beam:
            raise RuntimeError(f"no restricted-domain path at character {i}")
        # Deterministic finite width. The key order prevents hash-randomized choices.
        beam = dict(sorted(next_beam.items(), key=lambda item: (item[1][-1], item[0]))[:BEAM_WIDTH])
    values = list(next(iter(beam.values())))
    tape, taps = aki.simulate(tuple(range(25)), values, phase)
    return values, list(tape), transitions


def main() -> None:
    if sys.argv[1:] == ["freeze"]:
        OUT.mkdir(parents=True, exist_ok=False)
        started = {
            "status": "STARTED",
            "driver_sha256": sha(HERE.read_bytes()),
            "aki_sha256": AKI_SHA,
            "helper_sha256": HELPER_SHA,
            "seed": SEED,
            "domain": list(DOMAIN),
            "body_lengths": list(LENGTHS),
            "phases": list(PHASES),
            "beam_width": BEAM_WIDTH,
            "seconds_cap_per_eight_body_case": CAP_SECONDS,
            "menu": "One shared shuffled 25-character key; eight independent identity reset bodies; 914 balanced plaintext characters; only Aki numeric trigram values 0..82. Encode by deterministic state-beam search; direct literal replay required.",
            "scope": "Synthetic feasibility control only; does not rerun any Eye data or establish unknown-text recovery.",
        }
        (OUT / "STARTED.json").write_text(json.dumps(started, indent=2) + "\n", encoding="utf-8")
        print("FROZEN synthetic menu and source pins")
        return
    marker = json.loads((OUT / "STARTED.json").read_text(encoding="utf-8"))
    if marker["status"] != "STARTED" or marker["driver_sha256"] != sha(HERE.read_bytes()):
        raise RuntimeError("frozen source/marker mismatch")
    aki = load(AKI_PATH, marker["aki_sha256"], "aki")
    helper = load(HELPER_PATH, marker["helper_sha256"], "helper")
    alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
    if len(alphabet) != 25 or len(set(alphabet)) != 25:
        raise RuntimeError("expected 25 distinct symbols")
    rng = random.Random(marker["seed"])
    key_list = list(alphabet)
    rng.shuffle(key_list)
    key = tuple(key_list)
    # Balanced source makes all 25 key entries observable, independent of language.
    target = (alphabet * ((sum(LENGTHS) + len(alphabet) - 1) // len(alphabet)))[:sum(LENGTHS)]
    bodies, cursor = [], 0
    for n in LENGTHS:
        bodies.append(target[cursor:cursor + n])
        cursor += n
    deadline = time.monotonic() + CAP_SECONDS
    all_values, all_tapes, transition_counts = [], [], []
    try:
        cursor = 0
        for n, phase in zip(LENGTHS, PHASES):
            plain = target[cursor:cursor + n]
            vals, tape, transitions = encode_body(plain, key, phase, aki, deadline)
            if not all(0 <= x <= 82 for x in vals):
                raise AssertionError("encoder escaped 0..82")
            if "".join(key[x] for x in tape) != plain:
                raise AssertionError("key does not recover target text")
            literal, taps = aki.simulate(tuple(range(25)), vals, phase)
            if tuple(tape) != literal or len(taps) != n:
                raise AssertionError("literal replay mismatch")
            all_values.append(vals)
            all_tapes.append(tape)
            transition_counts.append(transitions)
            cursor += n
    except TimeoutError as exc:
        result = {"status": "UNKNOWN_TIME_CAP", "reason": str(exc), "completed_bodies": len(all_values)}
        (OUT / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result), flush=True)
        return
    seen = sorted({label for tape in all_tapes for label in tape})
    result = {
        "status": "PASS_RESTRICTED_DOMAIN_SYNTHETIC",
        "body_lengths": list(LENGTHS), "phases": list(PHASES), "event_count": sum(LENGTHS),
        "domain_min": min(x for body in all_values for x in body),
        "domain_max": max(x for body in all_values for x in body),
        "distinct_output_labels": len(seen), "output_labels": seen,
        "all_25_key_symbols_used": len(seen) == 25,
        "key": list(key), "target_text": target,
        "values": all_values, "tapes": all_tapes,
        "transition_counts": transition_counts,
        "literal_replay": "PASS",
        "seconds_cap": CAP_SECONDS,
    }
    (OUT / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("status", "event_count", "domain_min", "domain_max", "distinct_output_labels", "all_25_key_symbols_used", "transition_counts")}), flush=True)


if __name__ == "__main__":
    main()
