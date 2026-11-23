"""Draw independent practice plants and keep the sealed panel answer-free until grading."""

import asyncio
import json
from pathlib import Path
from secrets import randbits
import sys
from unittest.mock import patch

from fm1577_common import LENGTHS, awake, read, replay, utc, write
from br1619_prefix import independent_positions
from lf1672_sources import SourceIdentity
from ore1638_checks import legal_witness
import rg1678_panel as baseline
from se1669_run import cuts, full_shuffle
from sl1685_run import (ORDER, PREVIOUS, ROLES, RUNGS, Solver, crop, draw, exact_check)
from sl1685_runtime import CAPS, FREEZE, OUT, ROOT, WORK, begin, checked, checkpoint, committed, pin
from sr1652_inputs import parse_text

SEALED = OUT / "SEALED_FREEZE.json"
INPUTS = OUT / "INPUT_SEAL.json"
DECISIONS = OUT / "DECISIONS.json"
OUTPUT_SEAL = OUT / "OUTPUT_SEAL.json"
SHUFFLES = tuple(p + "-shuffle" for p in ORDER)
NULLS = tuple(f"{p}-{role}" for p in ORDER for role in ROLES)
SOURCE_METADATA = (
    "rung800_1676_20261123/SOURCES.json", "rung800_1676_20261123/DEV_INPUTS.json",
    "rung800b_1678_20261123/SOURCES.json", "anneal37_1680_20261123/OPENED_PROTOCOL.json",
    "emptypool780_1681_20261123/SOURCES.json", "emptypool780_1681_20261123/SOURCE_1677.json",
    "rarerows29_1682_20261123/SOURCES.json", "smoothfinish31_1683_20261123/FREEZE.json",
)
SOURCE_NAMES = {"SOURCES.json", "SOURCE_RESERVATION.json", "SOURCE_ALIAS_CHECK.json",
                "OPENED_PROTOCOL.json", "GENERATION.json", "PROTOCOL.json", "FREEZE.json"}


def source_identity(frozen, add_opened):
    previous = read(checked(frozen["predecessor_pool"]))
    receipts = [ROOT / spec["path"] for spec in previous["reservations"]]
    receipts.extend(ROOT / "results" / name for name in SOURCE_METADATA)
    for result in (ROOT / "results").glob("*_1684_*"):
        receipts.extend(path for path in result.iterdir() if path.name in SOURCE_NAMES)
    if add_opened:
        receipts.append(OUT / "OPENED_SOURCES.json")
    seen, used = SourceIdentity(), []
    for path in dict.fromkeys(receipts):
        if path.is_file():
            seen.record(read(path))
            used.append(pin(path))
    return seen, used


async def obtain(workers, frozen, stop, stage):
    identity, used = source_identity(frozen, stage == "sealed")

    async def language_sources(language):
        selected, attempts = [], []
        for work in frozen["source_candidates"][language]:
            if awake() >= stop:
                raise TimeoutError("Public source deadline")
            if work in identity.works:
                attempts.append(dict(work=work, status="reserved ID"))
                continue
            file = WORK / "sources" / f"pg{work}.txt"
            catalog = f"https://www.gutenberg.org/ebooks/{work}"
            directory = "/".join(str(work)[:-1]) + f"/{work}/{work}"
            cache = f"/cache/epub/{work}/pg{work}.txt"
            ending = "-8" if language == "fi" else ""
            urls = [
                f"https://ftp.gwdg.de/pub/misc/gutenberg/{directory}{ending}.txt",
                "https://www.gutenberg.org" + cache,
                "https://gutenberg.pglaf.org" + cache,
                f"https://mirrors.xmission.com/gutenberg/{directory}{ending}.txt",
            ]
            for i, url in enumerate(urls):
                result, _, _ = await workers.run(f"{stage}-source-pg{work}-{i}", "source", stop,
                                                 url, output=file, cap=18, curl=True)
                if result["status"] == "DISK_FLOOR":
                    raise OSError("Disk fell below 6 GiB before public source fetch")
                if result["status"] != "EXIT":
                    continue
                parsed = parse_text(work, language, file, catalog, url)
                if parsed is not None:
                    break
            else:
                attempts.append(dict(work=work, status="public text or language unavailable"))
                continue
            text, meta = parsed
            if len(text) < 12000 or identity.overlap(work, meta):
                attempts.append(dict(work=work, status="short or overlapping work"))
                continue
            identity.record(meta)
            selected.append((text, meta))
            attempts.append(dict(work=work, status="selected"))
            if len(selected) == 2:
                return selected, attempts
        raise RuntimeError(f"Fewer than two eligible public {language} books: {attempts}")

    cohorts = await asyncio.gather(*(language_sources(lang) for lang in ("en", "fi")))
    choices = {f"{lang}{i}": item for lang, (items, _) in zip(("en", "fi"), cohorts, strict=True)
               for i, item in enumerate(items)}
    write(OUT / f"{stage.upper()}_SOURCES.json", dict(utc=utc(), reservation_receipts=used,
          works={name: choices[name][1] for name in ORDER}, attempts=[rows for _, rows in cohorts]))
    return choices


