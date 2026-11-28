"""Run the co2000-v1 Separator16 practice search, with answers held for replay."""

from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import pairwise
from math import ceil, log2
from pathlib import Path
from random import Random
from subprocess import Popen, TimeoutExpired, run
import sys
import time

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

OUT = ROOT / "results/cipheronly_2000_20261128"
WORK = OUT / "generated"
environment(WORK / "tmp")
sys.dont_write_bytecode = True

import numpy as np

from cd1917_intake import encode as replay_encrypt
from cz1759_model import prefix_lengths
from el1774_model import universal_no_double
from fm1577_common import decrypt as replay_decrypt
from ls1748_data import encode as tokens
from nj1775_model import separated
from nj1775_run import parse_body
from sv1998_practice import Sheets, seed as generator_seed
from sz1996_practice import BOOKS, GEOMETRY, N, SPACE, book_specs, digest, geometry
from ws1993_cases import separator_key

EXE = WORK / "co2000-v1"
SRC = ROOT / "scripts/co2000_v1.cpp"
BUILD = ["clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror"]
NEAR_CPU, CEILING_CPU, BLIND_CPU = 180, 600, 1200
LETTERS, ALPHABET = 27, 28
BLANK = BEGIN = 27
CELLS, WIDTH = 1027, 16
ASSESSMENT = ("en1", "en2", "fi1", "fi2")
CLOSEOUT_SECONDS = 80
MATCH_BAR = ceil(0.98 * CELLS)
START = read(OUT / "START.json")
HARD_DEADLINE = START["start_awake"] + START["hard_awake_seconds"]
DEADLINE = HARD_DEADLINE - CLOSEOUT_SECONDS
IDENTITY = list(range(N))
CALIBRATION = ROOT / "results/near_class_recovery_gate_20261025"
REPLICATION = ROOT / "results/near_class_replication_20261025" / "SOURCES.json"


def check_clock():
    if awake() >= DEADLINE:
        raise TimeoutError("Three-hour awake cap, less the closeout reserve")


def record(name, **data):
    path = OUT / f"{name}.json"
    if path.exists():
        raise FileExistsError(path)
    row = dict(utc=utc(), awake_s=round(awake() - START["start_awake"], 3), **data)
    write(path, row)
    print(name, row.get("status", ""), row["awake_s"], flush=True)
    return row


def seed(label):
    return int.from_bytes(sha256(f"co2000-v1/{label}".encode()).digest()[:8], "big")


def lang(tag):
    return tag[:2]


def labels(count):
    return tuple(f"{language}{i}" for language in ("en", "fi") for i in range(1, count + 1))


def train_pins():
    en = read(CALIBRATION / "SOURCE_en.json")
    fi = read(CALIBRATION / "SOURCE_fi.json")
    fi_prose = read(REPLICATION)["corpora"]["fi"]
    return {
        "en": {en["book"]: en["raw"]},
        "fi": dict(zip([*fi["book"], fi_prose["book"]],
                       [*fi["raw"], {k: fi_prose[k] for k in ("path", "bytes", "sha256")}],
                       strict=True)),
    }


def counts(body, order):
    padded = np.concatenate((np.full(order, BEGIN, dtype=np.int32),
                             np.frombuffer(body, dtype=np.uint8).astype(np.int32)))
    code = np.zeros(len(body), dtype=np.int32)
    for j in range(order):
        code = code * ALPHABET + padded[j : j + len(body)]
    flat = code * LETTERS + padded[order:]
    return np.bincount(flat, minlength=ALPHABET**order * LETTERS).reshape(-1, LETTERS)


def train(sources):
    receipts = {}
    for language, specs in sources.items():
        check_clock()
        bodies = []
        for raw in specs.values():
            path = ROOT / raw["path"]
            verify(raw)
            bodies.append(tokens(parse_body(path.read_text(encoding="utf-8-sig"))[1], LETTERS))
        uni = sum((counts(body, 0) for body in bodies))
        p = (uni + 1.0) / (uni.sum() + LETTERS)
        for order, weight in enumerate((16.0, 24.0, 36.0), 1):
            freq = sum((counts(body, order) for body in bodies))
            backs = np.arange(len(freq)) % (ALPHABET**(order - 1))
            p = (freq + weight * p[backs]) / (freq.sum(axis=1, keepdims=True) + weight)
        table = np.log2(p).astype("<f4")
        frequency = np.asarray(sorted(range(LETTERS), key=lambda a: (-uni[0, a], a)), dtype="<i4")
        model = model_path(language)
        with model.open("wb") as out:
            out.write(table.tobytes())
            out.write(frequency.tobytes())
        receipts[language] = dict(pin=pin(model), normalized_lengths=list(map(len, bodies)),
                                  normalized_sha256=[sha256(body).hexdigest() for body in bodies],
                                  unigram_counts=uni[0].tolist())
    return receipts


