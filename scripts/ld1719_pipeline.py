"""Bind the unchanged 1710 searches and use the frozen 1715 reranker on caps."""
import shutil

import hf1715_run as handoff
import sp1710_fresh as frozen
import sp1710_run as historical
from ld1719_runtime import (
    ARCHIVE, ASSETS, BASE, HISTORY, V2, V2_DIR, at, awake, checkpoint, good, launch,
    match_commit, output, pin, read, stage, verify, write,
)


def bind():
    config = read(BASE)
    caps = config["screen"]
    frozen.FREEZE = BASE
    frozen.PROPOSAL_CAP = caps["proposal_cap"]
    frozen.PLANT_CAP = caps["primary_plant_cap"]
    historical.ASSETS = ASSETS
    historical.NATIVE = ASSETS / "sp1710_root.dylib"
    frozen.launch = historical.launch = handoff.launch = launch
    frozen.output = historical.output = handoff.output = output
    return caps


def archived(spec, *, copy_to=None):
    from pathlib import Path

    source = ARCHIVE / Path(spec["path"]).relative_to("generated/shuffleproof43_1710")
    verify(spec, source)
    if copy_to is not None:
        shutil.copyfile(source, copy_to)
        return verify(spec, copy_to)
    return source


def preflight(start):
    from nj1606_common import replay
    from sc1409_replay_io import text_hash
    from ss1686_moves import prefix_hits

    end = stage(0, start["start_awake"] + 900)
    match_commit("e8f1df55d", BASE)
    match_commit("29ac2f62b", V2)
    match_commit("29ac2f62b", V2_DIR / "CHANGE.json")
    config, v2 = read(BASE), read(V2)
    for spec in (*config["code"], *v2["code"], config["source_geometry"], config["source_contract"]):
        verify(spec)
    native = {}
    for name, spec in config["native"].items():
        source = ARCHIVE / "sp1710_assets" / name
        verify(spec, source)
        target = ASSETS / name
        if not target.exists():
            shutil.copy2(source, target)
        native[name] = verify(spec, target)
    bind()
    versions_path = output("preflight-versions")
    timing = launch("ld1719_worker.py", ("versions", versions_path), "preflight-load", 30, end)
    assert good(timing)
    versions = read(versions_path)
    for name in ("python", "numpy", "scipy", "pysolvers"):
        assert versions[name] == config[name], name
    change = read(V2_DIR / "CHANGE.json")
    assert versions["rerank"] == [change[k] for k in ("extra_awake_cap", "candidates", "sweeps", "tested_per_row")]
    assert versions["repair"] == [config["screen"][k] for k in ("exact_row_bound", "branch_cap")]
    for name, rev in (("SEALED_INPUTS.json", "d12468c93"), ("SEALED_DECISIONS.json", "478188e49"),
                      ("STAGE3.json", "76d3b3ee3")):
        match_commit(rev, HISTORY / name)
    intake = read(HISTORY / "SEALED_INPUTS.json")["inputs"]
    cases = read(HISTORY / "SEALED_DECISIONS.json")["cases"]
    archive_grades = read(HISTORY / "STAGE3.json")["grades"]
    reports = {}
    for tag in ("43-fi0-sp1710-960", "43-en1-sp1710-960"):
        pair = tuple(archived(intake[tag][k]) for k in ("packet", "root"))
        prior = cases[tag]["primary"]
        witness = read(archived(prior["raw"]))["certificate"]["witness"]
        key = output(f"preflight-{tag}-key")
        write(key, witness)
        assert text_hash(witness["plaintext"]) == archive_grades[tag]["text_sha256"]
        result = output(f"preflight-{tag}-known")
        roundtrip = launch("ld1719_worker.py", ("known", result, *pair, key), f"preflight-{tag}-known", 170, end)
        assert good(roundtrip), roundtrip
        reports[tag] = dict(timing=roundtrip, test=read(result), packet=pin(pair[0]), key=pin(key))
    tag = "43-fi0-sp1710-960"
    pair = tuple(archived(intake[tag][k]) for k in ("packet", "root"))
    selection = cases[tag]["selection"].copy()
    proposal = output("preflight-retained-proposal")
    selection["proposal"] = archived(selection["proposal"], copy_to=proposal)
    data = read(pair[0])
    assert prefix_hits(data, read(proposal)) == selection["prefix_hits"]
    candidates = [(-s["prefix_hits"], s["loss"], s["index"]) for s in selection["scores"]]
    assert len(candidates) == 16 and min(candidates)[-1] == selection["index"]
    attempt = frozen.primary("preflight-replay", pair, selection, end)
    assert attempt["status"] == "REPLAY", attempt
    raw = read(attempt["raw"]["path"])
    recovered = raw["certificate"]["witness"]
    historical_key = read(archived(cases[tag]["primary"]["raw"]))["certificate"]["witness"]
    assert recovered == historical_key
    assert text_hash(recovered["plaintext"]) == archive_grades[tag]["text_sha256"]
    return checkpoint("STAGE0", status="PASS", pipeline_versions=versions, assets=native,
                      known_roundtrips=reports, retained_proposal=pin(proposal), replay=attempt,
                      zero_tolerance_key_and_text=True, independent=replay(data, recovered, "L1249"))


