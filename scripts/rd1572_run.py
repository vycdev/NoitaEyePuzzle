"""Run the frozen-input and exactness stages of ROWDOM43."""
from pathlib import Path
import os
import shutil
import sys

from rd1572_runtime import GIB, OUT, PYTHON, ROOT, RSS_CAP, WORK
from rd1572_runtime import checkpoint, child, children, setup
from sc1409_replay_io import pin, read, verify, write

REFERENCE = Path("results/decktext83_1568_20261121")
ORIGIN = ROOT.with_name("NoitaEyePuzzle-lane3") / "generated"
WORKER = ROOT / "scripts/rd1572_worker.py"
LANGUAGES = ("en", "fi")
HISTORICAL = Path("results/tiecore360_1549_20261121/PINS.json")


def paths(label):
    return [WORK / "inputs" / f"{label}{suffix}" for suffix in (".json", ".root.json")]


def answer(label):
    return WORK / "answers" / ("-".join(label.split("-")[:2]) + ".json")


def copy_pin(spec, source, path):
    assert source.is_relative_to(ORIGIN)
    shutil.copyfile(source, path)
    return verify(dict(spec, path=str(path.relative_to(ROOT))))


def stage0():
    checkpoint("STAGE0_START", status="RUNNING", physical_memory_bytes=
               os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE"),
               workers=2, threads_per_child=1, rss_cap_bytes=RSS_CAP, disk_floor_bytes=6 * GIB)
    reference = read(REFERENCE / "STAGE0.json")
    old = read(HISTORICAL)
    frozen = [verify(row) for row in reference["frozen"]["frozen"]]
    assert all({key: row[key] for key in ("path", "bytes", "sha256")} in frozen
               for row in old["dependencies"] + list(old["archive"].values()))
    assets = {}
    for entry in old["assets"]:
        spec = entry["local"]
        name = Path(spec["path"]).name
        assert spec["sha256"] == reference["frozen"]["assets"][name]["sha256"]
        assets[name] = copy_pin(spec, ORIGIN / "cg1551/solver/assets" / name,
                                WORK / "assets" / name)
    exporter = copy_pin(reference["frozen"]["exporter"], ORIGIN / "cg1551/root_export",
                        WORK / "root_export")
    (WORK / "root_export").chmod(0o700)
    packets = {}
    for size in (29, 37, 43, 57):
        for lang in LANGUAGES:
            label = f"{size}-{lang}"
            plant = reference["plants"][label]
            item = copy_pin(plant["answer"], ORIGIN / plant["answer"]["path"].removeprefix("generated/"),
                            answer(label))
            inputs = {}
            for mode in ("full", "7_8"):
                inputs[mode] = {}
                for field, spec in plant["modes"][mode]["files"].items():
                    name = Path(spec["path"]).name
                    inputs[mode][field] = copy_pin(spec, ORIGIN / "dt1568/inputs" / name,
                                                   WORK / "inputs" / name)
            packets[label] = dict(answer=item, modes=inputs)
    write(WORK / "runs/input-pins.json", dict(assets=assets, exporter=exporter, packets=packets))
    counts = read(REFERENCE / "STAGE1.json")["formula_rows"]["43"]["full"]["cells"]
    formulas = {}
    from rd1572_worker import local_case
    from ds1484_packets import replay
    from nm1399_run import physical
    from sc1409_sat import SEED
    import pysolvers

    assert SEED == 1409 and any(Path(row["path"]).resolve() == Path(pysolvers.__file__).resolve()
                               for row in frozen)
    assert any(Path(row["path"]).resolve() == PYTHON.resolve() for row in frozen)
    for lang in LANGUAGES:
        label = f"43-{lang}-full"
        packet, root = paths(label)
        case = local_case(packet)
        truth = read(answer(label))
        assert len(replay(case.packet(), truth)) == 1027
        physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)
        dest = WORK / "runs" / f"{label}.count.json"
        timing = child(f"{label}-count", 170, [PYTHON, "-B", WORKER, "count", packet, root, dest])
        observed = read(dest)
        assert observed["cnf"] == counts[lang]["cnf"]
        assert not {"copy_ties", "rowdom"} & observed["families"].keys()
        formulas[lang] = dict(observed, timing=timing, replay_messages=len(case.ciphertext))
    checkpoint("STAGE0", status="PASS", seed=SEED, tie_groups=0, frozen=frozen,
               ref_1549=pin(HISTORICAL), ref_1568=pin(REFERENCE / "STAGE1.json"),
               inputs=read(WORK / "runs/input-pins.json"), formulas=formulas)


def compile_filter():
    return child("compile-filter", 90, ["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra",
                 ROOT / "scripts/rd1572_filter.cpp", "-o", WORK / "filter"])


