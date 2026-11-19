"""Allowlisted, opened synthetic pools with published C1 decisions."""
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
from itertools import islice, zip_longest
import json
from pathlib import Path
import sys

from ps1472_runtime import OUT, ROOT, WORK, checked, checkpoint, ensure, load, pin, setup, write

LANE1 = ROOT.with_name("NoitaEyePuzzle")
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
R = ROOT / "results"
FG = R / "freshgate716c_1412_20261118"
LD = R / "layoutdec_1460_20261119"
VERSE = R / "styletrans29_1465_20261119"
CL = R / "clauselean_1466_20261119"
STYLE = R / "styleen29_1468_20261119"
CF = R / "clausefresh_1453_20261119"
ER = R / "endrepair_1459_20261119"
CACHE = WORK / "archive"


@dataclass
class Archive:
    label: str
    packet: dict
    truth: dict | None
    entries: object
    expected: dict | None
    route: str | None
    count: int
    known: str
    lineage: str
    pins: list
    metadata_only: int = 0
    alias: str | None = None


def lines(path, tolerate_partial=False):
    with path.open() as stream:
        for line in stream:
            if not line.endswith("\n") and tolerate_partial:
                break
            yield json.loads(line)


def route_of(value):
    mapping = {None: None, "abstain": None, "both rules abstained": None,
               "empty certificate pool": None, "R2": "R2", "R2 accepted": "R2",
               "guarded R0": "guarded R0", "guarded R0 accepted": "guarded R0"}
    return mapping[value]


@cache
def inspect_file(path, byte_count, digest):
    return checked(dict(path=str(path), bytes=byte_count, sha256=digest))


def use(spec, base=ROOT):
    path = Path(spec["path"])
    if not path.is_absolute():
        path = base / path
    ensure(path.resolve().is_relative_to(base), f"Source is outside its named clone: {path}")
    return inspect_file(path, spec["bytes"], spec["sha256"])


def read_packet(spec, base=ROOT, readers=None):
    from ps1472_pool import packet_from

    return packet_from(use(spec, base), readers)


def read_truth(spec, base=ROOT):
    return load(use(spec, base)) if spec else None


def native_entries(label, metadata, retained, cutoff):
    """Pair the original ordinal/score bytes with full replay or archived witnesses."""
    rows = [] if metadata is None else [
        row for row in lines(metadata) if row["seconds"] <= cutoff]
    if not rows:
        return []
    present = {row["rank"]: row for path in retained for row in lines(path)}
    ensure([row["rank"] for row in rows] == list(range(1, len(rows) + 1)),
           f"{label}: the archived cutoff is not an ordinal prefix")
    if any(row["rank"] not in present for row in rows):
        final = OUT / "STAGE0_REFILL.json"
        runs = load(final)["runs"] if final.exists() else load(OUT / "REFILL_PROGRESS.json")
        job = runs[label]
        ensure(job["complete"], f"{label}: full replay only matched {job['matched']}/{job['expected']}")
        assert job["expected"] >= len(rows)
        extra = islice(lines(use(job["witnesses"]), tolerate_partial=True), len(rows))
    else:
        extra = [None] * len(rows)
    return (
        dict(row, witness=present[row["rank"]]["witness"] if row["rank"] in present else recovered["witness"])
        for row, recovered in zip(rows, extra, strict=True)
    )


