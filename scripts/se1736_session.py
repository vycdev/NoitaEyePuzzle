"""Resume the sealed 83-card practice panel without changing its worker settings."""

from datetime import datetime
from pathlib import Path
import random
import sys

from ft1578_runtime import awake, environment, free_disk, interruptible, pin, read, utc, write
import se1731_panel as panel

START = panel.OUT / "SESSION2_START.json"
HANDOFF = panel.OUT / "SESSION1.json"
START_UTC = "2026-11-24T16:47:31.978+00:00"
HARD_SECONDS = 12600


def remaining():
    start = read(START)
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(label, **fields):
    assert remaining() > 0, "Session 2 awake-time limit"
    row = dict(utc=utc(), awake_seconds=round(HARD_SECONDS - remaining(), 3),
               remaining_awake_seconds=round(remaining(), 3), **fields)
    write(panel.OUT / f"{label}.json", row)
    print(label, row["status"], row["remaining_awake_seconds"], flush=True)
    return row


def precheck():
    from ds1484_packets import encrypt
    from nj1606_common import LENGTHS, check_packet, mask, replay
    from rr1702_inputs import generate_key
    from sh1727_panel import probe

    free = free_disk()
    panel.git("fetch", "origin", "main")
    panel.confirm_pushed(HANDOFF, "a0de8dc0a")
    panel.confirm_pushed(HANDOFF)
    handoff = read(HANDOFF)
    assert tuple(handoff["order"]) == panel.DEFAULT_ORDER
    assert handoff["pending"] == ["fi1"] and handoff["answers_locked"]
    assert handoff["evaluator_answer_reopens"] == 0 and not handoff["progress"]
    assert not (panel.WORK / "fi1.progress.json").exists()
    assert not list((panel.WORK / "workers").glob("fi1*"))
    protocol_path = panel.checked(handoff["protocol"])
    intake_path = panel.checked(handoff["input_commitments"])
    protocol, intake = read(protocol_path), read(intake_path)
    assert protocol["status"] == "FROZEN_BEFORE_DRAW"
    assert intake["evaluator_answer_reopens"] == intake["solver_runs"] == 0
    panel.confirm_pushed(protocol_path, "67a36f7b2")
    panel.confirm_pushed(intake_path, "257eeaec5")
    panel.confirm_pushed(protocol_path)
    panel.confirm_pushed(intake_path)
    assert set(handoff["decision_commits"]) == set(panel.DEFAULT_ORDER) - {"fi1"}
    for tag, commit in handoff["decision_commits"].items():
        decision_path = panel.OUT / f"DECISION_{tag}.json"
        assert panel.confirm_pushed(decision_path) == commit
        decision = read(decision_path)
        assert decision["evaluator_answer_reopens"] == 0
        assert intake["inputs"][tag] == {k: decision[k] for k in ("packet", "root")}
    for spec in protocol["code"]:
        panel.confirm_pushed(panel.checked(spec), "67a36f7b2")
    inherited = read(panel.checked(protocol["inherited"]))
    correction = read(panel.checked(protocol["memory_correction"]))
    for spec in (*inherited["code"].values(), *inherited["assets"].values(),
                 *inherited["launcher"], inherited["schedule"], *correction["code"], *correction["assets"]):
        panel.checked(spec)
    for name in ("protocol", "continuation", "read_compatibility", "original"):
        panel.checked(protocol[name])
    pairs = intake["inputs"]
    for pair in pairs.values():
        packet = read(panel.checked(pair["packet"]))
        check_packet(packet, 83)
        assert [sum(x is not None for x in body) for body in packet["crib"]] == protocol["framing"]["supplied_cuts"]
        assert read(panel.checked(pair["root"]))["root_consistent"]
    commitments = intake["evaluator_commitments"]
    assert set(commitments) == {"en0", "en1", "fi0", "fi1"}
    hashes = {tag: panel.answer_hash(spec) for tag, spec in commitments.items()}

    readers = [83 * x // 27 for x in range(27)]
    rng = random.Random(1736900)
    bodies = [[rng.randrange(27) for _ in range(length)] for length in LENGTHS]
    key = generate_key(83, readers, 1736083) | {"plaintext": bodies}
    packet = dict(n=83, a=27, sites=readers, names=[], moves=[[0, list(range(83))]],
                  ciphertext=encrypt(bodies, key["q"], key["T"], readers), crib=bodies)
    fresh = replay(mask(packet, protocol["framing"]["supplied_cuts"]), key, "L1249")
    assert fresh == dict(decoded=True, forward=True, reverse=True, letters=1027, messages=9)
    controls = {mib: probe(mib, "footprint-probe", awake() + 30) for mib in (64, 256)}
    return dict(status="PASS", free_bytes=free, handoff=pin(HANDOFF),
                protocol=pin(protocol_path), input_commitments=pin(intake_path),
                v4_code_pins=len(protocol["code"]), verified_input_pairs=len(pairs), fi1=pairs["fi1"],
                answer_hashes=hashes, evaluator_answer_reopens=0, round_trip=fresh,
                round_trip_seeds=dict(key=1736083, text=1736900), footprint_controls=controls)


class Session2(panel.Panel):
    def __init__(self):
        super().__init__()
        self.order = ("fi1",)
        self.prior_decisions = read(HANDOFF)["decision_commits"]

    def session(self):
        self.session_commit = panel.confirm_pushed(START)
        checkpoint("SESSION2_RUN_START", status="RUNNING", order=self.order,
                   session_commit=self.session_commit, evaluator_answer_reopens=0)

    def close_stage(self, status):
        self.frozen.lock_check(self.intake["evaluator_commitments"])
        commits = self.prior_decisions | self.resolved
        checkpoint("SESSION2", status=status, pending=[] if "fi1" in commits else ["fi1"],
                   session_commit=self.session_commit, decision_commits=commits,
                   answers_locked=True, evaluator_answer_reopens=0)
        panel.publish("Checkpoint session 2 of the sealed 83-card puzzle panel",
                      [panel.OUT / f"{name}.json" for name in ("SESSION2_RUN_START", "SESSION2")])
        return status == "SEALED"


def main():
    environment(panel.WORK / "tmp")
    interruptible()
    assert not START.exists()
    start_awake = awake() - (datetime.fromisoformat(utc()) - datetime.fromisoformat(START_UTC)).total_seconds()
    write(START, dict(start_utc=START_UTC, start_awake=start_awake, hard_awake_seconds=HARD_SECONDS,
                      clock="CLOCK_UPTIME_RAW", evaluator_answer_reopens=0))
    try:
        checks = precheck()
    except Exception as exc:
        checkpoint("SESSION2_PRECHECK", status="FAIL", reason=f"{type(exc).__name__}: {exc}")
        raise
    checkpoint("SESSION2_PRECHECK", **checks)
    panel.publish("Start session 2 of the sealed 83-card puzzle panel",
                  [Path(__file__).resolve(), START, panel.OUT / "SESSION2_PRECHECK.json"])
    panel.remaining = remaining
    panel.checkpoint = checkpoint
    Session2().read_panel()


if __name__ == "__main__":
    main()
