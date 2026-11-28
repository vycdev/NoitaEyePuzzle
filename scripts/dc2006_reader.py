"""Conditionally pass frozen dc2006 decks to the frozen crib-free reader."""

from hashlib import sha256
import json
from math import log2
from pathlib import Path
import shutil

import numpy as np
from scipy.optimize import linear_sum_assignment

from ft1578_runtime import ROOT, pin, read, verify, write
from dc2006_model import CELLS, N, SPACE, distance, reverse_replay
from dc2006_run import (CONTROLS, DEADLINE, OUT, PLANTS, READER_BAR, TAGS, WORK,
                        check_clock, checkpoint, git, invoke, native_jobs, wire)
from ls1748_data import encode as tokens
from nj1775_run import parse_body

LETTERS, ALPHABET = SPACE + 1, SPACE + 2

def model_pins(protocol, name):
    if name == "dr2003-v1":
        return protocol["model"], protocol["source"]["training_pins"]
    return {k: v["pin"] for k, v in protocol["model_pins"].items()}, protocol["training_pins"]


def train_table(path, sources):
    bodies = []
    for spec in sources.values():
        verify(spec)
        source = ROOT / spec["path"]
        bodies.append(tokens(parse_body(source.read_text(encoding="utf-8-sig"))[1], LETTERS))

    def counts(body, order):
        raw = np.frombuffer(body, dtype=np.uint8).astype(np.int32)
        padded = np.concatenate((np.full(order, LETTERS, dtype=np.int32), raw))
        code = np.zeros(len(raw), dtype=np.int32)
        for j in range(order):
            code = code * ALPHABET + padded[j:j + len(raw)]
        return np.bincount(code * LETTERS + padded[order:],
                           minlength=ALPHABET**order * LETTERS).reshape(-1, LETTERS)

    unary = sum(counts(body, 0) for body in bodies)
    p = (unary + 1.0) / (unary.sum() + LETTERS)
    for order, weight in enumerate((16., 24., 36.), 1):
        freq = sum(counts(body, order) for body in bodies)
        back = np.arange(len(freq)) % (ALPHABET**(order - 1))
        p = (freq + weight * p[back]) / (freq.sum(axis=1, keepdims=True) + weight)
    frequency = sorted(range(LETTERS), key=lambda a: (-unary[0, a], a))
    path.write_bytes(np.log2(p).astype("<f4").tobytes() + np.asarray(frequency, dtype="<i4").tobytes())


def prepare(reader, folder):
    frozen = reader["frozen_commit"]
    code = git("show", f'{frozen}:{reader["code_path"]}')
    proto = git("show", f'{frozen}:{reader["protocol_path"]}')
    assert sha256(code).hexdigest() == reader["code_sha256"]
    assert sha256(proto).hexdigest() == reader["protocol_sha256"]
    snapshot = folder / Path(reader["code_path"]).name
    snapshot.write_bytes(code)
    exe = folder / reader["name"]
    # Try the byte-pinned executable first. A rebuild is also required to match its hash.
    pinned = reader["executable_pin"]
    local_lanes = (ROOT, ROOT.with_name("NoitaEyePuzzle-lane3"), ROOT.with_name("NoitaEyePuzzle"))
    possible = [lane / pinned["path"] for lane in local_lanes]
    original = next((path for path in possible if path.is_file()), None)
    if original:
        verify(pinned, original)
        shutil.copyfile(original, exe)
        exe.chmod(0o755)
    else:
        invoke([*reader["build"], str(snapshot), "-o", str(exe)])
    verify(pinned, exe)
    pins, training = model_pins(json.loads(proto), reader["name"])
    models = {}
    for language, spec in pins.items():
        target = folder / f"{language}.lm"
        possible = [lane / spec["path"] for lane in local_lanes]
        original = next((path for path in possible if path.is_file()), None)
        if original:
            verify(spec, original)
            shutil.copyfile(original, target)
        else:
            train_table(target, training[language])
        verify(spec, target)
        models[language] = target
    return exe, models


def read_candidates(path, repair):
    lines = path.read_text().splitlines()
    initializer = None
    if repair:
        label, *fields = lines[0].split()
        assert label == "initializer"
        initializer = dict(details=fields, deck=list(map(int, lines[1].split())))
        lines = lines[2:]
    label, cpu, proposed, evaluated, accepted, epochs, full, exact, cap, *moves = lines[0].split()
    assert label == "search"
    stats = dict(cpu_seconds=float(cpu), proposed=int(proposed), evaluated=int(evaluated),
                 accepted=int(accepted), epochs=int(epochs), full_trials=int(full),
                 exact_trials=int(exact), deadline_cap=bool(int(cap)),
                 deck_move_statistics=list(map(int, moves)))
    candidates = {}
    for i, expected in enumerate(("selected", "coverage", "pure")):
        label, coverage, bits = lines[1 + 4*i].split()
        assert label == expected
        deck, readers, move = [list(map(int, line.split())) for line in lines[2 + 4*i:5 + 4*i]]
        candidates[label] = dict(coverage=int(coverage), bits=float(bits),
                                 deck=deck, readers=readers, move=move)
    assert bool(int(exact)) == (candidates["selected"]["coverage"] == CELLS)
    return initializer, stats, candidates