def save_packet(name, packet):
    path = WORK / "packets" / f"{name}.json"
    write(path, packet)
    return pin(path)


def save_answer(name, truth, seed, windows, source):
    path = WORK / "evaluator" / f"{name}.answer.json"
    write(path, truth | dict(seed=seed, windows=windows, source=source))
    path.chmod(0o400)
    return pin(path)


def silent(row):
    return row["status"] in ("COMPLETE", "RADIUS_UNSAT") and not row.get("decision", {}).get("selection")


async def opened(workers, frozen):
    stop = begin("Stage 2 opened descent", CAPS["opened"])
    assert read(OUT / "CORRECTNESS.json")["status"] == "PASS"
    choices = await obtain(workers, frozen, stop, "opened")
    summary, lowest, latest = {}, None, None
    for rung in RUNGS:
        begin(f"Stage 2 rung {rung}", max(0, stop-awake()))
        solver = Solver(workers, frozen, rung, stop)
        plants = {}
        for name, seed in zip(ORDER, frozen["opened_plant_seeds"][str(rung)], strict=True):
            text, meta = choices[name]
            packet, truth, windows = draw(text, seed, rung, stop)
            label = f"open{rung}-{name}"
            spec = dict(packet=save_packet(label, packet), answer=save_answer(label, truth, seed, windows, meta),
                        source_work=meta["work"])
            plants[name] = packet, truth, spec

        async def assess(name):
            packet, truth, spec = plants[name]
            label = f"open{rung}-{name}"
            row, raw, _ = await solver.case(label, packet, name[:2], truth)
            picked = solver.decide(label, packet, row, raw, [])
            return row | spec | dict(grade=exact_check(packet, picked, truth))

        rows = dict(zip(ORDER, await asyncio.gather(*(assess(name) for name in ORDER)), strict=True))
        count = sum(row["grade"]["exact"] for row in rows.values())
        summary[str(rung)] = checkpoint(f"Stage 2 rung {rung}", "PASS" if count >= 3 else "STOP",
                                        exact=count, plants=rows)
        write(OUT / "OPENED.json", dict(rungs=summary, lowest_passing=lowest if count < 3 else rung))
        if count < 3:
            break
        lowest, latest = rung, plants

    controls = {}
    if lowest is not None:
        checkpoint("Stage 2 opened controls", "START", rung=lowest)
        solver = Solver(workers, frozen, lowest, stop)
        target, truth, _ = latest["en0"]
        shuffled, recipe = full_shuffle(target, frozen["opened_shuffle_seed"], cuts(lowest))
        assert crop(shuffled, lowest) == crop(target, lowest)
        test_cases = (("random", target, "random"), ("shuffle", shuffled, "smooth"))

        async def assess_control(name, packet, method):
            label = f"open{lowest}-{name}"
            proof = save_packet(label, packet)
            row, raw, _ = await solver.case(label, packet, "en", truth, method)
            solver.decide(label, packet, row, raw, [])
            return row | dict(packet=proof, silent=silent(row))

        controls = dict(zip((name for name, _, _ in test_cases),
                            await asyncio.gather(*(assess_control(*case) for case in test_cases)),
                            strict=True))
        controls["shuffle"]["recipe"] = recipe
        checkpoint("Stage 2 opened controls", "PASS" if all(r["silent"] for r in controls.values()) else "STOP",
                   rung=lowest)
    advance = lowest is not None and all(row["silent"] for row in controls.values())
    write(OUT / "OPENED.json", checkpoint("Stage 2 opened descent", "PASS" if advance else "STOP",
          rungs=summary, lowest_passing=lowest, controls=controls, sealed_authorized=advance))