def model_path(language):
    return WORK / f"{language}.lm"


@cache
def python_table(language):
    raw = model_path(language).read_bytes()
    return np.frombuffer(raw, count=(ALPHABET**3)*LETTERS, dtype="<f4").reshape(-1, LETTERS)


def score(text, language):
    table = python_table(language)
    total = 0.0
    for body in text:
        history = [BEGIN] * 3
        for letter in body:
            if letter == BLANK:
                total -= log2(LETTERS)
                history = [BEGIN] * 3
            else:
                i, j, k = history
                total += float(table[(i * ALPHABET + j) * ALPHABET + k, letter])
                history = [j, k, letter]
    return total


def split(values, bodies):
    text, start = [], 0
    for body in bodies:
        stop = start + len(body)
        text.append(values[start:stop])
        start = stop
    assert len(values) == start
    return text


def packet_file(folder, tag, bodies, key, budget, mode):
    check_clock()
    wire = folder / f"{tag}.in"
    parts = [[mode, key["advance"], search_seed(folder, tag), budget, DEADLINE], key["physical"]]
    parts.extend([len(row), *row] for row in bodies)
    if mode == -1:
        parts.extend([key["sites"], key["row"]])
    wire.write_text("".join(" ".join(map(str, row)) + "\n" for row in parts))
    return wire


def search_seed(folder, tag):
    return seed(f"search/{folder.relative_to(WORK).as_posix()}/{tag}")


def mode_key(key):
    return dict(physical=key["physical"], advance=key["advance"])


def native_decode(folder, tag, bodies, key, language):
    wire = packet_file(folder, tag, bodies, key, 0, -1)
    with wire.open() as stdin:
        proc = run([str(EXE), str(model_path(language))], stdin=stdin,
                   check=True, capture_output=True, text=True, timeout=10)
    header, body = proc.stdout.splitlines()
    _, coverage, bits = header.split()
    text = split(list(map(int, body.split())), bodies)
    assert sum(letter != BLANK for line in text for letter in line) == int(coverage)
    assert abs(score(text, language) - float(bits)) < 1e-6
    return text, float(bits)


def q_to_physical(reset, advance):
    inverse = pow(advance, -1, N)
    return [reset[p * inverse % N] for p in range(N)]


def q_from_physical(key):
    return [key["physical"][p * key["advance"] % N] for p in range(N)]


def make_key(reset, advance, sites, row):
    return dict(physical=q_to_physical(reset, advance), advance=advance, sites=list(sites), row=row)


def legal(key):
    return (sorted(key["physical"]) == IDENTITY and 0 < key["advance"] < N
            and len(key["sites"]) == LETTERS and separated(key["sites"], N)
            and all(0 <= p < N for p in key["sites"]) and sorted(key["row"]) == IDENTITY
            and sum(p != q for p, q in enumerate(key["row"])) == WIDTH
            and universal_no_double(key["row"], SPACE, key["sites"]))


def manual_trace(glyphs, key):
    """Physical-card array replay, retaining blank spots for diagnostic grades."""
    assert legal(key)
    n, advance, move = N, key["advance"], key["row"]
    inverse = pow(advance, -1, n)
    sites = {advance * p % n: a for a, p in enumerate(key["sites"])}
    result, read_sites = [], []
    for body in glyphs:
        deck = key["physical"].copy()
        line, used = [], []
        for glyph in body:
            position = deck.index(glyph)
            letter = sites.get(position, BLANK)
            line.append(letter)
            used.append(position * inverse % n)
            advanced = deck[advance:] + deck[:advance]
            if letter == SPACE:
                deck = advanced.copy()
                for dst, src in enumerate(move):
                    deck[dst * advance % n] = advanced[src * advance % n]
            else:
                deck = advanced
        result.append(line)
        read_sites.append(used)
    return result, read_sites


