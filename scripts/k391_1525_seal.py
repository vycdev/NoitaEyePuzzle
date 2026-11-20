"""Finish sealing the already-published 391-letter Noita fresh plan."""
from pathlib import Path

import k391_1525_fresh as fresh
import k391_1525_run as experiment
from sc1409_replay_io import pin, read


def main():
    experiment.setup()
    fresh.verify_settings()
    assert not fresh.PACKETS.exists() and not fresh.CHECK.exists()
    for path in (fresh.PLAN, fresh.SOURCES, Path("scripts/k391_1525_fresh.py")):
        fresh.run.published(path)
    plan = read(fresh.PLAN)
    fresh.watch.checkpoint(
        "FRESH_SEAL_RESUME", status="RUNNING", plan=pin(fresh.PLAN),
        reason="The fresh plan was published. The verification of its Python file passed an absolute Git tree path.",
        correction="Verify the published paths relative to the repository root before continuing.",
        unchanged_published_plan=True, packets_generated_before_resume=False,
    )
    experiment.publish(("STAGE3_ERROR", "FRESH_SEAL_RESUME", "SOURCE_DIRECTORY_REPAIR"),
                       "Resume step 1525 fresh Noita sealing from the published plan",
                       (Path("scripts/k391_1525_seal.py"),))
    with fresh.previous.deadline(fresh.previous.remaining() - 15):
        packets, keys, _, attempts = fresh.build_packets(plan)
        sealed = fresh.watch.checkpoint(
            "FRESH_PACKETS", status="SEALED", plan=pin(fresh.PLAN), cases=packets,
            answer_sha256={tag: fresh.generator.digest(key) for tag, key in keys.items()}, null_attempts=attempts,
        )
        fresh.check_packets(sealed, plan)
        experiment.publish(("FRESH_PACKETS",), "Seal the step 1525 fresh 391-letter Noita inputs")
        del keys
        check = fresh.handoff_check()
        available = fresh.previous.remaining()
        if available >= fresh.MIN_REMAINING:
            fresh.execute()
            return
        fresh.watch.checkpoint("HANDOFF_CHECK", status="PASS", sealing_entrypoint=pin(Path(__file__).relative_to(Path.cwd())),
                               **check)
        fresh.watch.checkpoint(
            "STAGE3", status="SEALED_HANDOFF", remaining_at_decision=available,
            fresh_launch_threshold=fresh.MIN_REMAINING, fresh_solver_children=0,
            packets=pin(fresh.PACKETS), handoff=pin(fresh.CHECK), command=fresh.REPRODUCE,
        )
        experiment.publish(("HANDOFF_CHECK", "STAGE3"), "Hand off the sealed step 1525 Noita panel")


if __name__ == "__main__":
    main()
