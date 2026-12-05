"""Audit exact sealed RUP bytes with all verified additions retained."""

from certify import GEN, RESULTS, cpu, native_check, sha_formula
from framing import digest, read, save
from onehot import clause_set, encode, independent_base, tapes


def main():
    outcomes = read(RESULTS / "controls.json")["packets"]
    output = RESULTS / "retained_shuffles.json"
    if output.exists():
        raise FileExistsError(output)
    records = []
    for i in (0, 1):
        starting = cpu()
        fixture = outcomes[i]
        control_file = GEN / f"controls_{374000 + i}.json"
        assert fixture["control"]["sha256"] == digest(control_file)
        packet = read(control_file)["shuffle"]
        original = fixture["shuffles"][0]
        rows = tapes(packet, 0, 25, independent=True)
        a, n, *_ = encode(rows)
        b, m = independent_base(rows)
        assert n == m and clause_set(a) == clause_set(b)
        assert sha_formula(a) == original["formula_sha256"]
        proof = GEN / f"shuffle_{374100 + i}_phase0.rup.gz"
        assert digest(proof) == original["proof"]["sha256"]
        replayed = native_check(b, m, proof, f"retained_shuffle_{374100 + i}", 40 - (cpu() - starting),
                                retain=True)
        if i == 0:
            assert replayed["status"] == "UNSAT" and replayed["additions"] == original["replay"]["additions"]
        row = {"seed": 374100 + i, "phase": 0, "source_status": original["status"],
               "formula_sha256": original["formula_sha256"], "proof_sha256": original["proof"]["sha256"],
               **replayed, "total_audit_cpu": cpu() - starting}
        records.append(row)
        save(output, {"records": records, "audit_cpu": sum(r["total_audit_cpu"] for r in records)})
        print(row, flush=True)


if __name__ == "__main__":
    main()
