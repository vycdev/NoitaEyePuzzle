"""Run the clock-gated unrestricted reader stage on synthetic packets only."""
from fm1577_common import GIB, awake, read, write
from fm1577_plants import shuffled
from fr1587_runtime import (INPUT, OUT, RESERVE, ROOT, WORK, Job, SoundnessAlarm, checkpoint,
                            disk, pin, remaining, run_jobs, setup)
from wr1580_plants import SHUFFLE_CUTS

FREE_CAP = 1800
NULL_SEED = 1587500


def main():
    setup()
    sweep = read(OUT / "STAGE1.json")
    if sweep["status"] != "SEALED":
        checkpoint("STAGE2", status="NOT_RUN", reason="Stage 1 did not close without an alarm.")
        return 0
    left = remaining()
    if left < 7200:
        checkpoint("STAGE2", status="NOT_RUN", reason="Fewer than two awake hours remained after stage 1.",
                   entry_remaining_seconds=left)
        return 0
    checkpoint("STAGE2_START", status="RUNNING", full_case_cap=FREE_CAP,
               free_arms=["fi0", "fi1", "shuffle-fi0", "en0 conditional on a Finnish certificate"],
               frozen_code=[pin(ROOT / "scripts" / f"fr1587_{name}.py")
                            for name in ("free", "runtime", "worker", "stage2")])
    disk()
    deadline = awake()+remaining()-RESERVE
    packet = WORK / "packets/free-toys.json"
    write(packet, dict(synthetic_toys=True))
    toy, = run_jobs([Job("free-toys", "TOYS", 180, packet)], deadline)
    checkpoint("FREE_TOYS", status=toy["status"], run=toy)
    if toy["status"] != "PASS":
        checkpoint("STAGE2", status="FREE_TOYS_FAILED", toys=toy["status"])
        return 1

    paths = {}
    for plant in ("fi0", "fi1", "en0"):
        source = read(INPUT / f"{plant}.json")
        assert "sites" not in source and not source["moves"] and not source["names"]
        paths[plant] = WORK / "packets" / f"free-{plant}.json"
        write(paths[plant], source | {"sites": None})
    fi0 = read(paths["fi0"])
    shuffled_cipher = shuffled(fi0["ciphertext"], SHUFFLE_CUTS, NULL_SEED)
    paths["shuffle-fi0"] = WORK / "packets/free-shuffle-fi0.json"
    write(paths["shuffle-fi0"], fi0 | {"ciphertext": shuffled_cipher})
    checkpoint("FREE_PACKETS", status="SEALED", packets={name: pin(path) for name, path in paths.items()},
               null_seed=NULL_SEED, null_cuts=SHUFFLE_CUTS,
               null_changes=sum(x != y for old, new in zip(fi0["ciphertext"], shuffled_cipher, strict=True)
                                for x, y in zip(old, new, strict=True)))

    load, = run_jobs([Job("free-fi0-load", "FREE-LOAD", 180, paths["fi0"])], deadline)
    checkpoint("FREE_LOAD", status=load["status"], run=load)
    if load["status"] == "MEMORY_CAP" or load["solver"].get("load_peak_rss_bytes", 0) > 5*GIB:
        checkpoint("STAGE2", status="FREE-MEMORY", load=load["status"],
                   reason="The per-child 4 GiB watchdog takes precedence over the 5 GiB load screen.")
        return 0
    if load["status"] != "LOADED":
        checkpoint("STAGE2", status="FREE_LOAD_FAILED", load=load["status"])
        return 1
    if load["solver"]["initial_cnf"]["clauses"] <= 2:
        checkpoint("STAGE2", status="SOUNDNESS_ALARM",
                   reason="The known-feasible FI0 packet contradicted the free-reader formula at build time.")
        return 2

    results = {}
    for plant in ("fi0", "fi1", "shuffle-fi0", "en0"):
        missing_finnish = plant == "en0" and not any(results[name]["status"] == "SAT"
                                                     for name in ("fi0", "fi1"))
        if missing_finnish:
            row = dict(status="NO_FINNISH_CERTIFICATE")
        else:
            cap = FREE_CAP
            if plant == "fi1":
                # Save a full null call before considering the optional EN0.
                target_deadline = deadline - FREE_CAP - 2
            else:
                target_deadline = deadline
            task = Job(f"free-{plant}", "FREE", cap, paths[plant])
            try:
                row, = run_jobs([task], target_deadline, shuffle=plant == "shuffle-fi0")
            except SoundnessAlarm as alarm:
                row = read(WORK / "runs" / (str(alarm)+".receipt.json"))
                checkpoint("STAGE2", status="SOUNDNESS_ALARM", results=results | {plant: row})
                return 2
        results[plant] = row
        checkpoint(f"FREE_{plant.upper().replace('-', '_')}", status=row["status"], run=row)
        if plant != "shuffle-fi0" and row["status"] in {"UNSAT", "UNSAT_ROOT"}:
            checkpoint("STAGE2", status="SOUNDNESS_ALARM", results=results,
                       reason=f"The known-feasible {plant.upper()} packet was declared impossible.")
            return 2

    plants = [results[name]["status"] for name in ("fi0", "fi1", "en0")]
    verdict = "FREEREAD-READS" if "SAT" in plants else "FREEREAD-CAPS"
    checkpoint("STAGE2", status=verdict, formula=load["solver"]["initial_cnf"],
               load_awake_seconds=load["awake_seconds"], load_peak_rss_bytes=load["peak_rss_bytes"],
               results=results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