def domains(label, *, packet=None, root=None, budget=180):
    from rd1572_domains import filter_input, summarize
    from rd1572_worker import local_case

    if packet is None:
        packet, root = paths(label)
    case = local_case(packet)
    directory = WORK / "runs"
    inp, stats, retained, excluded, result = [directory / f"{label}.{ext}" for ext in
                                              ("filter.in", "filter.txt", "retained", "excluded", "domain.json")]
    context = filter_input(case, read(root), inp)
    timing, files = None, {}
    if context is None:
        domain = dict(status="EMPTY")
    else:
        timing = child(f"{label}-filter", budget, [WORK / "filter", inp, stats, retained, excluded])
        domain = summarize(case.n, stats)
        domain["excluded_file"] = str(excluded)
        files = {path.suffix[1:]: pin(path.relative_to(ROOT)) for path in (inp, stats, retained, excluded)}
    write(result, domain)
    return dict(domain_path=result, retained=retained, domain=domain, context=context,
                timing=timing, files=files)


def freeze():
    return [pin(path) for path in (
        "scripts/rd1572_filter.cpp", "scripts/rd1572_domains.py", "scripts/rd1572_toys.py",
        "scripts/rd1572_worker.py", "scripts/rd1572_runtime.py",
        str((OUT / "PLAN.md").relative_to(ROOT)), str((WORK / "filter").relative_to(ROOT)))]


def receipt(run):
    return {field: run[field] for field in ("domain", "context", "timing", "files")}


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING")
    compiler = compile_filter()
    toy_script = ROOT / "scripts/rd1572_toys.py"
    generated = child("generate-toys", 100, [PYTHON, "-B", toy_script, "generate"])
    toys = {}
    for n in (7, 9):
        for trial in range(4):
            label = f"toy-{n}-{trial}"
            toys[label] = receipt(domains(label))
    toy_audit = WORK / "runs/toy-audit.json"
    verified = child("verify-toys", 420, [PYTHON, "-B", toy_script, "verify", toy_audit])
    checkpoint("STAGE1_TOYS", status="PASS", generate=generated, verify=verified,
               cases=read(toy_audit), filtering=toys)

    from rd1572_domains import check_membership

    filters, keyed_jobs = {}, []
    for lang in LANGUAGES:
        label = f"43-{lang}-full"
        packet, root = paths(label)
        run = domains(label, budget=720)
        truth = read(answer(label))
        check_membership(run["domain"], run["retained"], truth)
        filters[lang] = receipt(run)
        dest = WORK / "runs" / f"{label}.pruned-keyed.json"
        keyed_jobs.append((f"{label}-pruned-keyed", 300,
                          [PYTHON, "-B", WORKER, "keyed", packet, root, answer(label),
                           dest, run["domain_path"]]))
        checkpoint(f"STAGE1_FILTER_{lang.upper()}", status="PASS", planted_rows_surviving=len(truth["T"]),
                   **filters[lang])
    keyed = children(keyed_jobs)
    from rd1572_runtime import require

    checks = {}
    base = read(OUT / "STAGE0.json")["formulas"]
    for lang in LANGUAGES:
        label = f"43-{lang}-full"
        timing = keyed[f"{label}-pruned-keyed"]
        require(timing)
        result = read(WORK / "runs" / f"{label}.pruned-keyed.json")
        assert result["status"] == "SAT" and result["exact_messages"] == 9
        assert result["cnf"]["variables"] == base[lang]["cnf"]["variables"]
        assert result["cnf"]["clauses"] > base[lang]["cnf"]["clauses"]
        checks[lang] = dict(result, timing=timing, planted_rows_surviving=27)
    checkpoint("STAGE1", status="PASS", compiler=compiler, frozen=freeze(),
               keyed=checks, toys=pin((OUT / "STAGE1_TOYS.json").relative_to(ROOT)))


def stage2():
    frozen = read(OUT / "STAGE1.json")
    assert frozen["status"] == "PASS"
    for path in frozen["frozen"]:
        verify(path)
    checkpoint("STAGE2_START", status="RUNNING")
    source = read(OUT / "STAGE1_FILTER_EN.json")
    report = source["domain"]
    before, after = (report["row_bits"][field] for field in ("legal", "surviving"))
    below = sum(row["surviving"] < 1000 and row["surviving"] < row["legal"]
                for row in report["rows"])
    passed = before - after >= .25 * before or below >= 5
    checkpoint("STAGE2", status="PASS" if passed else "ROWDOM-WEAK", rows=report["rows"],
               row_bits=report["row_bits"], bit_reduction=report["bit_reduction"],
               reduced_below_1000=below, percent_cutoff=25, count_cutoff=5, search_authorized=passed)


def main():
    setup()
    for action in sys.argv[1:]:
        try:
            globals()[action]()
        except Exception as exc:
            checkpoint(f"{action.upper()}_ERROR", status=type(exc).__name__, detail=str(exc))
            raise


if __name__ == "__main__":
    main()
