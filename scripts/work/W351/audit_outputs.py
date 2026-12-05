"""Reload the saved W351 controls and graph decisions from their receipts."""

from collections import Counter
import json
from time import process_time

from column_repair import eye_menu, first_collision
from constructive_cover import direct_cover
from repair_witness import hit_candidate, smallest_supports
from screen import RECIPES, RESULTS, graph_inputs, save
from split_start import replay_certificate
from tagged_decks import verify_physical


def receipt(name, suffix=""):
    path = RESULTS / f"{name}{suffix}.json"
    return json.loads(path.read_text()) if path.is_file() else None


def inspect_shared_example(proof, menu, words, rows):
    suffix = Counter()
    notes = []
    terms = {(p, t): coefficient for p, t, coefficient in proof["terms"]}
    for p, row in enumerate(rows):
        carry = 0
        for t in range(len(row), 0, -1):
            carry += terms.get((p, t), 0)
            if carry:
                suffix[words[p][t - 1]] += carry
                assert t >= 2
                notes.append({"cell": [p, t], "transition": [row[t - 2], row[t - 1]],
                              "weight": carry, "action": words[p][t - 1]})
    assert not any(suffix.values())
    by_action = {}
    for pair in notes:
        by_action.setdefault(pair["action"], []).append(pair)
    direct = []
    for entries in by_action.values():
        cells = [tuple(entry["cell"]) for entry in entries]
        assert len(cells) == 2
        common = set(menu.members[cells[0]]) & set(menu.members[cells[1]])
        assert common
        direct.append({"observed_displacements": sorted(entries, key=lambda x: x["cell"]),
                       "column_ids": sorted(common), "anchor_columns": sorted(common & menu.anchors)})
    return sorted(direct, key=lambda x: x["observed_displacements"][0]["cell"])