if __name__ == "__main__":
    from ld1719_runtime import START, setup

    setup()
    preflight(read(START))


def start(tag, pair, end):
    result = frozen.select(tag, pair, end)
    if not result["complete"] or not result["proposal"]:
        raise TimeoutError(f"Incomplete proposal selection for {tag}")
    for row in result["scores"]:
        timing = row["timing"]
        if not good(timing) and timing["watchdog"] != "time":
            raise RuntimeError(f"Start failed: {timing['log']['path']}")
    return result


def primary(tag, pair, selection, end):
    result = frozen.primary(tag, pair, selection, end)
    if result["status"] == "ERROR" and result["timing"]["watchdog"] not in ("memory", "threads"):
        raise RuntimeError(f"Engine failed: {result['timing']['log']['path']}")
    return result


def repair(tag, pair, selection, cap, end):
    result = historical.run_proof(tag, "repair", f"{tag}.repair", cap, end,
                                  pair=pair, first=at(selection["first"]))
    if result["status"] == "ERROR" and result["timing"]["watchdog"] not in ("memory", "threads"):
        raise RuntimeError(f"Repair failed: {result['timing']['log']['path']}")
    return result


def finish(tag, pair, case, caps, end):
    if case["primary"]["status"] not in ("TIME_CAP", "ERROR"):
        return case
    cap = caps["fallback_plant_cap"]
    original = case["selection"]
    baseline = repair(tag, pair, original, cap, end)
    case["repair"] = baseline
    if baseline["status"] != "TIME_CAP" or baseline["timing"]["cap_awake_seconds"] < cap:
        return case
    reranked = handoff.handoff(tag, pair, original, end)
    case["selection"] = reranked
    if reranked["handoff"]["status"] != "IMPROVED":
        return case
    route = f"{tag}.v2"
    attempt = primary(route, pair, reranked, end)
    v2 = case["v2"] = dict(primary=attempt)
    if attempt["status"] in ("TIME_CAP", "ERROR"):
        v2["repair"] = repair(route, pair, reranked, cap, end)
    return case


def solve_shuffle(tag, pair, selection, caps, plant_pair, end):
    cap = caps["shuffle_cap"]
    if end - awake() < cap + 2:
        raise TimeoutError(f"Full shuffle budget unavailable for {tag}")
    pairs = {tag: plant_pair, tag + "-shuffle": pair}
    return handoff.matched_shuffle(tag, pairs, selection, cap, end)


def grade(case, packet, truth, tag):
    import hl1712_run as evaluation

    result = evaluation.grade_case(case, packet, truth)
    evaluated = case
    if not result["qualifying"] and "v2" in case:
        evaluated = case["v2"]
        result = evaluation.grade_case(evaluated, packet, truth)
        if result["route"]:
            result["route"] = "v2 " + result["route"]
    _, key = evaluation.witness(evaluated)
    if key:
        key_path = output(f"{tag}.selected-key")
        write(key_path, key)
        result["key"] = pin(key_path)
    return result
