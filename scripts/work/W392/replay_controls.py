"""Cross-check proof restoration on deliberately aggressive deletion streams."""

from itertools import combinations

from common import GEN, RESULTS, cpu, load, save
from guarded import engine, proof_lines
from incremental_rup import verify
from native_replay import COMPILER_INPUT, EXECUTABLE, TARGET, native
from qualify392 import write_proof
from common import sha


def pigeonholes(holes):
    def flag(pigeon, hole):
        return pigeon * holes + hole + 1

    clauses = [tuple(flag(pigeon, h) for h in range(holes)) for pigeon in range(holes + 1)]
    for h in range(holes):
        clauses.extend((-flag(p, h), -flag(q, h)) for p, q in combinations(range(holes + 1), 2))
    return clauses, holes * (holes + 1)


def main():
    start = cpu()
    native_qualification = load(TARGET)["qualification"]
    assert native_qualification["checker_source_sha256"] == sha(COMPILER_INPUT)
    assert native_qualification["checker_binary_sha256"] == sha(EXECUTABLE)
    checks = []
    for holes in (4, 5):
        clauses, top = pigeonholes(holes)
        with engine(clauses) as kernel:
            assert kernel.solve() is False
            originals = proof_lines(kernel)
        altered = []
        for line in originals:
            if not line.startswith("d "):
                altered.append(line)
                if line.strip() != "0":
                    altered.append(f"d {line}")
        path = GEN / f"delete_every_{holes}.rup.gz"
        write_proof(path, altered)
        optimized = native(clauses, top, path, 4, work_stem="mutation_check")
        incremental = verify(clauses, top, path, 4)
        assert optimized["status"] == incremental["status"] == "UNSAT"
        assert optimized["additions"] == incremental["additions"]
        checks.append({"holes": holes, "proof_sha256": sha(path),
                       "native": optimized, "incremental": incremental})
    assert any(r["native"]["restored"] > 0 for r in checks)
    save(RESULTS / "replay_controls.json", {"records": checks, "cpu_seconds": cpu() - start})
    print(checks, flush=True)


if __name__ == "__main__":
    main()
