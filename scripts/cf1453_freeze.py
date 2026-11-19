"""Record the CLAUSEFRESH comparison before launching any timed solver."""
from importlib.metadata import version
from pathlib import Path
import sys

from cf1453_data import OUT, PLANTS, NULL, SHUFFLED, SHUFFLE_SEED, check
from cf1453_watch import checkpoint
from pf1451_pool import MINIMUM, SCRAMBLE_SEED, score_config
from sc1409_replay_io import pin, read


def main():
    stage0 = OUT / "STAGE0.json"
    check(read(stage0)["status"] == "PASS" and not (OUT / "FREEZE.json").exists(),
          "Pin audit must pass before a new freeze")
    implementation = [pin(Path("scripts") / f"cf1453_{name}.py") for name in (
        "data", "watch", "prepare", "run", "evaluate", "freeze",
    )]
    scoring = score_config()
    checkpoint("FREEZE", status="FROZEN_BEFORE_TIMED_SOLVING",
               stage0=pin(stage0), implementation=implementation,
               runtime=dict(python=sys.version.split()[0], ortools=version("ortools"),
                            python_sat=version("python-sat"), numpy=version("numpy")),
               scope="Opened synthetic practice only, zero fresh-gate credit.",
               framing=dict(law="L1249", cards=29, names_unknown=True, supplied_readers=True,
                            messages=9, known_letters=385, total_letters=1027),
               cases=dict(primary=["en1", "fi1"], union=PLANTS, controls=[NULL, SHUFFLED]),
               budgets=dict(awake_limit_seconds=12600, root_export_seconds=90, search_seconds=1800,
                            repair_seconds=1200, archive_seconds=14400, memory_watchdog_bytes=4 << 30,
                            disk_floor_bytes=6 << 30, workers=2, search_threads_per_child=1,
                            search_text_limit=400, repair_span_seconds=300, reserve_seconds=180,
                            short_control_search_seconds=720, short_control_repair_seconds=480,
                            grade_cap_seconds=240, optional_order=["en0_oracle", "fi0"]),
               stages={
                   "0": "Verify published bytes and opened packets, replay dev EN_c and dev en1, freeze and push.",
                   "1": "Independent parallel en1 and fi1 lanes, plain adaptive B/P then TAILENC. Observe each "
                        "search at 600 s or terminal if earlier; no cross-plant stop. Grade only after children exit.",
                   "2": "Archived FRESHGATE38 null and prefix-matched SHUFFLED, same parallel clause and "
                        "TAILENC pipeline. Run each at full budget when it fits; 720+480 s if short.",
                   "3": "Replay and deduplicate frozen retained witnesses, then grade per engine and union. "
                        "C1 uses R2 followed by guarded R0. Report both decision checks, lost passes and scrambles.",
                   "4": "With at least 50 min left, run en0 adaptive clause for at most 1200 s/one certificate. "
                        "Supply exactly the distinct nonstructural move rows used in the first message's 37-letter "
                        "prefix, including the move across the first hidden boundary. No names/hidden text supplied. "
                        "Exclude oracle certificates from all unions. Next, if at least 30 min and full 1800+1200 s "
                        "plus root/proof/closeout reserve fit, run fi0 and publish a separate updated coverage union.",
                   "5": "Record the opened practice row. Prepare an unsubmitted fresh-gate handoff only if "
                        "at least 3/4 pass with clean controls and no wrong return.",
               },
               solver=dict(search="1426 adaptive plain B/P, frozen seed and independent runtimes",
                           repair="Frozen 1451 TAILENC: best clause S leader, three lowest-R2 hidden messages, "
                                  "releases 16, 32 and whole, strict R2 improvement, same bigram weights and rank caps",
                           observations="Read the existing atomic snapshot. Report 29 times fully fixed unsupplied "
                                        "move rows as a lower bound, apart from any oracle-supplied rows."),
               selector=dict(fourgram_floor=scoring["floor"], r0_margin=scoring["r0_margin"],
                             worst_message_floor=scoring["thresholds"], top=20,
                             maximum_spread=20, minimum_correct=MINIMUM,
                             order="Clause first, repair second, archive third. Stable encounter ties.",
                             certification="Both legal keys replay all nine messages exactly. Grade all retained "
                                           "witnesses. Require all unavailable distinct digests outside the top 20."),
               controls=dict(shuffle_seed=SHUFFLE_SEED, scramble_seed=SCRAMBLE_SEED,
                             shuffled="Keep en1's ciphertext prefix and crib intact in each message and permute "
                                      "its hidden ciphertext multiset until different and without adjacent doubles.",
                             scrambled="1451 shared per-message hidden-text permutations, scoring only. "
                                       "Use retained full texts. Exclude metadata-only rows.",
                             success="No C1 return for either solver control or for any scoring scramble."))


if __name__ == "__main__":
    main()
