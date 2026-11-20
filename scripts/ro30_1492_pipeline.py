"""Apply the step 1475 reader refuter and frozen E+P to a withheld puzzle."""
from dataclasses import replace
from pathlib import Path
from shutil import copyfile

from cl1466_engine import LayoutCase
from lb1394_common import LENGTHS, PREFIXES
from lf1458_refute import CLAUSE_CAP, PROP_CAP, format_rows, prop_packet
from ro1475_pipeline import clamped, prefix_case, select, solver_data, union as merge_pools
from ro1475_grade import summarize
from sc1409_replay_io import Case, native_input
import ps1472_pool
from ro30_1492_watch import GIB, Job, OUT, PYTHON, WORK, awake, pin, read, write

ROOT = Path.cwd()
ASSETS = WORK / "assets"
BUILD = WORK / "build"
PROP = BUILD / "prop1458"
ROOT_BIN = BUILD / "root_export"
ENGINE = ROOT / "scripts/ro30_1492_engine.py"
REFUTER = ROOT / "scripts/lf1458_refute.py"
CAP = 1200
LIMIT = 400
MINIMUM = 1007
ARM = "E+P"
ps1472_pool.ASSETS = ASSETS


def checked(item, path=None):
    target = Path(item["path"] if path is None else path)
    actual = pin(target)
    assert all(actual[field] == item[field] for field in ("bytes", "sha256")), actual
    return actual


def copy_pinned(item, old, destination, executable=False):
    checked(item, old)
    copyfile(old, destination)
    if executable:
        destination.chmod(0o755)
    return dict(source=pin(old), copy=checked(item, destination))


def assets():
    lane2 = ROOT.with_name("NoitaEyePuzzle-lane2")
    upstream = read(WORK / "baseline/PINS.json")["files"]
    frozen = read("results/readersoff_1475_20261119/PINS.json")
    items = {}
    for spec in frozen["scoring"]:
        name = Path(spec["path"]).name
        assert any(row["sha256"] == spec["sha256"] for row in upstream)
        items[name] = copy_pinned(spec, lane2 / "generated/cg1426/assets" / name, ASSETS / name)

    exporter = read("results/clauselean_1466_20261119/STAGE2.json")["build"]
    for key in ("binary", "source"):
        item = exporter[key]
        target = BUILD / Path(item["path"]).name
        items["root_" + key] = copy_pinned(item, lane2 / item["path"], target, key == "binary")

    props = read("results/layoutfam_1458_20261119/STAGE0.json")
    build = next(row for row in props["adapters"]["builds"] if Path(row["binary"]["path"]).name == "prop")
    for key, target in (("binary", PROP), ("source", PROP.with_suffix(".cpp"))):
        item = build[key]
        items["prop_" + key] = copy_pinned(item, ROOT / item["path"], target, key == "binary")
    assert items["prop_source"]["copy"]["sha256"] == read(
        "results/structgate716_1470_20261119/STAGE3.json")["build"]["source"]["sha256"]
    return items


def withheld(path):
    raw = read(path)
    assert "sites" not in raw and "readers" not in raw
    assert (raw["n"], raw["a"]) == (30, 27)
    assert tuple(map(len, raw["ciphertext"])) == tuple(map(len, raw["crib"])) == LENGTHS
    assert all(all(x is not None for x in line[:k]) and all(x is None for x in line[k:])
               for line, k in zip(raw["crib"], PREFIXES, strict=True))
    return Case(**(raw | {field: dict(raw[field]) for field in ("moves", "names")}))


def job(name, seconds, *command):
    return Job(name, seconds, lambda _: command)


def verdict(path, timing):
    if timing["watchdog"]:
        return "CAPPED"
    result = read(path)["status"]
    assert result in ("UNSAT", "ROOT_COMPLETE", "CAPPED")
    return result


