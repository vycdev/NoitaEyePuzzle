"""Record the stopped practice pilot and replay its already-scored leader."""

import json

from se1669_run import OUT, WORK, committed, configure, old_shape, runtime

from fm1577_common import awake, encrypt, read, replay, utc, write
from ore1638_checks import legal_witness
from sr1652_runtime import checked, pin, stage


def closeout():
    protocol = read(checked(committed(OUT / "PROTOCOL.json")))
    for spec in protocol["scripts"]:
        checked(spec)
    pilot = read(OUT / "PILOT.json")
    en0 = pilot["outcomes"]["trial-en0"]
    decision = en0["pools"]["query"]["decision"]
    assert not pilot["passed"] and decision["selected"] is None
    inputs = read(OUT / "PILOT_INPUTS.json")
    for name in ("raw_770_plant", "raw_770_shuffle"):
        checked(inputs[name])
    packet = read(checked(inputs["plant"]))
    truth = read(checked(inputs["opened_answer"]))
    query = en0["pools"]["query"]
    request = read(checked(query["request"]))
    assert request["packet"] == packet
    raw_path = WORK / "tmp/pilot-trial-en0-query-pool-output.json"
    raw = read(raw_path)
    profile = raw["profiles"]["5"]
    assert profile["sha256"] == query["stock_top_sha256"] and profile["evidence"] == query["stock"]
    assert profile["best"] == raw["absolute"]["eligible"]["certificate"]
    best = old_shape.grade(packet, truth, profile["best"])
    assert best["reading_sha256"] == profile["sha256"] and best["exact_messages"] == 9

    # Use the opened answer only to audit the one used row discussed in the wall receipt.
    key = read(checked(en0["prefix"]["key"]))
    row, = pilot["row_diagnostic"]["used_rows_differing"]
    rows = key["T"].copy()
    rows[row] = truth["T"][row]
    witness = dict(q=key["q"], T=rows, plaintext=truth["plaintext"])
    assert encrypt(witness["plaintext"], key["q"], key["T"], packet["sites"]) != packet["ciphertext"]
    assert legal_witness(packet, witness) == replay(packet, witness, "W4") == 9
    assert all(x is None or x == y for fixed, line in zip(request["fixed"], truth["plaintext"], strict=True)
               for x, y in zip(fixed, line, strict=True))
    write(OUT / "PILOT_REPLAY.json", dict(utc=utc(), opened_case=True, additional_searches=0,
        raw_pool_output=pin(raw_path), selector_decision=decision, counted_as_read=False,
        unselected_fivegram_leader_grade=best, fivegram_lift=profile["evidence"]["lift"],
        frozen_minimum_lift=protocol["stock"]["rule"]["min_lift"],
        exact_one_row_witness=dict(row=row, exact_messages=9, satisfies_pool_constraints=True)))

    files = sorted(path for path in WORK.rglob("*") if path.is_file())
    write(OUT / "RETENTION.json", dict(utc=utc(), ignored_bytes=sum(path.stat().st_size for path in files),
        files=[pin(path) for path in files], cleanup_required=False, fresh_sealed_packets=0,
        purpose="Keep the opened pilot and paired shuffle, recovered prefix key and raw pool evidence for replay."))
    children = [json.loads(line) for line in (OUT / "CHILDREN.jsonl").read_text().splitlines()]
    assert all(row["reaped"] for row in children)
    write(OUT / "CLOSEOUT.json", dict(utc=utc(), awake_seconds=awake()-runtime.START["start_awake"],
        hard_awake_seconds=runtime.START["cap_seconds"], workers_reaped=len(children),
        child_awake_seconds=sum(row["awake_seconds"] for row in children),
        child_cpu_seconds=sum(row["cpu_seconds"] for row in children), tracked_letters=899,
        full_shuffle_evaluated=False, sealed_panel_started=False))


if __name__ == "__main__":
    configure()
    with stage("Closeout of the stopped pilot"):
        closeout()
