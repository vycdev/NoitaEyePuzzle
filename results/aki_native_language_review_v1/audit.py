"""Independent saved-artifact audit for the Aki native synthetic calibration."""
from __future__ import annotations
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
CAL = ROOT / "results/aki_native_language_controls_v1"
RUNNER = CAL / "run.py"
CPP = ROOT / "scripts/bijective25_anneal.cpp"
HELPER = ROOT / "scripts/aki_substitution_calibration_v3.py"
SCREEN = ROOT / "results/aki_25cell_independent_screen_v1/screen.py"
EXPECTED = {
    "runner": "059f84deb5203ac52d1426dbef184a7d89a9069eb7c21265f82395b1d084a24f",
    "cpp": "1035707d09ba27feb91eba7176248d79dab8fea0b6e95a79c8aa85b0051c0cfb",
    "helper": "532ac85c06582cfdf6dc63fe549da4de7517170736c504abbf865ee98ce7ef62",
    "screen": "5b5b72812f86cfa17c518939f060c6c375d4e249d699b10a177aa8d115b11fee",
}
EXPECTED_SOURCES = {
    "English": {"path": "data/reference_texts/kalevala_english_pg5186.txt",
                "sha256": "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017",
                "alphabet": "ABCDEFGHIKLMNOPQRSTUVWXYZ"},
    "Finnish": {"path": "data/reference_texts/kalevala_finnish_pg7000.txt",
                "sha256": "23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631",
                "alphabet": "ABCDEFGHIJKLMNOPQRSTUVÅÄÖ"},
}
PHASES = (0, 1, 2, 0, 1, 2, 0, 1)
LENGTHS = (115, 115, 114, 114, 114, 114, 114, 114)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(name: str):
    return json.loads((CAL / name).read_text(encoding="utf-8-sig"))


def load_screen():
    spec = importlib.util.spec_from_file_location("independent_aki_ops_for_audit", SCREEN)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load pinned independent operation source")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def verify_start():
    start = json.loads((HERE / "STARTED.json").read_text(encoding="utf-8-sig"))
    if start.get("schema") != "aki-native-saved-review-started-v1" or start.get("status") != "STARTED":
        raise RuntimeError("review STARTED receipt mismatch")
    if start.get("audit_source_sha256") != sha(Path(__file__)):
        raise RuntimeError("audit source hash mismatch")
    for name, path in (("runner", RUNNER), ("cpp", CPP), ("helper", HELPER), ("screen", SCREEN)):
        if start.get("sources", {}).get(name) != EXPECTED[name] or sha(path) != EXPECTED[name]:
            raise RuntimeError(f"pinned {name} source mismatch")
    if start.get("expected_source_menu") != EXPECTED_SOURCES:
        raise RuntimeError("public source menu changed")
    if (HERE / "result.json").exists() or (HERE / "COMPLETION.json").exists():
        raise RuntimeError("review output must be fresh")
    return start


