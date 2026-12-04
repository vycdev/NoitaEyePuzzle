"""Check W301-local artifact sizes and decisive replay receipts."""
from decision_runner import BULK, OUT, read_json, save, sha, utc


def proof_receipts(payload):
    if isinstance(payload, dict):
        if payload.get("proof_sha256") and payload.get("decision") == "NO":
            yield payload
        if "queries" in payload:
            for receipt in payload["queries"].values():
                yield from proof_receipts(receipt)


def role_summary(arm):
    global_result = read_json(OUT / f"{arm}_roles.json")
    local = read_json(OUT / f"{arm}_local_roles.json")
    price = read_json(OUT / f"{arm}_priced_roles.json")
    roles = [set(map(int, row)) for row in global_result["possible"]]
    blocked = [set(map(int, row)) for row in global_result["blocked"]]
    for a in map(int, local["newly_witnessed_exceptional_roles"]):
        roles[a].add(1)
    for a in map(int, price["witnessed"]):
        roles[a].add(1)
    for a in map(int, price["excluded"]):
        blocked[a].add(1)
    if arm == "first9":
        extra = read_json(OUT / "first9_conditioned_roles.json")
        for a in map(int, extra["witnessed"]):
            roles[a].add(1)
        for a in map(int, extra["excluded"]):
            blocked[a].add(1)
    assert all(not (possible & excluded) for possible, excluded in zip(roles, blocked))
    return {
        "witnessed_roles": sum(len(eligible) for eligible in roles),
        "excluded_roles": sum(len(impossible) for impossible in blocked),
        "forced_strict": [a for a, status in enumerate(blocked) if 1 in status],
        "forced_exceptional": [a for a, status in enumerate(blocked) if 0 in status],
        "open_roles": [[a, role] for a in range(83) for role in range(2)
                       if role not in roles[a] and role not in blocked[a]],
    }


def main():
    choices = {"first9": 8, "first5": 10}
    bare = {"first9": 17, "first5": 18}
    for arm, expected in choices.items():
        historical = read_json(OUT / f"{arm}_inputs.json")
        current = read_json(OUT / f"{arm}_main_e{expected}.json")
        assert historical["priced_lower"] == expected
        assert historical["verified_bare"]["slots"] == bare[arm]
        reported = current["replay_witness"]
        assert reported["exceptions"] == expected and reported["slots"] == 27
        assert reported["literal_prefix_states_across_sources"] == 55_944
    assert read_json(OUT / "first5_bare17.json")["decision"] == "NO"
    assert read_json(OUT / "first5_bare_prefix.json")["pivot"] == 11

    artifact = {}
    paths = sorted(path for path in OUT.iterdir()
                   if path.is_file() and path.name != "verification.json")
    for path in paths:
        assert path.suffix == ".json" and path.stat().st_size < 1 << 20
        for receipt in proof_receipts(read_json(path)):
            proof = BULK / f"{receipt['stem']}.proof"
            assert proof.stat().st_size == receipt["proof_bytes"]
            assert sha(proof) == receipt["proof_sha256"]
            artifact[proof.name] = {"sha256": sha(proof), "bytes": proof.stat().st_size}

    for arm in (*choices, "merge12", "merge13", "merge23", "independent"):
        for route in ("physical", "csv"):
            for lead in ((1,) if arm == "independent" else (1, 2)):
                path = BULK / f"{arm}_{route}_{lead}.bin"
                artifact[path.name] = {"sha256": sha(path), "bytes": path.stat().st_size}
    sizes = {path.name: path.stat().st_size for path in paths}
    assert sum(sizes.values()) < 5 << 20
    report = {
        "utc": utc(),
        "schema": "W301 exact-cover receipts",
        "exceptions_at_27": choices,
        "bare_minimum": bare,
        "role_summary": {arm: role_summary(arm) for arm in choices},
        "other_result_files": len(paths),
        "other_result_bytes": sum(sizes.values()),
        "largest_other_result": max(sizes, key=sizes.get),
        "largest_other_result_bytes": max(sizes.values()),
        "bulk_under_generated_work_W301": artifact,
    }
    save("verification", report)
    manifest = OUT / "verification.json"
    assert manifest.stat().st_size < 1 << 20
    assert manifest.stat().st_size + sum(sizes.values()) < 5 << 20
    print({k: v for k, v in report.items() if k != "bulk_under_generated_work_W301"}, flush=True)


if __name__ == "__main__":
    main()
