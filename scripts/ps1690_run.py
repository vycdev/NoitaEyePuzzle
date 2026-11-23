"""Stage the frozen 29-card practice chain, with archived and fresh inputs separated."""

import asyncio
import json
from dataclasses import dataclass
import sys

from ps1690_runtime import (FREEZE, OLD_OUT, OLD_WORK, OUT, POOL_SECONDS, ROOT, START, WORK,
                            Workers, begin, checked, checkpoint, committed, pin, runtime)
from fm1577_common import awake, read, utc, write
from lf1672_panel import decide
from lf1672_run import metrics
import pr1688_run as previous
from ps1690_stream import Readings
from rg1678_freeze import eligibility
from rg1678_panel import reference_names, references
import sl1685_run as baseline

BASE_CODE = ROOT / "results/smoothladder29_1685_20261123"
ARCHIVE_FREEZE = OLD_OUT / "FREEZE.json"
ARCHIVE_GRADE = OLD_OUT / "REGRESSION.json"
NO_PAIR = "NO_PAIR"
ORDER, ROLES = baseline.ORDER, baseline.ROLES

# Keep all child requests, selections and temporary data in this run's workspace.
previous.WORK = baseline.WORK = WORK


class Pipeline(previous.Pipeline):
    validation_children = None

    async def child(self, case, mode, request, cap, *files):
        if self.validation_children is not None:
            label = f"{case.label}-{mode}"
            if (record := self.validation_children.get(label)) is not None:
                source = WORK/"tmp"/f"{label}-input.json"
                output = WORK/"outputs"/f"{label}.json"
                if record["status"] == "EXIT" and output.is_file():
                    raw = read(output)
                    if raw["status"] in ("COMPLETE", NO_PAIR):
                        assert read(source) == request
                        return raw, dict(run=record, request=pin(source), raw=pin(output))
                log = WORK/"logs"/f"{label}.log"
                if log.is_file():
                    log.rename(log.with_name(f"{label}-attempt-{record['start_utc'].replace(':', '')}.log"))
        return await super().child(case, mode, request, min(cap, POOL_SECONDS) if mode == "one" else cap, *files)

    async def widen(self, case, pools):
        if case.row["status"] != "COMPLETE":
            return
        refs = references(case.name, pools)
        candidate, reason = decide(case.raw, refs, self.rule)
        case.row["one_decision"] = dict(reason=reason, accepted=candidate is not None)
        source = checked(case.row.get("one_fallback", case.row)["raw"]).with_suffix(".pool")
        req = read(checked(case.raw["request"]))
        retain = case.name in ORDER
        repair, record = await self.child(case, "pair", req | dict(
            stock_accepted=candidate is not None, retain_membership=retain), POOL_SECONDS, source)
        case.repair = None if repair["status"] == NO_PAIR else repair
        fields = ("status", "elapsed_seconds", "ranked", "witnessed_rows", "pairs", "new_readings",
                  "union_size", "distinct_lower_bound", "row_probe")
        case.row["repair"] = record | {field: repair[field] for field in fields if field in repair}
        membership = (ROOT / record["raw"]["path"]).with_suffix(".pool") if record["raw"] else None
        if retain and membership is not None and repair["status"] == "COMPLETE":
            case.row["membership"] = pin(membership)
        case.row["two_row_pool_size"] = repair.get("union_size") if repair["status"] == "COMPLETE" else None
        if repair["status"] not in ("COMPLETE", NO_PAIR):
            case.row["status"] = "TWO_" + repair["status"]


def membership(case, truth):
    if case.raw is None or case.raw["status"] != "COMPLETE":
        return dict(exact_in_one_row=None, exact_in_two_row=None)
    reading = tuple(map(bytes, truth["plaintext"]))
    stock = checked(case.row.get("one_fallback", case.row)["raw"]).with_suffix(".pool")
    exact_one = reading in Readings.load(stock)
    if case.row.get("membership"):
        exact_pair = reading in Readings.load(checked(case.row["membership"]))
    else:
        exact_pair = None
    return dict(exact_in_one_row=exact_one, exact_in_two_row=exact_pair)


@dataclass
class Archived:
    rung: int
    case: previous.Case
    original: dict
    effective: dict
    answer: dict | None


