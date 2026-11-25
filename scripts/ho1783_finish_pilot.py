"""Resume the published pilot with corrected per-case checkpoint formatting."""
from ft1578_runtime import ROOT, awake, read, verify
import ho1783_run as h
import ho1783_stage2 as p


def completed_shuffle(tag):
    directory = h.WORK / "workers"
    timing_paths = sorted(directory.glob(f"{tag}-layout.*.timing.json"))
    if not timing_paths:
        return None
    timing = read(timing_paths[-1])
    layout = read(directory / f"{tag}.layout.json")
    if timing["status"] != "FINISHED" or not layout or layout["status"] != "PROVED_KEYLESS":
        return None
    cpu = timing["cpu_seconds"]
    return dict(layout=layout, layout_cpu_seconds=cpu, layout_timing=timing, certified=False,
                exact_replay=False, status="PROVED_KEYLESS", reader=None, cpu_seconds=cpu,
                awake_seconds=timing["awake_seconds"], recovered_from_worker_checkpoint=True)


def run():
    h.setup()
    h.stage(2)
    publication = read(h.OUT / "FREEZE_PUSH.json")
    commit = publication["freeze_commit"]
    h.git("merge-base", "--is-ancestor", commit, "origin/main")
    verify(publication["freeze"])
    assert h.git("show", f"{commit}:{p.FREEZE.relative_to(ROOT)}") == p.FREEZE.read_bytes()
    rule = read(p.FREEZE)
    for spec in rule["local_code"]:
        verify(spec)
    intake = read(h.OUT / "PILOT_DRAWS.json")["cases"]
    cases = {}
    for tag in rule["run_order"]:
        sources = intake[tag]
        packet = read(ROOT / verify(sources["source"])["path"])
        answer = sources.get("answer")
        truth = read(ROOT / verify(answer)["path"]) if answer else None
        cases[tag] = packet, truth

    results = {}
    repaired = completed_shuffle(p.TAGS[2])
    h.checkpoint("PILOT_OUTPUT_RECOVERY", status="RECOVERED_CHECKPOINT_FORMAT", freeze_commit=commit,
                 reason="Separate the stage's awake timestamp from the case's awake duration.",
                 recovered_finished_control=bool(repaired))
    for tag, (packet, truth) in cases.items():
        prior = read(h.OUT / f"PILOT_{tag}.json")
        if prior:
            results[tag] = prior["case"]
        elif tag == p.TAGS[2] and repaired:
            results[tag] = repaired
        elif h.ACTIVE - awake() > 12:
            results[tag] = p.pilot_case(tag, packet, truth, rule["cuts"])
        else:
            break
        if prior is None:
            h.checkpoint("PILOT_" + tag, status=results[tag]["status"], case=results[tag])
    projection = p.forecast(results)
    h.checkpoint("STAGE2", status="COMPLETE" if len(results) == len(cases) else "AWAKE_LIMIT",
                 freeze_commit=commit, supplied=sum(rule["cuts"]) if rule["cuts"] else 1027,
                 cases=results, projection=projection)


if __name__ == "__main__":
    run()
