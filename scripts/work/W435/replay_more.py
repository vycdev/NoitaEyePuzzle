"""Recheck capped unrestricted proofs using a separate exact propagation engine."""

import argparse
import gzip
import subprocess

from prepare import GEN, OUT
from calibrate import as_packet
from incremental_rup import verify
from onehot import independent_base
from w435_grades import decision, stats
from support import cpu, load, rows, save, sha, sha_formula

REPLAY_LIMIT = 650
FOLLOWUP_LIMIT = 180
STOP = "2026-12-09T20:23:00Z"


def qualify():
    base = [(1, 2), (-1, 2), (1, -2), (-1, -2)]
    report = {}
    fixtures = {"valid": ("1 0\n0\n", "UNSAT"),
                "premature": ("0\n", "UNKNOWN"), "truncated": ("1 0\n", "UNKNOWN")}
    for label, (word, status) in fixtures.items():
        path = GEN / f"followup_{label}.rup.gz"
        with gzip.open(path, "wt", encoding="ascii") as stream:
            stream.write(word)
        observed = verify(base, 2, path, 2)
        assert observed["status"] == status
        report[label] = observed
    assert report["valid"]["additions"] == 2 and report["premature"]["additions"] == 0
    return report


def main(stop_before):
    start = cpu()
    campaign = load(OUT / "campaign.json")
    assert campaign["state"] != "running"
    limit = min(FOLLOWUP_LIMIT, REPLAY_LIMIT - campaign["replay_cpu_seconds"] - 5)
    physical_path = GEN / "physical_packets.json"
    assert sha(physical_path) == load(OUT / "preflight.json")["physical_sha256"]
    physical = {ticket: as_packet(packet) for ticket, packet in load(physical_path).items()}
    phases = {}
    for key, status in campaign["phase_status"].items():
        ticket, phase = key.split(":")
        phases[ticket, int(phase)] = status

    ready = []
    for trial in campaign["records"]:
        key = trial["packet"], trial["phase"]
        if trial["status"] != "UNKNOWN" or phases[key] != "UNKNOWN" or not trial.get("proof"):
            continue
        if "cap" in (trial.get("reason") or ""):
            ready.append((key, trial))
    out = {"eligible": len(ready), "checks": []}
    target = OUT / "proof_replays.json"
    assert not target.exists()
    if ready and limit > 3 and decision(stats(phases)) == "open":
        out["qualification"] = qualify()
    for (ticket, phase), old in ready:
        if decision(stats(phases)) != "open":
            break
        now = subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()
        if now >= stop_before or limit - (cpu() - start) < 3:
            break
        if phases[ticket, phase] != "UNKNOWN":
            continue
        proof = GEN / old["proof"]
        assert sha(proof) == old["proof_sha256"]
        assert old["unrestricted"] == "UNSAT"
        base, top = independent_base(rows(physical[ticket], phase, 62))
        assert sha_formula(base) == old["formula_sha256"]
        allowance = min(150, limit - (cpu() - start) - 0.3)
        if allowance < 2:
            break
        checked = verify(base, top, proof, allowance)
        if checked["status"] == "UNSAT":
            phases[ticket, phase] = "UNSAT"
        out["checks"].append({"packet": ticket, "phase": phase, "pass": old["pass"],
                              "proof_sha256": old["proof_sha256"], **checked})
    out.update(
        cpu_seconds=cpu() - start,
        phase_status={f"{t}:{p}": v for (t, p), v in sorted(phases.items())},
        arms=stats(phases),
        decision=decision(stats(phases)),
    )
    save(target, out)
    print("Proof continuation:", out["eligible"], len(out["checks"]), out["cpu_seconds"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--stop-before", default=STOP)
    options = parser.parse_args()
    main(options.stop_before)
