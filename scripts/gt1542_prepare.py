"""Create answer-free puzzle inputs and seal answers without running recovery."""
import argparse
from dataclasses import replace
from itertools import combinations
from pathlib import Path
import secrets
import shutil
import signal
import sys
import time

from gt1542_runtime import (ARM, OUT, PLANTS, PREFIXES, PRIOR, PYTHON, ROOT, RULE, SHUFFLES,
                            SOLVER, WORK, Child, copy_pin, free_disk, local_pin, remaining,
                            setup, stage, verify_local)
from lb1394_common import LENGTHS, READERS, write
from sc1409_replay_io import Case, native_input, parse, read, verify

PREVIOUS = ROOT / "results/known391_1525_20261120"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
PRACTICE = WORK / "practice"
PROTOCOL = OUT / "PROTOCOL.json"
PINS = OUT / "PINS.json"
RESERVATION = OUT / "SOURCE_RESERVATION.json"
CHECKER = Path(__file__).resolve()


def verify_and_copy():
    import pysolvers

    old = read(PRIOR)
    pairs = [(row["copied"], SOLVER / "scripts" / name) for name, row in old["scripts"].items()]
    pairs += [(row["copied"], SOLVER / "assets" / name) for name, row in old["assets"].items()]
    pairs += [(old["exporter"]["copied"], WORK / "root_export"),
              (old["controller"], WORK / "frozen/bg1535_run.py")]
    copies = []
    for spec, dest in pairs:
        # Verify the working source and prior byte-identical local copy.
        verify(spec)
        if dest.parent == SOLVER / "scripts":
            verify(dict(spec, path=str(ROOT / "scripts" / dest.name)))
        if dest.name == "bg1535_run.py":
            verify(dict(spec, path=str(ROOT / "scripts/bg1535_run.py")))
        copies.append(copy_pin(spec, Path(spec["path"]), dest))
    assert {Path(row["path"]).resolve() for row in old["runtime"]} == {
        Path(pysolvers.__file__).resolve(), PYTHON.resolve()}
    write(PINS, dict(prior=local_pin(PRIOR), copies=copies, selector=list(map(verify, old["selector"])),
                     runtime=list(map(verify, old["runtime"]))))


def build_protocol():
    from kn25_1493_fresh import SAMPLER
    from sc1409_sat import SEED

    source = read(SAMPLER)
    for spec in source["source_model_pins"]:
        verify(spec)
    prior = read(PREVIOUS / "FRESH_PLAN.json")
    assert SEED == ARM["seed"] and tuple(prior["readers"]) == READERS
    assert prior["framing"] == dict(source["framing"], known_prefixes=list(PREFIXES),
                                    known_characters=391)
    write(PROTOCOL, dict(arm=ARM, rule=RULE, order=[*PLANTS, *SHUFFLES], framing=prior["framing"],
                         source_model_pins=source["source_model_pins"], pins=local_pin(PINS),
                         prepare=local_pin(CHECKER), source_reservation_code=local_pin(ROOT / "scripts/gt1542_sources.py"),
                         seals_opened_after_all_cells=True, no_pick_at_cap="miss"))


def launch(argv, name, folder, cap, *, cwd=ROOT):
    if remaining() < cap:
        raise TimeoutError(f"Insufficient awake time for {name}")
    child = Child(cap, lambda _: argv, folder / f"{name}.log", cwd=cwd)
    try:
        while not child.poll():
            time.sleep(.2)
        timing = child.receipt()
        if timing["returncode"] != 0 or timing["watchdog"]:
            raise RuntimeError(f"{name} did not complete: {timing['watchdog']}, exit {timing['returncode']}")
        return timing
    finally:
        child.stop("interrupted")


def trimmed(case):
    return replace(case, ciphertext=[line[:n] for line, n in zip(case.ciphertext, PREFIXES, strict=True)],
                   crib=[line[:n] for line, n in zip(case.crib, PREFIXES, strict=True)])


def build_root(case, folder):
    from ds1484_packets import graph

    folder.mkdir(parents=True, mode=0o700, exist_ok=False)
    packet, root_input, root = (folder / name for name in ("packet.txt", "prefix.txt", "root.json"))
    native_input(case, packet, 1200)
    native_input(trimmed(case), root_input, 90)
    assert parse(packet) == case
    timing = launch([WORK / "root_export", root_input, root, "root"], "export", folder, 90, cwd=SOLVER)
    masks = read(root)
    assert masks["status"] == "ROOT_COMPLETE" and masks["root_consistent"]
    assert len(masks["root_domains"]) == (graph(case.packet())[0] + case.a) * case.n
    assert all(0 < n < 1 << case.n for n in masks["root_domains"])
    return dict(packet=local_pin(packet), root=local_pin(root)), timing


