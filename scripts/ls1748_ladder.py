"""Run and grade the fixed 1726/1733 practice pipeline from zero supplied letters."""
import os
from pathlib import Path
import signal
import subprocess
from time import sleep

import ls1748_data as ls
from ft1578_runtime import Child

ARCHIVE = ls.ROOT / "generated/ladder43_1719/ld1719_assets"
V2 = ls.ROOT / "results/handoff57_1715_20261124/PREREGISTRATION.json"
RUNTIME = ls.ROOT / "scripts/ls1748_worker.py"


def assets():
    specs = ls.read(ls.BASE)["native"]
    for name, spec in specs.items():
        source = ARCHIVE / name
        if not source.exists():
            raise FileNotFoundError(source)
        ls.verify(spec, source)
        destination = ls.ASSETS / name
        if not destination.exists():
            # This is a read-only reference. Its content is checked against the historical pin.
            destination.symlink_to(source)
    guard = ls.ASSETS / "memory.dylib"
    if not guard.exists():
        obj = ls.TMP / "memory.o"
        source = ls.ROOT / "scripts/lp1722_memory.c"
        subprocess.run(["clang", "-O2", "-c", source, "-o", obj], check=True, timeout=40)
        subprocess.run(["clang", "-dynamiclib", obj, "-o", guard], check=True, timeout=40)
    return {name: ls.pin(ls.ASSETS / name) for name in (*specs, guard.name)}


def launch(entry, args, label, cap, end):
    cap = min(cap, end - ls.awake())
    if cap < 1:
        raise TimeoutError(f"Awake cap before {label}")
    log = ls.TMP / f"{label}.log"
    if log.exists():
        log = ls.TMP / f"{label}-{int(ls.awake()*1000)}.log"
    child = Child(RUNTIME.name, args, log, cap)
    try:
        while child.poll("threads" if child.peak_threads > 1 else None) is None:
            sleep(.25)
    finally:
        if child.result is None:
            child.poll("interrupted")
    timing = child.result | dict(label=label, log=ls.pin(log))
    if timing["returncode"] in (85, 86):
        timing["watchdog"] = "memory"
    ls.write(log.with_suffix(".timing.json"), timing)
    if timing["returncode"] and not timing["watchdog"] and args != ("guard",):
        raise RuntimeError(f"Worker {label} failed: {log.read_text()[-4500:]}")
    if args == ("guard",):
        assert timing["returncode"] == 86, timing
    print(label, timing["returncode"], timing["watchdog"], round(timing["cpu_seconds"], 3), flush=True)
    return timing


def end_worker(signum, frame):
    raise KeyboardInterrupt(f"Run interrupted by signal {signum}")


def bind(n):
    import ld1719_pipeline as panel
    import sp1710_fresh as frozen
    import sp1710_run as history
    import hf1715_run as handoff
    from ls1748_worker import bind_adapters

    bind_adapters()

    panel.BASE, panel.ASSETS = ls.BASE, ls.ASSETS
    panel.launch = launch
    panel.output = lambda tag: ls.TMP / f"{tag}.json"
    panel.bind()
    budget = ls.scale_budget(n)
    frozen.PROPOSAL_CAP = budget["start_s"]
    frozen.PLANT_CAP = budget["engine_s"]
    # Historical archived timers are allowed the shorter allocation from this run.
    history.ASSETS = ls.ASSETS
    handoff.launch = launch
    return panel, frozen, history, handoff


def make_root(path, language, tag, end, planted=None):
    from cl1466_engine import load_case
    from cs1464_engine import prefix_packet
    from ds1484_packets import graph

    case = load_case(path)
    case.lm = str(ls.ASSETS / f"lm_{language}.bin")
    case.source_model = str(ls.ASSETS / f"S_{language}.bin")
    prefix, raw, root = (ls.TMP / f"{tag}.{suffix}" for suffix in
                         ("prefix.txt", "root.raw.json", "root.json"))
    prefix_packet(case, prefix, ls.scale_budget(case.n)["root_s"])
    timing = launch("export", ("export", prefix, raw), f"{tag}-root",
                    ls.scale_budget(case.n)["root_s"], end)
    result = ls.read(raw)
    if timing["watchdog"]:
        raise TimeoutError(f"Root export {timing['watchdog']} cap")
    assert result["root_complete"] and result["root_consistent"], result["status"]
    result = {k: result[k] for k in ("status", "root_complete", "root_consistent", "root_domains")}
    if planted:
        states, edges, _ = graph(case.packet())
        n, a = case.n, case.a
        decks = [planted["q"]]
        for parent, child, letter in edges:
            assert child == len(decks)
            decks.append([decks[parent][(source+1) % n] for source in planted["T"][letter]])
        assignment = [(source+1) % n for row in planted["T"] for source in row]
        assignment.extend(glyph for row in decks for glyph in row)
        # The exporter can retain all state masks or just the action/reset prefix.
        masks = result["root_domains"]
        assert len(masks) in ((a+states)*n, (a+1)*n)
        assert all(mask & (1 << label) for mask, label in zip(masks, assignment))
    ls.write(root, result)
    return (path, root), timing


