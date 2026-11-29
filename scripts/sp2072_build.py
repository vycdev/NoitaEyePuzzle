"""Check historical hashes and reproduce the two true-move clock controls."""

from time import process_time

from sc2071_clocks import child_cpu, errors
from sp2072_common import (BUILD, PREVIOUS, ROOT, WORK, checkpoint, enter, historical_programs,
                           pin, previous_design, read, verify, write)


def main():
    enter("STAGE0")
    assert read(WORK.parent / "LEDGER_CHECK.json")["exact_repeat"] is False
    import sc2071_build
    import sc2071_est
    import sc2071_force

    start = process_time() + child_cpu()
    with historical_programs():
        build = sc2071_build.rebuild()
        native = dict(est=sc2071_est.build(), force=sc2071_force.build())
        archived = read(PREVIOUS / "BUILD.json")
        for row in archived["binaries"] + archived["archived_build"]["hashes"]:
            verify(row, BUILD / row["path"].rsplit("/", 1)[-1])
        for role, receipt in (("est", "ESTIMATOR_DESIGN"), ("force", "TOLERANCE_PLAN")):
            pins = read(PREVIOUS / f"{receipt}.json")["build"]
            for field in ("source", "binary"):
                verify(pins[field], ROOT / native[role][field]["path"])
        toys = sc2071_force.toys()

        design = {}
        for tag, sheet, trace in previous_design():
            oracle = trace["true_move_oracle"]
            result = sc2071_est.estimate(trace["input"], oracle_move=oracle["move"])
            actual = errors(result, trace["true_clocks"])
            assert actual == sheet["oracle_errors"]
            assert result["claims"] == oracle["claims"]
            path = WORK / f"oracle-{tag}.json"
            write(path, result)
            design[tag] = dict(input_trace=sheet["trace"], reproduced=pin(path), errors=actual)

    counts = {field: sum(row["errors"][field] for row in design.values())
              for field in ("space_count", "dropped", "inserted")}
    assert (counts["dropped"], counts["space_count"]) == (6, 360)
    checkpoint("STAGE0", status="PASS", build=pin(WORK.parent / "BUILD.json"),
               rebuild_hashes=native, known_key=build["known_key"], forcer_toys=toys,
               design_counts=counts, design=design, cpu_s=process_time() + child_cpu() - start)


if __name__ == "__main__":
    main()