def alternative_rows(move, n):
    """Enumerate identity, 3-cycles and pairs of disjoint swaps in the root domains."""
    sites = list(range(n))
    allowed = [{(old - 1) % n for old in move.inverse[new]} for new in sites]
    forced = {new for new in sites if new not in allowed[new]}
    if not forced:
        yield sites
    for a in sites:
        for b in sorted(allowed[a]):
            if b <= a:
                continue
            for c in sorted(allowed[b]):
                if c <= a or c == b or a not in allowed[c] or not forced.issubset((a, b, c)):
                    continue
                row = sites.copy()
                row[a], row[b], row[c] = b, c, a
                yield row
    swaps = [(a, b) for a in sites for b in sorted(allowed[a]) if b > a and a in allowed[b]]
    for (a, b), (c, d) in combinations(swaps, 2):
        if c in (a, b) or d in (a, b) or not forced.issubset((a, b, c, d)):
            continue
        row = sites.copy()
        row[a], row[b], row[c], row[d] = b, a, d, c
        yield row


def check(case_spec, folder, details=False):
    from ds1484_packets import decrypt, legal_row, replay
    from kn25_1493_checks import assumptions, build, check_key
    from pysat.solvers import Cadical300
    from sc1409_sat import FALSE, SEED

    case = parse(verify_local(case_spec["packet"]))
    key = read(folder / "answer.json")["key"]
    assert len(replay(case.packet(), key)) == RULE["total"]
    root = read(verify_local(case_spec["root"]))
    prefix = trimmed(case)
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, root, ARM_ENGINE)
        check_key(model, solver, key, ARM_ENGINE)
        trials = 0
        known = [x for line in prefix.crib for x in line]
        for letter in sorted(range(1, case.a), key=known.count):
            for row in alternative_rows(model.moves[letter], case.n):
                if row == key["T"][letter] or not legal_row(row, letter, case.readers, case.n):
                    continue
                trials += 1
                moves = key["T"].copy()
                moves[letter] = row
                if decrypt(prefix.ciphertext, key["q"], moves, case.readers, prefix.crib) != prefix.crib:
                    continue
                if decrypt(case.ciphertext, key["q"], moves, case.readers, case.crib) is not None:
                    continue
                given = assumptions(model, dict(q=key["q"], T=moves))
                assert FALSE not in given
                assert solver.solve(assumptions=given) is False
                result = dict(status="PASS", reencrypts_nine=True, supplied_key_sat=True, wrong_legal_row_unsat=True,
                              wrong_row_preserves_known_reads=True, all_other_rows_and_names_fixed=True)
                if details:
                    result.update(cnf=model.formula.counts(), wrong_row_trials=trials)
                write(folder / "check.json", result)
                return
    raise RuntimeError("No legal prefix-preserving wrong row found in the fixed preflight search")


ARM_ENGINE = "eager"


def generate_case(book, seeds, framing):
    # The same source sampler, L1249 key generator and 391-letter cut as 1528.
    from ds1484_packets import replay
    from fg1389_run import model_source
    from lf1458_family import make_context
    import kn25_1493_inputs as inputs

    inputs.PREFIXES = PREFIXES
    model, ring = model_source(framing), make_context(READERS)
    text, offsets = model["source"](Path(verify(book["body"])["path"]).read_text(), seeds["source_seed"])
    key, _ = ring["keygen"](seeds["key_seed"], 29)
    answer = dict(seeds=seeds, source_offsets=offsets, key=dict(key, plaintext=text))
    lang = book["language"]
    case = Case(29, 27, {}, {0: list(range(29))}, ring["encrypt"](text, key, 29), inputs.reframe(text),
                f"assets/lm_{lang}.bin", f"assets/S_{lang}.bin")
    assert len(replay(case.packet(), answer["key"])) == RULE["total"]
    assert tuple(map(len, case.crib)) == LENGTHS
    assert tuple(row.index(None) for row in case.crib) == PREFIXES
    assert all(a != b for line in case.ciphertext for a, b in zip(line, line[1:]))
    return case, answer


def check_plant(spec, answer, folder, details=False):
    folder.mkdir(parents=True, mode=0o700, exist_ok=False)
    write(folder / "answer.json", answer)
    write(folder / "inputs.json", spec)
    timing = launch([PYTHON, "-B", CHECKER, "check", folder, *(["--details"] if details else [])],
                    "check", folder, 240)
    return read(folder / "check.json"), timing