def gate_pools():
    grade_path = FG / "JOB_GRADE.json"
    grade = load(grade_path)["cases"]
    inputs = {row["case"]: row for row in load(FG / "SEALED_INPUTS.json")["rows"]}
    for item in load(FG / "JOB_SEALED_OUTPUTS.json")["case_seals"]:
        case = item["case"]
        root = use(item["file"])
        seal = load(root)
        key = inputs[case].get("answer")
        packet, truth = read_packet(inputs[case]["input"]), read_truth(key)
        meta = next((use(spec) for spec in seal["files"] if spec["path"].endswith(".certificates.jsonl")), None)
        kept = [use(spec) for spec in seal["files"] if spec["path"].endswith(".texts.jsonl")]
        prior_counts = {}
        for row, frozen in zip(grade[case], seal["evaluations"], strict=True):
            ensure(row["r2"] == frozen["r2"] and row["certificates"] == frozen["certificates"],
                   f"Published floor grade differs for {case}")
            expected = dict(frozen["selected"], correct=row["correct"]) if frozen.get("selected") else None
            if expected is not None:
                expected["residual_positions"] = row["residual_positions"]
            label = f"1412_{case}_{row['seconds']}"
            alias = prior_counts.setdefault(row["certificates"], label)
            same_prefix = alias != label
            yield Archive(label, packet, truth, [] if same_prefix else
                          native_entries(f"1412_{case}", meta, kept, row["seconds"]), expected,
                          "R2" if expected else None, row["certificates"], "7/16", f"1412_{case}",
                          [pin(grade_path), item["file"], inputs[case]["input"], *([key] if key else [])],
                          alias=alias if same_prefix else None)


def style_pools():
    from se1468_prepare import answer_commitment, make_plant
    from fg1389_run import model_source

    refill_finished = (OUT / "STAGE0_REFILL.json").exists()
    available = set() if refill_finished else set(load(OUT / "REFILL_PROGRESS.json"))
    for revision, directory, output_file, grade_file, cutoff in (
        (1465, VERSE, "PILOT_SEAL", "STAGE2", 600),
        (1465, VERSE, "PANEL_SEAL", "STAGE3", 1200),
        (1468, STYLE, "PILOT_RAW_SEAL", "PILOT", 600),
        (1468, STYLE, "PANEL_RAW_SEAL", "STAGE3", 1200),
    ):
        grade_path = directory / f"{grade_file}.json"
        grade = load(grade_path)["rows"]
        seal = load(directory / f"{output_file}.json")["cases"]
        inputs = load(directory / "SEALED_INPUTS.json")["cases"]
        for case, row in grade.items():
            ensure(case in ("en0", "en1", "null_en0") if revision == 1468 else
                   case in ("fi0", "fi1", "fi2", "fi3", "null_fi"), "Unopened style case")
            info, reference = seal[case], inputs[case]
            label = f"{revision}_{info['tag']}"
            if (not refill_finished and label not in available
                    and any(spec["path"].endswith(".certificates.jsonl") for spec in info["outputs"])):
                continue
            input_file = info["input"]
            packet = read_packet(input_file)
            if case.startswith("null"):
                truth = None
            elif revision == 1465:
                truth = read_truth(reference["answer"])
            else:
                plan = load(STYLE / "PROTOCOL.json")
                reserved = load(use(plan["source_reservation"]))["chosen"]
                source = use(reserved["body"]).read_text()
                model = model_source(plan["historical_framing"])
                plant = next(row for row in plan["cases"] if row["case"] == case)
                fresh, truth = make_plant(model, source, reserved["id"], plant)
                ensure(packet == fresh and answer_commitment(truth) == reference["answer_commitment"],
                       f"Opened 1468 answer digest changed: {case}")
            metadata = next((use(spec) for spec in info["outputs"]
                             if spec["path"].endswith(".certificates.jsonl")), None)
            kept = [use(spec) for spec in info["outputs"] if spec["path"].endswith(".texts.jsonl")]
            if revision == 1465:
                summary = row["selection"]
                count, pick, route = (summary[k] for k in ("eligible_distinct", "C1", "C1_source"))
            else:
                count, pick, route = row["pool"]["certificates"], row["C1"], row["pool"]["C1_source"]
            yield Archive(label, packet, truth, native_entries(label, metadata, kept, cutoff),
                          pick, route_of(route), count, "7/16", f"{revision}_{case}",
                          [pin(grade_path), pin(directory / f"{output_file}.json"), input_file])