def control_packets(name, packet, frozen, rung):
    config = dict(shuffle_seeds=frozen["sealed_shuffle_seeds"], null_seeds=frozen["sealed_null_seeds"])
    with patch.multiple(baseline, CUTS=cuts(rung)):
        # The generator calls framing.crop, so keep this patch over its iteration.
        from rg1676_run import __name__ as framing_module
        with patch(framing_module + ".CUTS", cuts(rung)):
            return list(baseline.case_controls(name, packet, config))


async def sealed_draw(workers, frozen):
    stop = begin("Stage 3 sealed draw")
    opened_row = read(checked(committed(OUT / "OPENED.json")))
    assert opened_row["sealed_authorized"] and not SEALED.exists() and not INPUTS.exists()
    rung = opened_row["lowest_passing"]
    assert rung in RUNGS and rung < 780
    write(SEALED, dict(status="FROZEN", utc=utc(), rung=rung, cuts=cuts(rung), freeze=committed(FREEZE),
                       opened=pin(OUT / "OPENED.json"), order=[*ORDER, *SHUFFLES, *NULLS],
                       sealed_gate=frozen["sealed_gate"]))
    choices = await obtain(workers, frozen, stop, "sealed")
    packets = {}
    for name in ORDER:
        text, meta = choices[name]
        seed = randbits(128)
        packet, truth, windows = draw(text, seed, rung, stop)
        answer = save_answer(name, truth, seed, windows, meta)
        controls = {label: dict(packet=save_packet(label, target), recipe=recipe)
                    for label, target, recipe in control_packets(name, packet, frozen, rung)}
        packets[name+"-shuffle"] = controls.pop(name+"-shuffle") | dict(language=name[:2])
        packets[name] = dict(packet=save_packet(name, packet), answer=answer, language=name[:2],
                             controls=controls, round_trips=9)
    assert awake() < stop
    count = sum(1+len(row.get("controls", {})) for row in packets.values())
    assert count == 152
    write(INPUTS, dict(utc=utc(), freeze=pin(SEALED), sources=pin(OUT / "SEALED_SOURCES.json"),
                       candidate_packets=count, packets=packets))
    checkpoint("Stage 3 sealed draw", "SEALED", rung=rung, candidate_packets=count, plants=len(ORDER))


def guard_answers():
    def audit(event, args):
        if event != "open" or not isinstance(args[0], (str, bytes, Path)):
            return
        path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
        if (path.is_relative_to(WORK / "evaluator") or path.is_relative_to(WORK / "sources")
                or path.name.endswith(".answer.json")):
            raise PermissionError("Sealed practice answer or source")
        if path.is_relative_to(ROOT.parent):
            relative = path.relative_to(ROOT.parent).parts
            if len(relative) >= 2 and relative[0].startswith("NoitaEyePuzzle"):
                if relative[1] in {"scratch", "data", "raw", "truth"} or (
                    relative[1] == "generated" and not path.is_relative_to(WORK)
                ):
                    raise PermissionError("Practice data outside this run's workspace")
    sys.addaudithook(audit)


async def sealed_solve(workers, frozen):
    stop = begin("Stage 3 sealed solve")
    protocol, inputs = (read(checked(committed(path))) for path in (SEALED, INPUTS))
    assert inputs["freeze"] == pin(SEALED) and protocol["freeze"] == pin(FREEZE)
    assert not DECISIONS.exists() and not OUTPUT_SEAL.exists()
    guard_answers()
    solver = Solver(workers, frozen, protocol["rung"], stop)
    rows, pools = {}, {}

    async def plant_group(name):
        spec = inputs["packets"][name]
        target = read(checked(spec["packet"]))
        row, raw, setup = await solver.case(name, target, spec["language"])
        rows[name], pools[name] = row | dict(packet=spec["packet"]), raw
        if setup is None:
            for role in ROLES:
                rows[f"{name}-{role}"] = dict(
                    status="RADIUS_UNSAT" if row["status"] == "RADIUS_UNSAT" else "PARENT_PREFIX_UNRESOLVED",
                    parent=name, shared_refutation=row["status"] == "RADIUS_UNSAT")
            return
        key, fixed, weak = setup
        for role in ROLES:
            label = f"{name}-{role}"
            control = spec["controls"][f"{name}-b{weak+1}-{role}"]
            packet = read(checked(control["packet"]))
            prefix = row["prefix"]
            cropped = crop(packet, protocol["rung"])
            assert cropped == read(checked(prefix["crop"]))
            assert independent_positions(cropped, key | dict(plaintext=cropped["crib"])) == prefix["independent_replay"]
            result, raw = await solver.pool(label, packet, key, fixed, weak, spec["language"])
            rows[label] = result | dict(parent=name, packet=control["packet"], shared_verified_prefix=True,
                                        crop_key=prefix["crop_key"])
            pools[label] = raw

    async def shuffled(name):
        spec = inputs["packets"][name]
        row, raw, _ = await solver.case(name, read(checked(spec["packet"])), spec["language"])
        rows[name], pools[name] = row | dict(packet=spec["packet"]), raw

    # Only these tasks can launch search workers, through one shared two-slot semaphore.
    await asyncio.gather(*(plant_group(name) for name in ORDER), *(shuffled(name) for name in SHUFFLES))
    for name in protocol["order"]:
        row = rows[name]
        if row["status"] == "COMPLETE":
            target = read(checked(row["packet"]))
            solver.decide(name, target, row, pools[name], baseline.references(name, pools))
    complete = all(row["status"] in ("COMPLETE", "RADIUS_UNSAT") for row in rows.values())
    write(DECISIONS, dict(utc=utc(), status="COMPLETE" if complete else "UNRESOLVED", rung=protocol["rung"],
                          freeze=pin(SEALED), inputs=pin(INPUTS), cases={name:rows[name] for name in protocol["order"]}))
    write(OUTPUT_SEAL, dict(utc=utc(), decisions=pin(DECISIONS), answer_reads_by_solver=0))
    checkpoint("Stage 3 sealed solve", "SEALED", rung=protocol["rung"], cases=len(rows), complete=complete)


