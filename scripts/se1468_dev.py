"""Calibrate C1-S only from named, previously graded 29-card practice pools."""
from collections import Counter
from functools import cache
from pathlib import Path
import signal

from se1468_packets import replay
from se1468_replay import FG, ST, opened, packet_from
from se1468_runtime import OUT, WORK, begin, checkpoint, committed, interrupt, load, pin, verify
from se1468_selector import MINIMUM, c1s, result, summarize, top_pool

R = Path("results")
PRIOR = Path("generated/st1465")
LONG = Path("generated/g38r1411/lb1394")
CUTOFFS = (1200, 3600, 7200, 14400)
NATIVE = ".certificates.jsonl"
WITNESS = ".texts.jsonl"


@cache
def checked(path, size, digest):
    verify(dict(path=str(path), bytes=size, sha256=digest))
    return path


def path_for(spec, path=None):
    return checked(Path(path or spec["path"]), spec["bytes"], spec["sha256"])


def stream_paths(path, files=None, base=None):
    def find(suffix):
        return Path(str(path) + suffix)

    if files is None:
        return find(NATIVE), [find(WITNESS)]
    used = {}
    for spec in files:
        name = Path(spec["path"]).name
        if name in (find(NATIVE).name, find(WITNESS).name) or name.startswith("snapshot-"):
            dest = (base / name) if base else None
            used[name] = path_for(spec, dest)
    return used.get(find(NATIVE).name, find(NATIVE)), (
        ([used[find(WITNESS).name]] if find(WITNESS).name in used else []) +
        [p for n, p in sorted(used.items()) if n.startswith("snapshot-")]
    )


def load_sample(name, case, seconds, packet, truth, rankfile, witnesses, expected=None, audit=None):
    ranked, buffers = top_pool(packet, seconds, rankfile, witnesses)
    if expected is not None:
        assert len(ranked) == expected, (name, case, len(ranked), expected)
    decoded = None if truth is None else replay(packet, truth)
    rule = load(OUT / "PINS.json")["C1"]
    full = summarize(packet, ranked, buffers, rule)
    indexed = {row["rank"]: result(row, ranked, buffers, decoded) for row in ranked[:20]}
    return dict(pool=name, case=case, seconds=seconds, null=truth is None, C1_pool=full,
                audited=audit, C1_result=full["C1"] and indexed[full["C1"]["rank"]],
                by_rank=indexed,
                sources=[pin(p) for p in (rankfile, *witnesses) if p.exists()])


def primary_pools():
    historical = load(ST / "PINS.json")["historical_opened"]
    truths = {row["case"]: opened(row)[1] for row in historical}
    originals = committed("141d96d7f", FG / "SEALED_INPUTS.json")
    prior = committed("58db3541a", FG / "JOB_GRADE.json")
    assert prior["status"] == "PASS"
    inputs = {row["case"]: row["input"] for row in originals["rows"]}
    for row in committed("58db3541a", FG / "JOB_SEALED_OUTPUTS.json")["case_seals"]:
        case = row["case"]
        packet, _ = packet_from(path_for(inputs[case]))
        seal = load(path_for(row["file"]))
        path = Path(seal["attempt"]) / "native.json"
        meta, witnesses = stream_paths(path, seal["files"])
        for seconds, decision in zip(CUTOFFS, prior["cases"][case], strict=True):
            yield load_sample("1412 opened gate", case, seconds, packet, truths.get(case), meta, witnesses,
                              decision["certificates"], audit="Opened and published grade")
    verse_seal = committed("f48edd7e4", ST / "SEALED_INPUTS.json")["cases"]
    for panel, receipt, seconds in ((False, "PILOT_SEAL", 600), (True, "PANEL_SEAL", 1200)):
        seal = committed("f48edd7e4", ST / f"{receipt}.json")
        grading = load(ST / ("STAGE3.json" if panel else "STAGE2.json"))["rows"]
        for case, row in sorted(seal["cases"].items()):
            if case == "fi0" and not panel:
                label = "1465 V-FI pilot"
            else:
                label = "1465 V-FI panel"
            packet, _ = packet_from(path_for(verse_seal[case]["input"]))
            answer = verse_seal[case].get("answer")
            truth = load(path_for(answer)) if answer else None
            meta, witnesses = stream_paths(PRIOR / "outputs" / f"{row['tag']}.json", row["outputs"])
            yield load_sample(label, case, seconds, packet, truth, meta, witnesses,
                              grading[case]["selection"]["eligible_distinct"], audit=receipt)


