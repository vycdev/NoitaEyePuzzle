"""Audit complete primary proofs that ran out of replay time."""

from time import sleep, perf_counter

from calibrate import as_packet, frames
from support import GEN, OUT, check_rup, cpu, independent_base, load, save, sha, sha_formula


def main():
    start = cpu()
    wall = perf_counter()
    target = OUT / "sealed.json"
    assert not target.exists()
    packet_file = GEN / "masked_packets.json"
    assert sha(packet_file) == load(OUT / "packets.json")["packet_sha256"]
    packets = load(packet_file)
    result = {"queries": [], "cap_cpu_seconds": 320, "cap_proofs": 12}
    visited = set()

    def checkpoint():
        result.update(cpu_seconds=cpu() - start, wall_seconds=perf_counter() - wall)
        save(target, result)

    while len(visited) < 12 and 320 - (cpu() - start) >= 3 and perf_counter() - wall < 5500:
        primary = load(OUT / "screen.json")
        item = next((r for r in primary["queries"]
                     if r["status"] == "UNKNOWN" and r.get("proof") and r["proof"] not in visited), None)
        if item is None:
            if len(primary["queries"]) == 216:
                break
            sleep(3)
            continue
        name, cutoff, phase = item["packet"], item["cutoff"], item["phase"]
        observed = frames(as_packet(packets[name]), (cutoff,))[cutoff, phase]
        clauses, top = independent_base(observed)
        path = GEN / item["proof"]
        assert sha_formula(clauses) == item["base_sha256"] and sha(path) == item["proof_sha256"]
        cap = min(55, 320 - (cpu() - start) - 0.5)
        checked = check_rup(clauses, top, path, cap, f"sealed_{name}_c{cutoff}_p{phase}")
        result["queries"].append({**item, "status": checked["status"], "replay": checked,
                                  "reason": checked.get("reason"),
                                  "from": "independent continuation of sealed primary proof"})
        visited.add(item["proof"])
        checkpoint()
        print(name, cutoff, phase, checked, flush=True)
    checkpoint()


if __name__ == "__main__":
    main()