def clause_records(spec, timing, mode, base):
    payload = load(use(spec, base)) if spec else {}
    for rank, row in enumerate(payload.get("certificates", []), 1):
        if mode == "watchdog":
            if (row["seconds"] + payload["solver_startup_seconds"] > timing["budget_seconds"]
                    or row["peak_rss_bytes"] >= 4 * (1 << 30)):
                continue
        elif row["seconds"] > timing["cap_seconds"]:
            continue
        yield {k: row[k] for k in ("witness", "text_sha256", "seconds")} | {"rank": rank}


def compact_pools():
    for grade_file, inputs_file in (("STAGE4", "STAGE3_INPUTS"), ("CROSSCHECK", "CROSSCHECK_FREEZE")):
        grade_path = CL / f"{grade_file}.json"
        inputs = load(CL / f"{inputs_file}.json")["cases"]
        for tag, row in load(grade_path)["cases"].items():
            name = tag if grade_file == "CROSSCHECK" else tag.rsplit("_", 1)[0]
            info = inputs[name]
            packet_spec = info.get("packet", info.get("adapted"))
            answer_base = LANE1 if grade_file == "CROSSCHECK" else LANE2
            truth = read_truth(info.get("answer"), answer_base)
            packet = read_packet(packet_spec, LANE2)
            output = row["output"]
            records = [{**entry, "sources": ["lean" if grade_file == "CROSSCHECK" else tag.rsplit("_", 1)[1]]}
                       for entry in clause_records(output, row["child"], "watchdog", LANE2)]
            lineage = ("1460_" + name.removeprefix("cross_") if grade_file == "CROSSCHECK" else "1412_" + name)
            yield Archive(f"1466_{tag}", packet, truth, records, row["C1"],
                          route_of(row["C1_reason"]), row["certificates"], "7/16",
                          lineage, [pin(grade_path), packet_spec, *([output] if output else [])])


def ld_entries(row, mode):
    budget = row["solver"]["cap_seconds"]
    def locate(suffix):
        return next((use(spec, LANE1) for spec in row["seals"] if spec["path"].endswith(suffix)), None)
    if mode == "clause":
        source = next((item for item in row["seals"] if item["path"].endswith("/native.json")), None)
        entries = clause_records(source, row["solver"], "budget", LANE1)
    else:
        meta, keys = locate(".certificates.jsonl"), locate(".alltexts.jsonl")
        partial = bool(row["solver"]["watchdog"])
        entries = []
        for record, key in zip_longest(lines(meta, partial) if meta else (), lines(keys, partial) if keys else ()):
            if record is None and partial:
                continue
            ensure(record and key, "Missing witnessed LAYOUTDEC ordinal")
            if record["seconds"] <= budget:
                entries.append(dict(record, witness=key["witness"]))
    entries = [dict(entry, engine=mode, local_rank=entry["rank"]) for entry in entries]
    # Match the precise historical scoring and key order as an additional check.
    saved = load(use(row["certificate_index"], LANE1))
    saved = saved.get("index", saved)["records"]
    ensure(len(saved) == len(entries) == row["total_keys"], "LAYOUTDEC archive count differs")
    for entry, grade in zip(entries, saved, strict=True):
        ensure(entry["text_sha256"] == grade["text_sha256"], "LAYOUTDEC archive order differs")
        entry.update({key: grade[key] for key in ("old4", "S", "worst")})
    return entries


def layout_pools():
    from ps1472_pool import union_entries

    family = {row["id"]: row["readers"] for row in load(R / "layoutfam_1458_20261119/FAMILY.json")["29"]}
    inputs = load(LD / "PROTOCOL.json")["cases"]
    for grade_file in ("STAGE2", "STAGE3"):
        grade_path = LD / f"{grade_file}.json"
        grade = load(grade_path)
        for label, branches in grade["cases"].items():
            info = inputs[label]
            layout = info.get("layout") or inputs["panel_en0"]["layout"]
            packet, truth = read_packet(info["input"], LANE1, family[layout]), read_truth(info.get("answer"), LANE1)
            groups = {}
            for mode, row in branches.items():
                if "certificate_index" not in row:
                    continue
                entries = ld_entries(row, mode)
                groups[mode] = entries
                unique, missing = union_entries([(mode, entries)])
                ensure(not missing, "Unexpected omitted LAYOUTDEC witnesses")
                yield Archive(f"1460_{label}_{mode}", packet, truth, unique, row["selected"],
                              route_of(row["C1"]), row["distinct"], "7/16", f"1460_{label}",
                              [pin(grade_path), info["input"], row["certificate_index"]])
            if label in grade.get("unions", {}):
                row = grade["unions"][label]
                unique, missing = union_entries([(mode, groups[mode]) for mode in row["engines_scored"]])
                ensure(not missing, "Unexpected omitted LAYOUTDEC union witnesses")
                yield Archive(f"1460_{label}_union", packet, truth, unique, row["selected"],
                              route_of(row["C1"]), row["distinct"], "7/16", f"1460_{label}", [pin(grade_path)])


