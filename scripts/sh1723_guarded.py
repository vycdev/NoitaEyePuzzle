"""Continue the sealed reads using a pre-exec XNU physical-footprint limit."""

import signal

from ft1578_runtime import GIB, ROOT, awake, pin, read, verify, write
import sh1723_run as frozen

CORRECTION = frozen.OUT / "HARD_MEMORY_CORRECTION.json"
WIDTH = frozen.OUT / "READ_COMPATIBILITY.json"
FI_SHUFFLE = frozen.OUT / "DECISION_fi-shuffle.json"
FI_PHASES = frozen.SOLVER / "fi-shuffle.phases.json"


def install():
    correction_commit = frozen.published(CORRECTION)
    amendment = read(CORRECTION)
    assert frozen.published(WIDTH) == amendment["width_correction_commit"]
    for spec in (*amendment["code"], *amendment["assets"]):
        verify(spec)
    original_command, original_reading = frozen.command, frozen.reading
    original_worker = frozen.Worker

    def command(phase, cap, *args):
        argv = original_command(phase, cap, *args)
        argv[0] = str(frozen.ASSETS / "sh1723_footprint")
        argv[5] = str(ROOT / "scripts/sh1723_guarded_worker.py")
        return argv

    class Worker(original_worker):
        def __init__(self, stem, phase, cap, args):
            self.limit = 9 * GIB // 2 if phase == "engine" else 5 * GIB
            super().__init__(stem, phase, cap, args)

        def poll(self, stop=False):
            row = super().poll(stop)
            if row is None:
                return None
            expected = f"FOOTPRINT_ACTIVE {self.limit}\n"
            confirmed = expected in self.log.read_text()
            row.update(footprint_limit_bytes=self.limit, footprint_confirmed=confirmed)
            if row["status"] == "ERROR" and row["returncode"] == -signal.SIGKILL and confirmed:
                if 100 * row["peak_rss_bytes"] >= 95 * self.limit:
                    row.update(status="MEMORY_CAP", termination="SIGKILL near the confirmed XNU footprint limit")
            if row["status"] in {"FINISHED", "CPU_CAP", "MEMORY_CAP"} and not confirmed:
                row["status"] = "ERROR"
            return row

    def reading(session, pairs, cases):
        old = read(FI_SHUFFLE)
        if old.get("memory_correction_commit") != correction_commit:
            assert frozen.published(FI_SHUFFLE) == amendment["first_fi_shuffle_decision_commit"]
            if frozen.deadline(session) - frozen.CLOSEOUT - awake() < frozen.READ_CPU:
                frozen.checkpoint(f"STAGE3_S{session}", session, status="TIME_LIMIT",
                                  decisions_pushed=[], remaining=frozen.ORDER)
                return False
            trials = read(FI_PHASES)
            if "vm_overrun" not in trials:
                rejected = trials.pop("engine")
                assert rejected == old["trials"]["engine"]
                trials["vm_overrun"] = rejected | {"output": amendment["archived_snapshot"]}
                write(FI_PHASES, trials)
            tag = "fi-shuffle"
            result = frozen.read_case(tag, session, pairs[tag], cases[tag])
            if result is None:
                return False
            assert result["trials"]["engine"]["timing"]["footprint_confirmed"]
            frozen.checkpoint(f"DECISION_{tag}", session, **result,
                              selection_commit=frozen.published(frozen.OUT / "SELECTIONS.json"),
                              proposal=cases[tag]["proposal"], packet=pin(pairs[tag][0]),
                              memory_correction_commit=correction_commit,
                              supersedes=amendment["first_fi_shuffle_decision_commit"])
            frozen.publish("Seal the Finnish shuffle decision under the hard footprint limit", [FI_SHUFFLE])
            frozen.published(FI_SHUFFLE)
        return original_reading(session, pairs, cases)

    frozen.command, frozen.Worker, frozen.reading = command, Worker, reading


if __name__ == "__main__":
    install()
    frozen.main()