def replay(glyphs, key, plain):
    assert all(BLANK not in line for line in plain)
    rows = [IDENTITY] * SPACE + [key["row"]]
    q = q_from_physical(key)
    assert replay_decrypt(glyphs, q, rows, key["sites"]) == plain
    assert replay_encrypt(key["sites"], q, rows, plain) == glyphs
    # Additionally follow every emitted glyph through the inverse dependency path.
    for body, text in zip(glyphs, plain, strict=True):
        spaces = []
        for t, (g, letter) in enumerate(zip(body, text, strict=True)):
            position = key["sites"][letter]
            end = t
            for u in reversed(spaces):
                position = (key["row"][(position + end - u - 1) % N] + 1) % N
                end = u
            assert q[(position + end) % N] == g
            if letter == SPACE:
                spaces.append(t)


def random_reference(key, label):
    for attempt in range(1000):
        _, moves, sites = separator_key(seed(f"{label}/bank"), seed(f"{label}/move/{attempt}"), WIDTH)
        if universal_no_double(moves[SPACE], SPACE, sites):
            return dict(mode_key(key), sites=list(sites), row=moves[SPACE])
    raise RuntimeError("Reference support draw cap")


def draw(sheets, tag, ident):
    glyphs, metadata, parent = sheets.draw(f"co2000-v1/{ident}/{tag}", lang(tag), WIDTH,
                                           ordered=False, audit=True)
    plain, reset, sites = parent
    label = metadata["label"]
    _, moves, check_sites = separator_key(generator_seed(f"{label}/bank"),
                                         generator_seed(f'{label}/move/{metadata["move_rejections"]}'),
                                         WIDTH)
    assert check_sites == sites
    key = make_key(reset, metadata["advance"], sites, moves[SPACE])
    assert digest([key["physical"], moves, list(sites), key["advance"]]) == metadata["key_sha256"]
    return glyphs, key, plain, metadata, parent


def freeze():
    check_clock()
    assert not (OUT / "PROTOCOL.json").exists()
    sources = train_pins()
    plant_specs = book_specs()
    assert not ({spec["id"] for spec in plant_specs.values()} &
                {book for books in sources.values() for book in books})
    frames = geometry()
    assert len(frames["frame"]["lengths"]) == 9 and sum(frames["frame"]["lengths"]) == CELLS
    models = train(sources)
    run([*BUILD, str(SRC), "-o", str(EXE)], cwd=ROOT, check=True, timeout=60)
    inputs = [ROOT / GEOMETRY, ROOT / "results/editneigh2_1842_20261126/PROTOCOL.json", SRC,
              Path(__file__), *(ROOT / "scripts" / f"{name}.py" for name in
              ("sv1998_practice", "sz1996_practice", "ws1993_cases", "pl1988_model",
               "fm1577_common", "cd1917_intake", "el1774_model", "ra1941_practice",
               "cz1760_packets", "en1840_pilot"))]
    record("PROTOCOL", status="FROZEN", task="co2000-v1", synthetic_only=True,
           framing=dict(lengths=frames["frame"]["lengths"], headers=frames["headers"],
                        opening_pairs=frames["frame"]["opening_pairs"], header_letters_scored=0),
           input_pins=[pin(p) for p in inputs], plant_books=BOOKS, plant_specs=plant_specs,
           training_pins=sources, model_pins=models, build=BUILD, executable=pin(EXE),
           model="Separate interpolated character 1–4-grams with literal interword spaces, "
                 "three boundary tokens at each reset and after a blank, and no cross-book n-grams. "
                 "Add-one unigrams and backoff pseudocounts 16/24/36. Blanks cost log2(27) bits.",
           search="24 CPU-timed annealing epochs alternating full structural, progressive "
                  "structural (12/24/48/83/full) and full joint letter/coverage objectives. "
                  "Exact best-weight separated bank when refitting. Feasible first-space sites "
                  "and required prefix sites are enforced if at least one remains at fixed deck. "
                  "Zero first-space survivors triggers the same-budget relaxed diagnostic search. "
                  "The engine records highest full-model score, max coverage, and the selected "
                  "exact/decode witness or max combined objective, without opening answers.",
           solver_fields=["nine synthetic ciphertext bodies", "matching language", "search seed",
                          "physical starting deck and advance only where specified"],
           stages=dict(intake=labels(4), references=labels(10), dev=ASSESSMENT,
                       controls={"en1-shuffle": "en1", "fi1-W4": "fi1"},
                       ceiling_cpu=CEILING_CPU, near_cpu=NEAR_CPU, blind_cpu=BLIND_CPU,
                       perturbed_swaps=[4, 16, 40], near_rule="largest k with at least 3/4 passing",
                       dev_rule="3/4 at the deck-supplied ceiling, 3/4 at k=40, 2/4 deck-withheld",
                       fresh=labels(4), fresh_rule="4+4 fresh; evaluate >=3/4 separately in each "
                       "language. Matched fresh controls are en1-shuffle and fi1-W4. "
                       "Close the run at the global deadline if full budgets cannot be completed."),
           decision=dict(correct_chars_min=MATCH_BAR, cells=CELLS, body_reencrypt=True,
                         equivalence="recovered key legal and exact re-encryption of all nine bodies",
                         nulls="no exact legal decode and no full-candidate letter score above "
                               "the language-specific maximum of ten random-key reference scores",
                         qualification="Do not grade an incomplete budget as a search failure."),
           reference_rule="20 fresh Separator16 practice sheets, one independently drawn legal "
                          "wrong bank/space move per sheet, with true reset and advance reused; "
                          "10 references per language. Freeze each maximum before the dev draws.",
           worker_limit=2)