def clausefresh_pools():
    from ps1472_pool import union_entries

    grade_path = CF / "STAGE4_FI0_UNION.json"
    grade = load(grade_path)
    inputs = load(CF / "STAGE0.json")
    for label, row in {**grade["cases"], **grade["controls"]}.items():
        info = inputs["packets"].get(label)
        packet_spec = info["local_copy"] if info else inputs["shuffled"]["input"]
        truth_spec = info.get("answer_copy") if info else None
        packet, truth = read_packet(packet_spec, LANE2), read_truth(truth_spec, LANE2)
        paths = [pin(grade_path), packet_spec]
        groups = []
        if label != "en0":
            solver = load(LANE2 / "generated/cf1453/outputs" / f"{label}.solver.json")
            spec = solver["certificates"]
            groups.extend(load(use(spec, LANE2)).items())
            paths.append(spec)
        if info:
            spec = inputs["fresh"][label]["full_witness_archive"]
            groups.append(("fg1412", load(use(spec, LANE2))))
            paths.append(spec)
        selected = row.get("union", row)
        unique, missing = union_entries(groups)
        ensure(missing == selected["metadata_only"], f"1453 archived metadata count differs: {label}")
        yield Archive(f"1453_{label}", packet, truth, unique, selected["c1"],
                      route_of(selected["checks"]["reason"]), selected["unique_replayed"], "3/8",
                      f"1438_{label}", paths, missing)


def endrepair_pools():
    from ps1472_pool import union_entries

    grade_path = ER / "GRADE.json"
    runs = load(ER / "STAGE3.json")["runs"]
    inputs = load(ER / "PREPARED.json")["inputs"]
    for label, row in load(grade_path)["cases"].items():
        info = inputs[label]
        packet = read_packet(info["packet"], LANE2)
        truth = load(LANE2 / "generated/er1459/answers" / f"{label}.json") if label.startswith(("opened_", "dev_")) else None
        groups = list(load(use(info["union"], LANE2)).items())
        repairs, paths = [], [pin(grade_path), info["packet"], info["union"]]
        for attempt in runs[label]["attempts"]:
            if attempt["output"]:
                repairs.extend(load(use(attempt["output"], LANE2))["candidates"])
                paths.append(attempt["output"])
        if repairs:
            groups.append(("endpoint repair", repairs))
        unique, missing = union_entries(groups)
        yield Archive(f"1459_{label}", packet, truth, unique, row["c1"], route_of(row["checks"]["reason"]),
                      row["unique_replayed"], "3/8", label.replace("opened_", "1438_"), paths, missing)


def same_decision(archive, pool, truth):
    """Match the archived C1 serialized choice, using its own recorded field names."""
    index, route = pool.c1()
    picked = pool.grade(index, truth)
    expected = archive.expected
    if expected is None:
        ensure(picked is None and route is None, f"{archive.label}: C1 expected abstention")
        return None
    ensure(picked is not None and route == archive.route, f"{archive.label}: C1 route differs, {route}")
    aliases = dict(equivalent_differences="residual_positions", residuals="residual_positions",
                   exact_messages="reencrypted_messages")
    picked["equivalent"] = truth is not None
    actual = {key: picked[aliases.get(key, key)] for key in expected}
    # One opened 1465 pilot had an answer-blind decision receipt.
    if "correct" in expected and expected["correct"] is None and truth is not None:
        actual["correct"] = None
        for key in ("equivalent_differences", "residual_positions"):
            if key in actual:
                actual[key] = None
    ensure(decision_bytes(actual) == decision_bytes(expected),
           f"{archive.label}: archived C1 bytes differ: {actual} != {expected}")
    return dict(text_sha256=picked["text_sha256"], correct=picked["correct"], route=route,
                comparison_sha256=sha256(decision_bytes(actual)).hexdigest())


