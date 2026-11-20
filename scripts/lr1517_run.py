"""Repair sealed synthetic pools and seal C1 decisions for a separate evaluator."""
import json
from pathlib import Path
import sys

import kn25_1493_grade as frozen
from cl1466_engine import load_case
from ds1484_packets import replay
from lr1434_score import Model
from lr1517_repair import FLOOR, LAYOUT_SECONDS, drive
from lr1517_runtime import GIB, OUT, PYTHON, ROOT, TABLES, WORK, Job, awake, checked, checkpoint, pin, read, remaining, setup, supervise, write
from sc1409_replay_io import text_hash

HERE = Path(__file__).resolve()
OLD29 = ROOT / "results/readersoff25b_1506_20261120"
OLD30 = ROOT / "results/union30_25_1501_20261120"
MINIMUM = 1007
C1 = frozen.c1


def read_inputs(labels):
    roots = read(OLD29 / "FRESH_ROOTS.json")
    for label in labels:
        if label == "fi1_30":
            control = read(OLD30 / "CONTROL_INPUTS.json")["cases"]["fi1"]
            seal = read(OLD30 / "DEV_SEAL.json")["union_inputs"]["fi1"]
            yield label, {"floor-00": dict(packet=control["packet"], root=control["root"],
                                         root_state="ROOT_COMPLETE", engines=seal)}
        else:
            engines = read(OLD29 / f"FRESH_{label.upper()}_SEAL.json")["engines"]
            yield label, {name: dict(entry, engines=engines.get(name, {}))
                          for name, entry in roots[label].items()}


def original_pool(entry):
    frozen.WORK = TABLES.parent
    frozen.parse = load_case
    pool, arms = frozen.solution_pool(entry, entry["engines"])
    assert len(arms) == 2 and all(row["evaluable"] for row in arms.values()), arms
    return pool.case, pool.entries


def write_pool(path, rows):
    with path.open("w") as stream:
        for row in rows:
            compact = {k: v for k, v in row.items() if k not in ("flat", "worst")}
            stream.write(json.dumps(compact, separators=(",", ":")) + "\n")


def file_pool(case, path, *, repaired=False):
    rows = []
    scorer = Model(case)
    with path.open() as stream:
        for line in stream:
            if not line.endswith("\n"):
                assert repaired
                break
            row = json.loads(line)
            if repaired and (row["awake_seconds"] > LAYOUT_SECONDS or row["peak_rss_bytes"] >= 4*GIB):
                continue
            key = row["witness"]
            flat = replay(case.packet(), key)
            assert C1.verify_key(case, key) == flat
            assert row["text_sha256"] == text_hash(key["plaintext"])
            assert (row["S"], row["old4"]) == (scorer.score(key["plaintext"]), scorer.score(key["plaintext"], 4))
            row.update(flat=flat, rank=len(rows)+1)
            if repaired:
                row["engines"] = ["repair"]
            rows.append(row)
    assert len({row["flat"] for row in rows}) == len(rows)
    return rows


def layout_worker(request, invoked):
    spec = read(request)
    case = load_case(checked(spec["packet"]))
    root = read(checked(spec["root"]))
    original = file_pool(case, checked(spec["original"]))
    drive(case, root, original, request.parent, invoked+LAYOUT_SECONDS-1, invoked)


def make_requests(panel, folder, filters=None):
    paths = {}
    for label, layouts in panel.items():
        paths[label] = {}
        for layout, entry in layouts.items():
            if entry["root_state"] == "UNSAT":
                continue
            assert entry["root_state"] == "ROOT_COMPLETE"
            target = folder / label / layout
            target.mkdir(parents=True)
            packet, root = (entry[field] for field in ("packet", "root"))
            if filters is None or label not in filters:
                case, original = original_pool(entry)
                pool = target / "original.jsonl"
                write_pool(pool, original)
                original_pin = pin(pool)
            else:
                original_pin = filters[label][layout]
                case = load_case(checked(packet))
                original = file_pool(case, checked(original_pin))
            write(target / "request.json", dict(packet=packet, root=root, original=original_pin,
                                               original_count=len(original)))
            paths[label][layout] = target / "request.json"
    return paths


def layout_jobs(requests, optional=()):
    jobs = [(label, layout, request) for label, layouts in requests.items() for layout, request in layouts.items()
            if read(request)["original_count"]]
    jobs.sort(key=lambda job: optional.index(job[:2])+1 if job[:2] in optional else 0)
    priority = iter(jobs)

    def lane():
        for label, layout, request in priority:
            if remaining() < LAYOUT_SECONDS + 300:
                checkpoint(f"DROP_{label.upper()}_{layout}", status="TIME_LIMIT")
                continue
            worker = request.parent / "worker"
            yield Job(worker, LAYOUT_SECONDS, lambda start: [PYTHON, "-B", HERE, "layout", request, start],
                      isolated=False)

    if jobs:
        supervise(*(lane() for _ in range(min(2, len(jobs)))))


