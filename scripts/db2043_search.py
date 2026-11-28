"""Frozen in-band schedule annealing, seals, and conditional deck-supplied reads."""

import argparse
from hashlib import sha256
from math import exp
from pathlib import Path
from random import Random
import resource
import signal
import subprocess
import sys
from time import process_time, sleep

from db2043_cases import controls, fresh_cases, pilot_cases, seed
from db2043_model import GradedScore
from db2043_run import (OUT, WORK, bands_for, checked_freeze, checkpoint, clock,
                        libraries, spaces_report, verified)
from ft1578_runtime import ROOT, awake, environment, pin, read, write
from sl2033_model import Layout
from sl2033_run import witness_audit
from wb2008_model import encode


def anneal(packet, random_seed, budget, config, deadline, progress):
    started = process_time()
    grid = Layout(packet["ciphertext"])
    band = bands_for(grid, packet["language"], config)
    rng = Random(random_seed)
    annealing = config["anneal"]
    epoch_length = annealing["epoch_cpu_s"]
    high, low = annealing["temperatures"][packet["language"]]
    next_checkpoint = annealing["snapshots_cpu_s"]
    best_bits = best_score = best_components = witness = None
    proposals = scores = accepted = 0
    epochs = []
    with GradedScore(*libraries(), grid, packet["move"], 27, deadline) as sc:
        def snapshot(status):
            write(progress, dict(status=status, cpu_s=process_time() - started,
                                 best_bits=hex(best_bits) if best_bits is not None else None,
                                 best_Vprime=best_score, best_components=best_components,
                                 witness=witness, epochs=epochs, proposals=proposals,
                                 evaluations=scores, accepted=accepted, **sc.stats()))

        def observe(bits, value):
            nonlocal best_bits, best_score, best_components, witness
            if best_score is None or value < best_score:
                best_bits, best_score, best_components = bits, value, sc.components
                if value == 0:
                    witness = witness_audit(sc, bits)

        status = "CPU_CAP"
        try:
            for offset in range(0, budget, epoch_length):
                if process_time() - started >= budget:
                    break
                if awake() >= deadline:
                    raise TimeoutError("annealing awake deadline")
                bits = band.uniform(rng)
                assert grid.legal(bits) and not band.violations(bits)
                value = sc.load(bits)
                scores += 1
                observe(bits, value)
                start_score = value
                if offset == 0:
                    snapshot("RUNNING")
                finish = min(budget, offset + epoch_length)
                temperature = high
                while best_score and (cpu := process_time() - started) < finish:
                    proposals += 1
                    if proposals % 64 == 1:
                        if awake() >= deadline:
                            raise TimeoutError("annealing awake deadline")
                        frac = max(0.0, min(1.0, (cpu - offset) / (finish - offset)))
                        temperature = high * (low / high) ** frac
                        if cpu >= next_checkpoint:
                            snapshot("RUNNING")
                            next_checkpoint += annealing["snapshots_cpu_s"]
                    proposal = band.proposal(bits, rng)
                    if proposal is None:
                        continue
                    edits, trial = proposal
                    new = sc.flip(edits)
                    scores += 1
                    observe(trial, new)
                    if new <= value or rng.random() < exp((value - new) / temperature):
                        accepted += 1
                        bits, value = trial, new
                    else:
                        assert sc.flip(edits) == value
                        scores += 1
                epochs.append(dict(cpu_s=process_time() - started, start_Vprime=start_score,
                                   end_Vprime=value, best_Vprime=best_score,
                                   end_spaces=band.spaces(bits)))
                assert grid.legal(bits) and not band.violations(bits)
                if best_score == 0:
                    status = "WITNESS"
                    break
        except TimeoutError:
            status = "AWAKE_CAP"
        snapshot(status)


def worker(mode, tag, folder):
    config = checked_freeze()
    spec = config[mode]
    budget = spec["cpu_s_per_case"]
    packet = read(folder / f"{tag}.packet.json")
    assert set(packet) == {"ciphertext", "move", "advance", "language"} and packet["advance"] == 1
    output = folder / f"{tag}.sealed.json"
    partial = folder / f"{tag}.partial.json"
    if output.exists():
        raise FileExistsError(output)
    deadline = clock()
    resource.setrlimit(resource.RLIMIT_CPU, (budget + 1, budget + 2))
    signal.signal(signal.SIGXCPU, signal.SIG_DFL)
    anneal(packet, spec["seeds"][tag], budget, config, deadline, partial)
    partial.replace(output)
    result = read(output)
    print(tag, result["status"], result["best_Vprime"], result["cpu_s"], flush=True)


