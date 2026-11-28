"""Frozen schedule annealing, matched controls, and sealed G1 replay."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, pairwise
from math import ceil, exp
from pathlib import Path
from random import Random
from statistics import median
import subprocess
import sys
from time import process_time, sleep

from ft1578_runtime import ROOT, awake, environment, pin, read, verify, write
from sl2033_model import Layout, Scorer, native, wrong_moves
from sl2033_run import (BUILD, HOLD, OUT, WORK, checked_freeze, checkpoint, clock,
                       sheet, witness_audit)
from wb2008_model import encode, replay

G1 = WORK / "g1"
READER = ROOT.with_name("NoitaEyePuzzle-lane3") / "results/cipheronly_2000_20261128"
CONFIG = OUT / "G1_FREEZE.json"
PARENTS = {"wrong12": "price-en3", "shuffle": "price-en4", "W4": "price-fi4"}
ORDER = (*HOLD, *PARENTS)


def seed(label):
    return int.from_bytes(sha256(f"sl2033-v1/{label}".encode()).digest()[:8], "big")


def digest(data):
    return sha256(repr(data).encode()).hexdigest()


def upstream(spec):
    path = READER.parents[1] / spec["path"]
    return verify(spec, path)


def prepare():
    clock()
    frozen = checked_freeze()
    pilot = read(OUT / "LANDSCAPE.json")
    assert pilot["status"] == "PASS" and not CONFIG.exists()
    lang_prior = {}
    for lang in ("en", "fi"):
        selected = [p for p in pilot["pilot"] if p["tag"][6:8] == lang]
        assert len(selected) == 2
        center = median(p["truth_space_decisions"]
                        / read(OUT / "STAGE0.json")["practice"][p["tag"]]["decisions"] for p in selected)
        temperature_scale = median(p["rows"][0]["median_V"] for p in selected)
        lang_prior[lang] = dict(center=center, half_width=0.035, initial=2 * temperature_scale,
                                final=temperature_scale / 16)
    protocol = read(READER / "PROTOCOL.json")
    reader = dict(binary=upstream(protocol["executable"]),
                  models={lang: upstream(model["pin"]) for lang, model in protocol["model_pins"].items()},
                  protocol=pin(READER / "PROTOCOL.json"), max_cpu_s=600, mode=0)
    parent_seed = {tag: seed(f"g1/{tag}") for tag in HOLD}
    checkpoint("G1_FREEZE", status="FROZEN", scope="Archived holdback search, zero named letters",
               landscape=pin(OUT / "LANDSCAPE.json"), model=pin(OUT / "FREEZE.json"),
               build=frozen["build"]["binary"], search=pin(Path(__file__)),
               control_dependencies=[pin(ROOT / "scripts" / script) for script in
                                     ("el1774_model.py", "fm1577_common.py", "ra1941_practice.py")],
               controls={control: dict(parent=tag, seed=seed(f"g1/control/{control}"))
                         for control, tag in PARENTS.items()},
               solver_seed={tag: parent_seed[PARENTS.get(tag, tag)] for tag in ORDER},
               languages=lang_prior, order=ORDER, workers=2, cpu_budget=1200, epoch_cpu_s=100,
               annealing="Independent exact-uniform legal starts in every epoch. Propose an "
                         "unrestricted bit flip with probability 1/2, a one-cell shift with 1/4, "
                         "or a global space/letter swap with 1/4. Reject illegal edits. Cool "
                         "geometrically from twice the pilot d=1 median to that median /16. "
                         "Alternate unrestricted epochs with pilot-density bands. In banded "
                         "epochs take legal one-step moves toward the band until inside, then "
                         "use the same Metropolis rule on exact V within the band.",
               retain="Keep the first lowest V. Stop for the first zero and independently "
                      "audit its full-body key. If a plant, give co2000-v1 the inferred deck, "
                      "language, and unit advance only. Of its outputs use the selected row; "
                      "require the supplied move, recovered schedule and nine-body replay.",
               control_specs="Matched W4 from FI4 text/reset/readers with fresh conditioned W4 "
                             "moves; fresh opening-tree/histogram/zero-double shuffle of EN4; "
                             "wrong 12/16 active-arrow move on EN3. All use the matched parent "
                             "seed and 1200 CPU seconds.",
               acceptance="At least 1007 of 1027 characters with an exactly replaying legal key "
                          "on 3/4 plants, no zero V on any control, and all controls complete. "
                          "Solutions and selected reader outputs are sealed before grading.",
               reader=reader)


def checked():
    config = read(CONFIG)
    assert config["status"] == "FROZEN"
    for spec in (config["landscape"], config["model"], config["build"], config["search"],
                 *config["control_dependencies"], config["reader"]["binary"],
                 config["reader"]["protocol"], *config["reader"]["models"].values()):
        verify(spec)
    return config


def opening_tree(rows):
    return [(a, b, next((t for t, (g, h) in enumerate(zip(rows[a], rows[b])) if g != h),
                        min(len(rows[a]), len(rows[b]))))
            for a, b in combinations(range(len(rows)), 2)]


def prepare_packets(config):
    from el1774_model import paired_moves
    from fm1577_common import decrypt, encrypt
    from ra1941_practice import shuffle_match

    packets = {}
    for tag in HOLD:
        # Worker exports contain ciphertext and the move only.
        source, move, _, _, spec = sheet(tag, include_truth=False)
        assert spec == read(OUT / "FREEZE.json")["input"][tag]
        packets[tag] = dict(ciphertext=source["ciphertext"], move=move, language=tag[6:8], role="plant")
    controls = {}
    for tag, rule in config["controls"].items():
        parent = rule["parent"]
        data = packets[parent].copy()
        data["role"] = tag
        base = data["ciphertext"]
        opening = opening_tree(base)
        if tag == "wrong12":
            _, data["move"] = wrong_moves(data["move"], rule["seed"])
            controls[tag] = dict(shared_active_arrows=12)
        elif tag == "shuffle":
            data["ciphertext"], attempts = shuffle_match(base, [], opening, rule["seed"])
            assert all(Counter(a) == Counter(b) for a, b in zip(base, data["ciphertext"], strict=True))
            controls[tag] = dict(attempts=attempts, per_body_counts=True)
        elif tag == "W4":
            _, _, _, answers, _ = sheet(parent, include_truth=True)
            plain, deck, readers = (answers[k] for k in ("plaintext", "q", "sites"))
            _, _, rows, _, rejects = paired_moves("W4", readers, readers, rule["seed"], clock)
            data["ciphertext"] = encrypt(plain, deck, rows, readers)
            assert decrypt(data["ciphertext"], deck, rows, readers) == plain
            controls[tag] = dict(rejected_W4_rows=rejects, reread_1027=True)
        if tag != "wrong12":
            assert data["ciphertext"] != base
        assert opening_tree(data["ciphertext"]) == opening
        assert all(g != h for row in data["ciphertext"] for g, h in pairwise(row))
        packets[tag] = data

    G1.mkdir(exist_ok=True)
    specs = {}
    for tag, data in packets.items():
        path = G1 / f"{tag}.packet.json"
        write(path, data)
        specs[tag] = pin(path)
    checkpoint("G1_PACKETS", status="FROZEN", packets=specs, control_audits=controls,
               config=pin(CONFIG))


def reader_output(tag, packet, witness, bits, config, budget, deadline):
    spec = config["reader"]
    path = G1 / f"{tag}.reader.in"
    deck = witness[0]
    rows = packet["ciphertext"]
    grid = Layout(rows)
    query = [[0, 1, seed(f"reader/{tag}"), budget, deadline], deck,
             *([len(row), *row] for row in rows)]
    path.write_text("".join(" ".join(map(str, line)) + "\n" for line in query))
    with path.open() as input_f, (G1 / f"{tag}.reader.log").open("w") as log:
        out = subprocess.run([str(ROOT / spec["binary"]["path"]),
                              str(ROOT / spec["models"][packet["language"]]["path"])],
                             stdin=input_f, stderr=log, text=True, stdout=subprocess.PIPE, check=True)
    lines = out.stdout.splitlines()
    assert lines[1].startswith("search ") and lines[2].startswith("selected ")
    cpu = float(lines[1].split()[1])
    reset, sites, move = [list(map(int, line.split())) for line in lines[3:6]]
    coverage = int(lines[2].split()[1])
    legal = None
    if reset == deck and move == packet["move"] and coverage == 1027:
        got = replay(rows, reset, move, sites[-1], grid.unpack(bits), len(sites))
        if got and len(set(sites)) == 27 and set(sites) == set(got[1]):
            traced, _ = got
            text = [[sites.index(p) for p in row] for row in traced]
            if encode(text, reset, move, sites) == rows:
                legal = dict(deck=reset, sites=sites, move=move, plaintext=text)
    return dict(cpu_s=cpu, coverage=coverage, legal_exact=legal,
                selected_model_bits=float(lines[2].split()[2]), deadline_cap=lines[1].split()[-1] == "1")


def run_case(tag, budget, packet, rng_seed, config, deadline, output):
    start = process_time()
    prior = config["languages"][packet["language"]]
    grid = Layout(packet["ciphertext"])
    dll = native(BUILD)
    rng = Random(rng_seed)
    epoch_cpu = config["epoch_cpu_s"]
    center, radius = prior["center"], prior["half_width"]
    low, high = round((center - radius) * grid.size), round((center + radius) * grid.size)
    rows, best_bits, best_v, witness, readout = [], None, None, None, None
    evaluated = accepted = proposals = 0
    next_snapshot = 20
    time_cap = False
    total_epochs = ceil(budget / epoch_cpu)
    best_by_arm = {}
    with Scorer(dll, grid, packet["move"], 27, deadline) as sc:
        def snapshot(status):
            write(output, dict(tag=tag, status=status, anneal_cpu_s=process_time() - start,
                               proposals=proposals, evaluated=evaluated, accepted=accepted,
                               best_V=best_v, best_bits=hex(best_bits) if best_bits is not None else None,
                               best_by_arm=best_by_arm, witness=witness, reader=readout,
                               epochs=rows, space_band=[low, high], **sc.stats()))

        def observe(value, trial, arm):
            nonlocal best_bits, best_v, witness
            if arm not in best_by_arm or value < best_by_arm[arm]:
                best_by_arm[arm] = value
            if best_v is None or value < best_v:
                best_v, best_bits = value, trial
                if value == 0:
                    witness = witness_audit(sc, trial)

        for epoch in range(total_epochs):
            if process_time() - start >= budget or awake() >= deadline:
                break
            banded = bool(epoch % 2)
            arm = "banded" if banded else "unrestricted"
            bits = grid.uniform(rng)
            try:
                value = sc.load(bits)
                evaluated += 1
                observe(value, bits, arm)
                temperature = prior["initial"]
                finish = min((epoch + 1) * epoch_cpu, budget)
                while best_v and process_time() - start < finish:
                    if awake() >= deadline:
                        time_cap = True
                        break
                    proposals += 1
                    if proposals % 128 == 0:
                        elapsed = process_time() - start
                        frac = max(0, min(1, (elapsed - epoch * epoch_cpu) / epoch_cpu))
                        temperature = prior["initial"] * (prior["final"] / prior["initial"])**frac
                        if elapsed >= next_snapshot:
                            snapshot("RUNNING")
                            next_snapshot += 20

                    draw = rng.randrange(4)
                    proposed = grid.proposal(bits, rng, ("flip", "flip", "shift", "swap")[draw])
                    if proposed is None:
                        continue
                    edits, trial = proposed
                    old_count, new_count = bits.bit_count(), trial.bit_count()
                    from_band = max(0, low - old_count, old_count - high) if banded else 0
                    to_band = max(0, low - new_count, new_count - high) if banded else 0
                    if to_band > from_band:
                        continue
                    v = sc.flip(edits)
                    evaluated += 1
                    observe(v, trial, arm)
                    if v <= value or (from_band and to_band < from_band) or rng.random() < exp((value - v) / temperature):
                        accepted += 1
                        bits, value = trial, v
                    else:
                        assert sc.flip(edits) == value
                        evaluated += 1
                rows.append(dict(epoch=epoch + 1, arm=arm, cpu_s=process_time() - start,
                                 last_V=value, best_V=best_v, space_decisions=bits.bit_count()))
                if best_v == 0 or time_cap:
                    break
                snapshot("RUNNING")
            except TimeoutError:
                time_cap = True
                break
        anneal_done = process_time() - start
        if witness is not None and packet["role"] == "plant":
            left = min(config["reader"]["max_cpu_s"], budget - anneal_done)
            if left >= 1 and awake() < deadline:
                snapshot("READER")
                readout = reader_output(tag, packet, witness, best_bits, config, left, deadline)
        snapshot("WITNESS" if witness is not None else "AWAKE_CAP" if time_cap or
                 anneal_done < budget else "CPU_CAP")
    return read(output)


def worker(tag):
    limit = clock()
    config = checked()
    specs = read(OUT / "G1_PACKETS.json")["packets"]
    packet = read(ROOT / verify(specs[tag])["path"])
    sealed = G1 / f"{tag}.sealed.json"
    if sealed.exists():
        raise FileExistsError(sealed)
    work = G1 / f"{tag}.partial.json"
    summary = run_case(tag, config["cpu_budget"], packet, config["solver_seed"][tag],
                       config, limit, work)
    work.replace(sealed)
    print(tag, summary["status"], summary["best_V"], summary["anneal_cpu_s"], flush=True)


def supervisor(config):
    checkpoint("STAGE2_START", status="STARTED", config=pin(CONFIG),
               packets=pin(OUT / "G1_PACKETS.json"))
    pending = [tag for tag in config["order"] if not (G1 / f"{tag}.sealed.json").exists()]
    running = {}
    errors = {}
    try:
        while (pending or running) and awake() < clock():
            while pending and len(running) < config["workers"]:
                tag = pending.pop(0)
                with (G1 / f"{tag}.worker.log").open("w") as log:
                    running[tag] = subprocess.Popen([sys.executable, "-B", __file__, "worker", tag],
                                                    stdout=log, stderr=subprocess.STDOUT, cwd=ROOT)
            for tag in list(running):
                rc = running[tag].poll()
                if rc is not None:
                    del running[tag]
                    if rc:
                        errors[tag] = rc
                    print(tag, "sealed" if not rc else f"failed ({rc})", flush=True)
            if pending or running:
                sleep(2)
    except TimeoutError:
        pass
    finally:
        for proc in running.values():
            if proc.poll() is None:
                proc.terminate()
        for proc in running.values():
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
    return errors


def finish(config, errors):
    clock(closeout=True)
    seals = {tag: pin(G1 / f"{tag}.sealed.json") for tag in config["order"]
             if (G1 / f"{tag}.sealed.json").is_file()}
    checkpoint("G1_SEAL", status="SEALED", outputs=seals, errors=errors)
    missing = list(set(config["order"]) - set(seals))
    results = {}
    for tag, spec in seals.items():
        output = read(ROOT / verify(spec)["path"])
        packet = read(G1 / f"{tag}.packet.json")
        row = {k: output[k] for k in ("status", "best_V", "epochs", "anneal_cpu_s", "proposals",
                                      "evaluated", "accepted", "exact_probes", "exact_nodes",
                                      "best_by_arm", "space_band")}
        if output["best_bits"] is not None:
            bits = int(output["best_bits"], 16)
            row["best_space_decisions"] = bits.bit_count()
        else:
            bits = None
        row.update(reader_cpu_s=0, qualifying_read=False, legal_witness=output["witness"] is not None)
        if packet["role"] == "plant":
            _, _, flags, answer, _ = sheet(tag, include_truth=True)
            grid = Layout(packet["ciphertext"])
            planted = grid.pack(flags)
            row["truth_space_decisions"] = planted.bit_count()
            if bits is not None:
                row["best_distance"] = (bits ^ planted).bit_count()
            if output["reader"] is not None:
                reading = output["reader"]
                row["reader_cpu_s"] = reading["cpu_s"]
                row["reader_coverage"] = reading["coverage"]
                if reading["legal_exact"]:
                    legal = reading["legal_exact"]
                    plain = legal["plaintext"]
                    assert encode(plain, legal["deck"], legal["move"], legal["sites"]) == packet["ciphertext"]
                    assert legal["move"] == packet["move"]
                    row["correct_characters"] = sum(a == b for x, y in zip(plain, answer["plaintext"], strict=True)
                                                    for a, b in zip(x, y, strict=True))
                    row["plaintext_sha256"] = digest(plain)
                    row["qualifying_read"] = row["correct_characters"] >= 1007
            if row["legal_witness"]:
                row["literal_deck_equal"] = output["witness"][0] == answer["q"]
        results[tag] = row
    reads = sum(results.get(tag, {}).get("qualifying_read", False) for tag in HOLD)
    legal_controls = sum(results.get(tag, {}).get("legal_witness", False) for tag in PARENTS)
    partial = missing or [tag for tag, row in results.items() if row["status"] == "AWAKE_CAP"]
    passed = not partial and reads >= 3 and legal_controls == 0
    passed_status = "PASS" if passed else "PARTIAL" if partial else "FAIL"
    checkpoint("STAGE2", status=passed_status, rows=results, qualifying_reads=reads, legal_controls=legal_controls,
               control_runs=sum(tag in results for tag in PARENTS), plant_runs=sum(tag in results for tag in HOLD),
               missing=sorted(missing), errors=errors, sealed=pin(OUT / "G1_SEAL.json"),
               anneal_cpu_s=sum(row["anneal_cpu_s"] for row in results.values()),
               reader_cpu_s=sum(row["reader_cpu_s"] for row in results.values()))
    if not passed:
        checkpoint("STAGE3", status="GATED", reason="G1 did not pass", fresh_cases_run=0,
                   portfolio_cases_run=0, cpu_s=0)


def g1():
    clock()
    if not CONFIG.exists():
        prepare()
    config = checked()
    if not (OUT / "G1_PACKETS.json").exists():
        prepare_packets(config)
    errors = supervisor(config)
    finish(config, errors)


if __name__ == "__main__":
    environment(WORK / "tmp")
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("g1", "worker"))
    parser.add_argument("tag", nargs="?", choices=ORDER)
    args = parser.parse_args()
    if args.action == "worker":
        worker(args.tag)
    else:
        g1()