def archive_cases():
    opened = read(checked(committed(BASE_CODE/"OPENED.json")))["rungs"]
    sealed = read(checked(committed(BASE_CODE/"DECISIONS.json")))["cases"]
    answers = read(checked(committed(BASE_CODE/"INPUT_SEAL.json")))["packets"]
    regression = read(checked(committed(ARCHIVE_GRADE)))["rungs"]
    diagnosis = read(checked(committed(OLD_OUT/"DIAGNOSIS_POOLS.json")))
    cases = []
    for rung, rows in ((740, opened["740"]["plants"]), (700, sealed), (660, opened["660"]["plants"])):
        for name, original in rows.items():
            if rung == 660 and name not in ("fi0", "en1"):
                continue
            parent_id, _, role = name.partition("-")
            parent = sealed[parent_id] if rung == 700 and role in ROLES else None
            label = (f"open{rung}-{name}" if rung != 700 else name)
            case = previous.archive_case(name, label, original, None, rung, parent)
            answer = None
            if name in ORDER:
                answer = answers[name]["answer"] if rung == 700 else original["answer"]
            if rung == 660:
                raw = (diagnosis["finnish660"]["receipt"] if name == "fi0" else
                       diagnosis["english660"]["receipts"][0])
                legacy = dict(repair=dict(raw=raw))
            else:
                legacy = regression[str(rung)][name]
            cases.append(Archived(rung, case, original, legacy, answer))
    return cases


def pool_equivalence(left, right):
    return {field: left[field] == right[field] for field in ("profiles", "absolute")}


async def rescore(pipeline, item):
    case, prior = item.case, item.effective
    source = read(checked(case.raw["request"]))
    initial = case.raw
    legacy = checked(case.row["raw"])
    stock_path = legacy.with_suffix(".hits")
    for spec in initial["streams"]:
        checked(spec)
    stream, effective = stock_path, initial
    case.row["archived_stock_raw"] = pin(legacy)
    if prior.get("one_fallback"):
        legacy = checked(prior["one_fallback"]["raw"])
        stream = legacy.with_suffix(".one")
        effective = read(legacy)
        assert initial["sweep"]["distinct_texts"] == 0
    if not stream.is_file() and effective["sweep"]["distinct_texts"] == 0:
        stream = WORK/"tmp/empty.hits"
    assert stream.is_file(), stream
    initial_ms = case.raw["request"]
    actual, record = await pipeline.child(case, "archive", source, POOL_SECONDS, legacy, stream)
    case.row["raw"], case.row["pool"] = record["raw"], record
    case.row["stock_pool_size"] = initial["sweep"]["distinct_texts"]
    case.row["one_row_pool_size"] = actual.get("sweep", {}).get("distinct_texts")
    case.raw = actual | dict(request=initial_ms)
    case.row["status"] = actual["status"]
    return dict(status=actual["status"], count=case.row["one_row_pool_size"],
                equal=pool_equivalence(actual, effective) if actual["status"] == "COMPLETE" else {},
                elapsed_seconds=record["run"]["awake_seconds"], legacy=pin(legacy))


def activate_panels():
    import pr1688_panels as panels

    panels.WORK, panels.OUT, panels.FREEZE = WORK, OUT, FREEZE
    panels.prior.WORK, panels.prior.OUT = WORK, OUT
    for attr, name in (("OPENED", "OPENED.json"), ("OPEN_INPUTS", "OPENED_INPUTS.json"),
                       ("SEALED", "SEALED_FREEZE.json"), ("INPUTS", "INPUT_SEAL.json"),
                       ("DECISIONS", "DECISIONS.json"), ("OUTPUT_SEAL", "OUTPUT_SEAL.json")):
        setattr(panels, attr, OUT/name)
    panels.Pipeline, panels.membership = Pipeline, membership
    panels.source_identity = source_identity
    return panels


def archive_rule():
    previous = read(checked(committed(ARCHIVE_FREEZE)))
    for spec in (*previous["code"], *previous["models"], *previous["native"],
                 previous["prior"], previous["predecessor_pool"], previous["older_empty_fallback"]):
        checked(spec)
    return previous


