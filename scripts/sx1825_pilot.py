"""Apply the frozen rule to seven opened practice packets with two owned readers."""

from collections import deque
from dataclasses import dataclass
from math import floor
import os
from pathlib import Path
from shutil import copy2
import signal
from time import sleep

import numpy as np

from ft1578_runtime import Child, awake, pin, read, verify, write
from lr1821_rank import reference_decode
from sx1825_inputs import MISSES, OUT, REGRESSIONS, SHUFFLES, TAGS, WORK, begin, checked, checkpoint
from sx1825_loop import (BASE_CPU, DECK_CPU, FIRST_CPU, LATER_CPU, RETRY_CPU, ROOT_CPU, ROUNDS,
                         add, halves, measurement, offer, supplied_hits)
from wr1784_checks import grade


@dataclass
class Job:
    path: Path
    phase: str
    budget: int
    config: dict

    def start(self, end):
        source = self.path.with_suffix(".request.json")
        write(source, self.config | {"phase": self.phase, "parent": os.getpid(),
                                     "work": str(WORK), "deadline": end - 1})
        return Child("sx1825_worker.py", ("launch", source, self.budget - 4),
                     self.path.with_suffix(".log"), end - awake())


def verdict(timing):
    rc = timing["returncode"]
    if timing["watchdog"] == "stage_time":
        return "AWAKE_CAP"
    if timing["watchdog"] == "memory":
        return "MEMORY_CAP"
    if timing["watchdog"] in {"CPU_CAP", "AWAKE_CAP"}:
        return timing["watchdog"]
    if rc in {-signal.SIGPROF, -signal.SIGXCPU}:
        return "CPU_CAP"
    if rc == 0:
        return "FINISHED"
    return "ERROR"


def run_reader(folder, name, assets, packet, first, menus, cap, original_root=None, previous=None):
    base = folder / name
    path = base.with_suffix(".packet.json")
    if previous is not None:
        assert read(checked(previous["packet"])) == packet
        return previous
    write(path, packet)
    config = dict(packet=str(path), assets=str(assets))
    timing = {}
    if original_root is None:
        root = base.with_suffix(".root.json")
        config["root"] = str(root)
        timing["root"] = yield Job(folder / f"{name}-root", "root", min(ROOT_CPU, cap), config)
        status = verdict(timing["root"])
        data = read(root)
        if status != "FINISHED" or not data or not data["root_complete"]:
            return dict(verdict=status if status != "FINISHED" else "ROOT_INCOMPLETE",
                        phase="root", timing=timing, packet=pin(path))
        cap -= timing["root"]["cpu_seconds"]
        if not data["root_consistent"]:
            return dict(verdict="PROVED_KEYLESS", phase="root", timing=timing, packet=pin(path),
                        root=pin(root))
    else:
        root = original_root
        config["root"] = str(root)
    if floor(cap) < 8:
        return dict(verdict="CPU_CAP", phase="root", timing=timing, packet=pin(path), root=pin(root))
    output = base.with_suffix(".reader.json")
    partial = base.with_suffix(".partial.json")
    inputs = base.with_suffix(".inputs.json")
    write(inputs, dict(menus=list(map(str, menus)), reader_cpu=floor(cap)))
    config.update(first=str(first), inputs=str(inputs), output=str(output), partial=str(partial))
    timing["reader"] = yield Job(folder / f"{name}-reader", "reader", floor(cap), config)
    status = verdict(timing["reader"])
    raw = read(output) or {}
    fallback = output.with_suffix(".fallback.json")
    terminal = {"LEGAL_KEY", "PROVED_KEYLESS"}
    if raw.get("status") not in terminal:
        other = read(fallback) or {}
        if other.get("status") in terminal:
            raw, output = other, fallback
    if status != "ERROR" and raw.get("status") in terminal:
        status = raw["status"]
    elif status == "FINISHED":
        status = raw.get("status", "ERROR")
    return dict(verdict=status, phase="reader", timing=timing, packet=pin(path), root=pin(root),
                reader=pin(output) if output.exists() else None, method=raw.get("method"),
                key=pin(output) if raw.get("key") else None, partial=pin(partial) if partial.exists() else None,
                fallback_candidate_keys=(read(fallback) or {}).get("formula", {}).get("candidate_keys"))


def cpu(result):
    return sum(x["cpu_seconds"] for x in result["timing"].values())


def start_spec(path, first, key, packet):
    guess = first["guess"]
    if all(key[x] == guess[x] for x in ("q", "T")):
        return None
    write(path, first | {"guess": {x: key[x] for x in ("q", "T")},
                         "prefix_hits": supplied_hits(packet, key)})
    return path


