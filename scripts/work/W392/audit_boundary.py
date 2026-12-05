"""Recheck the first full-layout assumption certificate with native RUP."""

from common import GEN, RESULTS, ROOT, cpu, direct, load, save, sha, tapes
from guarded import Guarded, compare, independent
from native_replay import native


def main():
    start = cpu()
    for fixture in load(RESULTS / "boundary.json")["fixtures"]:
        if not fixture.get("queries") or fixture["queries"][0]["status"] != "SAT":
            continue
        predecessor = fixture["cutoff"] - 1
        certificate = next(trial for trial in fixture["queries"] if trial["cutoff"] == predecessor)
        if certificate["status"] != "UNSAT":
            continue
        path = GEN / f"boundary_{fixture['seed']}.json"
        assert sha(path) == fixture["packet_sha256"]
        packet = load(path)["packet"]
        phase = fixture["phase"]
        rows = direct(packet, phase, predecessor)
        assert rows == tapes(packet, phase, predecessor)
        base = Guarded(rows, predecessor, fixture["cutoff"])
        rebuilt, top = independent(rows, predecessor, fixture["cutoff"])
        compare(base, rebuilt, top)
        proof = ROOT / certificate["proof"]["path"]
        assert sha(proof) == certificate["proof"]["sha256"]
        clauses = rebuilt + [(v,) for v in base.units(predecessor)]
        result = native(clauses, top, proof, 15, work_stem="boundary_proof")
        assert result["status"] == "UNSAT" and result["additions"] == certificate["replay"]["additions"]
        save(RESULTS / "boundary_replay.json", {"fixture": fixture["seed"], "predecessor": predecessor,
                                               "cpu_seconds": cpu() - start, "replay": result})
        print("boundary independent replay", result, flush=True)
        return
    raise RuntimeError("no eligible full-layout proof")


if __name__ == "__main__":
    main()
