"""Run checkpointed SUPPORTFIRST29 stages within the lane limits."""
import sys

from sp1595_runtime import (BUDGET, CLOSEOUT, OUT, ROOT, WORK, awake, checkpoint, digest,
                            physical, pin, read, setup, watchdog, write)

WORKER = ROOT / "scripts/sp1595_search.py"
JOBS = {
    "pilot": (4, 600), "pilot_null": (4, 300), "diagnostic": (4, 600),
    "main_a": (8, 1800), "main_a_null": (8, 600),
    "main_b": (4, 1200), "main_b_null": (4, 600),
    "main_c": (8, 1800), "main_c_null": (8, 600),
}
PREFIX = -135


def deadline():
    return read(OUT / "START.json")["start_awake"] + BUDGET - CLOSEOUT


def run(tag, cap=None, prefix=PREFIX, development=False):
    width, frozen_cap = JOBS["pilot" if tag == "development" else tag]
    if cap is None:
        cap = frozen_cap
    mode = "diagnose" if tag == "diagnostic" else "search"
    if tag == "diagnostic":
        prefix = -1
    key = "pilot" if tag in {"diagnostic", "development"} else tag
    expected = read(OUT / "STAGE0.json")["inputs"][key]
    packet = ROOT.parent / expected["path"]
    pin(packet, expected)
    basename = f"{tag}-{prefix}" if development else tag
    output = WORK / "runs" / f"{basename}.json"
    receipt = OUT / f"RUN_{basename}.json"
    if receipt.exists():
        return read(receipt)
    stop = deadline()
    if awake() + cap > stop:
        timing = dict(status="TIME_BLOCK", launched=False, cap_seconds=cap)
    else:
        timing = watchdog.run_child([WORKER, mode, width, prefix, packet, output, "{start}", "{cap}"],
                                    output, cap, stop)
    raw = read(output) if output.exists() else {}
    certificate = raw.pop("certificate", None)
    if certificate is not None:
        replay = physical(read(packet), certificate, width)
        saved = OUT / f"CERT_{basename}.json"
        write(saved, certificate)
        raw["replay"] = replay
        raw["certificate_pin"] = dict(path=str(saved.relative_to(ROOT)), **digest(saved))
    log = output.with_suffix(".log")
    if timing["status"] == "ERROR" and log.exists():
        raw["error_log_tail"] = log.read_text()[-4000:]
    data = dict(run=tag, input=expected, timing=timing, **raw)
    data["status"] = timing["status"]
    write(receipt, data)
    print(tag, timing["status"], raw.get("checker_calls"), raw.get("blocking_clauses"), flush=True)
    return data


def verify_frozen():
    bits = read(OUT / "FREEZE.json")
    for relative, expected in bits["files"].items():
        assert digest(ROOT / relative) == expected, relative


def pilot():
    verify_frozen()
    checkpoint("STAGE2_START", status="STARTED")
    plant = run("pilot")
    if plant["status"] != "SAT":
        checkpoint("STAGE2", status="SUPPORT-PILOT-FAIL", reason=plant["status"])
        return
    null = run("pilot_null")
    if null["status"] not in {"UNSAT", "TIME_CAP"}:
        checkpoint("STAGE2", status="SUPPORT-PILOT-FAIL",
                   reason="SOUNDNESS_ALARM" if null["status"] == "SAT" else null["status"])
        return
    diagnostic = plant
    if plant["wrong_support_refutations"] < 20:
        diagnostic = run("diagnostic")
    if diagnostic.get("wrong_support_refutations", 0) < 20:
        checkpoint("STAGE2", status="SUPPORT-PILOT-FAIL", reason=f"diagnostic {diagnostic['status']}")
        return
    checkpoint("STAGE2", status="PASS", refutation_measurement=diagnostic["run"],
               refutations=diagnostic["wrong_support_refutations"],
               median_wrong_support_seconds=diagnostic["median_wrong_support_seconds"],
               clauses_per_minute=diagnostic["clauses_per_minute"])


def main():
    verify_frozen()
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    checkpoint("STAGE3_START", status="STARTED")
    plants, nulls = {}, {}
    for tag in ("main_a", "main_b", "main_c"):
        if tag == "main_c" and deadline() - awake() < 2400:
            plants[tag] = "TIME_BLOCK"
            checkpoint("MAIN_C_SKIPPED", status="TIME_BLOCK")
            continue
        plants[tag] = run(tag)["status"]
        if plants[tag] == "SOUNDNESS_ALARM":
            checkpoint("STAGE3", status="SOUNDNESS_ALARM", plants=plants, nulls=nulls)
            return
        if plants[tag] == "SAT":
            if tag == "main_a" and deadline() - awake() < 1800:
                nulls[tag] = "TIME_BLOCK"
                continue
            nulls[tag] = run(f"{tag}_null")["status"]
            if nulls[tag] in {"SAT", "SOUNDNESS_ALARM"}:
                checkpoint("STAGE3", status="SOUNDNESS_ALARM", plants=plants, nulls=nulls)
                return
    verdicts = [verdict for tag, verdict in (("main_a", "SUPPORT-READS-W8"),
                                             ("main_b", "SUPPORT-READS-33")) if plants[tag] == "SAT"]
    checkpoint("STAGE3", status=" + ".join(verdicts) or "SUPPORT-CAPS", plants=plants, nulls=nulls)


if __name__ == "__main__":
    setup()
    mode, *rest = sys.argv[1:]
    if mode == "pilot":
        pilot()
    elif mode == "main":
        main()
    elif mode == "development":
        if not (OUT / "STAGE1_START.json").exists():
            checkpoint("STAGE1_START", status="STARTED")
        run(mode, int(rest[0]), int(rest[1]), development=True)
    elif mode == "toys":
        prefix = int(rest[0])
        output = WORK / "runs" / f"toys-{prefix}.json"
        result = watchdog.run_child(
            [ROOT / "scripts/sp1595_toys.py", output, "{start}", "{cap}", prefix],
            output, 300, deadline())
        if result["status"] == "ERROR":
            result["error_log_tail"] = output.with_suffix(".log").read_text()[-4000:]
        tests = read(output) if output.exists() else {}
        write(OUT / f"TOYS_{prefix}.json", dict(tests, timing=result))
        print("Toy exactness", result["status"], flush=True)
    else:
        raise ValueError(mode)