def run_workers(tasks, finish_after):
    """Supervise at most two single-threaded owned children."""
    pending = iter(tasks)
    active = {}
    exits = {}

    def next_task():
        task = next(pending, None)
        if task is None or awake() >= finish_after:
            return
        tag, argv, wire_path, destination, log = task
        with log.open("w") as stderr:
            if wire_path is None:
                proc = subprocess.Popen(argv, cwd=log.parent, stdout=stderr, stderr=subprocess.STDOUT)
            else:
                with wire_path.open() as stdin, destination.open("w") as stdout:
                    proc = subprocess.Popen(argv, cwd=log.parent, stdin=stdin, stdout=stdout, stderr=stderr)
        active[tag] = proc

    try:
        for _ in range(2):
            next_task()
        while active and awake() < finish_after:
            for tag, proc in tuple(active.items()):
                code = proc.poll()
                if code is None:
                    continue
                exits[tag] = code
                del active[tag]
                print(tag, "sealed" if not code else f"exit {code}", flush=True)
                next_task()
            if active:
                sleep(min(2.0, max(0.0, finish_after - awake())))
    finally:
        for proc in active.values():
            if proc.poll() is None:
                proc.terminate()
        for tag, proc in active.items():
            try:
                exits[tag] = proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
                exits[tag] = proc.wait()
    return exits


def verify_result(tag, packet, output, answer, parent, config):
    grid = Layout(packet["ciphertext"])
    band = bands_for(grid, packet["language"], config)
    truth = grid.pack([[x == 26 for x in row] for row in answer["plaintext"]])
    bits = int(output["best_bits"], 16) if output["best_bits"] is not None else None
    fields = {key: output[key] for key in ("status", "cpu_s", "epochs", "proposals",
                                         "evaluations", "accepted", "graded_failures", "max_G",
                                         "exact_probes", "exact_nodes")}
    fields.update(best_Vprime=None, parent=parent, exact_plant_deck=False, legal_replay=False,
                  reference=spaces_report(band, truth), distance=None)
    if bits is None:
        return fields
    assert grid.legal(bits) and not band.violations(bits)
    fields.update(best=spaces_report(band, bits), distance=(bits ^ truth).bit_count())
    with GradedScore(*libraries(), grid, packet["move"], 27, clock()) as sc:
        value = sc.load(bits)
        base, extra, _ = sc.components
        assert value == output["best_Vprime"] and sc.components == output["best_components"]
        fields.update(best_Vprime=value, V=base, G=extra)
        if value == 0:
            replay = witness_audit(sc, bits)
            assert list(replay) == output["witness"]
            fields.update(legal_replay=True, exact_replay_cells=1027,
                          exact_plant_deck=tag == parent and replay[0] == answer["q"])
        else:
            assert output["witness"] is None
    if tag == parent:
        assert encode(answer["plaintext"], answer["q"], answer["separator_row"], answer["sites"]) == grid.rows
    return fields