def verify_freeze():
    protocol = read(OUT / "PROTOCOL.json")
    assert protocol["status"] == "FROZEN"
    for spec in [*protocol["input_pins"], protocol["executable"],
                 *(model["pin"] for model in protocol["model_pins"].values())]:
        verify(spec)


def stage0():
    check_clock()
    record("STAGE0_START", status="RUNNING")
    folder = WORK / "intake"
    folder.mkdir()
    sheets = Sheets("intake", check_clock)
    results = []
    for tag in labels(4):
        check_clock()
        cipher, key, plain, metadata, _ = draw(sheets, tag, "intake")
        assert legal(key) and prefix_lengths(plain) == prefix_lengths(cipher)
        observed, bits = native_decode(folder, tag, cipher, key, lang(tag))
        assert observed == manual_trace(cipher, key)[0] == plain
        replay(cipher, key, observed)
        results.append(dict(tag=tag, chars=sum(map(len, plain)), exact=True,
                            legal_roundtrip=True, model_bits=bits, draw=metadata))
    record("STAGE0", status="PASS", rows=results, characters=sum(r["chars"] for r in results))
    return sheets


def references(fragments):
    check_clock()
    record("REFERENCES_START", status="RUNNING")
    folder = WORK / "references"
    folder.mkdir()
    sheets = Sheets("development", check_clock, fragments)
    rows = []
    for tag in labels(10):
        cipher, key, _, metadata, _ = draw(sheets, tag, "cutoff")
        wrong = random_reference(key, f"cutoff/{tag}/wrong")
        assert wrong != key and legal(wrong)
        text, bits = native_decode(folder, tag, cipher, wrong, lang(tag))
        assert text == manual_trace(cipher, wrong)[0]
        rows.append(dict(tag=tag, draw=metadata, reference_key_sha256=digest(wrong),
                         coverage=sum(a != BLANK for row in text for a in row), model_bits=bits))
    cutoff = {language: max(row["model_bits"] for row in rows if lang(row["tag"]) == language)
              for language in ("en", "fi")}
    record("REFERENCES", status="FROZEN", rows=rows, cutoff_model_bits_total=cutoff)
    return cutoff, sheets.source_factory.known_fragments


def suite(phase, identity, tags, controls, fragments=()):
    sheets = Sheets(phase, check_clock, fragments)
    cases = {}
    for tag in tags:
        cipher, key, plain, metadata, parent = draw(sheets, tag, identity)
        cases[tag] = dict(glyphs=cipher, key=key, plain=plain, draws=metadata, role="plant")
        law = controls.get(tag)
        if not law:
            continue
        if law == "shuffle":
            glyphs, fields = sheets.shuffle(f"co2000-v1/{identity}/{tag}/matched", cipher)
            assert all(Counter(a) == Counter(b) for a, b in zip(cipher, glyphs, strict=True))
        else:
            glyphs, fields = sheets.control(f"co2000-v1/{identity}/{tag}/matched", law, parent)
        assert prefix_lengths(glyphs) == prefix_lengths(cipher)
        assert all(a != b for row in glyphs for a, b in pairwise(row))
        cases[f"{tag}-{law}"] = dict(glyphs=glyphs, key=mode_key(key), draw=fields, role=law, parent=tag)
    return cases, sheets.source_factory.known_fragments


