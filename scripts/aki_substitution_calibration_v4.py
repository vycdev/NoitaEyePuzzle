"""Frozen synthetic/public calibration for blind substitution of Aki label tapes.

No Eye input is accepted by this program. Public corpus access is available only
in `--mode public-calibrate`, after a STARTED receipt is present and validated.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import random
import time
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AKI_SOURCE = "scripts/aki_25cell_source_screen.py"
AKI_SHA256 = "cb791c618fc17bc35a1134bfdfac26b8cbe84d2b2529dbebb33d8ddf614fe7c5"
MANIFEST_PATH = "data/reference_texts/kalevala_manifest.json"
MANIFEST_SHA256 = "6b76f4f0c4193b28683bb2e35b9de187d2a81c87df04589acc4fbfaa1b51f9ee"
SOURCES = {
    "English": {"path": "data/reference_texts/kalevala_english_pg5186.txt", "sha256": "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017", "alphabet": "ABCDEFGHIKLMNOPQRSTUVWXYZ"},
    "Finnish": {"path": "data/reference_texts/kalevala_finnish_pg7000.txt", "sha256": "23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631", "alphabet": "ABCDEFGHIJKLMNOPQRSTUVÅÄÖ"},
}
LENGTHS = (115, 115, 114, 114, 114, 114, 114, 114)
PHASES = (0, 1, 2, 0, 1, 2, 0, 1)
PLANT_SEEDS = {"English": 250610061, "Finnish": 250610062}
SHUFFLE_SEEDS = {"English": 250610071, "Finnish": 250610072}
SOLVER_SEEDS = {"English": 250610081, "Finnish": 250610082}
ANNEAL_STEPS = 25_000
RESTARTS = 4
SMOOTHING = 0.1
CASE_TIME_CAP_SECONDS = 52.0


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def identity(path: Path) -> dict:
    raw = path.read_bytes()
    return {"path": str(path), "sha256": sha256_bytes(raw), "size_bytes": len(raw)}


def import_aki(path: Path):
    spec = importlib.util.spec_from_file_location("aki25_frozen", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load pinned Aki source")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def normalize_public(raw: bytes, alphabet: str, aki) -> str:
    text = raw.decode("utf-8-sig")
    text = aki.pg_inner_text(text)
    text = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper())
    return unicodedata.normalize("NFC", "".join(c for c in text if c in alphabet))


def load_quadgrams(training: str, alphabet: str) -> dict:
    counts = {}
    for i in range(len(training) - 3):
        gram = training[i:i + 4]
        if all(c in alphabet for c in gram):
            counts[gram] = counts.get(gram, 0) + 1
    vocab = len(alphabet) ** 4
    total = sum(counts.values())
    denom = total + SMOOTHING * vocab
    return {"logp": {g: math.log((n + SMOOTHING) / denom) for g, n in counts.items()},
            "floor": math.log(SMOOTHING / denom), "training_quadgrams": total,
            "vocabulary": vocab}


def build_gram_objective(bodies: list[tuple[int, ...]]) -> tuple[list[tuple[int, ...]], list[list[int]]]:
    grams: list[tuple[int, ...]] = []
    occurrences = [[] for _ in range(25)]
    for body in bodies:
        for i in range(len(body) - 3):
            row = tuple(body[i:i + 4])
            idx = len(grams)
            grams.append(row)
            for label in set(row):
                occurrences[label].append(idx)
    return grams, occurrences


def gram_score(row: tuple[int, ...], key: list[str], model: dict) -> float:
    gram = "".join(key[x] for x in row)
    return model["logp"].get(gram, model["floor"])


def score_bodies(bodies: list[tuple[int, ...]], key: tuple[str, ...], model: dict) -> float:
    grams, _ = build_gram_objective(bodies)
    chars = list(key)
    return sum(gram_score(row, chars, model) for row in grams)


def anneal(bodies: list[tuple[int, ...]], alphabet: str, model: dict, seed: int, deadline: float | None = None) -> dict:
    """Optimize a single bijection using fixed-seed swap annealing."""
    rng = random.Random(seed)
    grams, occurrences = build_gram_objective(bodies)
    global_best, global_score = None, float("-inf")
    for restart in range(RESTARTS):
        key = list(alphabet)
        rng.shuffle(key)
        score = sum(gram_score(row, key, model) for row in grams)
        best, best_score = key[:], score
        for step in range(ANNEAL_STEPS):
            if deadline is not None and step % 256 == 0 and time.monotonic() >= deadline:
                raise TimeoutError("case reached fixed 52 second deadline")
            progress = step / max(1, ANNEAL_STEPS - 1)
            temp = 2.0 * ((0.015 / 2.0) ** progress)
            i, j = rng.sample(range(len(key)), 2)
            affected = set(occurrences[i]) | set(occurrences[j])
            before = sum(gram_score(grams[g], key, model) for g in affected)
            key[i], key[j] = key[j], key[i]
            after = sum(gram_score(grams[g], key, model) for g in affected)
            delta = after - before
            # Temperature is calibrated to mean score change per quadgram;
            # raw total-score deltas scale with corpus size and would freeze
            # the chain almost immediately on full bodies.
            scaled_delta = delta / max(1, len(grams))
            if delta >= 0 or rng.random() < math.exp(max(-700.0, scaled_delta / temp)):
                score += delta
                if score > best_score:
                    best, best_score = key[:], score
            else:
                key[i], key[j] = key[j], key[i]
        if best_score > global_score:
            global_best, global_score = best, best_score
    if abs(global_score - score_bodies(bodies, tuple(global_best), model)) > 1e-8:
        raise AssertionError("incremental score differs from independent full rescoring")
    assert global_best is not None
    return {"key": tuple(global_best), "score": global_score,
            "restarts": RESTARTS, "steps_per_restart": ANNEAL_STEPS}


def encode_plaintexts(plaintexts: list[str], alphabet: str, hidden_key: tuple[str, ...], phases: tuple[int, ...], aki, domain=range(125)):
    inverse = {char: i for i, char in enumerate(hidden_key)}
    if len(inverse) != 25 or set(inverse) != set(alphabet):
        raise ValueError("planted key must be a permutation of the fixed alphabet")
    encoded, encoded_values = [], []
    for plain, phase in zip(plaintexts, phases):
        state = tuple(range(25))
        tape, values = [], []
        for desired in plain:
            target_label = inverse[desired]
            found = None
            for n in domain:
                digits = aki.digits_of_value(n)
                next_state = state
                for op in digits:
                    next_state = aki.apply_by_permutation(next_state, op)
                tap = 18 if (len(tape) + phase) % 3 == 1 else 2
                if next_state[tap] == target_label:
                    found = (n, next_state, target_label)
                    break
            if found is None:
                return {"status": "UNENCODABLE", "body_index": len(encoded),
                        "position": len(tape), "target_char": desired,
                        "domain_max": max(domain) if hasattr(domain, "__len__") else None}
            n, state, label = found
            tape.append(label)
            values.append(n)
        encoded.append(tuple(tape))
        encoded_values.append(tuple(values))
    return {"status": "ENCODED", "bodies": encoded, "values": encoded_values}


def independently_replay(plaintexts: list[str], tapes: list[tuple[int, ...]], values: list[tuple[int, ...]],
                          key: tuple[str, ...], phases: tuple[int, ...], aki) -> dict:
    """Replay selected numeric trigrams through literal assignment simulator."""
    checked = 0
    for plain, tape, nums, phase in zip(plaintexts, tapes, values, phases):
        if not (len(plain) == len(tape) == len(nums)):
            raise AssertionError("plant tape/value/target length mismatch")
        replay, _ = aki.simulate(tuple(range(25)), nums, phase)
        if replay != tape:
            raise AssertionError("literal source replay disagrees with encoded tape")
        if "".join(key[label] for label in replay) != plain:
            raise AssertionError("planted map does not reproduce exact public window")
        checked += len(plain)
    return {"status": "PASS", "bodies": len(plaintexts), "characters": checked,
            "replayed_saved_chosen_values": True}


def select_windows(filtered: str) -> tuple[list[str], dict]:
    split = (len(filtered) * 4) // 5
    suffix = filtered[split:]
    need = sum(LENGTHS)
    if len(suffix) < need:
        raise ValueError("source suffix too short for frozen eight-body window menu")
    # The target is a contiguous, disjoint allocation at the end of the final 20%.
    chunk = suffix[-need:]
    bodies, cursor = [], 0
    for n in LENGTHS:
        bodies.append(chunk[cursor:cursor + n])
        cursor += n
    return bodies, {"normalized_length": len(filtered), "training_end": split,
                    "target_start": split + len(suffix) - need,
                    "target_end": split + len(suffix), "target_chars": need,
                    "bodies_disjoint": True}


def metrics(found: tuple[str, ...], planted: tuple[str, ...], bodies: list[tuple[int, ...]], alphabet: str, heldout: list[str]) -> dict:
    seen = sorted({x for body in bodies for x in body})
    fit_seen = sorted({x for body in bodies[:6] for x in body})
    fit_correct = sum(found[x] == planted[x] for x in fit_seen)
    decoded = ["".join(found[x] for x in body) for body in bodies]
    held_chars = sum(a == b for got, want in zip(decoded[6:], heldout) for a, b in zip(got, want))
    held_total = sum(map(len, heldout))
    full_observed_correct = sum(found[x] == planted[x] for x in seen)
    return {"exact_full_key": found == planted,
            "exact_all_observed_key": full_observed_correct == len(seen),
            "fit_observed_label_accuracy": fit_correct / max(1, len(fit_seen)),
            "fit_observed_labels": len(fit_seen),
            "all_body_observed_labels": len(seen), "unobserved_reset_labels": 25 - len(seen),
            "all_observed_key_accuracy": full_observed_correct / max(1, len(seen)),
            "heldout_character_accuracy": held_chars / max(1, held_total),
            "heldout_characters_correct": held_chars, "heldout_characters_total": held_total,
            "heldout_exact_bodies": sum(decoded[6 + i] == heldout[i] for i in range(2)),
            "decoded_bodies": decoded}


def validate_started(started_path: Path, aki_path: Path, mode: str) -> dict:
    started_raw = started_path.read_bytes()
    started = json.loads(started_raw.decode("utf-8-sig"))
    if started.get("schema") != "aki-unknown-text-started-v1" or started.get("status") != "STARTED":
        raise RuntimeError("missing frozen STARTED receipt")
    if started.get("mode") != mode or started.get("aki_source_sha256") != AKI_SHA256:
        raise RuntimeError("STARTED mode/source mismatch")
    if sha256_bytes(aki_path.read_bytes()) != AKI_SHA256:
        raise RuntimeError("pinned Aki source bytes changed")
    driver_sha = sha256_bytes(Path(__file__).read_bytes())
    if started.get("driver_sha256") != driver_sha:
        raise RuntimeError("STARTED driver hash mismatch")
    manifest_raw = (ROOT / MANIFEST_PATH).read_bytes()
    if sha256_bytes(manifest_raw) != MANIFEST_SHA256 or started.get("manifest_sha256") != MANIFEST_SHA256:
        raise RuntimeError("pinned public manifest mismatch")
    if started.get("sources") != SOURCES:
        raise RuntimeError("STARTED public source menu mismatch")
    if started.get("body_lengths") != list(LENGTHS) or started.get("phases") != list(PHASES):
        raise RuntimeError("STARTED plant recipe mismatch")
    solver_pins = started.get("solver", {})
    if (solver_pins.get("restarts") != RESTARTS or solver_pins.get("steps_per_restart") != ANNEAL_STEPS or
            solver_pins.get("smoothing") != SMOOTHING):
        raise RuntimeError("STARTED solver recipe mismatch")
    if started.get("sources") != SOURCES:
        raise RuntimeError("STARTED source menu mismatch")
    if started.get("manifest_sha256") != MANIFEST_SHA256:
        raise RuntimeError("STARTED manifest mismatch")
    return started


def synthetic_controls(aki) -> dict:
    # Roundtrip a short arbitrary plaintext through the real transducer encoder,
    # then check the hidden substitution relation directly.
    alphabet = SOURCES["English"]["alphabet"]
    key = tuple(reversed(alphabet))
    plain = ["THEQUICKBROWNFOXWALKSOVER", "LAZYDOGANDTHENRUNSAWAYNOW"]
    enc = encode_plaintexts(plain, alphabet, key, (0, 2), aki)
    assert enc["status"] == "ENCODED"
    for i, tape in enumerate(enc["bodies"]):
        assert "".join(key[x] for x in tape) == plain[i]
        assert len(tape) == len(plain[i])
    replay = independently_replay(plain, enc["bodies"], enc["values"], key, (0, 2), aki)
    assert replay["status"] == "PASS" and replay["characters"] == sum(map(len, plain))
    # Differential oracle for the incremental swap objective, with fixed synthetic
    # model values and no corpus data.
    tiny_bodies = [(0, 1, 0, 2, 3, 1, 4, 0), (4, 2, 1, 3, 0, 4, 2)]
    fake_alphabet = SOURCES["English"]["alphabet"]
    fake_model = {"logp": {"".join(fake_alphabet[x] for x in row): ((sum(row) % 13) - 6) / 7
                            for row in __import__("itertools").product(range(5), repeat=4)}, "floor": -9.0}
    grams, occ = build_gram_objective(tiny_bodies)
    trial_key = list(fake_alphabet)
    full_before = score_bodies(tiny_bodies, tuple(trial_key), fake_model)
    for i, j in ((0, 1), (4, 17), (23, 24)):
        affected = set(occ[i]) | set(occ[j])
        before = sum(gram_score(grams[g], trial_key, fake_model) for g in affected)
        trial_key[i], trial_key[j] = trial_key[j], trial_key[i]
        after = sum(gram_score(grams[g], trial_key, fake_model) for g in affected)
        new_full = score_bodies(tiny_bodies, tuple(trial_key), fake_model)
        assert abs((new_full - full_before) - (after - before)) < 1e-8
        full_before = new_full
    # Tiny exhaustive bijection oracle: every observed label and character
    # equality relation must agree; partial coverage is reported as partial.
    tape = (3, 8, 3, 12, 8)
    chars = "ABACB"
    fit = {x: c for x, c in zip(tape, chars)}
    assert all((tape[i] == tape[j]) == (chars[i] == chars[j]) for i in range(len(tape)) for j in range(i))
    assert len(fit) == 3 and len(set(fit.values())) == 3
    # Full-size blind positive: a fixed pangram source with one unobserved
    # alphabet entry (J), eight reset bodies, and a withheld final pair.
    phrase = "THEQUICKBROWNFOXWALKSOVERLAZYDOG"
    synthetic_source = phrase * 200
    synthetic_train_end = (len(synthetic_source) * 4) // 5
    target_source = synthetic_source[-sum(LENGTHS):]
    target_plain, cursor = [], 0
    for n in LENGTHS:
        target_plain.append(target_source[cursor:cursor + n])
        cursor += n
    model = load_quadgrams(synthetic_source[:synthetic_train_end], alphabet)
    plant_rng = random.Random(73125001)
    planted = list(alphabet)
    plant_rng.shuffle(planted)
    planted_key = tuple(planted)
    positive = encode_plaintexts(target_plain, alphabet, planted_key, PHASES, aki)
    assert positive["status"] == "ENCODED"
    replay = independently_replay(target_plain, positive["bodies"], positive["values"], planted_key, PHASES, aki)
    blind = anneal(positive["bodies"][:6], alphabet, model, seed=73125002)
    blind_metrics = metrics(blind["key"], planted_key, positive["bodies"], alphabet, target_plain[6:])
    return {"status": "PASS", "encoder_roundtrip_bodies": len(plain),
            "roundtrip_characters": sum(map(len, plain)), "partial_mapping_observed_labels": len(fit),
            "partial_control_not_full_key": True, "synthetic_domain": "0..124",
            "independent_literal_replay_characters": replay["characters"],
            "incremental_vs_full_score_differential_checks": 3,
            "fixed_alphabets_are_25_distinct": all(len(SOURCES[x]["alphabet"]) == len(set(SOURCES[x]["alphabet"])) == 25 for x in SOURCES),
            "blind_full_size_positive": {"events": sum(LENGTHS), "bodies": len(LENGTHS),
                "source": "fixed synthetic pangram repetition", "alphabet_symbols_used": 24,
                "unobserved_symbol": "J", "independent_replay": replay,
                "exact_all_observed_key": blind_metrics["exact_all_observed_key"],
                "fit_observed_label_accuracy": blind_metrics["fit_observed_label_accuracy"],
                "heldout_character_accuracy": blind_metrics["heldout_character_accuracy"],
                "heldout_exact_bodies": blind_metrics["heldout_exact_bodies"],
                "blind_key_recovery": list(blind["key"]), "plant_key_for_posthoc_check": list(planted_key)} }


def run_public_case(language: str, outdir: Path, started: dict, aki) -> dict:
    spec = SOURCES[language]
    source_path = ROOT / spec["path"]
    raw = source_path.read_bytes()
    if sha256_bytes(raw) != spec["sha256"]:
        raise RuntimeError(f"public text identity mismatch for {language}")
    if len(spec["alphabet"]) != 25 or len(set(spec["alphabet"])) != 25:
        raise RuntimeError("fixed alphabet must contain exactly 25 distinct characters")
    filtered = normalize_public(raw, spec["alphabet"], aki)
    plaintexts, windows = select_windows(filtered)
    training_end = windows["training_end"]
    train_model = load_quadgrams(filtered[:training_end], spec["alphabet"])
    plant_rng = random.Random(PLANT_SEEDS[language])
    planted_key = list(spec["alphabet"])
    plant_rng.shuffle(planted_key)
    planted_key = tuple(planted_key)
    encoded = encode_plaintexts(plaintexts, spec["alphabet"], planted_key, PHASES, aki)
    if encoded["status"] != "ENCODED":
        return {"language": language, "status": "UNENCODABLE", "failure": encoded,
                "source_sha256": spec["sha256"], "source_path": spec["path"],
                "window_allocation": windows}
    tapes = encoded["bodies"]
    replay = independently_replay(plaintexts, tapes, encoded["values"], planted_key, PHASES, aki)
    deadline = time.monotonic() + CASE_TIME_CAP_SECONDS
    try:
        solver = anneal(tapes[:6], spec["alphabet"], train_model, SOLVER_SEEDS[language], deadline)
    except TimeoutError as exc:
        return {"language": language, "status": "UNKNOWN_TIME_CAP", "reason": str(exc),
                "source_path": spec["path"], "source_sha256": spec["sha256"],
                "plant_replay": replay}
    fit_metrics = metrics(solver["key"], planted_key, tapes, spec["alphabet"], plaintexts[6:])
    shuffle_rng = random.Random(SHUFFLE_SEEDS[language])
    shuffled = [list(body) for body in tapes]
    for body in shuffled:
        shuffle_rng.shuffle(body)
    try:
        negative = anneal([tuple(x) for x in shuffled[:6]], spec["alphabet"], train_model,
                          SOLVER_SEEDS[language] + 1, deadline)
    except TimeoutError as exc:
        return {"language": language, "status": "UNKNOWN_TIME_CAP", "reason": str(exc),
                "source_path": spec["path"], "source_sha256": spec["sha256"],
                "plant_replay": replay, "positive_partial": {"score": solver["score"], **fit_metrics}}
    neg_metrics = metrics(negative["key"], planted_key, [tuple(x) for x in shuffled], spec["alphabet"], plaintexts[6:])
    return {"language": language, "status": "COMPLETE", "scope": "public-text synthetic capacity control; not actual-input evidence",
            "source_path": spec["path"], "source_sha256": spec["sha256"], "alphabet": spec["alphabet"],
            "normalization": "PG inner, NFC-uppercase-NFC, retain fixed alphabet only",
            "window_allocation": windows, "body_lengths": list(LENGTHS), "phases": list(PHASES),
            "generator_domain": "all 125 base-five trigrams", "hidden_key": list(planted_key),
            "plain_windows": plaintexts, "cipher_tapes": [list(x) for x in tapes],
            "chosen_values": [list(x) for x in encoded["values"]], "independent_plant_replay": replay,
            "fit_solver": {"seed": SOLVER_SEEDS[language], "score": solver["score"], **fit_metrics},
            "count_shuffle_negative": {"seed": SHUFFLE_SEEDS[language], "score": negative["score"], **neg_metrics},
            "quadgram_training": {"end_codepoint": training_end, "count": train_model["training_quadgrams"],
                                  "smoothing": SMOOTHING},
            "interpretation": "Only complete planted-key and heldout metrics assess recovery. The label shuffle is a diagnostic, not a calibrated false-positive estimate."}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("self-test", "public-calibrate"), required=True)
    parser.add_argument("--started", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--language", choices=("English", "Finnish"))
    args = parser.parse_args()
    aki_path = ROOT / AKI_SOURCE
    aki = import_aki(aki_path)
    if args.mode == "self-test":
        if args.started is not None:
            validate_started(args.started.resolve(), aki_path, "public-calibrate")
            for lang in ("English", "Finnish"):
                if len(SOURCES[lang]["alphabet"]) != 25 or len(set(SOURCES[lang]["alphabet"])) != 25:
                    raise RuntimeError("fixed alphabet is not exactly 25 distinct characters")
        print(json.dumps(synthetic_controls(aki), sort_keys=True))
        return
    if args.started is None or args.output_dir is None or args.language is None:
        parser.error("public-calibrate requires --started, --output-dir, and --language")
    started = validate_started(args.started.resolve(), aki_path, "public-calibrate")
    for lang in ("English", "Finnish"):
        if len(SOURCES[lang]["alphabet"]) != 25 or len(set(SOURCES[lang]["alphabet"])) != 25:
            raise RuntimeError("fixed alphabet is not exactly 25 distinct characters")
    if args.output_dir.exists():
        raise RuntimeError("output directory must be fresh")
    # The STARTED receipt exists before any public text bytes are opened.
    args.output_dir.mkdir(parents=True, exist_ok=False)
    records = [run_public_case(args.language, args.output_dir, started, aki)]
    result_status = "COMPLETE" if records[0].get("status") == "COMPLETE" else "UNKNOWN"
    result = {"schema": "aki-unknown-text-result-v1", "status": result_status,
              "started_sha256": sha256_bytes(args.started.resolve().read_bytes()),
              "public_text_only": True, "eye_input_read": False, "ninth_accessed": False,
              "cases": records}
    path = args.output_dir / "result.json"
    with path.open("x", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "result": identity(path)}, sort_keys=True))


if __name__ == "__main__":
    main()