def run():
    report = {}
    for catalogue in RECIPES:
        for scope in ("all", "anchor"):
            started = process_time()
            name = f"{catalogue}_{scope}"
            words, rows, other_words, other_rows, graph = graph_inputs(catalogue, scope)
            original = receipt(name)
            tagged = receipt(name, "_tagged")
            assert original["direct_links"] == tagged["checked_links"] == graph["direct_links"]
            alphabet = tuple(sorted(set().union(*rows)))
            checked = {}
            cpu = {"primary": original["cpu_seconds"], "arbitrary_decks": tagged["cpu_seconds"],
                   "opening_audit": receipt("opening_transfer")["scopes"][name]["cpu_seconds"]}
            for domain, modulus in (("field", 83), ("integers", None)):
                checked[f"tagged_{domain}_terms"] = sum(
                    replay_certificate(c, other_words, other_rows, modulus, retag=True)
                    for c in tagged[domain]["star_certificates"])
            if tagged["status"] == "FEASIBLE":
                independent = verify_physical(tagged["witness"], other_words, other_rows, alphabet)
                assert all(independent[k] == value for k, value in tagged["replay"].items())
                assert independent["reachable_orbit_size"] == 83
                checked["arbitrary_deck_witness"] = independent
                orbit = receipt(name, "_orbit")
                assert orbit["checked_links"] == graph["direct_links"]
                cpu["orbit_minimum"] = orbit["cpu_seconds"]
                if "witness" in orbit:
                    replay = verify_physical(orbit["witness"], other_words, other_rows, alphabet)
                    assert replay == orbit["replay"]
                    checked["minimum_orbit_witness"] = replay
                reset = receipt(name, "_reset_groups")
                assert reset["checked_links"] == graph["direct_links"]
                cpu["reset_groups"] = reset["cpu_seconds"]
                merge = receipt(name, "_reset_merge")
                if merge:
                    cpu["reset_merge"] = merge["cpu_seconds"]
                repartition = receipt(name, "_repartition")
                if repartition:
                    cpu["reset_repartition"] = repartition["cpu_seconds"]
                if "selected" in reset or merge:
                    if repartition:
                        chosen = repartition["selected"]
                        expected = chosen.get("replay", merge["replay"])
                    elif merge:
                        chosen = merge["selected"]
                        expected = merge["replay"]
                    else:
                        chosen = reset["selected"]
                        expected = chosen["replay"]
                    checked["grouped_reset_witness"] = verify_physical(
                        chosen["witness"], other_words, other_rows, alphabet)
                    assert checked["grouped_reset_witness"] == expected
            else:
                assert scope == "all" and tagged["status"] == "INTEGER_COLLISION"
                menu, independent, _, _ = eye_menu(catalogue)
                other_menu_words, _ = independent(set(menu.columns))
                support = next(c for c in tagged["integers"]["star_certificates"]
                               if c["cards"] == [[8, 9], [8, 19]])
                checked["shared_integer_example"] = inspect_shared_example(support, menu, other_menu_words, rows)
                repair = receipt(catalogue, "_column_repair")
                cpu["column_repair"] = repair["cpu_seconds"]
                extra = receipt(catalogue, "_repair_witness")
                if extra:
                    cpu["repair_witness"] = extra["cpu_seconds"]
                    chosen = extra["selected"]
                else:
                    chosen = repair["selected"]
                if catalogue == "constructive_100_2":
                    proofs = repair["states"] + extra["new_proofs"]
                    for stage in ("constructive_cover", "constructive_cover_expanded",
                                  "constructive_retention", "constructive_incremental"):
                        candidate = receipt(stage)
                        if candidate is None:
                            continue
                        cpu[stage] = candidate["cpu_seconds"]
                        proofs.extend(candidate.get("new_proofs", ()))
                        if ("selected" in candidate
                                and len(candidate["selected"]["deletions"]) < len(chosen["deletions"])):
                            chosen = candidate["selected"]
                    supports = smallest_supports(proofs)
                    for support, proof in supports.items():
                        rebuilt, _ = independent(menu.anchors | set(support))
                        replay_certificate(proof, rebuilt, rows, None, retag=True)
                    lower = receipt("constructive_cover_expanded")["lower_bound"]
                    possible, nodes = direct_cover(supports, lower - 1, process_time() + 15)
                    assert not possible
                    assert hit_candidate(supports, menu.removable, lower - 1, (), process_time() + 15) is None
                    retained = receipt("constructive_retention")["retained"]
                    bound_words, _ = independent(menu.anchors | set(retained))
                    assert lower == len(menu.removable) - len(retained)
                    assert first_collision(menu, bound_words, process_time() + 10) is None
                    checked["constructive_lower_bound"] = {
                        "replayed_minimal_supports": len(supports), "independent_cover_nodes": nodes,
                        "deletions": lower, "retained_integer_collision_free": len(retained),
                    }
                kept = menu.anchors | (menu.removable - set(chosen["deletions"]))
                derived, links = independent(kept)
                assert links == chosen["replayed_links"]
                checked["repaired_witness"] = verify_physical(chosen["witness"], derived, rows, alphabet)
                assert checked["repaired_witness"] == chosen["replay"]
            cpu["final_replay"] = process_time() - started
            assert sum(cpu.values()) < 500
            report[name] = {"checks": checked, "cpu_seconds": cpu, "total_cpu_seconds": sum(cpu.values())}
    artifacts = [p for p in RESULTS.iterdir() if p.suffix == ".json" and p.stem != "output_audit"]
    sizes = [p.stat().st_size for p in artifacts]
    assert max(sizes) < 2 ** 20 and sum(sizes) < 5 * 2 ** 20
    save("output_audit", {**report, "artifact_budget_excluding_audit": {
        "files": len(sizes), "total_bytes": sum(sizes), "largest_bytes": max(sizes),
    }})
    print({name: round(x["total_cpu_seconds"], 3) for name, x in report.items()})


if __name__ == "__main__":
    run()
