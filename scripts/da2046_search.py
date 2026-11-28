"""Freeze and supervise the random-start and sealed fresh deck-search panels."""

import argparse
from collections import deque
from hashlib import sha256
from itertools import chain
import subprocess
import sys
from time import process_time, sleep

from da2046_model import Scorer, cascade, distance, native, reference, trace
from da2046_run import BUILD, OUT, WORK, checked, checkpoint, clock, verify_zero
from ft1578_runtime import ROOT, awake, environment, pin, read, verify, write
from wb2008_model import encode

PILOT_CONTROLS = {f"{lang}-{family}": (family, f"price-{lang}1")
                  for lang in ("en", "fi") for family in ("shuffle", "wrong12")}
FRESH_CONTROLS = {"W4": ("W4", "fresh-fi2"), "shuffle": ("shuffle", "fresh-en2"),
                  "wrong12": ("wrong12", "fresh-en1")}


def seed(label):
    return int.from_bytes(sha256(f"noita/da2046-v1/20261128/{label}".encode()).digest()[:8], "big")


def control_cases(packets, answers, plan, seeds):
    from db2043_cases import controls

    audits = {}
    for label, (family, parent) in plan.items():
        sample = {parent: packets[parent]}
        audit = controls(sample, answers, {family: parent}, {family: seeds[label]}, clock)
        packets[label] = sample[family]
        audits[label] = dict(family=family, **audit[family])
    return audits


def freeze(stage):
    clock()
    base = checked()
    from db2043_cases import FRESH_BOOK, FRESH_PLANTS, PILOT_PLANTS, book_spec, frame_from_legacy

    previous = read(OUT / ("LANDSCAPE.json" if stage == "P" else "STAGE2.json"))
    previous_path = OUT / ("LANDSCAPE.json" if stage == "P" else "STAGE2.json")
    assert previous["status"] == "PASS" and not (OUT / f"{stage}_FREEZE.json").exists()
    plants, controls = (PILOT_PLANTS, PILOT_CONTROLS) if stage == "P" else (FRESH_PLANTS, FRESH_CONTROLS)
    search_seeds = {tag: seed(f"{stage}/search/{tag}") for tag in (*plants, *controls)}
    control_seeds = {tag: seed(f"{stage}/control/{tag}") for tag in controls}
    files = ["da2046_search.py", "db2043_cases.py", "ra1941_practice.py", "fm1577_common.py"]
    extra = {}
    if stage == "G":
        files += ["pl1988_model.py", "cz1759_sources.py", "cz1760_packets.py", "nj1775_model.py"]
        extra.update(fresh_sources={lang: book_spec(*spec) for lang, spec in FRESH_BOOK.items()},
                     fresh_frame=frame_from_legacy(),
                     fresh_seeds={tag: {component: seed(f"G/draw/{tag}/{component}")
                                        for component in ("source", "bank", "move")} for tag in plants},
                     generator="Step 2043's fresh sheet factory, with disjoint step-2046 draw substreams. "
                               "Apply the fixed opening/copy geometry, reject source grammar failures, "
                               "and condition the supplied width-16 move on universal no-double.")
    checkpoint(f"{stage}_FREEZE", status="FROZEN", prior_gate=pin(previous_path),
               base=pin(OUT / "FREEZE.json"), build=base["build"],
               files=[pin(ROOT / "scripts" / name) for name in files], plants=plants, controls=controls,
               search_seeds=search_seeds, control_seeds=control_seeds,
               cpu_budget=300 if stage == "P" else 1200, workers=2,
               annealer="Uniform random start each 30 process-CPU seconds. Metropolis at geometric "
                        "temperature 8 to 0.15 per epoch (shorten the last epoch to the cap). "
                        "70% uniform transposition, 20% uniform oriented 3-cycle, 10% reversal of a "
                        "non-wrapping uniformly located segment with a uniformly drawn length 3–9. "
                        "Retain first lowest S and stop at the first S=0 or CPU/awake cap.",
               deck_class="Raw transposition distance to truth. Exact class allows only rotation "
                          "symmetries of the supplied move and any assignment of unused glyphs. "
                          "S=0 and independent re-encryption are also required.",
               success=("At least 2/4 exact class legal, or at least 3/4 strictly below the lowest "
                        "control score per language and within 16 swaps of the planted deck."
                        if stage == "P" else "At least 3/4 exact class legal and 0/3 controls legal."),
               **extra)