def grade_key(packet, run, answer):
    key = read(checked(run["key"]))["key"]
    if answer is None:
        from lw1780_layout import physical

        return dict(legal=True, qualifies=False, **physical(packet, key, frozen_law=False))
    return grade(packet, key, answer)


def play(tag, item, assets, table, threshold, previous):
    folder = WORK / tag
    folder.mkdir(exist_ok=True)
    packet = read(checked(item["packet"]))
    first_path = checked(item["first"])
    first = read(first_path)
    menus = list(map(checked, item["menus"]))
    answer = read(checked(item["answer"])) if "answer" in item else None
    baseline = yield from run_reader(folder, "initial", assets, packet, first_path, menus,
                                     BASE_CPU, checked(item["root"]), previous.get("initial"))
    total = cpu(baseline)
    series = {}
    for arm in ("A", "B", "C") if tag in MISSES else ("A", "B") if tag in REGRESSIONS else ("A",):
        trial, current, attempts = baseline, packet, []
        stopping = "round limit"
        for step in range(1, ROUNDS + 1):
            if trial["verdict"] in {"LEGAL_KEY", "PROVED_KEYLESS", "ERROR", "AWAKE_CAP"}:
                stopping = trial["verdict"]
                break
            if not trial.get("partial"):
                stopping = "no partial candidate"
                break
            saved = read(checked(trial["partial"]))
            candidate = saved["key"]
            proposed, anchors = reference_decode(current, candidate["q"], candidate["T"])
            offered = offer(current, proposed, table, threshold, arm, answer)
            lengths = measurement(current, offered, answer)
            row = dict(round=step, offered=lengths, projected_by_message=list(map(len, proposed)),
                       candidate_source=saved["source"], supplied_hits=saved["supplied_hits"],
                       prefix_anchor_swaps=anchors, attempts=[])
            attempts.append(row)
            if lengths["letters"] == 0:
                stopping = "no letters past gate and margin"
                break
            for retry in (False, True):
                name = f"{arm.lower()}{step}" + ("-half" if retry else "")
                proposal = add(current, offered)
                budget = min(floor(DECK_CPU - total),
                             RETRY_CPU if retry else FIRST_CPU if step == 1 else LATER_CPU)
                if budget < 8:
                    stopping = "deck CPU cap"
                    break
                seed = start_spec(folder / f"{name}.first.json", first, candidate, proposal)
                next_trial = yield from run_reader(folder, name, assets, proposal, seed or first_path,
                                                   menus, budget, previous=previous.get(name))
                row["attempts"].append(dict(offered=measurement(current, offered, answer),
                                            result=next_trial, half_retry=retry))
                total += cpu(next_trial)
                if next_trial["verdict"] == "PROVED_KEYLESS":
                    offered = halves(offered)
                    stopping = "proved conflict"
                    if not retry and any(offered):
                        continue
                    break
                if next_trial["verdict"] in {"ERROR", "AWAKE_CAP", "ROOT_INCOMPLETE"}:
                    stopping = next_trial["verdict"]
                    break
                if next_trial["phase"] == "root":
                    stopping = "root cap"
                    break
                current, trial = proposal, next_trial
                row["retained"] = row["attempts"][-1]["offered"]
                row["extension_feasibility"] = "certified" if trial["key"] else "provisional"
                stopping = trial["verdict"] if trial["key"] else "round limit"
                break
            if "retained" not in row or trial.get("key"):
                break
        certificate = grade_key(packet, trial, answer) if trial.get("key") else None
        series[arm] = dict(rounds=attempts, stop=stopping, final_verdict=trial["verdict"],
                           added=sum(x["retained"]["letters"] for x in attempts if "retained" in x),
                           wrong_added=(sum(x["retained"]["wrong"] for x in attempts if "retained" in x)
                                        if answer is not None else None),
                           cpu_seconds=cpu(baseline) + sum(cpu(y["result"]) for x in attempts for y in x["attempts"]),
                           final_supplied=sum(v is not None for line in current["crib"] for v in line),
                           read=bool(certificate and certificate["qualifies"]),
                           certificate=certificate)
    assert total <= DECK_CPU, (tag, total)
    return dict(initial=baseline, arms=series, reader_cpu_seconds=total,
                case_kind="shuffle" if tag in SHUFFLES else "practice")


def saved_calls(case):
    calls = {"initial": case["initial"]}
    for arm, row in case["arms"].items():
        for round_ in row["rounds"]:
            for attempt in round_["attempts"]:
                name = f"{arm.lower()}{round_['round']}" + ("-half" if attempt["half_retry"] else "")
                calls[name] = attempt["result"]
    return calls