def refute(case, layouts, directory, name):
    directory.mkdir(parents=True, exist_ok=True)
    prefix = prefix_case(case)
    packet = directory / "prefix.txt"
    prop_packet(prefix, packet)
    rows = []
    start = awake()
    for layout in layouts:
        now = awake()
        label = layout["id"]
        record = dict(id=label, status="UNSAT", layer="identity", depth=0)
        rows.append(record)
        if layout["row_zero_legal"]:
            folder = directory / label
            folder.mkdir(exist_ok=True)
            readers, prop, candidate, clause = (folder / f for f in
                                                 ("readers.txt", "prop.json", "case.json", "clause.json"))
            readers.write_text(format_rows([layout["readers"]]))
            t = yield job(f"{name}_{label}_prop", PROP_CAP, PROP, packet, prop, "--rd-free",
                          "--rv-prop", "--rv-root-only", "--reader-layout", readers)
            record.update(status=verdict(prop, t), layer="PROP", depth=1, prop=t)
            if record["status"] == "ROOT_COMPLETE":
                write(candidate, dict(vars(prefix), sites=layout["readers"]))
                t = yield job(f"{name}_{label}_clause", CLAUSE_CAP, PYTHON, "-B", REFUTER, "clause",
                              candidate, prop, clause)
                record.update(status=verdict(clause, t), layer="clauses", depth=2, clause=t)
        record["seconds"] = awake() - now
    retained = sorted((row for row in rows if row["status"] != "UNSAT"), key=lambda row: -row["depth"])
    result = dict(survivors=[row["id"] for row in retained], rows=rows, seconds=awake() - start)
    write(directory / "scan.json", result)
    return result


def root_job(case, directory, name):
    directory.mkdir(parents=True, exist_ok=True)
    packet, native, readers, root = (directory / f for f in ("packet.json", "input.txt", "readers.txt", "root.json"))
    write(packet, dict(solver_data(case), sites=case.readers))
    native_input(prefix_case(case), native, 90)
    readers.write_text(format_rows([case.readers]))
    return packet, root, job(name, 90, ROOT_BIN, native, root, "root", readers)


def search(case, layout, directory, name, *, engine=ENGINE, limit=LIMIT, cap=CAP):
    packet, root, task = root_job(clamped(case, layout), directory, f"{name}_root")
    root_time = yield task
    root_state = verdict(root, root_time)
    if root_state != "ROOT_COMPLETE":
        return dict(state=f"ROOT_{root_state}", certificates=0, root=root_time,
                    root_file=pin(root) if root.exists() else None, timing=None, native=None)
    target = directory / "native.json"
    def command(start):
        if engine == ENGINE:
            return [PYTHON, "-B", engine, packet.resolve(), root.resolve(), target.resolve(), start+cap-.8, limit, start, ARM]
        return [PYTHON, "-B", engine, "solve", packet.resolve(), root.resolve(), target.resolve(), start+cap-.8, limit, start, "lean"]

    timing = yield Job(name, cap, command, directory.resolve())
    state, records = accepted(target, timing)
    return dict(state=state, certificates=len(records), root=root_time, root_file=pin(root), timing=timing,
                native=pin(target) if target.exists() else None)


def accepted(path, timing):
    raw = read(path) if path.is_file() else {}
    rows = raw.get("certificates", ())
    records = [row for row in rows if row["seconds"] + raw["solver_startup_seconds"] <= timing["budget_seconds"]
               and row["peak_rss_bytes"] < 4 * GIB]
    assert len(rows) <= LIMIT and len({row["text_sha256"] for row in rows}) == len(rows)
    assert raw.get("replay_rejections", 0) == 0 and timing["reaped"]
    return timing["watchdog"] or raw.get("status", "BEFORE_SNAPSHOT"), records


def pools(case, menu, output):
    layouts = {}
    for name, row in output.items():
        layout = menu[name]
        packet = clamped(case, layout).packet() | {"language": Path(case.lm).stem.removeprefix("lm_")}
        records = [] if row["native"] is None else accepted(Path(row["native"]["path"]), row["timing"])[1]
        assert len(records) == row["certificates"]
        records = [dict(value, layout=name, layout_rank=i) for i, value in enumerate(records, 1)]
        pool, _, replayed = ps1472_pool.build_pool(packet, records)
        assert replayed == len(records)
        layouts[name] = pool
    return layouts, merge_pools(case, layouts)


def score(pool, plaintext=None):
    return summarize(pool, select(pool), plaintext)