def sealed_grade(frozen):
    stop = begin("Stage 3 post-seal grade")
    protocol, inputs, output = (read(checked(committed(path))) for path in (SEALED, INPUTS, OUTPUT_SEAL))
    decisions = read(checked(output["decisions"]))
    assert committed(DECISIONS) == output["decisions"]
    assert decisions["freeze"] == pin(SEALED) and decisions["inputs"] == pin(INPUTS)
    rung, rows, packets = protocol["rung"], decisions["cases"], inputs["packets"]
    raw_pools = {name: read(checked(row["raw"])) for name, row in rows.items() if row["status"] == "COMPLETE"}
    plants, controls = {}, {}
    for name, row in rows.items():
        picked = None
        if row["status"] == "COMPLETE":
            refs, raw = baseline.references(name, raw_pools), raw_pools[name]
            from lf1672_panel import decide
            from rg1678_freeze import eligibility
            assert row["references"] == refs and row["guard_check"] == eligibility(raw, refs, frozen)
            picked, reason = decide(raw, refs, frozen)
            decision = row["decision"]
            assert reason == decision["reason"]
            assert picked == (read(checked(decision["selection"])) if decision["selection"] else None)
            if picked is not None:
                target = read(checked(row["packet"]))
                assert legal_witness(target, picked) == replay(target, picked, "W4") == 9
        common = dict(status=row["status"], metrics=row.get("metrics"),
                      reason=row.get("decision", {}).get("reason"))
        if name in ORDER:
            spec = packets[name]
            target, answer = (read(checked(spec[field])) for field in ("packet", "answer"))
            assert legal_witness(target, answer) == replay(target, answer, "W4") == 9
            meta = answer["source"]
            text, actual_meta = parse_text(meta["work"], name[:2], checked(meta["raw"]),
                                           meta["catalog"], meta["fetch_url"])
            replayed, truth, windows = draw(text, answer["seed"], rung, stop)
            assert target == replayed and meta == actual_meta
            assert truth | dict(seed=answer["seed"], windows=windows, source=meta) == answer
            count = 1
            for label, packet, recipe in control_packets(name, target, frozen, rung):
                control = packets[label] if label.endswith("-shuffle") else spec["controls"][label]
                assert packet == read(checked(control["packet"]))
                assert json.loads(json.dumps(recipe)) == control["recipe"]
                count += 1
            plants[name] = common | exact_check(target, picked, answer) | dict(regenerated=count)
        else:
            controls[name] = common | dict(silent=silent(row))
    exact = sum(row["exact"] for row in plants.values())
    shuffles, nulls = ({name:controls[name] for name in labels} for labels in (SHUFFLES, NULLS))
    passed = exact >= 3 and all(row["silent"] for row in controls.values()) and decisions["status"] == "COMPLETE"
    write(OUT / "GRADE.json", checkpoint("Stage 3 post-seal grade", "PASS" if passed else "STOP",
          exact=exact, plants=plants, shuffles=shuffles, nulls=nulls, rung=rung, decisions=pin(DECISIONS),
          passed=passed, tracked_letters=rung if passed else 800, eye_recovery_gate_credit=0))