def perturbed(key, k, label):
    shuffled = key["physical"].copy()
    rng = Random(seed(label))
    swaps = [rng.sample(range(N), 2) for _ in range(k)]
    for i, j in swaps:
        shuffled[i], shuffled[j] = shuffled[j], shuffled[i]
    return dict(physical=shuffled, advance=key["advance"])


def packet_key(answer, mode, ident, tag, k):
    if mode == 2:
        return dict(physical=IDENTITY, advance=1)
    if mode == 1:
        return perturbed(answer["key"], k, f"transpositions/{ident}/{tag}")
    return mode_key(answer["key"])


def run_pairs(packets):
    for start in range(0, len(packets), 2):
        check_clock()
        running = []
        try:
            for tag, wire, stdout, stderr in packets[start : start + 2]:
                with wire.open() as s_in, stdout.open("x") as s_out, stderr.open("x") as s_err:
                    proc = Popen([str(EXE), str(model_path(lang(tag)))],
                                 stdin=s_in, stdout=s_out, stderr=s_err)
                running.append((tag, proc, stderr))
            for tag, proc, stderr in running:
                # The native process also checks the same absolute awake deadline.
                result = proc.wait(timeout=max(1, DEADLINE - awake() + 3))
                if result:
                    raise RuntimeError(f"{tag} worker exited {result}: {stderr.read_text()[-2000:]}")
                print(f"{tag} search sealed locally", flush=True)
        finally:
            for _, proc, _ in running:
                if proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=3)
                    except TimeoutExpired:
                        proc.kill()
                        proc.wait()


def unpack(path, advance):
    lines = path.read_text().splitlines()
    header, space_count, *spaces = lines[0].split()
    assert header == "spaces" and int(space_count) == len(spaces)
    header, cpu, proposals, evaluated, accepted, epochs, full, exacts, cap = lines[1].split()
    assert header == "search"
    rows = {}
    for i in (2, 6, 10):
        name, covered, bits = lines[i].split()
        reset, sites, row = [list(map(int, line.split())) for line in lines[i + 1 : i + 4]]
        rows[name] = dict(key=make_key(reset, advance, sites, row),
                          coverage=int(covered), model_bits=float(bits))
    return dict(cpu_s=float(cpu), proposals=int(proposals), evaluated=int(evaluated),
                accepted=int(accepted), epochs=int(epochs), full_scores=int(full),
                full_coverage_evaluations=int(exacts), deadline_cap=(cap == "1"),
                first_space_candidates=list(map(int, spaces)), candidates=rows)


def aligned_keys(key, truth, mode):
    if mode != 2:
        return key
    # Report coordinate agreement after the best reset rotation of the free-deck search.
    q, true = q_from_physical(key), q_from_physical(truth)
    shift = max(range(N), key=lambda k: sum(q[i] == true[(i + k) % N] for i in range(N)))
    return make_key([q[(i - shift) % N] for i in range(N)], truth["advance"],
                    [(site + shift) % N for site in key["sites"]],
                    [(key["row"][(i - shift) % N] + shift) % N for i in range(N)])


def match_count(a, b):
    return sum(x == y for x, y in zip(a, b, strict=True))


