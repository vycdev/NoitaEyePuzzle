"""Draw and grade fresh public-source practice panels behind the stage gates."""

import asyncio
import json
from secrets import randbits
from unittest.mock import patch

from fm1577_common import awake, read, replay, utc, write
from lf1672_panel import decide
from lf1672_sources import SourceIdentity
from pr1688_run import Case, Pipeline, membership, silent
from pr1688_runtime import FREEZE, OUT, PRIOR, ROOT, WORK, begin, checked, checkpoint, committed, pin
from rg1678_panel import references
from rg1678_freeze import eligibility
from sl1685_run import ORDER, ROLES, draw, exact_check
import sl1685_panel as prior
from sr1652_inputs import parse_text

OPENED = OUT / "OPENED.json"
OPEN_INPUTS = OUT / "OPENED_INPUTS.json"
SEALED = OUT / "SEALED_FREEZE.json"
INPUTS = OUT / "INPUT_SEAL.json"
DECISIONS = OUT / "DECISIONS.json"
OUTPUT_SEAL = OUT / "OUTPUT_SEAL.json"
SHUFFLES = tuple(f"{name}-shuffle" for name in ORDER)
NULLS = tuple(f"{name}-{role}" for name in ORDER for role in ROLES)
SEALED_ORDER = (*ORDER, *SHUFFLES, *NULLS)
EXTRA_METADATA = (
    "smoothladder29_1685_20261123/SEALED_SOURCES.json",
    "smoothfinish31_1683_20261123/FI_PROTOCOL.json",
    "fullmovecube33_1684_20261123/FREEZE.json",
)
SEALED_ONLY_METADATA = (
    "smoothladder29_1685_20261123/OPENED_SOURCES.json",
    "hardrows37_1677_20261123/RULE.json",
    "cubefinish31_1654_20261123/FI_GENERATION.json",
    "toprows31_1687_20261123/FREEZE.json",
    "poolrepair660_1688_20261123/OPENED_SOURCES.json",
)


def source_identity(rule, sealed):
    previous = read(checked(rule["predecessor_pool"]))
    receipts = [ROOT / spec["path"] for spec in previous["reservations"]]
    receipts.extend(ROOT/"results"/name for name in (*prior.SOURCE_METADATA, *EXTRA_METADATA))
    if sealed:
        receipts.extend(ROOT/"results"/name for name in SEALED_ONLY_METADATA)
    seen, pins = SourceIdentity(), []
    for path in dict.fromkeys(receipts):
        if path.is_file():
            seen.record(read(path))
            pins.append(pin(path))
    return seen, pins


async def sources(workers, rule, stop, stage):
    with patch.object(prior, "source_identity", source_identity):
        return await prior.obtain(workers, rule, stop, stage)


def controls(name, packet, rule, rung):
    result = {}
    for label, target, recipe in prior.control_packets(name, packet, rule, rung):
        result[label] = dict(packet=prior.save_packet(label, target), recipe=recipe)
    return result


def draw_panel(rung, stop, rule, books, sealed):
    prefix = "sealed" if sealed else f"open{rung}"
    packets = {}
    for index, name in enumerate(ORDER):
        label = f"{prefix}-{name}"
        text, metadata = books[name]
        seed = randbits(128) if sealed else rule["opened_seeds"][str(rung)][index]
        packet, truth, windows = draw(text, seed, rung, stop)
        item = dict(packet=prior.save_packet(label, packet), language=name[:2],
                    answer=prior.save_answer(label, truth, seed, windows, metadata))
        if sealed or index == 0:
            matching = controls(label, packet, rule | dict(
                sealed_shuffle_seeds={label:rule["sealed_shuffle_seeds"][name]},
                sealed_null_seeds={label:rule["sealed_null_seeds"][name]}), rung)
            packets[f"{name}-shuffle"] = matching.pop(f"{label}-shuffle") | dict(language=name[:2])
            item["controls"] = matching
        packets[name] = item
    expected = 152 if sealed else 41
    assert sum(1+len(row.get("controls", {})) for row in packets.values()) == expected
    return packets