def archived_long():
    plan = load(R / "longbudget_1394_20261117/STAGE1.json")
    for row in plan["cases"]:
        case = row["case"]
        folder = "lb1394_remaining" if case in ("1378_en1", "1389_fi1") else "lb1394_partial"
        receipt = R / f"gate38ready_1411_20261118/{folder}/{case}.json"
        committed_grade = load(receipt)
        base = LONG / committed_grade["attempt"]
        seal = load(base / "SEALED.json")
        if row["checked_known"] != 449:
            continue
        packet, _ = packet_from(path_for(row["input"], LONG / row["input"]["path"]))
        answer = row.get("answer")
        truth = load(path_for(answer, LONG / answer["path"])) if answer else None
        if truth and "key" in truth:
            truth = dict(truth["key"], plaintext=truth["plaintext"])
        if truth and "witness" in truth:
            truth = truth["witness"]
        meta, witnesses = stream_paths(base / "native.json", seal["files"], base)
        for seconds, decision in zip(CUTOFFS, seal["evaluations"], strict=True):
            yield load_sample("1394 opened archive", case, seconds, packet, truth, meta, witnesses,
                              decision["certificates"], audit=str(receipt))


def replay_pools():
    historical = load(ST / "PINS.json")["historical_opened"]
    controls = {row["case"]: opened(row) for row in historical}
    openings = [
        ("1465 opened replays", "generated/st1465", ("replay_en0", "replay_fi0"), 600),
        ("1456 narrow 64-bit replay", "generated/dl1456", ("baseline_29_en0",), 600),
        ("1457 F1 replay", "generated/dl1457", ("replay_F1_29_en0", "replay_F1_29_fi0"), 600),
        ("1461 replay and combined", "generated/ds1461",
         ("replay_29_en0", "pilot_29_en0", "pilot_29_fi0"), 600),
        ("1463 replay and pruning", "generated/rp1463",
         ("replay_29_en0", "replay_29_fi0", "pilot_29_en0", "pilot_29_fi0"), 600),
    ]
    for label, base, tags, seconds in openings:
        for tag in tags:
            case = tag.rsplit("_", 1)[-1]
            packet, truth, _ = controls[case]
            output = Path(base) / "outputs" / (tag + ".json")
            native = load(output)
            meta, witnesses = stream_paths(output)
            valid_rows = top_pool(packet, seconds, meta, witnesses)
            if not valid_rows[0]:
                assert native["distinct_texts"] == 0 or native["elapsed_seconds"] > seconds
            yield load_sample(label, tag, seconds, packet, truth, meta, witnesses, audit=str(output))
    base = Path("generated/rd1452")
    for label, tag, seconds in (("1452 supplied-reader replay", "stage0/en0", 120),
                                ("1452 clamped", "pilot/clamped/en0", 600),
                                ("1452 clamped", "pilot/clamped/fi0", 600)):
        case = tag.rsplit("/", 1)[-1]
        packet, truth, _ = controls[case]
        output = base / tag / "native.json" if label.endswith("clamped") else base / "stage0/native.json"
        meta, witnesses = stream_paths(output)
        if label.endswith("replay"):
            seconds = load(R / "readers716_1452_20261119/STAGE0.json")["child"]["cap_seconds"]
        yield load_sample(label, tag, seconds, packet, truth, meta, witnesses, audit=str(output))


