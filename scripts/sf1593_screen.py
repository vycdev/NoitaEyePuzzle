"""Compare the pinned search in fresh processes under the two memory remedies."""
import sys

from fm1577_common import GIB, awake, read
from sf1593_pins import FACTS, GUIDES, OUT, WORK, checkpoint, input_path, key_path, start, table
from sf1593_runtime import timed

SCREEN_SECONDS = 300
BATCH_SECONDS = 52


def steer_command(tag, language, prior, facts, guides, *, batch_end=None, trial_end=None):
    def args(output, began, end):
        common = (input_path(tag), output, prior or "-", table(language), facts or "-",
                  began, end if trial_end is None else trial_end, *guides)
        if batch_end is None:
            return ("cs1590_worker.py", *common)
        return ("sf1593_worker.py", str(batch_end), *common)
    return args


def stage1_deadline():
    return start()["start_awake"] + read(OUT / "STAGE1_START.json")["awake_seconds"] + 2400


def closed(raw):
    # Each binary split adds one open branch net. All other losses close branches.
    return 1 + raw.get("stat", {}).get("splits", 0) - raw.get("frontier", 1)


def measure(name, runs, raw, elapsed):
    cpu = sum(row["cpu_seconds"] for row in runs)
    peak = max(row["peak_rss_bytes"] for row in runs)
    texts = raw.get("legal_texts_found", 0)
    nodes = closed(raw)
    completed = (peak < 4*GIB and
                 (elapsed >= SCREEN_SECONDS-.8 or raw.get("status") in ("OPTIMAL", "UNSAT")))
    return checkpoint(f"SCREEN_{name}", status="PASS" if completed else "FAIL",
                      cap_seconds=SCREEN_SECONDS, elapsed_awake_seconds=elapsed,
                      cpu_seconds=cpu, peak_rss_bytes=peak, nodes_closed=nodes,
                      nodes_closed_per_cpu_second=nodes/cpu, texts_found=texts,
                      texts_per_cpu_second=texts/cpu, search_status=raw.get("status"),
                      interval=[raw.get("lower"), raw.get("upper")],
                      runs=[dict(status=r["status"], started_utc=r["started_utc"],
                                 cpu_seconds=r["cpu_seconds"], peak_rss_bytes=r["peak_rss_bytes"])
                            for r in runs])


def alloc_screen():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING", cap_seconds=2400)
    row, raw = timed("alloc-toys", "toy", min(awake()+120, stage1_deadline()),
                     lambda output, *_: ("cs1590_toys.py", output, table("en", 4), table("en")),
                     alloc=True)
    assert row["status"] == "PASS" and raw["rows"] == read(OUT / "STAGE0.json")["toys"]["rows"]
    checkpoint("TOYS_alloc", status="PASS", cases=raw["cases"], impossible=raw["impossible"],
               agrees_with_brute_force=True)
    began = awake()
    end = began+SCREEN_SECONDS
    assert end < stage1_deadline()
    trial = steer_command("dev-en-899", "en", key_path("dev-en-899"), FACTS, GUIDES)
    row, raw = timed("alloc-screen", "screen", end, trial, alloc=True, zero=began)
    measure("alloc", [row], raw, awake()-began)


def restart_batches(label, mode, tag, language, prior, facts, guides, end, began, *, alloc=False):
    assert not (WORK / "outputs" / f"{label}.json").exists(), label
    runs, raw = [], {}
    while awake() < end-.7:
        # Give clause-building and the final atomically published state time to
        # finish before the per-child watchdog. The last batch shares the trial cap.
        batch_end = awake()+BATCH_SECONDS
        command = steer_command(tag, language, prior, facts, guides, batch_end=batch_end,
                                trial_end=end)
        run, raw = timed(label, mode, min(end, batch_end+6), command, alloc=alloc, zero=began,
                         suffix=f"-b{len(runs)+1:02d}")
        runs.append(run)
        status = run["status"]
        if status in ("MEMORY_CAP", "ROUND_CAP", "OPTIMAL", "UNSAT") or awake() >= end-.7:
            break
        if status == "TIME_CAP":
            # A native slice can outlast the batch's exit grace. Resume from
            # the last atomic, still-exact checkpoint while trial time remains.
            assert raw.get("state"), "batch watchdog without a checkpoint"
        else:
            assert status == "BATCH", status
    return runs, raw


def restart_screen(*, retry=False):
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    if not retry:
        row, raw = timed("restart-toys", "toy", min(awake()+300, stage1_deadline()),
                         lambda output, *_: ("sf1593_toys.py", output, table("en", 4), table("en")))
        assert row["status"] == "PASS" and (raw["cases"], raw["impossible"]) == (84, 34)
        checkpoint("TOYS_restart", **raw)
    began = awake()
    end = began+SCREEN_SECONDS
    assert end < stage1_deadline()
    label = "restart-retry-screen" if retry else "restart-screen"
    runs, raw = restart_batches(label, "screen", "dev-en-899", "en",
                                key_path("dev-en-899"), FACTS, GUIDES, end, began)
    measure("restart", runs, raw, awake()-began)


if __name__ == "__main__":
    {"alloc": alloc_screen, "restart": restart_screen,
     "restart-retry": lambda: restart_screen(retry=True)}[sys.argv[1]]()
