"""Recheck retained W4 practice keys and summarize the resource receipts."""

from ft1578_runtime import GIB, pin, read, verify, write
from lw1780_layout import physical
from ws1846_inputs import CONTROL, FINNISH, MISSES, OUT, REPLAY, SHUFFLE, WORK, checkpoint, load
from ws1846_search import BUDGET_CPU, distance


def measure(tag, packet, guess, decisions, grades, known, answer=None):
    choice, grade = decisions[tag], grades[tag]
    timing, raw = choice["timing"], choice.get("result", {})
    if timing:
        assert timing["reaped"] and timing["cpu_seconds"] <= BUDGET_CPU
        assert timing["peak_sampled_threads"] <= 1
        verify(choice["log"])
    if grade["verified_key"]:
        key = load(grade["witness"])
        assert physical(packet, key, frozen_law=False) == REPLAY
        assert distance(guess["T"], key["T"]) == raw["distance"]
        assert choice["candidate"] and load(choice["candidate"])["key"] == key
        if answer:
            correct = sum(x == y for a, b in zip(answer["plaintext"], key["plaintext"], strict=True)
                          for x, y in zip(a, b, strict=True))
            assert grade["correct"] == correct
    else:
        assert not choice["candidate"] and not grade["qualifies"]
    return dict(case=tag, known=known, verdict=grade["status"], correct=grade.get("correct"),
                cpu_seconds=round(timing["cpu_seconds"], 3) if timing else None,
                peak_rss_bytes=timing["peak_rss_bytes"] if timing else None,
                entry_indicators=raw.get("variable_entries"),
                forced_changes=raw.get("forced_entries"),
                rounds_started=len(raw.get("rounds", [])),
                rounds_finished=sum(r["status"] != "RUNNING" for r in raw.get("rounds", [])),
                maximum_proved_radius=raw.get("maximum_proved_radius"),
                current_radius=raw.get("active_radius"), global_unsat=raw.get("global_unsat", False),
                prefix_models=raw.get("reader", {}).get("candidate_keys"),
                sat_conflicts=raw.get("reader", {}).get("sat", {}).get("conflicts"),
                distance_to_proposal=grade.get("distance_to_proposal"),
                planted_move_entry_distance=grade.get("planted_move_entry_distance"),
                verified_key=grade["verified_key"])


def audit():
    precheck = read(OUT / "STAGE0.json")["inputs"]
    protocol = read(OUT / "PROTOCOL.json")
    for spec in [*protocol["source"], *protocol["assets"].values(), *protocol["controls"].values()]:
        verify(spec)
    stage1 = read(OUT / "STAGE1.json")
    perturbed = read(OUT / "STAGE1_PERTURB.json")
    panel = read(OUT / "STAGE2.json")
    decisions = load(panel["decision_receipt"])["cases"]
    pilot = []
    for tag in (*MISSES, FINNISH, SHUFFLE):
        case = precheck[tag]
        answer = load(case["answer"]) if "answer" in case else None
        pilot.append(measure(tag, load(case["packet"]), load(case["guess"]), decisions,
                             panel["grades"], case["known"], answer))
    full, mutated = precheck[CONTROL], perturbed["input"]
    full_packet, truth = load(stage1["input_full_control"]), load(full["answer"])
    null = precheck[SHUFFLE]
    controls = [
        measure(CONTROL, full_packet, load(full["guess"]), stage1["decisions"],
                stage1["grades"], 1027, truth),
        measure(CONTROL + "-perturbed", full_packet, load(mutated["guess"]), perturbed["decisions"],
                perturbed["grades"], 1027, truth),
        measure(SHUFFLE, load(null["packet"]), load(null["guess"]), stage1["decisions"],
                stage1["grades"], 720),
    ]
    key_count = sum(row["verified_key"] for row in controls + pilot)
    checkpoint("AUDIT", status="PASSED", control_cases=controls, pilot_cases=pilot,
               independently_replayed_keys=key_count, messages_replayed=9 * key_count)
    write(OUT / "TRACKED_ROWS.json", dict(
        step=1846, date="2026-11-26", tier=1, solver="Exact directed move-entry bounds",
        model="83-card W4 with supplied reader sites and a common unknown reset",
        budget_cpu_seconds=BUDGET_CPU, nominal_search_slice_cpu_seconds=1100,
        known_letters=sorted({row["known"] for row in pilot}), pilot_verdict=panel["status"],
        qualified_english=panel["qualifying_english"], cases=pilot,
        report="notes/W4SEARCH_20261126.md"))
    files = sorted(path for path in WORK.rglob("*") if path.is_file())
    total = sum(path.stat().st_size for path in files)
    if total <= GIB:
        checkpoint("RETENTION", status="KEPT", scratch_bytes=total, scratch_files=len(files),
                   scratch_over_1_gib=False, removed_bytes=0,
                   kept="Step-owned runnable assets, requests, native root, logs and decisions. "
                        "Compact verified keys and frozen controls are tracked.")
    else:
        checkpoint("RETENTION", status="CLEANUP_AFTER_PUBLICATION", scratch_bytes=total,
                   scratch_files=len(files), scratch_over_1_gib=True,
                   manifest=[pin(path) for path in files if path.stat().st_size >= 1 << 20])


if __name__ == "__main__":
    audit()