def continuations():
    previous = {}
    diagnostics = OUT / "initial_cap_handling"
    for tag in TAGS:
        path = OUT / f"CASE_{tag}.json"
        original_path = diagnostics / path.name
        if not path.exists() or original_path.exists():
            continue
        calls = saved_calls(read(path))
        if not any(call["verdict"] == "MEMORY_CAP" and call.get("partial") for call in calls.values()):
            continue
        diagnostics.mkdir(exist_ok=True)
        copy2(path, original_path)
        previous[tag] = calls
    if previous:
        for name in ("STAGE2.json", "STAGE3.json"):
            path = OUT / name
            if path.exists():
                copy2(path, diagnostics / name)
                path.unlink()
        checkpoint("CAP_CONTINUATION_START", status="RESUMING_SAVED_PARTIALS",
                   cases={tag: list(calls) for tag, calls in previous.items()})
    return previous


def schedule(games, end):
    waiting = deque(games)
    running = {}

    def advance(tag, game, timing=None):
        try:
            job = game.send(timing)
        except StopIteration as done:
            checkpoint(f"CASE_{tag}", status="FINISHED", **done.value)
            return
        if awake() >= end - 1:
            # Complete the record without starting another child after the cap.
            advance(tag, game, dict(returncode=None, watchdog="stage_time", cpu_seconds=0.0))
            return
        running[tag] = game, job, job.start(end)
        print(f"{tag} {job.path.name} {job.budget} CPU s", flush=True)

    try:
        while waiting or running:
            while waiting and len(running) < 2:
                tag = waiting.popleft()
                advance(tag, games[tag])
            for tag, (game, job, child) in list(running.items()):
                stop = None
                if awake() >= end:
                    stop = "stage_time"
                elif child.cpu is not None and child.cpu >= job.budget - 1:
                    stop = "CPU_CAP"
                timing = child.poll(stop)
                if timing is not None:
                    del running[tag]
                    assert timing["peak_sampled_threads"] <= 1, timing
                    advance(tag, game, timing)
            if running:
                sleep(.25)
    finally:
        for _, _, child in running.values():
            child.poll("interrupted")


def summarize():
    receipts = {tag: read(OUT / f"CASE_{tag}.json") for tag in TAGS}
    summary = {}
    for arm in ("A", "B", "C"):
        games = {tag: row["arms"][arm] for tag, row in receipts.items() if arm in row["arms"]}
        summary[arm] = dict(english_reads=sum(games[tag]["read"] for tag in MISSES),
                            finnish_reads=sum(games[tag]["read"] for tag in REGRESSIONS) if arm != "C" else None,
                            added=sum(row["added"] for row in games.values()),
                            wrong_added=sum(row["wrong_added"] or 0 for row in games.values()),
                            reader_cpu_seconds=sum(row["cpu_seconds"] for row in games.values()),
                            by_case={tag: {k: row[k] for k in ("read", "added", "wrong_added", "cpu_seconds",
                                                               "stop", "final_verdict", "final_supplied")}
                                     for tag, row in games.items()})
    a = summary["A"]
    shuffles = {tag: dict(keyless=a["by_case"][tag]["final_verdict"] == "PROVED_KEYLESS",
                          no_extension=all(row["offered"]["letters"] == 0 for row in
                                           receipts[tag]["arms"]["A"]["rounds"]))
                for tag in SHUFFLES}
    passed = a["english_reads"] >= 2 and a["finnish_reads"] == 2 and all(
        row["keyless"] and row["no_extension"] for row in shuffles.values())
    checkpoint("STAGE2", status="PASS" if passed else "FAIL", arms=summary, shuffles=shuffles,
               reader_cpu_seconds=sum(result["reader_cpu_seconds"] for result in receipts.values()),
               cases={tag: pin(OUT / f"CASE_{tag}.json") for tag in TAGS})
    if not passed:
        checkpoint("STAGE3", status="GATED", decks_drawn=0, reason="Stage 2 development gate failed")


def stage2():
    end = begin(2)
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    rule = read(OUT / "RULE.json")
    correction = read(OUT / "CAP_CONTINUATION.json")
    for spec in rule["declared_code"]:
        if correction and spec == correction["original_code"]:
            spec = correction["continued_code"]
        verify(spec)
    pins = read(OUT / "PINS.json")
    assets = checked(pins["reader_assets"]["sh1723_footprint"]).parent
    tables = {lang: np.fromfile(checked(spec["table"]), dtype="<f8")
              for lang, spec in read(OUT / "MODELS.json")["models"].items()}
    previous = continuations() if correction else {}
    games = {}
    for tag in TAGS:
        lang = "fi" if tag.startswith("fi") else "en"
        threshold = rule["language"]["thresholds"][lang]["bits_per_letter"]
        if tag in previous or not (OUT / f"CASE_{tag}.json").exists():
            games[tag] = play(tag, pins["cases"][tag], assets, tables[lang], threshold,
                              previous.get(tag, {}))
    schedule(games, end)
    summarize()