def grade_deck(candidate, initial, answer):
    # Use one common gauge for corrected and displaced positions. Separately report
    # the new deck's own closest representative, since the optimal rotation can change.
    truth = answer["unit_deck"]
    initial_distance = distance(initial, truth)
    shift = initial_distance["rotation"]
    target = [truth[(i + shift) % N] for i in range(N)]
    corrected = sum(a != c and b == c for a, b, c in zip(initial, candidate, target, strict=True))
    displaced = sum(a == c and b != c for a, b, c in zip(initial, candidate, target, strict=True))
    return dict(before=initial_distance, after=distance(candidate, truth),
                corrected_slots=corrected, displaced_slots=displaced)


def grade_candidate(candidate, initial, glyphs, answer):
    deck, readers, move = (candidate[k] for k in ("deck", "readers", "move"))
    text = reverse_replay(glyphs, deck, readers, move)
    assert (text is not None) == (candidate["coverage"] == CELLS)
    row = dict(coverage=candidate["coverage"], bits=candidate["bits"], exact=text is not None)
    if answer is not None:
        row["deck"] = grade_deck(deck, initial, answer)
    if text is None:
        return row
    row["certificate"] = dict(deck=deck, readers=readers, move=move, plaintext=text)
    if answer is None:
        return row
    match = np.zeros((SPACE, SPACE), dtype=np.int32)
    for recovered, planted in zip(text, answer["plain"], strict=True):
        for a, b in zip(recovered, planted, strict=True):
            if a < SPACE and b < SPACE:
                match[a, b] += 1
    old, new = linear_sum_assignment(match, maximize=True)
    rename = {int(a): int(b) for a, b in zip(old, new, strict=True)}
    rename[SPACE] = SPACE
    renamed = [[rename[a] for a in body] for body in text]
    renamed_sites = readers.copy()
    for a, b in rename.items():
        renamed_sites[b] = readers[a]
    assert reverse_replay(glyphs, deck, renamed_sites, move) == renamed
    row["correct_after_renaming"] = sum(a == b for body, true in zip(renamed, answer["plain"], strict=True)
                                        for a, b in zip(body, true, strict=True))
    row["rename"] = rename
    return row


def chained(settings, pilot, seal):
    folder = WORK / "stage2" / "solver"
    folder.mkdir(parents=True)
    reader = settings["reader"]
    exe, models = prepare(reader, folder)
    jobs, glyphs, packets, outputs = [], {}, {}, {}
    for tag in TAGS:
        check_clock()
        spec = seal["cases"][tag]["packet"]
        verify(spec)
        bodies = [list(map(int, line.split()))[1:]
                  for line in (ROOT / spec["path"]).read_text().splitlines()[1:]]
        assert len(bodies) == 9 and sum(map(len, bodies)) == CELLS
        glyphs[tag] = bodies
        header = [reader["mode"], 1, settings["seeds"][tag], settings["native_budget"], DEADLINE]
        initial = pilot["cases"][tag]["recovered_deck"]
        packets[tag] = wire(folder / f"{tag}.in", header, bodies, before=[initial])
        outputs[tag] = folder / f"{tag}.out"
        jobs.append((tag, [str(exe), str(models[tag[:2]])], packets[tag], outputs[tag], folder / f"{tag}.log"))
    timings = native_jobs(jobs)
    assert all(row["cpu_seconds"] <= settings["cpu_ceiling"] for row in timings.values())
    sealed = checkpoint("STAGE2_SEAL", status="SEALED", binary=pin(exe),
                        language_models={tag: pin(path) for tag, path in models.items()},
                        cases={tag: dict(packet=pin(packets[tag]), output=pin(outputs[tag]), **timings[tag])
                               for tag in TAGS})
    grades = {}
    for tag in TAGS:
        verify(sealed["cases"][tag]["output"])
        init, stats, candidates = read_candidates(outputs[tag], reader["mode"] == 1)
        initial = pilot["cases"][tag]["recovered_deck"]
        answer = (read(WORK / "stage1" / "evaluator" / f"{tag}.json") if tag in PLANTS else None)
        graded = {name: grade_candidate(candidate, initial, glyphs[tag], answer)
                  for name, candidate in candidates.items()}
        for name, row in graded.items():
            certificate = row.pop("certificate", None)
            if certificate is not None:
                evaluator = WORK / "stage2" / "evaluator"
                evaluator.mkdir(exist_ok=True)
                path = evaluator / f"{tag}-{name}.json"
                write(path, certificate)
                row["certificate"] = pin(path)
        if init is not None and answer is not None:
            init["comparison"] = grade_deck(init["deck"], initial, answer)
        success = graded["selected"].get("correct_after_renaming", 0) >= READER_BAR
        grades[tag] = dict(initializer=init, search=stats, candidates=graded, read=success)
    reads = sum(grades[tag]["read"] for tag in PLANTS)
    nulls = sum(grades[tag]["candidates"]["selected"]["exact"] for tag in CONTROLS)
    passed = reads >= 3 and nulls == 0
    checkpoint("STAGE2", status="PASS" if passed else "FEASIBILITY_MISS", reader=reader,
               attempted=len(TAGS), plant_reads=reads, control_replays=nulls, cases=grades,
               cpu_seconds=round(sum(row["cpu_seconds"] for row in timings.values()), 6),
               owner_panel="NOT_RUN")
    if passed:
        checkpoint("NEXT_PANEL_SETTINGS", status="FROZEN_SETTINGS_ONLY",
                   stage1_protocol=pin(OUT / "PROTOCOL.json"), reader=settings, fresh_cases_generated=0,
                   owner_recovery_rule="3/4 plants at 98% or above with exact legal replay and all differences certified equivalent. Matched controls must produce no readable text.")
