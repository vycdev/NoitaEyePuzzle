"""Rebuild the investigation offline from archived inputs, then validate it."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys

from corpus import ROOT

REBUILT_FILES = [
    "data/derived/messages.json", "data/derived/ninji_render_function.c",
    "data/derived/source_audit.json", "data/derived/trigrams.csv",
    "results/cipher_models.json", "results/construction.json", "results/direction_paths.csv",
    "results/eye_coordinates.csv", "results/spatial.json", "results/structure.json",
    "results/toy_deck_model.json", "results/transitions.csv", "results/wheel_constraints.json",
    "results/headers.json", "results/nonlinear_feedback.json",
    "results/feedback_followup.json", "results/deck_orbit_bound.json",
    "results/holdswap_search.json",
    "results/homophone_probe.json",
    "results/holdswap_verify.json",
    "results/reverse_pair_probe.json",
    "results/affine_gak.json",
    "results/cycle82_probe.json",
    "results/affine_action_probe.json", "results/affine_action_verify.json",
    "results/general_orbit_probe.json",
    "results/rotation_shuffle_probe.json",
    "results/affine_coordinate_search.json", "results/affine_algebra_probe.json",
    "results/triangular_decoder_probe.json",
    "results/adjacent_rotation_search.json",
    "results/collision_period_probe.json", "results/projective_coordinate_probe.json",
    "results/predecessor_anchor_probe.json",
    "results/shifted_holdswap_probe.json", "results/adjacent_codebook_probe.json",
    "results/adjacent_rotation_bv.json",
    "results/header_phase_holdswap.json", "results/prefix_reverse_decoder.json",
    "results/prefix_history_probe.json", "results/adjacent_return_domains.json",
    "results/prefix_right_probe.json", "results/adjacent_lazy_decoder.json",
    "results/prefix_right_returns.json", "results/adjacent_lazy_lookahead.json",
    "results/lumikki_alignment_probe.json",
    "results/adjacent_nogood_support.json",
    "results/adjacent_nogood_search.json",
    "results/wheel_piecewise_probe.json", "results/collision_sparse_trio_probe.json",
    "results/adjacent_prefix_state.json",
    "results/adjacent_hit_budget.json", "results/adjacent_second_anchor.json",
    "results/whole_finnish_source_probe.json",
    "results/adjacent_normalization_bound.json",
]
OPTIONAL_AUDITS = ["results/game_assets.json", "results/noita_eye_initializer.asm",
                   "results/native_initializer_emulation.json", "results/mechanism_probe.json",
                   "results/holdswap_solver_attempt.json", "results/reverse_pair_solver.json",
                   "results/affine_action_solver.json", "results/affine_coordinate_solver.json",
                   "results/adjacent_rotation_solver.json", "results/projective_coordinate_third.json",
                   "results/adjacent_rotation_bv_solver.json", "results/adjacent_backend_benchmark.json",
                   "results/adjacent_order_search.json", "results/prefix_reverse_solver.json",
                   "results/adjacent_lazy_attempts.json", "results/lore_crib_probe.json",
                   "results/lore_all_text_probe.json", "results/adjacent_lazy_lookahead_attempts.json",
                   "results/adjacent_nogood_support_attempts.json",
                   "results/adjacent_nogood_search_attempts.json",
                   "results/adjacent_lazy_native_attempts.json",
                   "results/adjacent_prefix_state_attempts.json",
                   "results/adjacent_hit_budget_attempts.json",
                   "results/adjacent_second_anchor_attempts.json",
                   "results/adjacent_native_long_recipe.json",
                   "results/adjacent_native_long_attempts.json",
                   "results/adjacent_local_gram_attempt.json",
                   "results/adjacent_local_family_attempt.json",
                   "results/adjacent_partial_crib_attempts.json",
                   "results/adjacent_prefix_capacity_attempts.json",
                   "results/adjacent_paired_return_attempt.json",
                   "results/adjacent_guarded_return_attempt.json",
                   "results/adjacent_guarded_pair_attempt.json",
                   "results/adjacent_seeded_frontier_attempts.json",
                   "results/adjacent_global_seeded_attempts.json",
                   "results/adjacent_hybrid_rank_attempt.json",
                   "results/adjacent_language_attempt.json",
                   "results/adjacent_language_block_attempt.json",
                   "results/adjacent_language_bestfirst_attempt.json",
                   "results/adjacent_language_suffix_kernel_attempt.json",
                   "results/adjacent_language_suffix_bestfirst_attempt.json",
                   "results/adjacent_language_suffix_fullsize_attempt.json",
                   "results/adjacent_language_pair_boolean_attempt.json",
                   "results/adjacent_language_pair_boolean_table.bin",
                   "results/adjacent_language_pair_suffix_attempt.json",
                   "data/generated/adjacent_actual_weighted_checkpoint_archive.json",
                   "data/generated/adjacent_actual_eye_pair_boolean_table.bin",
                   "data/generated/adjacent_weighted_anchor_recovery_checkpoint_archive.json",
                   "results/adjacent_weighted_anchor_recovery_attempt.json",
                   "results/rotation_shuffle_aba_certificate.json",
                   "data/generated/modular_shuffle_edge_checkpoint_archive.json",
                   "results/modular_shuffle_edge_certificate.json",
                   "data/generated/modular_shuffle_m50_full_key_checkpoint_archive.json",
                   "results/modular_shuffle_m50_full_key_certificate.json"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="smoke run; replaces full statistical results with lower-resolution ones")
    args = parser.parse_args()
    commands = [["scripts/corpus.py"], ["scripts/spatial.py"], ["scripts/structure.py"],
                ["scripts/cipher_models.py"], ["scripts/wheel_constraints.py"], ["scripts/deck_model.py"],
                ["scripts/construction.py"],
                ["scripts/headers.py"], ["scripts/nonlinear_feedback.py"],
                ["scripts/feedback_followup.py"], ["scripts/deck_orbit_bound.py"],
                ["scripts/holdswap_search.py", "--mode", "certificates", "--skip-marker", "--max-symbols", "26"],
                ["scripts/holdswap_verify.py"],
                ["scripts/homophone_probe.py"],
                ["scripts/reverse_pair_probe.py"],
                ["scripts/affine_gak.py"],
                ["scripts/cycle82_probe.py"],
                ["scripts/affine_action_probe.py"], ["scripts/affine_action_verify.py"],
                ["scripts/general_orbit_probe.py"],
                ["scripts/rotation_shuffle_probe.py"],
                ["scripts/affine_coordinate_search.py"], ["scripts/affine_algebra_probe.py"],
                ["scripts/triangular_decoder_probe.py"],
                ["scripts/adjacent_rotation_search.py"],
                ["scripts/collision_period_probe.py"], ["scripts/projective_coordinate_probe.py"],
                ["scripts/predecessor_anchor_probe.py"],
                ["scripts/shifted_holdswap_probe.py"], ["scripts/adjacent_codebook_probe.py"],
                ["scripts/adjacent_rotation_bv.py"],
                ["scripts/adjacent_backend_benchmark.py", "--replay-result", "results/adjacent_backend_benchmark.json"],
                ["scripts/header_phase_holdswap.py"], ["scripts/prefix_reverse_decoder.py"],
                ["scripts/prefix_reverse_decoder.py", "--replay-solver", "results/prefix_reverse_solver.json"],
                ["scripts/prefix_history_probe.py"], ["scripts/adjacent_return_domains.py"],
                ["scripts/prefix_right_probe.py"], ["scripts/adjacent_lazy_decoder.py"],
                ["scripts/adjacent_lazy_decoder.py", "--replay-result", "results/adjacent_lazy_attempts.json"],
                ["scripts/prefix_right_returns.py"], ["scripts/adjacent_lazy_lookahead.py"],
                ["scripts/adjacent_lazy_lookahead.py", "--replay-result", "results/adjacent_lazy_lookahead_attempts.json"],
                ["scripts/lumikki_alignment_probe.py"],
                ["scripts/adjacent_nogood_support.py"],
                ["scripts/adjacent_nogood_support.py", "--mode", "replay", "--input", "results/adjacent_nogood_support_attempts.json"],
                ["scripts/adjacent_nogood_search.py"],
                ["scripts/adjacent_nogood_search.py", "--replay-result", "results/adjacent_nogood_search_attempts.json"],
                ["scripts/wheel_piecewise_probe.py"], ["scripts/collision_sparse_trio_probe.py"],
                ["scripts/adjacent_prefix_state.py"], ["scripts/adjacent_lazy_native.py"],
                ["scripts/adjacent_prefix_search.py"],
                ["scripts/adjacent_hit_budget.py"],
                ["scripts/adjacent_hit_budget.py", "--replay-result", "results/adjacent_hit_budget_attempts.json"],
                ["scripts/adjacent_second_anchor.py"],
                ["scripts/adjacent_second_anchor.py", "--replay-result", "results/adjacent_second_anchor_attempts.json"],
                ["scripts/whole_finnish_source_probe.py"],
                ["scripts/adjacent_native_long.py"],
                ["scripts/adjacent_local_gram_probe.py"],
                ["scripts/adjacent_local_family_probe.py"],
                ["scripts/adjacent_normalization_bound.py"],
                ["scripts/adjacent_partial_crib_archive.py"],
                ["scripts/adjacent_prefix_capacity_archive.py"],
                ["scripts/adjacent_paired_return_archive.py"],
                ["scripts/adjacent_guarded_return_archive.py"],
                ["scripts/adjacent_guarded_pair_archive.py"],
                ["scripts/adjacent_seeded_frontier_archive.py"],
                ["scripts/adjacent_global_seeded_archive.py"],
                ["scripts/adjacent_hybrid_rank_archive.py"],
                ["scripts/adjacent_language_archive.py"],
                ["scripts/adjacent_language_block_archive.py"],
                ["scripts/adjacent_language_bestfirst_archive.py"],
                ["scripts/adjacent_language_suffix_kernel_archive.py"],
                ["scripts/adjacent_language_suffix_bestfirst_archive.py"],
                ["scripts/adjacent_language_suffix_fullsize_archive.py"],
                ["scripts/adjacent_language_pair_boolean_archive.py"],
                ["scripts/adjacent_language_pair_suffix_archive.py"],
                ["scripts/adjacent_actual_weighted_checkpoint_archive.py"],
                ["scripts/adjacent_weighted_anchor_recovery_checkpoint_archive.py"],
                ["-m", "unittest", "discover", "-s", "tests", "-v"]]
    if args.quick:
        commands[2] += ["--trials", "100", "--spatial-trials", "10", "--isomorph-trials", "10"]
        commands[6] += ["--trials", "100"]
    for command in commands:
        print("Running: " + " ".join([sys.executable, *command]), flush=True)
        subprocess.run([sys.executable, "-X", "utf8", *command], cwd=ROOT, check=True)
    hashes = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in REBUILT_FILES}
    optional = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                for name in OPTIONAL_AUDITS if (ROOT / name).is_file()}
    reproduction = {"python": platform.python_version(), "quick": args.quick,
                    "commands": commands, "output_sha256": hashes,
                    "archived_optional_audit_sha256": optional,
                    "optional_audit_scope": "Audits excluded from the default rebuild; regeneration requirements are documented per artifact. Offline verification checks their archived bytes only."}
    (ROOT / "results/reproduction.json").write_text(json.dumps(reproduction, indent=2) + "\n", "utf-8", newline="\n")
    print("All experiments and verification passed.")


if __name__ == "__main__":
    main()
