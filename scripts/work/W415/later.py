"""Measure checked admission at later cutoffs on the already frozen null cohort."""

from collections import Counter

from calibrate import as_packet, frames, measure
from support import GEN, OUT, complete_witness, cpu, load, save, sha
from walk import witness_from_chart

CUTOFFS = (78, 74, 70)
PACKETS = tuple(f"{arm}_{i:02}" for i in range(16) for arm in ("hist", "euler"))
TOTAL = 70


def main():
    start = cpu()
    packet_path = GEN / "masked_packets.json"
    assert sha(packet_path) == load(OUT / "packets.json")["packet_sha256"]
    packets = load(packet_path)
    table = {name: frames(as_packet(packets[name]), CUTOFFS) for name in PACKETS}
    result = {"records": [], "cutoffs": {}, "packet_sha256": sha(packet_path)}
    best = {}
    target = OUT / "later.json"
    assert not target.exists()
    for cutoff in CUTOFFS:
        grade = {}
        for name in PACKETS:
            chosen = best.get(name)
            old_phase = chosen["phase"] if chosen else None
            order = tuple(dict.fromkeys((old_phase, 0, 1, 2))) if chosen else (0, 1, 2)
            records = []
            for phase in order:
                remaining = TOTAL - (cpu() - start)
                frame = table[name][cutoff, phase]
                record = None
                if phase == old_phase:
                    known = load(GEN / chosen["witness"])["chart"]
                    improved = witness_from_chart(frame, [known[str(g)] for g in range(83)])
                    if improved:
                        path = GEN / f"later_{name}_c{cutoff}_p{phase}_witness.json"
                        save(path, improved)
                        record = {"status": "SAT", "witness": path.name, "witness_sha256": sha(path),
                                  "replay": complete_witness(frame, improved), "from": "fixed chart replay"}
                if record is None:
                    if remaining < 4:
                        record = {"status": "UNKNOWN", "reason": "aggregate late-control cap"}
                    else:
                        record = measure(frame, f"later_{name}_c{cutoff}_p{phase}",
                                         min(2, remaining - 2), min(3, remaining - 3))
                records.append(record)
                result["records"].append({"packet": name, "cutoff": cutoff, "phase": phase, **record})
                if record["status"] == "SAT":
                    best[name] = {"phase": phase, "witness": record["witness"]}
                    break
            grade[name] = ("SAT" if any(r["status"] == "SAT" for r in records)
                           else "UNSAT" if all(r["status"] == "UNSAT" for r in records) else "UNKNOWN")
        counts = {arm: Counter(grade[name] for name in PACKETS if name.startswith(arm))
                  for arm in ("hist", "euler")}
        result["cutoffs"][cutoff] = {"counts": counts, "packet_status": grade}
        result["cpu_seconds"] = cpu() - start
        save(target, result)
        print("late cutoff", cutoff, counts, result["cpu_seconds"], flush=True)
        if any(counts[arm]["SAT"] < 12 for arm in counts) or TOTAL - (cpu() - start) < 4:
            break


if __name__ == "__main__":
    main()