async def solve_panel(workers, rule, rung, stop, packets, sealed):
    prefix = "sealed" if sealed else f"open{rung}"
    pipeline = Pipeline(workers, rule, rung, stop)
    null_names = NULLS if sealed else tuple(f"en0-{role}" for role in ROLES)
    shuffle_names = SHUFFLES if sealed else ("en0-shuffle", "en0-random")

    async def group(name):
        item = packets[name]
        packet = read(checked(item["packet"]))
        label = f"{prefix}-{name}"
        case, setup = await pipeline.parent(name, label, packet)
        case.row["packet"] = item["packet"]
        result = [case]
        if name not in ORDER or (not sealed and name != "en0"):
            return result
        for role in ROLES:
            control = f"{name}-{role}"
            if setup is None:
                result.append(Case(control, f"{prefix}-{control}", {}, dict(
                    status=case.row["status"], parent=name,
                    shared_refutation=case.row["status"] == "RADIUS_UNSAT"), None))
                continue
            spec = item["controls"][f"{label}-b{setup[-1]+1}-{role}"]
            target = read(checked(spec["packet"]))
            matched = await pipeline.null(control, f"{prefix}-{control}", target, case, setup)
            matched.row["packet"] = spec["packet"]
            result.append(matched)
        return result

    async def shuffle(name):
        if name == "en0-random":
            target = packets["en0"]["packet"]
            method = "random"
        else:
            target = packets[name]["packet"]
            method = "smooth"
        case, _ = await pipeline.parent(name, f"{prefix}-{name}", read(checked(target)), method=method)
        case.row["packet"] = target
        return [case]

    groups = await asyncio.gather(*(group(name) for name in ORDER),
                                  *(shuffle(name) for name in shuffle_names))
    by_label = {case.name:case for cases in groups for case in cases}
    assert set(by_label) == set([*ORDER, *shuffle_names, *null_names])
    return await pipeline.evaluate([by_label[name] for name in (*ORDER, *shuffle_names, *null_names)])


def grade_panel(cases, packets):
    plants, control_rows = {}, {}
    for case in cases:
        if case.name in ORDER:
            truth = read(checked(packets[case.name]["answer"]))
            assert replay(case.packet, truth, "W4") == 9
            plants[case.name] = case.row | exact_check(case.packet, case.picked, truth) | membership(case, truth)
        else:
            control_rows[case.name] = case.row | dict(silent=silent(case.row))
    wrong = [name for name, row in plants.items() if row["correct"] is not None and not row["exact"]]
    exact = sum(row["exact"] for row in plants.values())
    return dict(exact=exact, wrong=wrong, plants=plants, controls=control_rows,
                passed=exact >= 3 and not wrong and all(row["silent"] for row in control_rows.values()))


async def opened(workers, rule):
    stop = begin("Stage 2 fresh opened panel", rule["limits"]["opened_awake_seconds"])
    assert read(checked(committed(OUT/"REGRESSION.json")))["passed"]
    books = await sources(workers, rule, stop, "opened")
    rounds, cohorts, lowest = {}, {}, None
    for rung in (660, 620):
        if rung == 620 and (lowest is None or stop-awake() < 1200):
            break
        begin(f"Stage 2 opened {rung}", stop-awake())
        packets = draw_panel(rung, stop, rule, books, sealed=False)
        cohorts[str(rung)] = packets
        write(OPEN_INPUTS, dict(freeze=pin(FREEZE), sources=pin(OUT/"OPENED_SOURCES.json"), rungs=cohorts))
        results = await solve_panel(workers, rule, rung, stop, packets, sealed=False)
        result = grade_panel(results, packets)
        rounds[str(rung)] = result
        if result["passed"] and (rung == 660 or result["exact"] == 4):
            lowest = rung
        checkpoint(f"Stage 2 opened {rung}", "PASS" if result["passed"] else "STOP",
                   exact=result["exact"], wrong=result["wrong"],
                   controls_silent=sum(row["silent"] for row in result["controls"].values()))
        write(OPENED, dict(rungs=rounds, lowest_passing=lowest, sealed_authorized=lowest is not None))
        if rung == 660 and not result["passed"]:
            break
    checkpoint("Stage 2 opened panel", "PASS" if lowest else "STOP", selected_rung=lowest)


async def sealed_draw(workers, rule):
    stop = begin("Stage 3 sealed generation")
    observed = read(checked(committed(OPENED)))
    assert observed["sealed_authorized"] and not SEALED.exists() and not INPUTS.exists()
    rung = observed["lowest_passing"]
    assert rung in (660, 620)
    write(SEALED, dict(status="FROZEN", utc=utc(), freeze=committed(FREEZE), opened=committed(OPENED),
                       rung=rung, order=SEALED_ORDER, sealed_gate=rule["sealed_gate"]))
    books = await sources(workers, rule, stop, "sealed")
    packets = draw_panel(rung, stop, rule, books, sealed=True)
    write(INPUTS, dict(status="SEALED", utc=utc(), protocol=pin(SEALED),
                       sources=pin(OUT/"SEALED_SOURCES.json"), packets=packets, candidate_packets=152))
    checkpoint("Stage 3 sealed generation", "SEALED", rung=rung, candidate_packets=152)