def practice():
    stage("STAGE0_START", status="RUNNING")
    free_disk()
    verify_and_copy()
    build_protocol()
    orig = read(PREVIOUS / "SOURCE_RESERVATION.json")["books"]["fresh_en1"]
    book = dict(orig, body=dict(orig["body"], path=str(LANE2 / orig["body"]["path"])))
    framing = read(PROTOCOL)["framing"]
    # A wrong-row control needs a row with no known observations but at least
    # one later use. Screen only the throwaway generator's draw for this property.
    for draw in range(64):
        seeds = dict(source_seed=15420030 + 2 * draw, key_seed=15420031 + 2 * draw)
        case, answer = generate_case(book, seeds, framing)
        known = {x for line in case.crib for x in line if x is not None}
        active = {x for line in answer["key"]["plaintext"] for x in line}
        if (active - known) - {0}:
            break
    else:
        raise RuntimeError("No throwaway draw supplies an unobserved row used in the suffix")
    spec, export = build_root(case, PRACTICE / "inputs")
    check_result, timing = check_plant(spec, answer, PRACTICE / "evaluator", details=True)
    stage("STAGE0", status="PASS", practice=dict(input=spec, export=export, checks=check_result, timing=timing,
                                               public_corpus=book["id"], seeds=answer["seeds"], fixture_draws=draw + 1),
          pins=local_pin(PINS), protocol=local_pin(PROTOCOL))
    # Practice is expendable. Keep the recorded timings and the source pin.
    shutil.rmtree(PRACTICE)


def fresh():
    from fg1389_run import match_null
    from k391_1525_run import check_shuffle

    stage("STAGE1_GENERATION_START", status="RUNNING")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    protocol, source = read(PROTOCOL), read(RESERVATION)
    books = source["books"]
    assert set(books) == set(PLANTS)
    assert [books[label]["language"] for label in PLANTS] == ["en", "fi", "en", "fi"]
    preflight = WORK / "preflight"
    sealed = WORK / "sealed"
    sealed.mkdir(mode=0o700, exist_ok=False)
    cells, seals, checks, shuffles = {}, {}, {}, {}
    for index, label in enumerate(PLANTS):
        seeds = {field: secrets.randbits(80) for field in ("source_seed", "key_seed")}
        case, answer = generate_case(books[label], seeds, protocol["framing"])
        root_dir = SOLVER / "inputs" / label
        spec, _ = build_root(case, root_dir)
        checks[label], _ = check_plant(spec, answer, preflight / label)
        # The generator and automated checks are done before the answers are sealed.
        seal = sealed / f"{label}.json"
        (preflight / label / "answer.json").replace(seal)
        assert seal.stat().st_mode & 0o777 == 0o600
        seals[label] = local_pin(seal)
        cells[label] = dict(spec, kind="root", cap=ARM["root_seconds"])
        null_label = SHUFFLES[index]
        null_seed = 154239100 + index
        null, attempts = match_null(case.packet(), null_seed)
        check_shuffle(case.packet(), null)
        shuffle_case = replace(case, ciphertext=null["ciphertext"])
        assert trimmed(shuffle_case) == trimmed(case)
        packet = root_dir / "shuffle.txt"
        native_input(shuffle_case, packet, 1200)
        assert parse(packet) == shuffle_case
        cells[null_label] = dict(packet=local_pin(packet), root=spec["root"], kind="shuffle",
                                 cap=ARM["shuffle_seconds"])
        shuffles[null_label] = dict(parent=label, seed=null_seed, attempts=attempts, same_prefix_root=True)
    write(OUT / "PANEL.json", dict(cells=cells, sealed_answers=seals, shuffles=shuffles,
                                  reservation=local_pin(RESERVATION), protocol=local_pin(PROTOCOL)))
    stage("STAGE1", status="SEALED", checks=checks, panel=local_pin(OUT / "PANEL.json"),
          recovery_children=0, unopened_seals=True)
    shutil.rmtree(preflight)


def interrupt(signum, _frame):
    raise KeyboardInterrupt(f"Signal {signum}")


def main():
    import os

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("practice", "fresh", "check"))
    parser.add_argument("folder", type=Path, nargs="?")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    setup()
    os.umask(0o077)
    signal.signal(signal.SIGTERM, interrupt)
    if args.action == "check":
        check(read(args.folder / "inputs.json"), args.folder, args.details)
    elif args.action == "practice":
        practice()
    else:
        fresh()


if __name__ == "__main__":
    main()
