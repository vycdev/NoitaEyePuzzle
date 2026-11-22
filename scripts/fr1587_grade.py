"""Grade fully sealed synthetic reader searches in a separate evaluator process."""
from statistics import median

from fm1577_common import read, replay, seen_entries
from fr1587_runtime import INPUT, OUT, PRIOR, REFUTER, ROOT, checkpoint, pin
from wl1585_coordinates import conjugate, reposition

PLANTS = ("en0", "en1", "fi0", "fi1")
UNSAT = {"UNSAT", "UNSAT_ROOT"}


def grade(cert, truth, base):
    n = base["n"]
    readers = cert["readers"]
    assert replay(base | {"sites": readers}, cert, "W4") == 9
    assert cert["plaintext"] == truth["plaintext"] == base["crib"]
    shift = (readers[0]-truth["readers"][0]) % n
    rotated = all((old+shift) % n == new for old, new in zip(truth["readers"], readers, strict=True))
    offsets = [(i+shift) % n for i in range(n)]
    moves = [conjugate(row, offsets) for row in truth["T"]]
    names = reposition(truth["q"], offsets)
    visible = seen_entries(truth, truth["readers"])
    visible_matches = (sum(cert["T"][x][offsets[site]] == moves[x][offsets[site]] for x, site in visible)
                       if rotated else None)
    return dict(same_readers=readers == truth["readers"], ring_rotation=shift if rotated else None,
                exact_visible_move_entries_after_rotation=visible_matches, visible_move_entries=len(visible),
                exact_reset_names_after_rotation=sum(x == y for x, y in zip(cert["q"], names, strict=True))
                if rotated else None, equivalent_on_all_nine_messages=True)


def run_stats(values):
    if not values:
        return dict(count=0)
    return dict(count=len(values), min=min(values), median=median(values), max=max(values))


def main():
    stage = read(OUT / "STAGE1.json")
    assert stage["status"] in {"SEALED", "SOUNDNESS_ALARM"}
    free = read(OUT / "STAGE2.json") if (OUT / "STAGE2.json").exists() else {}
    tallies, free_grade = {}, {}
    all_wrong_awake, all_wrong_cpu = [], []
    for plant in PLANTS:
        base = read(INPUT / f"{plant}.json")
        if plant == "fi0":
            old = read(PRIOR / "PANEL_PAIR.json")["runs"]["panel-fi0"]
            data = read(REFUTER / "REFUTE_fi0.json")
            assert data["survivors"] == [old["layout"]] and data["layouts"] == 82 and not data["unscanned"]
            assert all(row["status"] in UNSAT for row in data["rows"] if row["layout"] != old["layout"])
            certs = {old["layout"]: [dict(certificate=pin(PRIOR / "CERT_panel-fi0.json"),
                                          awake_seconds=old["timing"]["awake_seconds"],
                                          cpu_seconds=old["timing"]["cpu_seconds"])]}
            tally = dict(verdict="RECOVERED", counts={"SAT": 1, "UNSAT": 0},
                         final={old["layout"]: "SAT"}, archived_refuter_exclusions=81,
                         source=pin(PRIOR / "PANEL_PAIR.json"))
            runs = {}
        else:
            seal = read(OUT / f"SEAL_{plant.upper()}.json")
            closed = read(OUT / f"CLOSED_{plant.upper()}.json")
            for item in seal["source_hashes"]:
                assert item == pin(ROOT / item["path"])
            assert seal["frozen_order"] == list(closed["final"])
            assert seal["utc"] <= closed["utc"]
            runs = closed["runs"]
            certs = {lay: [row for row in rows if row["status"] == "SAT"]
                     for lay, rows in runs.items() if lay in closed["certified"]}
            tally = {field: closed[field] for field in ("verdict", "counts", "final")}
        # The evaluator file is opened only after both sweep stages are sealed.
        answer = ROOT / "generated/wr1580/answers" / f"{plant}.json"
        truth = read(answer)
        assert replay(base | {"sites": truth["readers"]}, truth, "W4") == 9
        grades = {}
        for layout, entries in certs.items():
            grades[layout] = []
            for row in entries:
                item = row["certificate"]
                cert = read(ROOT / item["path"])
                assert item == pin(ROOT / item["path"])
                grades[layout].append(dict(certificate=item, awake_seconds=row["awake_seconds"],
                                           cpu_seconds=row["cpu_seconds"], **grade(cert, truth, base)))
        wrong = [row for lay, rows in runs.items() if lay != truth["layout"]
                 for row in rows if row["status"] in UNSAT]
        first_wrong = [min((row for row in rows if row["status"] in UNSAT),
                           key=lambda row: row["awake_seconds"])
                       for lay, rows in runs.items() if lay != truth["layout"]
                       and any(row["status"] in UNSAT for row in rows)]
        wrong_awake = [row["awake_seconds"] for row in first_wrong]
        wrong_cpu = [row["cpu_seconds"] for row in first_wrong]
        all_wrong_awake.extend(wrong_awake)
        all_wrong_cpu.extend(wrong_cpu)
        tallies[plant] = tally | dict(planted_layout=truth["layout"], certificates=grades,
                                     wrong_layout_refutations=run_stats(wrong_awake),
                                     wrong_layout_refutations_cpu=run_stats(wrong_cpu),
                                     wrong_layout_refutation_run_count=len(wrong),
                                     times_for_true_layout=runs.get(truth["layout"], []))
        free_row = free.get("results", {}).get(plant, {})
        if free_row.get("status") == "SAT":
            item = free_row["certificate"]
            assert item == pin(ROOT / item["path"])
            free_cert = read(ROOT / item["path"])
            free_grade[plant] = grade(free_cert, truth, base)
    recovered = sum(row["verdict"] == "RECOVERED" and
                    list(row["certificates"]) == [row["planted_layout"]]
                    for row in tallies.values())
    partial = any(row["certificates"] for name, row in tallies.items() if name != "fi0")
    verdict = ("SWEEP-4OF4" if recovered == 4 else "SWEEP-3OF4" if recovered == 3 else
               "SWEEP-PARTIAL" if partial or recovered > 1 else "SWEEP-FAIL")
    checkpoint("GRADE", status="GRADED", verdict=verdict, recovered=recovered,
               plants=tallies, wrong_layout_refutations=run_stats(all_wrong_awake),
               wrong_layout_refutations_cpu=run_stats(all_wrong_cpu),
               free_verdict=free.get("status", "NOT_RUN"), free_grade=free_grade)


if __name__ == "__main__":
    main()
