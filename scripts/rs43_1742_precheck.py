"""Check the published rule, hard footprint guard, and two synthetic replays."""
import sys

from c43_1735_inputs import pair, sample
from ft1578_runtime import awake
from nj1606_common import replay
from sc1409_replay_io import text_hash

import rs43_1742_runtime as rt


FRESH_EN = "m43-opened-en0-600"
FRESH_FI = "m43-opened-fi0-600"
STAGE0_CAP = 600


def precheck():
    caps = rt.setup()
    end = rt.begin(0, rt.read(rt.START)["start_awake"] + STAGE0_CAP)
    rt.ladder.match_commit("8ff914420", rt.M43)
    rule = rt.read(rt.M43)
    for spec in (*rule["code"], *rule["dependencies"], *rule["worker_assets"],
                 *(rule[k] for k in ("historical_pipeline", "stage1", "stage1_depth"))):
        rt.verify(spec)
    for spec in rule["code"]:
        rt.ladder.match_commit("8ff914420", rt.ROOT / spec["path"])
    for path in (rt.ROOT / "notes/MENU43_600_20261124.md", rt.PAST / "STAGE3.json",
                 rt.PAST / "OPENED_INPUTS.json"):
        rt.ladder.match_commit("0d1aa270d", path)
    freeze = rt.read(rt.at(rule["historical_pipeline"]))
    for spec in (freeze["pipeline"], freeze["memory_guard"], *freeze["pipeline_dependencies"],
                 *freeze["pipeline_assets"].values(), *freeze["controller_dependencies"], *freeze["wrappers"]):
        rt.verify(spec)
    rt.m43.compile_guard(end)
    rt.m43.compile_rows(end)
    admitted = rt.launch("limits", (), "guard-check", 15, end)
    rt.m43.check(admitted)
    refused = rt.launch("guard-probe", (), "guard-over-limit", 15, end)
    assert refused["returncode"] == 86 and refused["watchdog"] == "memory"
    work = rt.read(rt.ROOT / "generated/bracket43_1726/evaluator/ld1719_opened_sources.json")
    packet, key, draw = sample("en0", ("en0",), work["works"]["en0"], [])
    known = replay(packet, key, "L1249")
    assert known == dict(decoded=True, forward=True, reverse=True, letters=1027, messages=9)

    old = rt.read(rt.PAST / "STAGE3.json")["oracles"][FRESH_EN]["forced"]["grade"]
    receipt = rt.read(rt.PAST / "OPENED_INPUTS.json")
    paths = pair(receipt["inputs"][FRESH_EN])
    archived = rt.read(rt.at(old["key"]))
    raw = rt.read(rt.OLD_WORK / "runs" / f"{FRESH_EN}.held-out-oracle.primary.json")
    truth = rt.read(rt.at(receipt["answer_commitments"][FRESH_EN]))
    assert archived == raw["certificate"]["witness"]
    assert archived["plaintext"] == truth["plaintext"]
    assert text_hash(archived["plaintext"]) == old["text_sha256"]
    physical = replay(rt.read(paths[0]), archived, "L1249")

    from ld1719_pipeline import primary

    shared = rt.read(rt.OLD_WORK / "runs" / f"{FRESH_EN}.selection.json")
    forced = rt.OLD_WORK / "runs" / f"{FRESH_EN}.held-out-oracle.forced-proposal.json"
    result = primary("precheck-forced-en", paths, shared | dict(proposal=rt.pin(forced)), end)
    assert result["status"] == "REPLAY", result
    recovered = rt.read(rt.at(result["raw"]))["certificate"]["witness"]
    assert recovered == archived
    assert replay(rt.read(paths[0]), recovered, "L1249") == physical and awake() < end
    rt.checkpoint("STAGE0", status="PASS", free_bytes=rt.free_disk(), caps=caps,
                  rule=rt.pin(rt.M43), rule_revision="8ff914420", report_revision="0d1aa270d",
                  guard=rt.pin(rt.GUARD), rows=rt.pin(rt.ROWS), admitted=admitted, refused=refused,
                  fresh=dict(replay=known, draw=draw), witness=dict(replay=physical, pin=old["key"],
                  text_sha256=old["text_sha256"], zero_tolerance=True, engine=result["timing"]))


if __name__ == "__main__":
    try:
        precheck()
    except Exception as exc:
        if rt.START.exists():
            rt.checkpoint("STAGE0", status="STOPPED", reason=f"{type(exc).__name__}: {exc}")
        raise