def decision_bytes(row):
    return json.dumps(row, sort_keys=True, separators=(",", ":")).encode()


def save(archive):
    import numpy as np
    from ps1472_pool import build_pool, counts_by_accuracy

    label = archive.label
    result_path = CACHE / f"{label}.json"
    if result_path.is_file():
        return load(result_path)
    if archive.alias:
        base = load(CACHE / f"{archive.alias}.json")
        expected = archive.expected
        if expected is not None:
            ensure(base["C1"]["comparison_sha256"] == sha256(decision_bytes(expected)).hexdigest()
                   and base["C1"]["route"] == archive.route, f"{label}: repeated-cutoff C1 bytes differ")
        else:
            ensure(base["C1"] is None, f"{label}: repeated-cutoff C1 abstention differs")
        row = dict(base, label=label, reencrypted_certificates=0, reused_witness_prefix=archive.alias,
                   source_pins=archive.pins)
        write(result_path, row)
        print(label, "verified equal cutoff prefix", archive.alias, flush=True)
        return row
    pool, truth, replays = build_pool(archive.packet, archive.entries, archive.truth)
    ensure(len(pool.records) == archive.count, f"{label}: pool count changed {len(pool.records)} != {archive.count}")
    check = same_decision(archive, pool, truth)
    correct = counts_by_accuracy(pool, truth)
    target = CACHE / f"{label}.npz"
    np.savez(target, texts=pool.texts, old4=pool.old4, message4=pool.message4, s5=pool.s5,
             correct=correct, digest=np.asarray([row["text_sha256"] for row in pool.records]))
    row = dict(label=label, known=archive.known, language=archive.packet["language"], lineage=archive.lineage,
               truth=truth is not None, count=len(correct), metadata_only=archive.metadata_only,
               reencrypted_certificates=replays, C1=check, C1_exact_decision_replay=True, file=pin(target),
               at_98=int((correct >= 1007).sum()), best_correct=int(correct.max()) if len(correct) and truth is not None else None,
               source_pins=archive.pins)
    write(result_path, row)
    print(label, len(correct), row["at_98"], check and check["correct"], flush=True)
    return row


def inventory(groups):
    CACHE.mkdir(exist_ok=True)
    for group in groups:
        for archive in group():
            save(archive)


def close():
    rows = [load(path) for path in sorted(CACHE.glob("*.json"))]
    ensure(load(OUT / "STAGE0_REFILL.json")["complete"] == 9
           and sum(row["label"].startswith(("1412_", "1465_", "1468_")) for row in rows) == 30,
           "Opened witness reconstruction or grading is still pending")
    ensure(all(row["C1_exact_decision_replay"] for row in rows), "Incomplete C1 replay")
    ensure(len({row["label"] for row in rows}) == len(rows), "Duplicate pool label")
    checkpoint("STAGE0", status="PASS", archives=rows, archive_count=len(rows),
               proven_certificates=sum(row["reencrypted_certificates"] for row in rows),
               nonempty_716=sum(row["known"] == "7/16" and row["count"] > 0 for row in rows),
               metadata_only_38=sum(row["metadata_only"] for row in rows), excluded_from_fitting="all 1470 pools")


if __name__ == "__main__":
    setup()
    groups = dict(layout=layout_pools, compact=compact_pools, clausefresh=clausefresh_pools,
                  endrepair=endrepair_pools, gate=gate_pools, style=style_pools)
    if sys.argv[1:] == ["close"]:
        close()
    else:
        inventory([groups[name] for name in sys.argv[1:]])