async def sealed_solve(workers, rule):
    stop = begin("Stage 3 blind decisions")
    protocol, seal = (read(checked(committed(path))) for path in (SEALED, INPUTS))
    assert protocol["freeze"] == pin(FREEZE) and seal["protocol"] == pin(SEALED)
    assert not DECISIONS.exists() and not OUTPUT_SEAL.exists()
    prior.guard_answers()
    cases = await solve_panel(workers, rule, protocol["rung"], stop, seal["packets"], sealed=True)
    rows = {case.name:case.row for case in cases}
    assert list(rows) == list(protocol["order"])
    write(DECISIONS, dict(status="SEALED", utc=utc(), inputs=pin(INPUTS), protocol=pin(SEALED), cases=rows))
    write(OUTPUT_SEAL, dict(status="SEALED", utc=utc(), decisions=pin(DECISIONS), answer_reads_by_solver=0))
    checkpoint("Stage 3 blind decisions", "SEALED", rung=protocol["rung"], cases=len(rows))


def sealed_grade(rule):
    stop = begin("Stage 3 post-seal grading")
    output = read(checked(committed(OUTPUT_SEAL)))
    assert output["decisions"] == committed(DECISIONS)
    decisions = read(checked(output["decisions"]))
    protocol, seal = (read(checked(decisions[key])) for key in ("protocol", "inputs"))
    packets = seal["packets"]
    rows = decisions["cases"]
    raw = {}
    for name, row in rows.items():
        if row["status"] in ("COMPLETE", "REFERENCE_UNRESOLVED"):
            effective = row.get("repair")
            if effective is None or effective["status"] == "NO_PAIR":
                effective = row.get("one_fallback", row)
            raw[name] = read(checked(effective["raw"]))
    cases, replayed = [], 0
    for name, row in rows.items():
        packet = read(checked(row["packet"])) if "packet" in row else {}
        candidate = None
        if row["status"] == "COMPLETE":
            refs = references(name, raw)
            # A completed reference blocked only by one of its own partners still has a pool.
            assert refs == row["references"]
            assert eligibility(raw[name], refs, rule) == row["guard_check"]
            candidate, reason = decide(raw[name], refs, rule)
            assert row["decision"]["reason"] == reason
            selection = row["decision"]["selection"]
            assert candidate == (read(checked(selection)) if selection else None)
            if candidate:
                assert replay(packet, candidate, "W4") == 9
        base, widened = None, None
        if name in ORDER:
            item = packets[name]
            answer = read(checked(item["answer"]))
            metadata = answer["source"]
            book, meta = parse_text(metadata["work"], name[:2], checked(metadata["raw"]),
                                    metadata["catalog"], metadata["fetch_url"])
            expected, truth, windows = draw(book, answer["seed"], protocol["rung"], stop)
            assert expected == packet and meta == metadata
            assert answer == truth | dict(seed=answer["seed"], windows=windows, source=meta)
            replayed += 1
            label = f"sealed-{name}"
            settings = rule | dict(sealed_shuffle_seeds={label:rule["sealed_shuffle_seeds"][name]},
                                   sealed_null_seeds={label:rule["sealed_null_seeds"][name]})
            for control, target, recipe in prior.control_packets(label, packet, settings, protocol["rung"]):
                spec = packets[f"{name}-shuffle"] if control.endswith("-shuffle") else item["controls"][control]
                assert target == read(checked(spec["packet"])) and json.loads(json.dumps(recipe)) == spec["recipe"]
                replayed += 1
            baseline = row.get("one_fallback", row).get("raw")
            if baseline:
                base = read(checked(baseline))
                request = row.get("one_fallback", row).get("request")
                if request is None:
                    request = pin(WORK/"tmp"/f"{label}-pool-input.json")
                base["request"] = request
            if row.get("repair", {}).get("raw"):
                widened = read(checked(row["repair"]["raw"]))
        cases.append(Case(name, name, packet, row, base, repair=widened, picked=candidate))
    result = grade_panel(cases, packets)
    assert replayed == 152
    rung = protocol["rung"]
    write(OUT/"GRADE.json", checkpoint("Stage 3 post-seal grade", "PASS" if result["passed"] else "STOP",
          rung=rung, tracked_letters=rung if result["passed"] else 700, eye_recovery_gate_credit=0,
          regeneration_count=replayed, decision_commitment=output["decisions"], **result))