def run_panel(mode, stage, config):
    deadline = clock()
    plan = config[mode]
    folder = WORK / mode
    folder.mkdir(exist_ok=True)
    assert not (OUT / f"{stage}_SEAL.json").exists()
    checkpoint(f"{stage}_START", status="STARTED", freeze=pin(OUT / "FREEZE.json"))
    before = process_time()
    prep = pilot_cases() if mode == "pilot" else fresh_cases(config, clock)
    packets, answers = prep
    audits = controls(packets, answers, plan["controls"], plan["control_seeds"], clock)
    tags = (*plan["plants"], *plan["controls"])
    packet_pins = {}
    tasks = []
    for tag in tags:
        path = folder / f"{tag}.packet.json"
        assert not (folder / f"{tag}.sealed.json").exists()
        write(path, packets[tag])
        packet_pins[tag] = pin(path)
        argv = [sys.executable, "-B", str(Path(__file__).resolve()), "worker", mode, tag, str(folder)]
        tasks.append((tag, argv, None, None, folder / f"{tag}.worker.log"))
    checkpoint(f"{stage}_PACKETS", status="EXPORTED", packets=packet_pins, control_audits=audits)
    exits = run_workers(tasks, deadline)
    output_pins = {tag: pin(folder / f"{tag}.sealed.json") for tag in tags
                   if (folder / f"{tag}.sealed.json").exists()}
    seal = checkpoint(f"{stage}_SEAL", status="SEALED" if len(output_pins) == len(tags) else "PARTIAL",
                      outputs=output_pins, exits=exits)
    # Evaluator material first reaches disk after the native outputs are sealed.
    evaluator = folder / "evaluator"
    evaluator.mkdir(exist_ok=True)
    for tag, answer in answers.items():
        write(evaluator / f"{tag}.answer.json", answer)
    rows = {}
    for tag, output_pin in output_pins.items():
        check_parent = plan["controls"].get(tag, tag)
        rows[tag] = verify_result(tag, packets[tag], read(verified(output_pin)), answers[check_parent],
                                  check_parent, config)
    full = len(rows) == len(tags) and all(row["status"] in ("CPU_CAP", "WITNESS") for row in rows.values())
    exact = sum(row["exact_plant_deck"] for row in rows.values())
    control_rows = [rows[tag] for tag in plan["controls"] if tag in rows]
    legal_controls = sum(row["legal_replay"] for row in control_rows)
    controls_with_scores = [row["best_Vprime"] for row in control_rows if row["best_Vprime"] is not None]
    control_floor = min(controls_with_scores, default=None)
    close_below = sum(control_floor is not None and row["best_Vprime"] is not None
                      and row["best_Vprime"] < control_floor and row["distance"] <= 64
                      for tag, row in rows.items() if tag in plan["plants"])
    passed = (exact >= 2 or close_below >= 3) if mode == "pilot" else (exact >= 3 and legal_controls == 0)
    status = "PASS" if full and passed else "FAIL" if full else "INCOMPLETE"
    result = checkpoint(stage, status=status, rows=rows, exact_decks=exact, legal_controls=legal_controls,
                        control_floor=control_floor, plants_close_below_controls=close_below,
                        case_count=len(rows), worker_cpu_s=sum(row["cpu_s"] for row in rows.values()),
                        controller_cpu_s=process_time() - before, seal=pin(OUT / f"{stage}_SEAL.json"),
                        evaluator={tag: pin(evaluator / f"{tag}.answer.json") for tag in answers},
                        missing=sorted(set(tags) - output_pins.keys()), eye_reads=0)
    assert seal["status"] == "SEALED" or result["status"] == "INCOMPLETE"
    return result


def reader_parse(output, packet, supplied, answer):
    from dr2012_model import legal, replay, support, trace

    lines = output.read_text().splitlines()
    assert lines[0].startswith("spaces ")
    stats = {}
    witnesses = []
    i = 1
    while i < len(lines):
        kind, *fields = lines[i].split()
        if kind == "search":
            stats.update(cpu_s=float(fields[0]), awake_cap=fields[-1] == "1")
            i += 1
        elif kind == "widths":
            i += 1
        else:
            if kind == "exact":
                when, language, size = fields
                i += 1
                kind, *fields = lines[i].split()
                assert kind == "witness"
            else:
                assert kind == "coverage"
            count, model_score = int(fields[0]), float(fields[1])
            deck, sites, move = [list(map(int, line.split())) for line in lines[i + 1:i + 4]]
            key = dict(physical=deck, sites=sites, row=move, advance=packet["advance"])
            assert deck == supplied and legal(key)
            text = trace(key, packet["ciphertext"])
            assert count == sum(x < 27 for row in text for x in row)
            if kind == "witness":
                assert support(key) == int(size) and count == 1027
                assert replay(key, text, packet["ciphertext"]) == list(map(len, packet["ciphertext"]))
                letters = sum(b != 26 for row in answer["plaintext"] for b in row)
                correct = sum(a == b and b != 26
                              for left, right in zip(text, answer["plaintext"], strict=True)
                              for a, b in zip(left, right, strict=True))
                witnesses.append(dict(correct_letters=correct, planted_letters=letters,
                                      pass_letters=100 * correct >= 98 * letters,
                                      matching_cells=sum(a == b for a_row, b_row in
                                                         zip(text, answer["plaintext"], strict=True)
                                                         for a, b in zip(a_row, b_row, strict=True)),
                                      replayed_bodies=9, language_index=int(language), move_size=int(size),
                                      at_cpu_s=float(when), model_score=model_score,
                                      text_sha256=sha256(bytes(x for row in text for x in row)).hexdigest()))
            else:
                stats["max_coverage"] = count
            i += 4
    assert "cpu_s" in stats
    return dict(stats, witnesses=len(witnesses), selected=witnesses[-1] if witnesses else None)


