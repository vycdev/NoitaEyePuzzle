"""Replay the 83-card controls and check whether the sealed panel fits."""

from pathlib import Path
import argparse
import resource
import time

from ft1578_runtime import GIB, ROOT, awake, environment, free_disk, pin, read, utc, verify, write


OUT = ROOT / "results/sealedhidden83_1721_20261124"
WORK = ROOT / "generated/sealedhidden83_1721"
PRIOR = ROOT / "results/hidden83_1720_20261124"
HARD_LIMIT = 4 * 3600
RESERVE = 30 * 60
WORKERS = 2
LANGUAGES = ("hidden-en", "hidden-fi")
PLANTS_PER_LANGUAGE = 2
SHUFFLES_PER_LANGUAGE = 1
READ_CAP = 1_500
SOURCE_SEED = 1721000000
KEY_SEED = 1721000083


def remaining():
    return read(OUT / "START.json")["start_awake"] + HARD_LIMIT - awake()


def checkpoint(label, **fields):
    row = dict(utc=utc(), remaining_awake_seconds=round(remaining(), 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row["status"], row["remaining_awake_seconds"], flush=True)
    return row


def check_roundtrip(packet, key):
    from nj1606_common import CUTS_960, check_packet, replay

    check_packet(packet, 83)
    supplied = tuple(sum(letter is not None for letter in body) for body in packet["crib"])
    assert supplied == CUTS_960
    result = replay(packet, key, "L1249")
    assert result == dict(messages=9, letters=1027, forward=True, decoded=True, reverse=True)
    return dict(**result, supplied=sum(supplied), hidden=result["letters"] - sum(supplied))


def stage0():
    assert remaining() > 0
    disk = free_disk()
    checkpoint("STAGE0_START", status="RUNNING", available_disk_bytes=disk, disk_floor_bytes=6 * GIB)
    before = time.process_time()
    from sc1409_replay_io import text_hash
    from sd1716_packets import GEOMETRY, SOURCES, plant

    fresh, key = plant("1721-precheck", SOURCES["hidden-en"], SOURCE_SEED, KEY_SEED, hidden=True)
    fresh_replay = check_roundtrip(fresh, key)
    packet_path = WORK / "sh1721_control.packet.json"
    key_path = WORK / "sh1721_control.key.json"
    write(packet_path, fresh)
    write(key_path, key)
    key_path.chmod(0o600)

    intake_path = PRIOR / "STAGE0.json"
    result_path = PRIOR / "STAGE3.json"
    packet_pin = verify(read(intake_path)["cases"]["hidden-en"]["packet"])
    archived = read(result_path)["cases"]["hidden-en"]
    witness_pin = verify(archived["witness"])
    witness = read(ROOT / witness_pin["path"])
    old_replay = check_roundtrip(read(ROOT / packet_pin["path"]), witness)
    assert archived["score"]["correct"] == 1027 and archived["score"]["residuals"] == []
    digest = text_hash(witness["plaintext"])
    assert digest == archived["score"]["text_sha256"]

    checkpoint("STAGE0", status="PASS", disk_available_bytes=disk,
               fresh=dict(**fresh_replay, packet=pin(packet_path), key=pin(key_path),
                          source=pin(SOURCES["hidden-en"]), framing=pin(GEOMETRY),
                          source_seed=SOURCE_SEED, source_seed_used=key["source_seed"], key_seed=KEY_SEED),
               archived_1720_english=dict(**old_replay, packet=packet_pin, witness=witness_pin,
                                          text_sha256=digest, intake=pin(intake_path), result=pin(result_path)),
               solver_children=0, controller_cpu_seconds=round(time.process_time() - before, 6),
               controller_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def stage1():
    assert remaining() > 0 and read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING")
    freeze_path = PRIOR / "FREEZE.json"
    freeze = read(freeze_path)
    assert freeze["cpu_cap_seconds"] == 420
    score_path = PRIOR / "STAGE2.json"
    cases = read(score_path)["cases"]
    totals = {}
    for language in LANGUAGES:
        starts = cases[language]["starts"]
        assert set(starts) == {str(i) for i in range(16)}
        assert all(row["status"] == "FINISHED" for row in starts.values())
        totals[language] = sum(row["cpu_seconds"] for row in starts.values())

    timing_paths = [PRIOR / f"{name}_TIMINGS.json" for name in ("STAGE1", "STAGE2_EN", "STAGE2_FI")]
    jobs = [row for path in timing_paths for row in read(path).values()]
    assert all(row["reaped"] and row["returncode"] == 0 for row in jobs)
    observed_cpu = sum(row["cpu_seconds"] for row in jobs)
    observed_awake = sum(row["awake_seconds"] for row in jobs)
    wall_per_cpu = observed_awake / observed_cpu
    cases_per_language = PLANTS_PER_LANGUAGE + SHUFFLES_PER_LANGUAGE
    proposal_cpu = sum(totals.values()) * cases_per_language
    read_cpu = READ_CAP * cases_per_language * len(LANGUAGES)
    proposals_awake = proposal_cpu / WORKERS * wall_per_cpu
    reads_awake = read_cpu / WORKERS
    total_awake = proposals_awake + reads_awake + RESERVE
    available = remaining()

    checkpoint("STAGE1_FORECAST", status="TIME_LIMIT" if total_awake > available else "FITS",
               available_at_admission_seconds=round(available, 3),
               additional_awake_seconds_needed=round(max(0, total_awake - available), 3),
               projected_proposals_awake_seconds=round(proposals_awake, 3),
               projected_reads_awake_seconds=round(reads_awake, 3),
               projected_panel_awake_seconds=round(proposals_awake + reads_awake, 3),
               reserve_awake_seconds=RESERVE, required_with_reserve_awake_seconds=round(total_awake, 3),
               ideal_two_worker_seconds_with_reserve=round((proposal_cpu + read_cpu) / WORKERS + RESERVE, 3),
               proposal_cpu_seconds=round(proposal_cpu, 6), read_budget_cpu_seconds=read_cpu,
               historical_proposal_cpu_seconds=totals,
               observed_workers=len(jobs), observed_cpu_seconds=round(observed_cpu, 6),
               observed_sum_of_worker_awake_seconds=round(observed_awake, 6),
               observed_proposal_awake_per_cpu=round(wall_per_cpu, 9),
               observed_peak_proposal_rss_bytes=max(row["peak_rss_bytes"] for row in jobs),
               method="Use both 16-start proposal totals from step 1720, count three cases per language, "
                      "divide by two and apply the measured proposal-worker awake-to-CPU ratio. Reserve the "
                      "full read allowance on all six blind cases at ideal two-worker throughput, as the "
                      "step 1716 forecast did. Draw, sealing and startup overhead is outside this estimate.",
               proposal_freeze=pin(freeze_path), historical_scores=pin(score_path),
               historical_timings=[pin(path) for path in timing_paths],
               planned_settings=dict(workers=WORKERS, plants_per_language=PLANTS_PER_LANGUAGE,
                                     shuffles_per_language=SHUFFLES_PER_LANGUAGE, supplied_letters=960,
                                     starts_per_case=16, proposal_cap_cpu_seconds=freeze["cpu_cap_seconds"],
                                     selection=freeze["selection_rule"], combined_read_cpu_seconds=READ_CAP,
                                     read_order=["exact row repair", "v2 glyph-path reranking", "exact row repair",
                                                 "1699 ranked search if still unresolved"],
                                     each_exact_repair_cap_cpu_seconds=360, hard_child_limit_bytes=5 * GIB,
                                     hard_ranked_child_limit_bytes=9 * GIB // 2,
                                     pass_rule="At least 3/4 plants at 98% or more correct letters, all residuals "
                                               "certified by a legal ciphertext-equivalent key, nine exact "
                                               "re-encryptions each and both full-budget shuffles silent."),
               freeze_pushed=False, sealed_packets_drawn=0, solver_children=0, decisions=0, grades=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-utc", default=utc())
    parser.add_argument("--start-awake", type=float, default=awake())
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    environment(WORK / "tmp")
    if (OUT / "START.json").exists():
        parser.error("the step already has a clock receipt")
    write(OUT / "START.json", dict(start_utc=args.start_utc, start_awake=args.start_awake,
                                  hard_awake_seconds=HARD_LIMIT, clock="macOS CLOCK_UPTIME_RAW"))
    try:
        stage0()
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", error=f"{type(error).__name__}: {error}", solver_children=0)
        raise
    stage1()


if __name__ == "__main__":
    main()