def applicable_sources(sealed):
    # Read source metadata only. No archives, historical answers, or other clones.
    import pr1688_panels as panels

    previous = read(checked(archive_rule()["predecessor_pool"]))
    paths = [spec["path"] for spec in previous["reservations"]]
    paths.extend("results/"+path for path in (*panels.prior.SOURCE_METADATA, *panels.EXTRA_METADATA))
    paths.extend("results/"+path for path in (
        "smoothseed37_1686_20261123/FREEZE.json",
        "toprows31_1687_20261123/FREEZE.json",
        "cubefinish31_1654_20261123/FI_FREEZE.json",
        "core31_1689_20261123/FREEZE.json",
        "core31_1689_20261123/SOURCES.json",
    ))
    if sealed:
        paths.extend("results/"+path for path in panels.SEALED_ONLY_METADATA)
        paths.extend(("results/rarerows29_1682_20261123/OPENED_SOURCES.json",
                      str((OUT/"OPENED_SOURCES.json").relative_to(ROOT))))
    return [ROOT/path for path in dict.fromkeys(paths) if (ROOT/path).is_file()]


def source_identity(rule, sealed):
    from lf1672_sources import SourceIdentity

    identity = SourceIdentity()
    specs = rule["source_reservations"]["sealed" if sealed else "opened"].copy()
    if sealed:
        specs.append(pin(OUT/"OPENED_SOURCES.json"))
    for spec in specs:
        identity.record(read(checked(spec)))
    return identity, specs


def freeze(prior):
    native = [WORK/"tmp"/f"{part}.dylib" for part in ("stock", "trace", "deadline", "diagnosis", "reopen")]
    rules = prior | dict(
        step=1690, utc=utc(), previous=pin(ARCHIVE_FREEZE), validation=pin(OUT/"EQUIVALENCE.json"),
        limits={k: v for k, v in prior["limits"].items() if k != "complete_distinct_readings"} |
               dict(pool_awake_seconds=POOL_SECONDS, stage0_awake_seconds=3000, regression_awake_seconds=2400),
        caps="A capped or errored pool abstains. A required control or reference must resolve for the gate.",
        deduplication="Intern exact body-tail bytes after common supplied prefixes. Exact comparisons resolve hash collisions. "
                      "Readings are sequences of body IDs. Preserve the legacy traversal and first union witness.",
        scoring="Closed masks are derived from the exact pooled body tails; fixed-size score batches preserve original "
                "binary64 addition order and exact quantiles. The selector and matched reference rules are unchanged.",
        source_reservations={k:[pin(path) for path in applicable_sources(k == "sealed")]
                             for k in ("opened", "sealed")},
        source_rule=prior["source_rule"].replace("1676–1688", "1676–1690"),
        opened_seeds={"660": [16906600+i for i in range(4)], "620": [16906200+i for i in range(4)]},
        sealed_shuffle_seeds={name:1690250+i for i,name in enumerate(ORDER)},
        sealed_null_seeds={name:{role:1690400+4*i+j for j,role in enumerate(ROLES)}
                           for i,name in enumerate(ORDER)},
        code=[pin(path) for path in sorted((ROOT/"scripts").glob("ps1690_*"))
              if path.name != "ps1690_close.py"] + [pin(ROOT/"scripts/ore1638_search.cpp")],
        native=[pin(path) for path in native],
        rerun="~/eyeloop/venv/bin/python -B scripts/ps1690_run.py {verify,regression,opened,draw,solve,grade}",
    )
    write(FREEZE, rules)
    checkpoint("Stage 0 streaming equivalence", "FROZEN", freeze=pin(FREEZE))