def worker(packet_path, sealed, rng_seed, budget, deadline):
    packet = read(packet_path)
    assert set(packet) == {"ciphertext", "move", "advance", "language"}
    assert packet["advance"] == 1 and packet["language"] in ("en", "fi")
    with Scorer(native(BUILD), packet["ciphertext"], packet["move"], packet["advance"]) as scorer:
        result = scorer.search(rng_seed, budget, deadline)
        assert scorer.score(result["deck"]) == (result["score"], result["separator"])
    write(sealed, result | dict(seed=rng_seed, budget_cpu_s=budget, awake_capped=awake() >= deadline))


def run_jobs(jobs, deadline):
    """Two single-threaded owned children at a time, with idle polling."""
    queue = deque(jobs)
    active = {}
    try:
        while queue or active:
            if awake() >= deadline + 3:
                raise TimeoutError("Worker batch reached its measured-awake deadline")
            while queue and len(active) < 2 and awake() < deadline:
                tag, command, cwd, incoming, outgoing, error = queue.popleft()
                with incoming.open() if incoming else open('/dev/null') as stdin, \
                     outgoing.open("x") as stdout, error.open("x") as stderr:
                    active[tag] = (subprocess.Popen(command, cwd=cwd, stdin=stdin,
                                                    stdout=stdout, stderr=stderr), error)
            for tag, (proc, error) in list(active.items()):
                code = proc.poll()
                if code is None:
                    continue
                del active[tag]
                if code:
                    raise RuntimeError(f"Search worker {tag} exited {code}: {error.read_text()[-2000:]}")
                print(tag, "worker sealed", flush=True)
            if active:
                sleep(1)
            elif queue and awake() >= deadline:
                raise TimeoutError("Awake limit prevented remaining workers from starting")
    finally:
        for proc, _ in active.values():
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


def same_deck_class(deck, planted, rows, move):
    used = set(chain.from_iterable(rows))
    n = len(deck)
    positions = {g: p for p, g in enumerate(planted)}
    return any(all((move[(p + shift) % n] - move[p]) % n == shift for p in range(n))
               and all((p - positions[g]) % n == shift for p, g in enumerate(deck) if g in used)
               for shift in range(n))


def grade(packet, answer, result):
    rows, move, a = (packet[key] for key in ("ciphertext", "move", "advance"))
    deck, s, score = (result[key] for key in ("deck", "separator", "score"))
    assert sorted(deck) == list(range(len(move)))
    assert reference(rows, deck, move, advance=a)[:2] == (score, s)
    paths = trace(rows, deck, move, s, a)
    summary = dict(score=score, separator=s, legal_replay=score == 0,
                   spaces=sum(p == s for p in chain.from_iterable(paths)),
                   cpu_s=result["cpu_s"], awake_capped=result["awake_capped"],
                   proposals=result["proposals"], evaluations=result["evaluations"],
                   budget_cpu_s=result["budget_cpu_s"],
                   swap_distance=None, exact_deck_class=False, reencrypted_bodies=0,
                   planted_spaces=None, space_decision_errors=None)
    if score == 0:
        bank, _ = verify_zero(rows, deck, move, s)
        summary.update(legal_bank=bank, reencrypted_bodies=len(rows))
    if answer is not None:
        planted, truth, true_site = (answer[key] for key in ("q", "plaintext", "sites"))
        assert encode(truth, planted, move, true_site) == rows
        planted_sites = [[true_site[g] for g in row] for row in truth]
        summary.update(swap_distance=distance(deck, planted),
                       exact_deck_class=score == 0 and same_deck_class(deck, planted, rows, move),
                       planted_spaces=sum(g == 26 for g in chain.from_iterable(truth)),
                       space_decision_errors=cascade(paths, planted_sites, s, true_site[-1]))
    return summary