def diagnostics(proposals, selected, truth, data):
    if not selected or not truth:
        return {}
    used = {x for body in truth["plaintext"] for x in body[:-1]}
    reset = sum(x != y for x, y in zip(selected["q"], truth["q"], strict=True))
    wrong = sorted(x for x in used if selected["T"][x] != truth["T"][x])
    absent = [x for x in wrong if truth["T"][x] not in selected["rankings"][x]]
    absent_all = [x for x in absent if all(truth["T"][x] not in p["rankings"][x] for p in proposals)]
    return dict(wrong_reset_names=reset, correct_reset_names=data["n"]-reset, used_rows=len(used),
                wrong_used_rows=wrong, absent_selected_rows=absent, absent_all_start_rows=absent_all,
                first_choice_supplied_hits=selected["prefix_hits"])


def judge(packet, key, truth):
    ls.replay(packet, key)
    ls.replay(packet, truth)
    residuals = [[m, i, x, y]
                 for m, (left, right) in enumerate(zip(truth["plaintext"], key["plaintext"], strict=True))
                 for i, (x, y) in enumerate(zip(left, right, strict=True)) if x != y]
    correct = ls.TOTAL-len(residuals)
    return dict(correct=correct, equivalence_certified=True, residuals=residuals,
                qualifying=correct >= 1007,
                rendering_replacement_characters=sum(ls.render(body, packet["a"]).count("�")
                                                     for body in key["plaintext"]))


def worker_summary(tag):
    prefixes = (tag + "-", tag + ".")
    timings = [ls.read(path) for path in ls.TMP.glob(f"{tag}*.timing.json")
               if path.name.startswith(prefixes)]
    elapsed = {"proposal": 0.0}
    for timing in timings:
        label = timing["label"][len(tag):].lstrip(".-")
        group = "proposal" if label.startswith("start-") else label
        elapsed[group] = elapsed.get(group, 0.0) + timing["cpu_seconds"]
    return dict(cpu_s=round(sum(elapsed.values()), 3),
                cpu_by_phase={k: round(v, 3) for k, v in elapsed.items()},
                workers=len(timings), peak_sampled_threads=max(
                    (row["peak_sampled_threads"] for row in timings), default=0),
                worker_caps={row["label"]: round(row["cap_awake_seconds"], 3)
                             for row in timings if row["watchdog"]})


def solve(tag, path, language, truth, end):
    packet = ls.read(path)
    n = packet["n"]
    normal = ls.scale_budget(n)
    begun = ls.awake()
    end = min(end, begun+normal["rung_s"])
    panel, frozen, history, handoff = bind(n)
    runs, selection, prior, key = {}, None, None, None
    try:
        pair, root_timing = make_root(path, language, tag, end, truth)
        runs["root"] = "COMPLETE"
        selection = frozen.select(tag, pair, end)
        if not selection["proposal"]:
            runs["proposal"] = "TIME_CAP"
        else:
            prior = selection
            runs["proposal"] = "COMPLETE"
            engine = panel.primary(tag, pair, selection, end)
            runs["engine"] = engine["status"]
            key = extract(engine)
            if key is None and engine["status"] in ("TIME_CAP", "ERROR"):
                repair = panel.repair(tag, pair, selection, normal["repair_s"], end)
                runs["repair"] = repair["status"]
                key = extract(repair)
                if key is None and repair["status"] == "TIME_CAP":
                    # The stock handoff is min(60 s, this size's allowance).
                    current_launch = handoff.launch
                    handoff.launch = lambda entry, args, label, cap, stop: launch(
                        entry, args, label, min(cap, normal["rerank_s"]), stop)
                    try:
                        selection = handoff.handoff(tag, pair, selection, end)
                    finally:
                        handoff.launch = current_launch
                    runs["rerank"] = selection["handoff"]["status"]
                    if runs["rerank"] == "IMPROVED":
                        engine = panel.primary(tag+"-v2", pair, selection, end)
                        runs["v2_engine"] = engine["status"]
                        key = extract(engine)
                        if key is None and engine["status"] in ("TIME_CAP", "ERROR"):
                            repair = panel.repair(tag+"-v2", pair, selection, normal["repair_s"], end)
                            runs["v2_repair"] = repair["status"]
                            key = extract(repair)
    except TimeoutError as error:
        key = None
        runs["rung_cap"] = str(error)
    selected = ls.read(ls.ROOT / selection["proposal"]["path"]) if selection and selection["proposal"] else None
    proposals = []
    if prior:
        for trial in prior["scores"]:
            if "loss" in trial:
                proposals.append(ls.read(panel.output(f"{tag}.start-{trial['index']:02d}")))
    diag = diagnostics(proposals, selected, truth, packet)
    record = dict(route_status=runs, **worker_summary(tag), awake_s=round(ls.awake()-begun, 3),
                  findings=diag, caps=[name for name, status in runs.items()
                                       if "CAP" in status or name == "rung_cap"],
                  starts_completed=len(proposals), grade=None)
    if key:
        result = judge(packet, key, truth)
        witness = path.with_name(path.stem + ".recovered.key.json")
        ls.write(witness, key)
        record["grade"] = result
        record["key"] = ls.pin(witness)
    return record, selection, locals().get("pair")