async def verify(workers):
    stop = begin("Stage 0 streaming equivalence", 3000, read(START)["start_awake"])
    prior = archive_rule()
    (WORK/"tmp/empty.hits").touch()
    items = archive_cases()
    pipelines = {rung:Pipeline(workers, prior, rung, stop) for rung in (740, 700, 660)}
    journal = OUT/"CHILDREN.jsonl"
    child_rows = {row["label"]:row for line in journal.read_text().splitlines()
                  if (row := json.loads(line))} if journal.exists() else {}
    for pipeline in pipelines.values():
        pipeline.validation_children = child_rows
    tiny_path = WORK/"outputs/tiny-equivalence.json"
    if tiny_path.exists():
        tiny_run, tiny = child_rows["tiny-equivalence"], read(tiny_path)
    else:
        tiny_run, tiny, _ = await workers.run("tiny-equivalence", "tiny", stop, cap=180)
    prepared = await asyncio.gather(*(rescore(pipelines[item.rung], item) for item in items))
    details = {}
    assert tiny_run["status"] == "EXIT" and tiny["status"] == "PASS", tiny_run
    paired, skipped = [], []
    for item, equivalence in zip(items, prepared, strict=True):
        case = item.case
        tag = f"{item.rung}/{case.name}"
        details[tag] = dict(one=equivalence, case=case.row)
        assert equivalence["status"] == "COMPLETE" and all(equivalence["equal"].values()), tag
        legacy = read(checked(item.effective["repair"]["raw"]))
        if legacy["status"] != "OVERFLOW":
            paired.append((item, tag, legacy))
        else:
            skipped.append(tag)
    for rung in pipelines:
        pools = {item.case.name:item.case.raw for item in items if item.rung == rung}
        await asyncio.gather(*(pipelines[rung].widen(item.case, pools) for item, _, _ in paired
                               if item.rung == rung))
    for item, tag, legacy in paired:
        case = item.case
        row = case.row["repair"]
        summary = {field:row.get(field) == legacy.get(field) for field in
                   ("status", "ranked", "witnessed_rows", "union_size", "new_readings")}
        if legacy["status"] == "COMPLETE" and row["status"] == "COMPLETE":
            summary.update(pool_equivalence(case.repair, legacy))
        assert all(summary.values()), (tag, summary)
        details[tag]["pair"] = dict(equal=summary, elapsed_seconds=row["elapsed_seconds"])
    # Re-evaluate completed historical verdicts against the exact historical reference profiles.
    decisions = 0
    for item, tag, _ in paired:
        case, old = item.case, item.effective
        if "decision" not in old:
            continue
        raw = case.repair or case.raw
        selected, reason = decide(raw, old["references"], prior)
        reference_key = read(checked(old["decision"]["selection"])) if old["decision"]["selection"] else None
        assert reason == old["decision"]["reason"] and selected == reference_key, tag
        assert eligibility(raw, old["references"], prior) == old["guard_check"], tag
        details[tag]["decision_equal"] = True
        decisions += 1
    # Exercise the new native one-row stream on an archive with a substantial nonempty pool.
    example = next(item for item in items if item.rung == 740 and item.case.name == "en0")
    source = read(checked(example.case.raw["request"]))
    clone = previous.Case("en0", "native-one-check", example.case.packet, {}, None)
    fresh, one_check = await pipelines[740].child(clone, "pool", source, POOL_SECONDS)
    assert fresh["status"] == "COMPLETE" and fresh["sweep"] == example.case.raw["sweep"]
    assert all(pool_equivalence(fresh, example.case.raw).values())
    write(OUT/"EQUIVALENCE.json", checkpoint("Stage 0 streaming comparisons", "PASS",
          tiny=tiny, archived_one=len(items), archived_pair=len(paired),
          completed_archived_decisions=decisions, native_one_check=one_check,
          skipped_overflow_comparisons=skipped, details=details))
    assert awake() < stop
    freeze(prior)


def rule():
    spec = committed(FREEZE)
    frozen = read(checked(spec))
    for path in (*frozen["code"], *frozen["native"], *frozen["models"], frozen["previous"],
                 frozen["validation"], frozen["older_empty_fallback"]):
        checked(path)
    return frozen