def reader_stage(config, grade):
    deadline = clock()
    spec = config["reader"]
    exe = verified(spec["executable"])
    models = [str(verified(spec["models"][lang])) for lang in ("en", "fi")]
    folder = WORK / "reader"
    folder.mkdir(exist_ok=True)
    checkpoint("STAGE4_START", status="STARTED", freeze=pin(OUT / "FREEZE.json"))
    input_pins = {}
    tasks, inputs = [], {}
    for tag in config["fresh"]["plants"]:
        if not grade["rows"][tag]["legal_replay"]:
            continue
        packet = read(WORK / "fresh" / f"{tag}.packet.json")
        deck = read(WORK / "fresh" / f"{tag}.sealed.json")["witness"][0]
        deadline_spec = [0, packet["advance"], seed(f"reader/{tag}"), spec["cpu_s_per_case"], deadline]
        rows = [deadline_spec, deck, *([len(row), *row] for row in packet["ciphertext"])]
        request, output = folder / f"{tag}.in", folder / f"{tag}.out"
        request.write_text("".join(" ".join(map(str, row)) + "\n" for row in rows))
        input_pins[tag] = pin(request)
        tasks.append((tag, [str(exe), *models], request, output, folder / f"{tag}.log"))
        inputs[tag] = packet, deck
    checkpoint("STAGE4_PACKETS", status="EXPORTED", packets=input_pins)
    exits = run_workers(tasks, deadline)
    pins = {tag: pin(folder / f"{tag}.out") for tag, rc in exits.items() if rc == 0}
    checkpoint("STAGE4_SEAL", status="SEALED" if len(pins) == len(tasks) else "PARTIAL",
               outputs=pins, exits=exits)
    rows = {tag: reader_parse(verified(spec), *inputs[tag], read(verified(grade["evaluator"][tag])))
            for tag, spec in pins.items()}
    qualifies = sum(row["selected"] is not None and row["selected"]["pass_letters"]
                    for row in rows.values())
    powered = len(rows) == len(tasks) and not any(row["awake_cap"] for row in rows.values())
    status = "PASS" if powered and qualifies >= 3 else "FAIL" if powered else "INCOMPLETE"
    checkpoint("STAGE4", status=status, rows=rows, qualifying=qualifies, control_keys=0,
               controls_without_deck=len(config["fresh"]["controls"]),
               cpu_s=sum(row["cpu_s"] for row in rows.values()), eye_reads=0)


def run():
    clock()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert read(OUT / "STAGE1.json")["status"] == "COMPLETE"
    config = checked_freeze()
    pilot = run_panel("pilot", "STAGE2", config)
    if pilot["status"] != "PASS":
        checkpoint("STAGE3", status="GATED", reason=f"Gate P {pilot['status']}", cases_run=0, cpu_s=0)
        checkpoint("STAGE4", status="GATED", reason="Gate G did not run", cases_run=0, cpu_s=0)
        return
    clock()
    fresh = run_panel("fresh", "STAGE3", config)
    if fresh["status"] != "PASS":
        checkpoint("STAGE4", status="GATED", reason=f"Gate G {fresh['status']}", cases_run=0, cpu_s=0)
        return
    reader_stage(config, fresh)


if __name__ == "__main__":
    environment(WORK / "tmp")
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("run", "worker"))
    parser.add_argument("mode", nargs="?", choices=("pilot", "fresh"))
    parser.add_argument("tag", nargs="?")
    parser.add_argument("folder", type=Path, nargs="?")
    args = parser.parse_args()
    if args.action == "worker":
        worker(args.mode, args.tag, args.folder)
    else:
        run()