def replay_plant(plant: dict, source_name: str, screen) -> dict:
    spec = EXPECTED_SOURCES[source_name]
    if plant.get("source") != spec:
        raise AssertionError(f"{source_name}: saved source identity mismatch")
    windows = plant["windows"]
    if windows["target_chars"] != 914 or windows["target_end"] - windows["target_start"] != 914:
        raise AssertionError(f"{source_name}: target window is not 914 chars")
    if windows["target_end"] != windows["normalized_length"] or windows["training_end"] > windows["target_start"]:
        raise AssertionError(f"{source_name}: training/target windows overlap or target is not suffix")
    if tuple(plant["phases"]) != PHASES:
        raise AssertionError(f"{source_name}: frozen phases mismatch")
    key = tuple(plant["key"])
    if len(key) != 25 or len(set(key)) != 25 or set(key) != set(spec["alphabet"]):
        raise AssertionError(f"{source_name}: planted key is not a 25-symbol permutation")
    plaintext, tapes, values = plant["plaintext"], plant["tapes"], plant["values"]
    if len(plaintext) != 8 or len(tapes) != 8 or len(values) != 8:
        raise AssertionError(f"{source_name}: expected eight bodies")
    replayed = []
    total = 0
    for b, (plain, tape, nums) in enumerate(zip(plaintext, tapes, values)):
        if not (len(plain) == len(tape) == len(nums) == LENGTHS[b]):
            raise AssertionError(f"{source_name}: body {b} has wrong aligned length")
        state = tuple(range(25))
        emitted = []
        for i, n in enumerate(nums):
            if type(n) is not int or not 0 <= n < 125:
                raise AssertionError(f"{source_name}: trigram value out of full-domain bounds")
            for orientation in (n // 25, (n // 5) % 5, n % 5):
                state = screen.operation(state, orientation)
            emitted.append(state[18 if (i + PHASES[b]) % 3 == 1 else 2])
        emitted = tuple(emitted)
        if emitted != tuple(tape):
            raise AssertionError(f"{source_name}: independent operation replay differs from saved tape")
        decoded = "".join(key[label] for label in emitted)
        if decoded != plain:
            raise AssertionError(f"{source_name}: planted key does not reproduce saved source window")
        replayed.append({"body_index": b, "events": len(emitted), "observed_labels": len(set(emitted)),
                         "independent_tape_replay": True, "plaintext_match": True})
        total += len(emitted)
    if total != 914:
        raise AssertionError(f"{source_name}: total events mismatch")
    observed_all = sorted({label for body in tapes for label in body})
    return {"source": source_name, "events": total, "body_lengths": list(map(len, tapes)),
            "fit_bodies": 6, "heldout_bodies": 2, "fit_labels": len({x for b in tapes[:6] for x in b}),
            "all_body_observed_labels": len(observed_all), "unobserved_reset_labels": 25 - len(observed_all),
            "windows_disjoint": windows["training_end"] <= windows["target_start"],
            "window_metadata": windows, "body_replays": replayed,
            "planted_key": list(key), "observed_labels": observed_all}


def verify_result(name: str, plant: dict, plant_summary: dict, alphabet: str, helper) -> dict:
    result = load_json(name)
    if result.get("status") != "COMPLETE":
        raise AssertionError(f"{name}: native process not complete")
    nums = result.get("key")
    if not isinstance(nums, list) or len(nums) != 25 or sorted(nums) != list(range(25)):
        raise AssertionError(f"{name}: native key is not a 25-symbol permutation")
    recovered = tuple(alphabet[i] for i in nums)
    truth = tuple(plant["key"])
    tapes = [tuple(x) for x in plant["tapes"]]
    plaintext = plant["plaintext"]
    seen_fit = {x for row in tapes[:6] for x in row}
    seen_all = {x for row in tapes for x in row}
    fit_accuracy = sum(recovered[x] == truth[x] for x in seen_fit) / len(seen_fit)
    all_accuracy = sum(recovered[x] == truth[x] for x in seen_all) / len(seen_all)
    exact_used = all(recovered[x] == truth[x] for x in seen_all)
    held_decoded = ["".join(recovered[x] for x in row) for row in tapes[6:]]
    held_exact = sum(a == b for a, b in zip(held_decoded, plaintext[6:]))
    held_correct = sum(a == b for x, y in zip(held_decoded, plaintext[6:]) for a, b in zip(x, y))
    held_total = sum(map(len, plaintext[6:]))
    got = result.get("metrics", {})
    checks = {
        "exact_all_observed_key": exact_used,
        "fit_observed_label_accuracy": fit_accuracy,
        "all_observed_key_accuracy": all_accuracy,
        "heldout_character_accuracy": held_correct / held_total,
        "heldout_exact_bodies": held_exact,
        "heldout_characters_correct": held_correct,
        "heldout_characters_total": held_total,
    }
    for field, value in checks.items():
        if isinstance(value, float):
            if field not in got or abs(float(got[field]) - value) > 1e-12:
                raise AssertionError(f"{name}: saved metric {field} differs from independent recomputation")
        elif got.get(field) != value:
            raise AssertionError(f"{name}: saved metric {field} differs from independent recomputation")
    # The wrapper saved an independent helper-side full objective recomputation.
    # This audit cannot repeat that score without the exact dense model weights.
    score_check = (isinstance(result.get("score"), (int, float)) and
                   isinstance(result.get("score_independently_recomputed"), (int, float)) and
                   abs(result["score"] - result["score_independently_recomputed"]) < 1e-6)
    if not score_check:
        raise AssertionError(f"{name}: runner's stored score cross-check failed")
    return {"artifact": name, "status": result["status"], "elapsed_seconds": result.get("elapsed_seconds"),
            "native_key_indices": nums, "independently_recovered_key": list(recovered),
            "independent_metrics": checks, "saved_metric_match": True,
            "score_equals_runner_helper_recompute": score_check,
            "score_limit": "Auditor did not independently reconstruct dense weights from corpora; equality is the saved runner/helper full-score cross-check, not an independent language-model rebuild."}


def main():
    verify_start()
    runner_text = RUNNER.read_text(encoding="utf-8-sig")
    cpp_text = CPP.read_text(encoding="utf-8-sig")
    if "wire = native_input(training, alphabet, model, tapes[:6], seed)" not in runner_text:
        raise AssertionError("runner does not pass exactly the first six tapes")
    if "'heldout_sent_to_solver': False" not in runner_text:
        raise AssertionError("runner lacks explicit heldout isolation receipt")
    if "if (!(std::cin>>body_count)) throw std::runtime_error(\"missing body count\")" not in cpp_text:
        raise AssertionError("native body_count extraction guard missing")
    if "if (!(std::cin>>n)) throw std::runtime_error(\"missing body length\")" not in cpp_text:
        raise AssertionError("native body length extraction guard missing")
    source_arts = {name: sha(path) for name, path in (("runner", RUNNER), ("cpp", CPP), ("helper", HELPER), ("screen", SCREEN))}
    root_started = load_json("STARTED.json")
    if root_started.get("actual_input_access") is not False or root_started.get("sources") != EXPECTED_SOURCES:
        raise AssertionError("native calibration protocol scope or source menu mismatch")
    if root_started.get("restarts") != 16 or root_started.get("proposals") != 100000:
        raise AssertionError("native search budget differs from frozen protocol")
    screen = load_screen()
    plants = {}
    plant_summaries = {}
    for lang in ("English", "Finnish"):
        plant = load_json(f"{lang}_plant.json")
        plants[lang] = plant
        plant_summaries[lang] = replay_plant(plant, lang, screen)
    runs = {}
    for lang, alphabet in (("English", EXPECTED_SOURCES["English"]["alphabet"]),
                           ("Finnish", EXPECTED_SOURCES["Finnish"]["alphabet"])):
        positive_started = load_json(f"{lang}_positive_STARTED.json")
        shuffle_started = load_json(f"{lang}_shuffle_STARTED.json")
        if positive_started.get("fit_bodies") != 6 or positive_started.get("heldout_sent_to_solver") is not False:
            raise AssertionError(f"{lang}: positive fit/heldout solver boundary mismatch")
        if shuffle_started.get("fit_bodies") != 6 or shuffle_started.get("heldout_sent_to_solver") is not False:
            raise AssertionError(f"{lang}: shuffle fit/heldout solver boundary mismatch")
        positive = verify_result(f"{lang}_positive_result.json", plants[lang], plant_summaries[lang], alphabet, None)
        shuffled = load_json(f"{lang}_shuffle_result.json")
        if shuffled.get("status") != "COMPLETE":
            raise AssertionError(f"{lang}: count-shuffle solver run incomplete")
        runs[lang] = {"positive": positive,
                      "shuffle": {"status": shuffled["status"], "elapsed_seconds": shuffled.get("elapsed_seconds"),
                                  "score_equals_runner_helper_recompute": abs(shuffled["score"] - shuffled["score_independently_recomputed"]) < 1e-6}}
    result = {
        "schema": "aki-native-language-saved-review-v1", "status": "PASS",
        "scope": {"saved_synthetic_public_artifacts_only": True, "public_text_reread": False,
                  "Eye_input_read": False, "ninth_accessed": False, "raw_or_private_read": False},
        "preflight_disclosure": "Before this review STARTED was written, artifact directory names, frozen runner/C++ source, and the native STARTED metadata were inspected to establish audit paths/schema. No plant JSON, positive/shuffle result JSON, public text, or Eye input was opened before STARTED.",
        "source_hashes": source_arts,
        "core_input_guards": {"body_count_checked": True, "body_length_checked": True},
        "fit_heldout_isolation": {"runner_passes_tapes_slice_0_6": True, "native_input_has_only_fitting_bodies": True,
                                  "per_run_receipts_mark_heldout_not_sent": True},
        "plants": plant_summaries,
        "solver_runs": runs,
        "fullscore_limit": "Native score equals the runner's independently recomputed helper score. This auditor did not reread public corpora or have the dense model weights, so did not independently rebuild the model/full score.",
        "interpretation": "Synthetic/public-text capability calibration only. It does not test any Eye input or validate the Aki model against actual text."
    }
    with (HERE / "result.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(result, out, indent=2, ensure_ascii=False)
        out.write("\n")
    completion = {"schema": "aki-native-language-saved-review-completion-v1", "status": "COMPLETED",
                  "started_sha256": sha(HERE / "STARTED.json"), "audit_sha256": sha(Path(__file__)),
                  "result_sha256": sha(HERE / "result.json")}
    with (HERE / "COMPLETION.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(completion, out, indent=2)
        out.write("\n")
    print(json.dumps({"status": result["status"], "languages": {k: v["positive"]["independent_metrics"] for k,v in runs.items()}}, sort_keys=True))


if __name__ == "__main__":
    main()