async def regression(workers, frozen):
    stop = begin("Stage 1 archived regression", frozen["limits"]["regression_awake_seconds"])
    items = archive_cases()
    equivalence = read(checked(frozen["validation"]))
    skipped = set(equivalence["skipped_overflow_comparisons"])
    pipelines = {rung:Pipeline(workers, frozen, rung, stop) for rung in (740, 700, 660)}
    for item in items:
        case = item.case
        row = equivalence["details"][f"{item.rung}/{case.name}"]["case"]
        case.row = row
        case.raw = read(checked(row["raw"])) | dict(request=case.raw["request"])
        if row.get("repair") and row["repair"]["status"] != NO_PAIR:
            case.repair = read(checked(row["repair"]["raw"]))
    by_rung = {rung:[item.case for item in items if item.rung == rung] for rung in pipelines}
    for rung in (700, 660):
        current = by_rung[rung]
        refs = {case.name:case.raw for case in current}
        for case in current:
            if f"{rung}/{case.name}" in skipped:
                await pipelines[rung].widen(case, refs)
        if rung == 700:
            repeat = {case.name:case for case in current if case.name in ("en0-null0-repeat", "en0-null1-repeat")}
            evaluate_rows(current, frozen, pipelines[rung])
            checkpoint("Stage 1 overflow and paired control",
                       "PASS" if all(previous.silent(case.row) for case in repeat.values()) else "STOP",
                       controls={name:dict(status=c.row["status"], size=c.row["two_row_pool_size"],
                                           lower_bound=c.row["repair"].get("distinct_lower_bound"),
                                           decision=c.row.get("decision")) for name,c in repeat.items()})
    output, gate = {}, True
    for rung, cases in by_rung.items():
        if rung != 700:
            evaluate_rows(cases, frozen, pipelines[rung])
        rows = {}
        for item in items:
            if item.rung != rung:
                continue
            case = item.case
            if item.answer is None:
                case.row["silent"] = previous.silent(case.row)
                gate &= case.row["silent"]
            else:
                answer = read(checked(item.answer))
                case.row.update(baseline.exact_check(case.packet, case.picked, answer))
                case.row.update(membership(case, answer))
                if rung != 660:
                    gate &= case.row["exact"]
            case.row["effective_pool_size"] = (case.row.get("two_row_pool_size")
                if case.repair is not None else case.row["one_row_pool_size"])
            rows[case.name] = case.row
        output[str(rung)] = rows
        checkpoint(f"Stage 1 regression {rung}", "PASS" if gate else "STOP",
                   exact=sum(row.get("exact", False) for row in rows.values()),
                   silent=sum(row.get("silent", False) for row in rows.values()))
    write(OUT/"REGRESSION.json", checkpoint("Stage 1 archived regression", "PASS" if gate else "STOP",
          passed=gate, rungs=output, note="660 archived misses are diagnostics; any accepted wrong text blocks progression."))
    # A diagnostic wrong accept is also a failed regression; a diagnostic abstention alone is allowed.
    diagnostic_wrong = [name for name,row in output["660"].items()
                        if row["correct"] is not None and not row["exact"]]
    if diagnostic_wrong:
        result = read(OUT/"REGRESSION.json")
        write(OUT/"REGRESSION.json", result | dict(status="STOP", passed=False, diagnostic_wrong=diagnostic_wrong))
        checkpoint("Stage 1 archived diagnostic wrong accepts", "STOP", cases=diagnostic_wrong)


def evaluate_rows(cases, frozen, pipeline):
    effective = {case.name:case.repair if case.repair is not None else case.raw for case in cases}
    statuses = {case.name:case.row["status"] for case in cases}
    for case in cases:
        if case.row["status"] != "COMPLETE":
            continue
        if any(statuses.get(ref) not in (None, "COMPLETE", "RADIUS_UNSAT") for ref in reference_names(case.name)):
            case.row["status"] = "REFERENCE_UNRESOLVED"
            continue
        raw = effective[case.name]
        refs = references(case.name, effective)
        case.row["metrics"] = metrics(raw)
        case.picked = pipeline.baseline.decide(case.label, case.packet, case.row, raw, refs)


def main():
    runtime.setup_dirs()
    workers = Workers()
    action = sys.argv[1]
    if action == "verify":
        asyncio.run(verify(workers))
        return
    frozen = rule()
    if action == "regression":
        asyncio.run(regression(workers, frozen))
        return
    panels = activate_panels()
    if action == "grade":
        panels.sealed_grade(frozen)
    else:
        handler = {"opened":panels.opened, "draw":panels.sealed_draw, "solve":panels.sealed_solve}[action]
        asyncio.run(handler(workers, frozen))


if __name__ == "__main__":
    main()