def panel(stage):
    limit = clock()
    config = read(OUT / f"{stage}_FREEZE.json")
    assert config["status"] == "FROZEN"
    for spec in (*config["files"], config["base"], config["prior_gate"], config["build"]["binary"]):
        verify(spec)
    number = 2 if stage == "P" else 3
    checkpoint(f"STAGE{number}_START", status="STARTED", freeze=pin(OUT / f"{stage}_FREEZE.json"),
               deadline_awake=limit)
    started = process_time()
    from db2043_cases import fresh_cases, pilot_cases

    packets, answers = pilot_cases() if stage == "P" else fresh_cases(config, clock)
    controls = control_cases(packets, answers, config["controls"], config["control_seeds"])
    assert set(answers) == set(config["plants"]) and set(packets) == set(answers) | set(controls)
    root = WORK / stage
    root.mkdir(exist_ok=False)
    jobs, input_pins, sealed_paths = [], {}, {}
    for i, (tag, packet) in enumerate(packets.items()):
        path = root / f"case-{i:02d}.json"
        write(path, packet)
        sealed = path.with_suffix(".sealed.json")
        input_pins[tag], sealed_paths[tag] = pin(path), sealed
        args = [path, sealed, config["search_seeds"][tag], config["cpu_budget"], limit]
        command = [sys.executable, "-B", __file__, "worker", *map(str, args)]
        jobs.append((tag, command, root, None, path.with_suffix(".log"), path.with_suffix(".err")))
    answer_hashes = {tag: sha256(repr(answer).encode()).hexdigest() for tag, answer in answers.items()}
    checkpoint(f"{stage}_PACKETS", status="READY", packets=input_pins, controls=controls,
               answer_commitments=answer_hashes, answer_hash_serialization="Python ordered repr")
    prep = process_time() - started
    run_jobs(jobs, limit)
    seal = checkpoint(f"{stage}_SEAL", status="SEALED", outputs={tag: pin(path) for tag, path in sealed_paths.items()})
    start_grade = process_time()
    evaluator = root / "evaluator"
    evaluator.mkdir()
    for tag, answer in answers.items():
        assert sha256(repr(answer).encode()).hexdigest() == answer_hashes[tag]
        write(evaluator / f"{tag}.json", answer)
    summaries = {}
    for tag, packet in packets.items():
        clock()
        verify(input_pins[tag])
        verify(seal["outputs"][tag])
        summaries[tag] = grade(packet, answers.get(tag), read(sealed_paths[tag]))
    exact = sum(summaries[tag]["exact_deck_class"] for tag in answers)
    legal_controls = sum(summaries[tag]["legal_replay"] for tag in controls)
    within = 0
    minima = {}
    if stage == "P":
        minima = {lang: min(summaries[tag]["score"] for tag in controls if packets[tag]["language"] == lang)
                  for lang in ("en", "fi")}
        for tag in answers:
            summaries[tag]["near_and_below_controls"] = (
                summaries[tag]["swap_distance"] <= 16 and summaries[tag]["score"] < minima[packets[tag]["language"]])
        within = sum(summaries[tag]["near_and_below_controls"] for tag in answers)
    passed = (exact >= 2 or within >= 3) if stage == "P" else (exact >= 3 and legal_controls == 0)
    capped = any(row["awake_capped"] for row in summaries.values())
    checkpoint(f"STAGE{number}", status="INCOMPLETE" if capped else "PASS" if passed else "FAIL",
               gate=stage, rows=summaries, exact_plants=exact, plant_cases=len(answers),
               control_cases=len(controls), legal_controls=legal_controls, language_control_minima=minima,
               near_and_below_controls=within, cpu_s=sum(row["cpu_s"] for row in summaries.values()),
               controller_cpu_s=prep + process_time() - start_grade,
               preparations_cpu_s=prep, grade_cpu_s=process_time() - start_grade,
               evaluator={tag: pin(evaluator / f"{tag}.json") for tag in answers},
               seal=pin(OUT / f"{stage}_SEAL.json"))
    if not passed or capped:
        for later in range(number + 1, 5):
            checkpoint(f"STAGE{later}", status="GATED", gate="G" if later == 3 else "reader",
                       reason=f"Gate {stage} {'incomplete at awake cap' if capped else 'failed'}",
                       plant_cases=0, control_cases=0, cpu_s=0)


if __name__ == "__main__":
    environment(WORK / "tmp")
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("freeze", "panel", "worker"))
    parser.add_argument("args", nargs="+")
    action, args = vars(parser.parse_args()).values()
    if action == "worker":
        worker(args[0], args[1], int(args[2]), float(args[3]), float(args[4]))
    else:
        stage, = args
        assert stage in ("P", "G")
        globals()[action](stage)