def possible_spaces(glyphs, supplied_key):
    """Check the pre-space bank bound independently by the gaps between forced readers."""
    inverse = {g: p for p, g in enumerate(q_from_physical(supplied_key))}
    sweep = [[(inverse[g] - t) % N for t, g in enumerate(row)] for row in glyphs]
    sites = []
    for s in range(N):
        required = {s}
        for row in sweep:
            required.update(row[:row.index(s)] if s in row else row)
        ordered = sorted(required)
        gaps = [b - a for a, b in pairwise([*ordered, ordered[0] + N])]
        if (min(gaps) >= 2 and len(ordered) <= LETTERS <=
                len(ordered) + sum(max(0, (gap - 2) // 2) for gap in gaps)):
            sites.append(s)
    return sites


def metrics(text, candidate, answer, mode):
    truth = answer["key"]
    plain = answer["plain"]
    key = aligned_keys(candidate, truth, mode)
    truth_support = {p for p, q in enumerate(truth["row"]) if p != q}
    found_support = {p for p, q in enumerate(key["row"]) if p != q}
    first_spaces = lambda rows: [next((i for i, a in enumerate(body) if a == SPACE), None) for body in rows]
    return dict(correct_chars=sum(match_count(x, y) for x, y in zip(text, plain, strict=True)),
                deck_sites=match_count(q_from_physical(key), q_from_physical(truth)),
                unnamed_sites=len(set(key["sites"]) & set(truth["sites"])),
                named_sites=match_count(key["sites"], truth["sites"]),
                space_site=(key["sites"][SPACE] == truth["sites"][SPACE]),
                first_space_bodies=match_count(first_spaces(text), first_spaces(plain)),
                support_sites=len(truth_support & found_support),
                moved_arcs=sum(key["row"][p] == truth["row"][p] for p in truth_support))


def evaluate(search, answer, mode, cutoff, language, budget):
    hits = None
    for name, candidate in search["candidates"].items():
        glyphs = answer["glyphs"]
        text, _ = manual_trace(glyphs, candidate["key"])
        coverage = sum(letter != BLANK for row in text for letter in row)
        assert coverage == candidate["coverage"]
        assert abs(score(text, language) - candidate["model_bits"]) < 1e-6
        exact = coverage == CELLS
        if exact:
            replay(glyphs, candidate["key"], text)
        candidate["legal_exact_replay"] = exact
        candidate["plaintext_sha256"] = digest(text)
        if answer["role"] == "plant":
            candidate["agreement"] = metrics(text, candidate["key"], answer, mode)
        if name == "selected" and answer["role"] == "plant":
            hits = candidate["agreement"]["correct_chars"]
    full_key = search["candidates"]["selected"]["legal_exact_replay"]
    assert full_key == bool(search["full_coverage_evaluations"])
    if mode == 0:
        assert sorted(search["first_space_candidates"]) == possible_spaces(answer["glyphs"], answer["key"])
    if mode == 0 and answer["role"] == "plant":
        assert answer["key"]["sites"][SPACE] in search["first_space_candidates"]
    complete = not search["deadline_cap"] and search["cpu_s"] >= budget
    above = search["candidates"]["pure"]["model_bits"] > cutoff
    return dict(search, role=answer["role"], budget_complete=complete, cutoff_model_bits=cutoff,
                control_above_cutoff=above if answer["role"] != "plant" else None,
                control_pass=complete and not full_key and not above if answer["role"] != "plant" else None,
                fixed_deck_impossible=mode == 0 and not search["first_space_candidates"],
                exact_legal_key=full_key, correct_chars=hits,
                read=complete and full_key and hits is not None and hits >= MATCH_BAR)


def trial(ident, cases, mode, budget, cutoff, k=0, stage_start=True):
    check_clock()
    if stage_start:
        record(f"{ident}_START", status="RUNNING", budget_cpu_seconds=budget, cases=list(cases))
    folder = WORK / ident.lower()
    folder.mkdir()
    solver, evaluator = folder / "solver", folder / "evaluator"
    solver.mkdir()
    evaluator.mkdir()
    work, by_tag = [], {}
    # Run plants first. All outputs, including the controls, are sealed before grading.
    ordered = sorted(cases, key=lambda tag: ("-" in tag, tag))
    for tag in ordered:
        case = cases[tag]
        answer = evaluator / f"{tag}.json"
        write(answer, case)
        packet = packet_key(case, mode, ident, tag, k)
        input_file = packet_file(solver, tag, case["glyphs"], packet, budget, mode)
        output, stderr = solver / f"{tag}.out", solver / f"{tag}.log"
        work.append((tag, input_file, output, stderr))
        by_tag[tag] = dict(input=pin(input_file), answer=pin(answer), advance=packet["advance"],
                           seed=search_seed(solver, tag), glyph_sha256=digest(case["glyphs"]))
    # No answer object or path is passed to the worker. Grade from sealed files only.
    run_pairs(work)
    for tag, _, output, stderr in work:
        by_tag[tag].update(output=pin(output), progress=pin(stderr))
    seal = record(f"{ident}_SEAL", status="SEALED_BEFORE_GRADING", cases=by_tag)
    check_clock()
    evaluated = {}
    for tag in ordered:
        files = seal["cases"][tag]
        verify(files["answer"])
        verify(files["output"])
        answer = read(ROOT / files["answer"]["path"])
        search = unpack(ROOT / files["output"]["path"], files["advance"])
        evaluated[tag] = evaluate(search, answer, mode, cutoff[lang(tag)], lang(tag), budget)
        evaluated[tag]["draw"] = answer.get("draws", answer.get("draw"))
    plants = [x for x in evaluated.values() if x["role"] == "plant"]
    controls = [x for x in evaluated.values() if x["role"] != "plant"]
    return dict(rows=evaluated, reads=sum(x["read"] for x in plants),
                control_pass=all(x["control_pass"] for x in controls),
                complete=all(x["budget_complete"] for x in evaluated.values()),
                total_cpu_s=sum(x["cpu_s"] for x in evaluated.values()))


def main():
    check_clock()
    verify_freeze()
    try:
        intake = stage0()
    except Exception as error:
        record("STAGE0", status="FAIL", reason=repr(error))
        raise
    cutoff, fragments = references(intake.source_factory.known_fragments)
    check_clock()
    record("STAGE1_START", status="RUNNING", budget_cpu_seconds=CEILING_CPU,
           cutoff=cutoff, cases=[*ASSESSMENT, "en1-shuffle", "fi1-W4"])
    control_plan = {"en1": "shuffle", "fi1": "W4"}
    dev, fragments = suite("development", "dev", ASSESSMENT, control_plan, fragments)
    ceiling = trial("STAGE1", dev, 0, CEILING_CPU, cutoff, stage_start=False)
    passed = ceiling["reads"] >= 3 and ceiling["control_pass"]
    record("STAGE1", status="PASS" if passed else ("FAIL" if ceiling["complete"] else "INCOMPLETE"),
           **ceiling)
    if not passed:
        record("GATES", status="STOPPED", reached=1, stage2="CLOSED_BY_CEILING",
               stage3="CLOSED_BY_CEILING", eye_runs=0, owner_gate_credit=0)
        return

    check_clock()
    record("STAGE2_START", status="RUNNING", largest_rule="largest among 4/16/40 with at least 3/4 reads",
           budget_cpu_seconds=NEAR_CPU)
    plants = {tag: row for tag, row in dev.items() if row["role"] == "plant"}
    qualifying = []
    for k in (4, 16, 40):
        result = trial(f"STAGE2_K{k}", plants, 1, NEAR_CPU, cutoff, k)
        record(f"STAGE2_K{k}", status="COMPLETE" if result["complete"] else "INCOMPLETE", k=k, **result)
        if result["reads"] >= 3:
            qualifying.append(k)
    largest = max(qualifying, default=None)
    record("STAGE2", status="PASS" if largest == 40 else "FAIL", largest_repaired_k=largest)
    if largest != 40:
        record("GATES", status="STOPPED", reached=2, stage3="CLOSED_BY_BASIN", eye_runs=0,
               owner_gate_credit=0)
        return

    check_clock()
    blind = trial("STAGE3_DEV", plants, 2, BLIND_CPU, cutoff)
    record("STAGE3_DEV", status="PASS" if blind["reads"] >= 2 else "FAIL", **blind)
    if blind["reads"] < 2:
        record("GATES", status="STOPPED", reached=3, fresh="CLOSED_BY_DEVELOPMENT", eye_runs=0,
               owner_gate_credit=0)
        return
    check_clock()
    record("STAGE3_FRESH_START", status="RUNNING", budget_cpu_seconds=BLIND_CPU,
           cases=[*labels(4), "en1-shuffle", "fi1-W4"])
    fresh, _ = suite("pilot", "fresh", labels(4), control_plan, fragments)
    final = trial("STAGE3_FRESH", fresh, 2, BLIND_CPU, cutoff, stage_start=False)
    by_language = {language: sum(row["read"] for tag, row in final["rows"].items() if lang(tag) == language)
                   for language in ("en", "fi")}
    passed = min(by_language.values()) >= 3 and final["control_pass"]
    record("STAGE3_FRESH", status="PASS" if passed else ("FAIL" if final["complete"] else "INCOMPLETE"),
           tracked_known_letters=0, reads_by_language=by_language, **final)
    record("GATES", status="COMPLETED", reached=3, eye_runs=0, tracked_pass=passed,
           owner_gate_credit=0, reason="Synthetic stage only. No Eye run in this task.")


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--freeze"]:
            freeze()
        elif not sys.argv[1:]:
            main()
        else:
            raise SystemExit("Usage: co2000_run.py [--freeze]")
    except (TimeoutError, TimeoutExpired) as error:
        record("TIME_LIMIT", status="INCOMPLETE", reason=str(error))
        raise SystemExit(2)
