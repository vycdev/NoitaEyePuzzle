"""Audit the completed W432 receipts and pin the reproducible inputs."""

from hashlib import sha256
from pathlib import Path

from bank import CAP, GENERATED, RESULTS, ROOT, load, save


def pin(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": sha256(data).hexdigest()}


def receipt():
    files = ("controls.json", "frontier.json", "sat_controls.json", "radius_controls.json", "companions.json")
    controls, frontier, sat_controls, radius_controls, companions = [load(RESULTS / name) for name in files]
    search_cpu = controls["cpu"] + frontier["search_cpu"] + sat_controls["cpu"] + companions["search_cpu"]
    search_cpu += radius_controls["controller_cpu"]
    search_cpu += sum(r["cpu"] for row in radius_controls["controls"] for r in row["runs"])
    replay_cpu = frontier["replay_cpu"] + companions["replay_cpu"]
    used = set(files)
    if (RESULTS / "core_controls.json").exists():
        used.add("core_controls.json")
        search_cpu += load(RESULTS / "core_controls.json")["cpu"]
    decisions = []
    for ordinal in range(7):
        bound = frontier["cases"][ordinal]
        assert ordinal == bound["ordinal"] == companions["cases"][ordinal]["ordinal"]
        row = {"ordinal": ordinal, "mask": bound["mask"], "clique_bound": len(bound["clique"]),
               "graph_color_count": companions["cases"][ordinal]["colors"],
               "candidates": {}, "main_passes": {}}
        feasible = bound["first_step_optimized"] <= CAP
        excluded = len(bound["clique"]) > CAP
        for label in ("chart", "branch", "sat", "coupled"):
            name = f"{label}{ordinal}.json"
            run = load(RESULTS / name)
            assert run["ordinal"] == ordinal and run["mask"] == row["mask"]
            used.add(name)
            search_cpu += run["search_cpu"]
            replay_cpu += run["replay_cpu"]
            row["main_passes"][label] = run["status"]
            if "witness" in run:
                upper = run["replay"]["literal"]["distinct_physical_maps"]
                assert upper == len({shift for _, shift in run["witness"]["action_scalars"]})
                assert run["replay"]["literal"]["deck_reads"] == 1027
                assert run["replay"]["literal"]["reachable_orbit_size"] == 83
                assert run["status"] == ("FEASIBLE" if upper <= CAP else "UNKNOWN")
                row["candidates"][label] = upper
                feasible |= upper <= CAP
            if run["status"] in ("EXCLUDED", "EXHAUSTED"):
                assert (label == "sat" and run["proof"]) or (label == "branch" and run["verified_nodes"])
                excluded = True
        name = f"radius{ordinal}.json"
        neighborhood = load(RESULTS / name)
        used.add(name)
        assert neighborhood["ordinal"] == ordinal and neighborhood["mask"] == row["mask"]
        search_cpu += neighborhood["search"]["cpu"]
        replay_cpu += neighborhood["replay"]["cpu"] + neighborhood["controller_cpu"]
        row["radius"] = neighborhood["status"]
        row["radius_minimum"] = neighborhood["search"]["minimum"]
        core_name = f"core{ordinal}.json"
        if (RESULTS / core_name).exists():
            used.add(core_name)
            core = load(RESULTS / core_name)
            assert core["ordinal"] == ordinal and core["mask"] == row["mask"]
            search_cpu += core["search_cpu"]
            replay_cpu += core["replay_cpu"]
            row["core_condition"] = core["status"]
            if core["status"] == "EXHAUSTED":
                assert core["verified_nodes"] and core["proof"]
                excluded = True
        assert not (feasible and excluded)
        row["status"] = "FEASIBLE" if feasible else "EXCLUDED" if excluded else "UNKNOWN"
        decisions.append(row)
    assert search_cpu <= 3600 and replay_cpu <= 700

    relative = ("data/derived/messages.json", "data/derived/trigrams.csv", "results/work/W422/frontier.json",
                "results/work/W422/classification.json")
    source_files = ("bank.py", "branch.py", "qualify_bank.py", "run_bank.py", "residue_cnf.py",
                    "chart.cpp", "coupled_chart.cpp", "companions.py", "radius.cpp", "radius.py",
                    "core_branch.py", "receipt.py")
    pins = {name: pin(ROOT / name) for name in relative}
    sources = {f"scripts/work/W432/{name}": pin(ROOT / "scripts/work/W432" / name) for name in source_files}
    bulk = {}
    for i, row in enumerate(decisions):
        for label, ext in (("case", "txt"), ("chart", "txt"), ("coupled", "txt"), ("sat", "cnf")):
            path = GENERATED / f"{label}{i}.{ext}"
            bulk[str(path.relative_to(ROOT))] = pin(path)
        assert bulk[f"generated/work_W432/case{i}.txt"]["sha256"] == frontier["cases"][i]["native_input_sha256"]
        sat = load(RESULTS / f"sat{i}.json")
        assert bulk[f"generated/work_W432/sat{i}.cnf"] == {
            "bytes": sat["cnf"]["size"], "sha256": sat["cnf"]["sha256"]}

    proof_entries = sorted(p for p in RESULTS.iterdir() if p.name.startswith(("branch_proof", "core_proof")))
    used.update(p.name for p in proof_entries)
    sizes = {name: (RESULTS / name).stat().st_size for name in sorted(used)}
    assert all(n < 2 ** 20 for n in sizes.values())
    out = {"decisions": decisions, "known_search_cpu": search_cpu, "known_replay_cpu": replay_cpu,
           "inputs": pins, "sources": sources, "ignored_bulk": bulk, "compact_results_bytes": sizes,
           "ignored_bulk_command_reference": str(Path("notes/work/WORK_W432.md"))}
    save(RESULTS / "receipt.json", out)
    assert sum(sizes.values()) + (RESULTS / "receipt.json").stat().st_size < 5 * 2 ** 20
    print("known CPU seconds", round(search_cpu, 3), round(replay_cpu, 3),
          "compact bytes", sum(sizes.values()), flush=True)


if __name__ == "__main__":
    receipt()
