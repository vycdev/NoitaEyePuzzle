"""Summarize the staged synthetic decision and inventory retained generated files."""
from ft1578_runtime import pin, read, write
from sf2097_run import OUT, WORK, checkpoint

NEXT_BASELINE = ("Test which cross-space card constraints let the true-size reader recover off-16 "
                 "practice sheets from 30 opening cells.")
NEXT_PROFILE = ("Use the planted physical keys to diagnose the 30-cell reader's false true-size "
                "refutation on the affected practice sheets.")
NEXT_PORTFOLIO = ("Run 1,800-CPU-second true-size baselines on the practice sheets that "
                  "failed the portfolio to measure how the reader fares without size competition.")
NEXT_CONTROL = "Audit the legal key on the failed matched control before designing another pilot."
NEXT_SEALED = "Run the sealed P31 practice gate with its committed budgets and controls."
NEXT_READY = "Freeze and seal P31 with the successful practice portfolio and its matched controls."
CLOSED = "GATED"


def downstream(base):
    profile = read(OUT / "STAGE1.json")
    if profile is None:
        reason = ("Both known-size baseline searches failed." if base["status"] == "STOP"
                  else "The known-size baseline did not complete within the awake budget.")
        profile = checkpoint("STAGE1", status=CLOSED, reason=reason, exact={}, range_runs={}, cpu_s=0,
                             true_refuted=None, median_surviving=None, wrong_bank_refuted=None)
    pilot = read(OUT / "STAGE2.json")
    if pilot is None:
        pilot = checkpoint("STAGE2", status=CLOSED, reason=f"Stage 1 status was {profile['status']}.",
                           reads=0, planned=4, true={}, controls={}, cpu_s=0, new_cpu_s=0)
    gate = read(OUT / "P31.json")
    if gate is None:
        gate = checkpoint("P31", status=CLOSED, reason=f"Stage 2 status was {pilot['status']}.",
                          sealed=0, controls_sealed=0, ran=False)
    return profile, pilot, gate


def metrics():
    base = read(OUT / "BASELINE.json")
    replay = read(OUT / "STAGE0_REPLAY.json")
    oracle = read(OUT / "ORACLE.json")
    profile, pilot, gate = downstream(base)
    worker_cpu = replay["row"]["cpu_s"] + base["cpu_s"] + profile["cpu_s"] + pilot["new_cpu_s"]
    worker_cpu += gate.get("cpu_s", 0)
    retained = [pin(path) for path in sorted(WORK.rglob("*")) if path.is_file()]
    write(OUT / "RETAINED.json", dict(bytes=sum(row["bytes"] for row in retained), files=retained,
                                    retained_reasons="Frozen builds, synthetic inputs, search and replay receipts, "
                                                     "and sealed gate data when applicable.",
                                    removed=[]))
    case_results = " and ".join(f"{row['sheet']} size {row['planted_width']} {row['status'].lower()}"
                                for row in base["cases"])
    baseline = f"True-size baseline {base['reads']}/2 reads ({case_results})."
    observed = baseline
    if profile["status"] != CLOSED:
        observed += (f" The short screen proved {profile['true_refuted']} true sizes keyless."
                     f" Median surviving sizes {profile['median_surviving']}. Range filter "
                     f"refuted {profile['wrong_bank_refuted']}/{len(profile['range_runs'])} recorded-bank cribs.")
    if pilot["status"] != CLOSED:
        exact = sum(row.get("correct") == 1027 for row in pilot["true"].values())
        observed += (f" Portfolio {pilot['reads']}/4 reads, {exact} exact, "
                     f"{len(pilot['true'])} sheets attempted.")
        c = pilot["controls"]
        observed += f" Matched controls attempted {len(c)}/3 with {sum(bool(row.get('key')) for row in c.values())} keys."
    observed += f" P31 {gate['status'].lower().replace('_', ' ')}."
    next_task = (NEXT_BASELINE if base["status"] != "PASS" else
                 NEXT_PROFILE if profile.get("true_refuted") else
                 NEXT_CONTROL if any(row.get("inadmissible_key") for row in pilot["controls"].values()) else
                 NEXT_PORTFOLIO if pilot["status"] != "PASS" else
                 NEXT_SEALED if gate["sealed"] and not gate["ran"] else NEXT_READY)
    budget = (f"1,800 CPU s per baseline case, 30 per size screen, 2,400 per portfolio sheet, "
              f"one worker, {worker_cpu:,.2f} worker CPU s consumed.")
    write(OUT / "TRACKED_ROW.json", dict(date="2026-11-29", step=2097, reader="js2005-v1 and sp2097-v1",
                                       setting="8–16 moved cards withheld in the proposed portfolio",
                                       cells_per_body=30, result=observed, budget=budget,
                                       baseline_reads=base["reads"], baseline_attempts=base["attempted"],
                                       actual_eye_calls=0, eye_glyph_files_opened=0))
    if base["status"] == "STOP":
        daily = [
            "We tested whether a short opening can recover a practice message when the number of cards moved is unknown.",
            "The reader already let us supply that number, and the small-deck checks agreed with brute force.",
            "Even with the right number supplied, the reader recovered neither of the two practice sheets within its time budget.",
            "That result kept the wrong-size screen, the combined search, and the hidden-answer test closed.",
            "The original puzzle stayed untouched, and the next test should help the reader use more information from each space move.",
        ]
    else:
        controls_with_keys = sum(bool(row.get("key")) for row in pilot["controls"].values())
        control_sentence = ("The controls produced no key" if not controls_with_keys else
                            f"{controls_with_keys} of the control searches produced a key")
        daily = [
            "We tested whether short openings can recover practice messages when the number of moved cards is unknown.",
            f"The reader recovered {base['reads']} of two archived sheets when given the number of moved cards.",
            f"The short check left a median of {profile['median_surviving']:g} possible sizes on the practice sheets.",
            f"The longer search recovered {pilot['reads']} of four practice sheets, and {control_sentence.lower()}.",
            "The original puzzle stayed untouched, and the next test depends on these practice results.",
        ]
    checkpoint("CLOSEOUT", status=base["status"] if profile["status"] == CLOSED else pilot["status"],
               ledger_status="NOTHING at this budget" if pilot["status"] != "PASS" else "PRACTICE PASS",
               daily=daily, next=next_task,
               limits="Synthetic practice only. The two true-size baselines used archived English sheets. "
                      "The later panel used newly drawn practice sheets. Capped searches leave their keys unresolved.",
               revisit=("The frozen synthetic gate returns its four read and two control verdicts."
                        if pilot["status"] == "PASS" else
                        "A true-size ceiling on the misses or a stronger portfolio establishes enough "
                        "reading power for a fresh synthetic gate."),
               replay_cpu_s=replay["row"]["cpu_s"], baseline_cpu_s=base["cpu_s"],
               worker_cpu_s=worker_cpu, oracle_cpu_s=oracle["cpu_s"],
               total_measured_cpu_s=worker_cpu+oracle["cpu_s"],
               retained=pin(OUT / "RETAINED.json"), eye_glyph_files_opened=0, eye_solver_calls=0)


if __name__ == "__main__":
    metrics()
