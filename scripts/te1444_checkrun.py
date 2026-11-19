"""Supervise the pre-pilot exactness and size checks."""
import sys

from sc1409_replay_io import parse, pin, read, write
from te1444_pins import CHECK, OLD, OUT, PILOTS, PYTHON, WIDTHS, WORK, best, configure, item, supervisor


def run():
    supervisor.begin(1)
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    protocol = read(OLD / "FREEZE.json")
    library = CHECK(protocol["root"])

    def job(name, mode, cap, *args):
        output = WORK / "outputs" / f"{name}.json"
        return name, [PYTHON, "-B", "scripts/te1444_checks.py", mode, output, library, *args], cap

    def batch(jobs, audits):
        queued = []
        for name, command, cap in jobs:
            output = WORK / "outputs" / f"{name}.json"
            timer = output.with_suffix(".timing.json")
            if timer.exists() and output.exists() and read(output)["status"] == "PASS":
                prior = read(timer)
                if prior["reaped"] and prior["watchdog"] is None and prior["returncode"] == 0:
                    audits[name] = read(output) | {"timing": prior, "output": pin(output)}
                    continue
            queued.append((name, command, cap))
        if not queued:
            return
        for name, timing in supervisor.children(queued).items():
            assert timing["reaped"] and timing["returncode"] == 0 and timing["watchdog"] is None, timing
            output = WORK / "outputs" / f"{name}.json"
            result = read(output)
            assert result["status"] == "PASS"
            audits[name] = result | {"timing": timing, "output": pin(output)}
        supervisor.checkpoint("STAGE1_PROGRESS", status="CHECKING", cases=audits)

    audits = {}
    for width in WIDTHS:
        jobs = []
        for tag in PILOTS:
            packet, seed = item(tag, protocol)
            answer = WORK / "inputs" / f"member_{tag}.json"
            write(answer, best.answer_key(parse(packet), tag))
            jobs.append(job(f"member_{tag}_{width}", "member", 120, packet, seed, width, answer))
        batch(jobs, audits)
    batch([job("toys", "toys", 420), job("saved_fi0", "saved", 420)], audits)
    ref = read(OUT / "STAGE0.json")
    for tag in PILOTS:
        for width in WIDTHS:
            assert audits[f"member_{tag}_{width}"]["membership"]["objective"] == ref["cases"][tag][
                "planted_objectives"][width]
    assert audits["saved_fi0"]["feasible"] == sum(c["candidates"] for c in ref["fi0_returns"])
    supervisor.checkpoint("STAGE1", status="PASS", cases=audits)


if __name__ == "__main__":
    configure()
    try:
        run()
    except Exception as error:
        supervisor.checkpoint("STAGE1_ERROR", status="ERROR", error=repr(error))
        raise