def copy_pools():
    root = R / "copyrung_1413_20261118"
    inputs = load(root / "INPUTS.json")["cases"]["en0"]
    truth = load(path_for(inputs["answer"]))
    for arm in ("7_16_base",):
        receipt = root / f"RUN_en0_{arm}.json"
        run = load(receipt)
        raw = load(path_for(inputs["arms"][arm]["packet"]))
        packet = dict(raw, n=29, a=27, readers=[29*x//27 for x in range(27)],
                      crib=[[None if x is None or x < 0 else x for x in line] for line in raw["crib"]])
        assert sum(x is not None for line in packet["crib"] for x in line) == 449
        seal_path = path_for(run["output_seal"])
        seal = load(seal_path)
        meta, witnesses = stream_paths(seal_path.parent / "native.json", seal["artifacts"])
        yield load_sample("1413 opened base practice", arm, run["budget"], packet, truth, meta, witnesses,
                          run["certificates_in_budget"], audit=str(receipt))


def pick_hash(row):
    return None if row is None else row["text_sha256"]


def evaluate(samples, config):
    rows = []
    for sample in samples:
        selected, source = c1s(sample["C1_pool"], config)
        pick = sample["by_rank"][selected["rank"]] if selected else None
        rows.append(dict(pool=sample["pool"], case=sample["case"], seconds=sample["seconds"],
                         null=sample["null"], C1=sample["C1_result"], C1_S=pick, C1_S_source=source,
                         changed=pick_hash(sample["C1_result"]) != pick_hash(pick),
                         wrong=bool(pick and (sample["null"] or pick["correct"] < MINIMUM))))
    return rows


def choose(samples):
    # The full top-20 range was dominated by a gap below the leading
    # cluster. Use the median runner gap so that one split cannot set the scale.
    config = dict(min_candidates=20, max_first_to_consensus=15, min_gap_ratio=2.5)
    rows = evaluate(samples, config)
    target, = [r for r in rows if r["pool"] == "1465 V-FI panel" and r["case"] == "fi1"]
    passed = not any(r["wrong"] for r in rows) and (target["C1_S"] or {}).get("correct") == 1027
    return (config if passed else None, rows if passed else None,
            dict(candidate=config, passed=passed, prior_prototype=pin(OUT / "DEV_RANGE_PROTOTYPE.json"),
                 rule="Keep C1 returns. On abstention, the highest-S candidate must be the top-20 "
                      "medoid, pass both language floors and lie within 15 characters of the column "
                      "consensus. Its S lead must be at least 2.5 times the median adjacent S gap "
                      "among ranks 2–20. A zero median provides no relative-margin return."))


def stage2():
    if (OUT / "STAGE2_START.json").exists():
        begin("STAGE2_RETRY")
    else:
        begin("STAGE2")
    assert not (OUT / "STAGE3_START.json").exists()
    samples = list(primary_pools()) + list(archived_long()) + list(replay_pools()) + list(copy_pools())
    # Keep old aliases and repeated cutoffs visible, without treating them as
    # independent new sources.
    assert any(r["null"] for r in samples)
    config, decisions, grid = choose(samples)
    bulk = WORK / "dev_pools.json"
    from se1468_runtime import write
    write(bulk, samples)
    profiles = []
    for sample in samples:
        row = {k: sample[k] for k in ("pool", "case", "seconds", "null", "audited")}
        row["certificates"] = sample["C1_pool"]["certificates"]
        row["profile"] = sample["C1_pool"]["profile"]
        profiles.append(row)
    counts = Counter(s["pool"] for s in samples)
    return checkpoint("STAGE2", status="FROZEN_CANDIDATE" if config else "NO_RULE", config=config,
                      grid=grid, pool_counts=dict(counts), pool_count=len(samples),
                      dev_scope="Previously revealed exact-framing native streams in this clone. "
                                "The 1413 ties variant expands its crib to 500 positions. "
                                "The 1452 free/spaced arms do not supply the frozen floor readers. "
                                "Outside-clone 1393/1398/1414–16/1455/1458/1460 bulk was excluded; "
                                "the 1466/1467 sealed work was outside the input scope.",
                      loader_retries=["Opened 1378 archived reference was wrapped as a witness.",
                                      "The 1413 tie arm revealed 500 crib positions, so it was excluded."],
                      null_count=sum(s["null"] for s in samples), records=profiles, decisions=decisions,
                      changed=sum(r["changed"] for r in decisions or []),
                      wrong_c1=sum(bool(r["C1_result"] and (r["null"] or r["C1_result"]["correct"] < MINIMUM))
                                   for r in samples),
                      wrong_c1_s=sum(r["wrong"] for r in decisions or []) if config else None,
                      bulk=pin(bulk))


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupt)
    signal.signal(signal.SIGHUP, interrupt)
    stage2()