def choose(case, per_layout, folder):
    distinct = {}
    for source in ("original", "repair"):
        for layout, rows in per_layout.items():
            for row in rows[source]:
                if row["flat"] not in distinct:
                    distinct[row["flat"]] = dict(row, rank=len(distinct)+1, layout=layout, also_layouts=[])
                else:
                    first = distinct[row["flat"]]
                    if layout != first["layout"] and layout not in first["also_layouts"]:
                        first["also_layouts"].append(layout)
    pool = C1.Pool(None, case, list(distinct.values()), {})
    C1.ASSETS = TABLES
    pick, rule = C1.choose_c1(pool, C1.ranked(pool))
    record = frozen.pick_record(pick, folder)
    if record is not None:
        record.update(layout=pick["layout"], also_layouts=pick["also_layouts"])
    return dict(C1=record, rule=rule, distinct=len(distinct),
                readable=sum(row["old4"] >= FLOOR for row in distinct.values()))


def seal(name, requests, folder):
    decisions = {}
    for label, layouts in requests.items():
        per_layout, records = {}, {}
        case = None
        for layout, request in layouts.items():
            spec = read(request)
            case = load_case(checked(spec["packet"]))
            original = file_pool(case, checked(spec["original"]))
            raw = request.parent / "alternatives.jsonl"
            status_path = request.parent / "repair.json"
            worker = request.parent / "worker/child.json"
            repair = file_pool(case, raw, repaired=True) if raw.exists() else []
            state = read(status_path) if status_path.exists() else {}
            timing = read(worker) if worker.exists() else None
            assert timing is None or timing["reaped"]
            status = state.get("status", "EMPTY" if not original else "DROPPED")
            if timing and timing["watchdog"]:
                status = timing["watchdog"]
            records[layout] = dict(request=pin(request), original_count=len(original),
                                   alternatives=pin(raw) if raw.exists() else None,
                                   repair_count=len(repair), timing=timing, status=status,
                                   repair_receipt=pin(status_path) if status_path.exists() else None,
                                   seeds=state.get("seeds", []), totals=state.get("totals", {}),
                                   accepted=len(state.get("accepted", [])), passes=state.get("finished_passes", 0))
            per_layout[layout] = dict(original=original, repair=repair)
        base = folder / label
        before, after = base / "baseline", base / "repaired"
        for path in (before, after):
            path.mkdir(parents=True, exist_ok=True)
        baseline = choose(case, {name: dict(original=rows["original"], repair=[])
                                 for name, rows in per_layout.items()}, before)
        decision = choose(case, per_layout, after)
        decisions[label] = dict(layouts=records, baseline=baseline, decision=decision)
    return checkpoint(name, status="SEALED", cases=decisions)


def evaluation(stage, action, extra=()):
    folder = WORK / ("eval-" + stage.lower() + "-" + action)
    script = HERE.with_name("lr1517_evaluate.py")
    _, = supervise(iter_job(Job(folder, 180, lambda _: [PYTHON, "-B", script, action, stage, *extra])))
    return read(OUT / f"{stage}_{action.upper()}.json")


def iter_job(job):
    yield job


def pilot():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING", design=pin(OUT / "DESIGN.json"),
               code=[pin(HERE.with_name(f"lr1517_{name}.py"))
                     for name in ("runtime", "repair", "checks", "run", "evaluate")])
    folder = WORK / "pilot"
    requests = make_requests(dict(read_inputs(["en1"])), folder)
    layout_jobs(requests)
    seal("PILOT_OUTPUTS", requests, folder)
    grade = evaluation("PILOT", "grade")
    row = grade["cases"]["en1"]
    checkpoint("STAGE1", status="CONTINUE" if row["best"] > 1000 else "STOP_NO_CLIMB",
               pilot_success=row["passed"], grade=pin(OUT / "PILOT_GRADE.json"),
               outcomes=grade["cases"])


def dev():
    assert read(OUT / "STAGE1.json")["status"] == "CONTINUE"
    checkpoint("STAGE2_START", status="RUNNING")
    folder = WORK / "dev"
    panel = dict(read_inputs(["en0", "fi0", "fi1", "fi1_30", "null_en0"]))
    controls = {label + "_removed": entries for label, entries in read_inputs(["en1", "fi1"])}
    base = make_requests(controls, WORK / "control_source")
    input_path = WORK / "control_requests.json"
    write(input_path, {name: {layout: str(p) for layout, p in files.items()} for name, files in base.items()})
    filtered = evaluation("DEV", "filter", (input_path,))["controls"]
    requests = make_requests(panel | controls, folder, filtered)
    en0_extra = ("en0", "floor-03-rev")
    layout_jobs(requests, optional=(("fi1_30", "floor-00"), en0_extra))
    seal("DEV_OUTPUTS", requests, folder)
    grade = evaluation("DEV", "grade")
    checkpoint("STAGE2", status="PASS" if grade["dev_pass"] else "FAIL",
               grade=pin(OUT / "DEV_GRADE.json"), passes=grade["passes"],
               wrong_picks=grade["wrong_picks"], shuffle_silent=grade["shuffle_silent"])


if __name__ == "__main__":
    setup()
    action, *args = sys.argv[1:]
    if action == "layout":
        layout_worker(Path(args[0]), float(args[1]))
    else:
        {"pilot": pilot, "dev": dev}[action]()
