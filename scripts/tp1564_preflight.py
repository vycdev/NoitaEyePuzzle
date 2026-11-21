"""Pin the frozen inputs and compare the archived 1560 EN0 build paths."""
from pathlib import Path
import shutil

from tp1564_runtime import (ARCHIVE, OLD_WORK, OUT, PREFLIGHT, WORK, awake, checked,
                            checkpoint, pin, read, start, verify, worker, write)
from tp1564_ties import derive


ARMS = ("tied", "untied")


def copy_pinned(spec, destination, fallback=None):
    source = Path(spec["path"])
    if not source.is_file() and fallback is not None:
        source = fallback
    verify(dict(spec, path=str(source)))
    shutil.copy2(source, destination)
    return verify(dict(spec, path=str(destination)))


def pins():
    old = read(ARCHIVE / "PINS.json")
    frozen = {name: verify(spec) for name, spec in old["frozen"].items()}
    for name in ("ug1560_followup", "ug1560_worker", "ug1560_decode", "ug1560_runtime",
                 "ug1560_run", "ug1560_cohort", "ug1560_sources", "eg1547_sources",
                 "fg1389_sources", "fg1412_sources", "gt1542_sources", "ro1475_sources"):
        path = Path(f"scripts/{name}.py")
        frozen[str(path)] = pin(path)
    for row in read(ARCHIVE / "PREFREEZE.json")["wrapper"]:
        assert frozen[row["path"]] == verify(row)
    for field in ("geometry", "contract", "core"):
        record = read(ARCHIVE / "PREFREEZE.json")[field]
        frozen[record["path"]] = verify(record)
    prior = Path("/Users/vycdev/code/NoitaEyePuzzle-lane3/generated/tt1554/assets")
    assets = {name: copy_pinned(spec, WORK / "assets" / name, prior / name)
              for name, spec in old["assets"].items()}
    exporter = copy_pinned(old["exporter"], WORK / "assets/root_export",
                           prior / "root_export")
    replay = WORK / "replay"
    for source in (Path("scripts/eg1279_priors.py"), Path("scripts/tk1310_common.py"),
                   Path("results/eyegeom_1279_20261110/EYE_GEOMETRY.json")):
        dest = replay / source
        dest.parent.mkdir(parents=True, exist_ok=True)
        copy_pinned(frozen[str(source)], dest)
    builds = {}
    for name, row in read(ARCHIVE / "STAGE5.json")["builds"].items():
        dest = replay / "generated/tk1310" / f"{name}.dylib"
        dest.parent.mkdir(parents=True, exist_ok=True)
        builds[name] = copy_pinned(row["binary"], dest)
    result = dict(frozen=frozen, assets=assets, exporter=exporter, blind_binaries=builds,
                  arm=old["arm"], seed=old["seed"], certificate_limit=old["certificate_limit"],
                  controller=old["controller"], selector="C1", trim_cells=4, repair_limit=5000)
    assert (result["arm"], result["seed"], result["certificate_limit"]) == ("E+P", 1409, 400)
    write(OUT / "PINS.json", result)


def stage0():
    deadline = start() + PREFLIGHT
    assert awake() < deadline
    checkpoint("STAGE0_START", status="RUNNING")
    pins()
    archive = read(ARCHIVE / "STAGE5_EN0.json")
    cohort = read(ARCHIVE / "COHORT.json")
    old_en0 = cohort["plants"]["en0"]
    packet, root, answer = [verify(old_en0[field])["path"]
                            for field in ("packet", "root", "answer_commitment")]
    old_ties = verify(archive["derivation"]["ties"])
    verification = derive([("archive-en0", packet, 1560000)], deadline)["archive-en0"]
    assert verification["ties"]["sha256"] == old_ties["sha256"]
    assert verification["ciphertext_sha256"] == archive["derivation"]["ciphertext_sha256"]
    for field in ("blind_sha256", "alternatives_sha256"):
        assert verification["pipeline"][field] == archive["derivation"]["pipeline"][field]
    jobs, outputs = [], {}
    for arm in ARMS:
        outputs[arm] = WORK / "outputs" / f"archive-en0-{arm}-formula.json"
        ties = verification["ties"]["path"] if arm == "tied" else "-"
        jobs.append(worker(f"archive-en0-{arm}", 180, "keyed", packet, root, answer,
                           outputs[arm], ties, "digest"))
    timing = checked(jobs, deadline)
    formulas = {}
    for arm, output in outputs.items():
        row = read(output)
        historical = archive["runs"][arm]
        snapshot = read(verify(historical["solver_snapshot"])["path"])
        signature = row["formula"]
        assert signature["counts"] == historical["initial_cnf"] == snapshot["initial_cnf"]
        assert signature["families"] == snapshot["initial_families"]
        assert signature["topology"] == {
            key: value for key, value in snapshot["topology"].items()
            if key not in {"text_blocking_clauses", "deferred_match_literals"}
        }
        timing[f"archive-en0-{arm}"]["solver_conflicts"] = row["solver_conflicts"]
        formulas[arm] = dict(row, snapshot=historical["solver_snapshot"], archived_inventory_match=True)
    assert formulas["untied"]["formula"]["ordered_clauses_sha256"] != formulas["tied"]["formula"]["ordered_clauses_sha256"]
    toy_out = WORK / "outputs/toy.json"
    toy_timing = checked([worker("toy", 60, "toy", toy_out)], deadline)["toy"]
    toy = read(toy_out)
    toy_timing["solver_conflicts"] = toy["solver_conflicts"]
    assert (toy["cards"], toy["keys"], toy["texts"]) == (7, 80, 4)
    pilot = cohort["plants"]["fi0"]
    assert read(ARCHIVE / "STAGE4.json")["plants"]["fi0"]["read"]
    for field in ("packet", "root", "answer_commitment"):
        verify(pilot[field])
    checkpoint("STAGE0", status="PASS", tie_rebuild=verification, formulas=formulas,
               historical_clause_digests_published=False, formula_timings=timing,
               toy=dict(toy, timing=toy_timing), pilot=pilot)


if __name__ == "__main__":
    try:
        stage0()
    except Exception as error:
        checkpoint("STAGE0_ERROR", status="STOPPED", error=repr(error))
        raise