def extract(result):
    path = result.get("raw")
    if result["status"] not in ("REPLAY", "LEGAL_KEY") or not path:
        return None
    raw = ls.read(ls.ROOT / path["path"])
    if result["status"] == "REPLAY":
        return raw["certificate"]["witness"]
    return raw["key"]


def opened(n, lang, label):
    full, truth, draw = ls.plant(n, lang, label, ls.seed_for(label))
    key = ls.PLANTS / f"{label}.planted.key.json"
    bare = ls.PLANTS / f"{label}.json"
    ls.write(bare, ls.masked(full, 0))
    ls.write(key, truth)
    row = dict(draw=draw, input=ls.pin(bare), planted=ls.pin(key), runs={})
    return full, truth, row


def trial(full, truth, tag, lang, rung, end):
    path = ls.PLANTS / f"{tag}.json"
    data = ls.masked(full, rung)
    ls.write(path, data)
    assert ls.replay(data, truth)["reverse"]
    checkpoint = ls.TMP / f"{tag}.result.json"
    if saved := ls.read(checkpoint):
        ls.verify(saved["result"]["input"], path)
        pair = tuple(ls.ROOT / spec["path"] for spec in saved["pair"]) if saved["pair"] else None
        if pair:
            for spec, target in zip(saved["pair"], pair, strict=True):
                ls.verify(spec, target)
        return saved["result"], saved["selection"], pair
    result, selection, pair = solve(tag, path, lang, truth, end)
    result["input"] = ls.pin(path)
    ls.write(checkpoint, dict(result=result, selection=selection,
                              pair=[ls.pin(p) for p in pair] if pair else None))
    return result, selection, pair


def null_trial(full, parent, rung, choice, pair, end):
    n = full["n"]
    tag = f"ladder-{n}-shuffle-{rung}"
    data, changes = ls.matched(ls.masked(full, rung), ls.seed_for(tag+"/"+parent))
    path = ls.TMP / f"{tag}.packet.json"
    ls.write(path, data)
    checkpoint = ls.TMP / f"{tag}.result.json"
    if saved := ls.read(checkpoint):
        ls.verify(saved["input"], path)
        return saved
    panel, frozen, history, handoff = bind(n)
    cap = ls.scale_budget(n)["shuffle_s"]
    if end - ls.awake() < cap + 3:
        return dict(status="TIME_LIMIT", rung=rung, parent=parent)
    result = handoff.matched_shuffle(parent, {parent: pair, parent+"-shuffle": (path, pair[1])},
                                     choice, cap, end)
    receipt = dict(status=result["status"], cpu_s=round(result["timing"]["cpu_seconds"], 3),
                   rung=rung, parent=parent, declared_scope=result.get("scope"),
                   changed=sum(r["changed"] for r in changes), input=ls.pin(path))
    ls.write(checkpoint, receipt)
    return receipt


def run(end):
    signal.signal(signal.SIGTERM, end_worker)
    pilot = "pilot-13-en"
    full, truth, pilot_result = opened(13, "en", pilot)
    result, _, _ = trial(full, truth, f"{pilot}-600", "en", 600, end)
    pilot_result["runs"]["600"] = result
    report = dict(pilot=pilot_result, decks={})
    if not result["grade"] or not result["grade"]["qualifying"]:
        ls.record("STAGE2", status="PILOT_FAILED", **report)
        return report
    ls.record("STAGE2_PROGRESS", status="PILOT_PASSED", **report)
    for n in (13, 19, 27, 33):
        optional_budget = ls.scale_budget(n)
        if n == 33 and end - ls.awake() < 2*optional_budget["rung_s"] + optional_budget["shuffle_s"] + 10:
            report["optional_33"] = "INSUFFICIENT_AWAKE_RESERVE"
            break
        report["decks"][str(n)] = row = dict(plants={}, shuffle=None)
        best = None
        for lang in ("en", "fi"):
            label = f"ladder-{n}-{lang}"
            full, truth, plant = opened(n, lang, label)
            row["plants"][lang] = plant
            for rung in ls.RUNGS:
                normal = ls.scale_budget(n)
                if end - ls.awake() < normal["rung_s"] + normal["shuffle_s"] + 5:
                    if best is not None:
                        row["shuffle"] = null_trial(*best, end)
                    ls.record("STAGE2", status="TIME_LIMIT", **report)
                    return report
                tag = f"{label}-{rung}"
                result, choice, pair = trial(full, truth, tag, lang, rung, end)
                plant["runs"][str(rung)] = result
                ls.record("STAGE2_PROGRESS", status="RUNNING", **report)
                if result["grade"] and result["grade"]["qualifying"]:
                    plant["first_read"] = rung
                    if best is None or rung < best[2]:
                        best = (full, tag, rung, choice, pair)
                    break
        if best is not None:
            row["shuffle"] = null_trial(*best, end)
        ls.record("STAGE2_PROGRESS", status="RUNNING", **report)
    ls.record("STAGE2", status="COMPLETE", **report)
    return report
