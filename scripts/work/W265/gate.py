"""Develop, freeze, solve and reveal the W265 synthetic gate."""

import json
import math
import random
import re
import secrets
import signal
import subprocess
import sys
import unicodedata
from bisect import bisect_right
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from time import perf_counter

import replay
import solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BULK = ROOT / "generated/work_W265"
RESULT = ROOT / "results/work/W265"
NOTE = ROOT / "notes/work/WORK_W265.md"
SOURCES = {
    "EN": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": ROOT / "data/raw/gutenberg_45046_finnish.txt",
}
DEV_SEED = 20261203265
WINDOW_CAP = 8192
SHUFFLE_CAP = 8192
SWAP_STEPS = 16384
PREFIX = 24
MINIMUM_CORRECT = 1007
ARMS = ("plant", "rail_shuffle", "palette_swap")


class ConstructionFailure(Exception):
    pass


def now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def serialize(record):
    return (json.dumps(record, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def digest(data):
    return sha256(data).hexdigest()


def pin(path, data=None):
    data = path.read_bytes() if data is None else data
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": digest(data)}


def write(path, record):
    data = serialize(record)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as file:
        file.write(data)
    path.chmod(0o444)
    return pin(path, data)


def checked(entry):
    path = ROOT / entry["path"]
    data = path.read_bytes()
    if pin(path, data) != entry:
        raise ValueError(f"Hash mismatch for {path}")
    return json.loads(data)


def protocol_hash():
    note = NOTE.read_text(encoding="utf-8")
    protocol = note.split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0]
    return digest(protocol.encode())


def book_sections(language):
    lines = SOURCES[language].read_text(encoding="utf-8-sig").splitlines()
    if language == "EN":
        start, end = lines.index("RUNE I."), lines.index("EPILOGUE")
        heading = re.compile(r"RUNE [IVXL]+\.")
    else:
        start = lines.index("1.")
        end = next(i for i, line in enumerate(lines) if line.startswith("End of Project Gutenberg's"))
        heading = re.compile(r"[1-9][0-9]?\.")
    heads = [i for i in range(start, end) if heading.fullmatch(lines[i])]
    assert len(heads) == 50 and heads[0] == start
    if language == "FI":
        assert [lines[i] for i in heads] == [f"{n}." for n in range(1, 51)]
    normalized = []
    for left, right in zip(heads, heads[1:] + [end]):
        if language == "EN":
            assert lines[left + 1].strip()
            body = [line for line in lines[left + 2:right] if line.strip() != "BOOK II"]
        else:
            title_start = next(i for i in range(left + 1, right) if lines[i].strip())
            title_end = next(i for i in range(title_start + 1, right) if not lines[i].strip())
            body = lines[title_end:right]
        text = unicodedata.normalize("NFC", " ".join(body)).upper()
        normalized.append(re.sub(r"[^A-ZÅÄÖ]+", " ", text).strip())
    return normalized


class Book:
    def __init__(self, language):
        self.language = language
        self.sections = book_sections(language)
        self.ends = tuple(accumulate(map(len, self.sections)))
        self.length = self.ends[-1]
        n = self.length
        self.splits = {"train": (0, n // 2), "develop": (n // 2, 3 * n // 4),
                       "fresh_1": (3 * n // 4, 7 * n // 8), "fresh_2": (7 * n // 8, n)}
        self.sha256 = digest(serialize(self.sections))

    def intervals(self, split):
        start, stop = self.splits[split]
        return [(section, max(start, lo) - lo, min(stop, hi) - lo)
                for section, (lo, hi) in enumerate(zip((0,) + self.ends, self.ends))
                if lo < stop and start < hi]

    def training_sections(self):
        return [self.sections[section][start:stop] for section, start, stop in self.intervals("train")]

    def info(self):
        return {"split_intervals": self.splits, "normalized_chars": self.length,
                "normalized_sha256": self.sha256, "sections": len(self.sections),
                "section_ends": self.ends}


class Windows:
    def __init__(self, book, split):
        self.book = book
        self.intervals = book.intervals(split)
        self.totals = {n: tuple(accumulate(max(0, stop - start - n + 1)
                                          for _, start, stop in self.intervals))
                       for n in solver.LENGTHS}

    def draw(self, length, rng):
        totals = self.totals[length]
        ticket = rng.randrange(totals[-1])
        interval = bisect_right(totals, ticket)
        section, start, _ = self.intervals[interval]
        start += ticket - (totals[interval - 1] if interval else 0)
        stop = start + length
        return (section, start, stop), self.book.sections[section][start:stop]


def overlaps(window, used):
    section, start, stop = window
    return any(s == section and a < stop and start < b for s, a, b in used)


def no_doubles(row):
    return all(a != b for a, b in zip(row, row[1:]))


def draw_plant(windows, used, key_rng, source_rng):
    pair = key_rng.choice(solver.ORDER_PAIRS)
    origins, plaintext, ciphertext, attempts = [], [], [], []
    for length in solver.LENGTHS:
        for attempt in range(1, WINDOW_CAP + 1):
            window, text = windows.draw(length, source_rng)
            if overlaps(window, used) or overlaps(window, origins):
                continue
            row = solver.encode(text, pair)
            if no_doubles(row):
                origins.append(window)
                plaintext.append(text)
                ciphertext.append(row)
                attempts.append(attempt)
                break
        else:
            raise ConstructionFailure(f"Window cap at body {len(origins) + 1}")
    used.extend(origins)
    return {"key": solver.key_orders(pair), "origins": origins, "plaintext": plaintext,
            "ciphertext": ciphertext, "source_proposals": attempts}


def enough_changes(row, shuffled):
    for parity in range(2):
        indices = range(PREFIX + parity, len(row), 2)
        if 4 * sum(row[i] != shuffled[i] for i in indices) < len(indices):
            return False
    return True


def rail_shuffle(row, rng):
    for proposal in range(1, SHUFFLE_CAP + 1):
        shuffled = row.copy()
        for parity in range(2):
            rail = row[PREFIX + parity::2]
            rng.shuffle(rail)
            shuffled[PREFIX + parity::2] = rail
        if no_doubles(shuffled) and enough_changes(row, shuffled):
            return shuffled, proposal
    raise ConstructionFailure("Uniform suffix shuffle cap")


def palette_swap(row, rng):
    shuffled = row.copy()
    indices = [range(PREFIX + parity, len(row), 2) for parity in range(2)]
    moves = 0
    for _ in range(SWAP_STEPS):
        i, j = rng.sample(indices[rng.randrange(2)], 2)
        x, y = shuffled[i], shuffled[j]
        if x == y or (y - i) % 83 >= solver.SIZE or (x - j) % 83 >= solver.SIZE:
            continue
        if any(0 <= k < len(row) and shuffled[k] == swap
               for k, swap in ((i - 1, y), (i + 1, y), (j - 1, x), (j + 1, x))):
            continue
        shuffled[i], shuffled[j] = y, x
        moves += 1
    if not enough_changes(row, shuffled):
        raise ConstructionFailure("Compatible suffix shuffle changed too few sites")
    return shuffled, moves


def draw_control(plant, sampler, rng):
    rows_and_counts = [sampler(row, rng) for row in plant["ciphertext"]]
    rows, counts = map(list, zip(*rows_and_counts))
    changed = replay.control(plant["ciphertext"], rows, compatible=sampler is palette_swap)
    return {"ciphertext": rows, "shuffle_counts": counts, "suffix_changes_by_rail": changed}


def make_cohort(books, seed, development):
    master = random.Random(seed)
    records = []
    for language in solver.LANGUAGES:
        used = []
        for ordinal in (1, 2):
            seeds = [master.getrandbits(128) for _ in range(4)]
            split = "develop" if development else f"fresh_{ordinal}"
            label = {"language": language, "plant_number": ordinal, "split": split}
            windows = Windows(books[language], split)
            try:
                plant = draw_plant(windows, used, random.Random(seeds[0]), random.Random(seeds[1]))
            except ConstructionFailure as error:
                for arm in ARMS:
                    records.append({**label, "arm": arm, "failure": str(error)})
                continue
            records.append({**label, "arm": "plant", **plant})
            for arm, sampler, sampler_seed in zip(ARMS[1:], (rail_shuffle, palette_swap), seeds[2:]):
                try:
                    control = draw_control(plant, sampler, random.Random(sampler_seed))
                except ConstructionFailure as error:
                    control = {"failure": str(error)}
                records.append({**label, "arm": arm, **control})
    for record in records:
        record["id"] = f"{master.getrandbits(80):020x}"
    assert len({record["id"] for record in records}) == 12
    master.shuffle(records)
    return records


def packet(record):
    return {"id": record["id"], "ciphertext": record["ciphertext"]}


def solve(path, model_path):
    start = perf_counter()
    proc = subprocess.run([sys.executable, "-I", "-B", "-S", str(HERE / "solver.py"), str(model_path)],
                          input=path.read_bytes(), capture_output=True)
    wall = perf_counter() - start
    if proc.returncode in (-signal.SIGKILL, -signal.SIGXCPU):
        return {"selection": {"status": "cap", "selected": None, "best": {}}, "wall_seconds": wall}
    if proc.returncode:
        raise RuntimeError(proc.stderr.decode())
    result = json.loads(proc.stdout)
    if result["cpu_seconds"] >= solver.CPU_LIMIT:
        result["selection"] = {"status": "cap", "selected": None, "best": {}}
    return {**result, "wall_seconds": wall}


def verify_best(observed, selection, model):
    for language, best in selection["best"].items():
        replay.verify(observed, best["plaintext"], best["key"])
        assert replay.score(best["plaintext"], model["tables"][language]) == best["score"]
        assert best["margin"] == best["score"] - model["thresholds"][language]


def differences(original, recovered):
    return [[body, i, a, b] for body, (left, right) in enumerate(zip(original, recovered))
            for i, (a, b) in enumerate(zip(left, right)) if a != b]


def preflight(tables):
    compared = 0
    for length in range(22):
        text = solver.ALPHABET[:length]
        for pair in solver.ORDER_PAIRS:
            orders = solver.key_orders(pair)
            observed = replay.emit(text, orders)
            assert observed == solver.encode(text, pair)
            assert replay.inverse(observed, orders) == text
            assert solver.decode(solver.declock(observed), pair) == text
            compared += 1
    long_text = "".join(solver.ALPHABET[(i * i + 13 * i + i // 30) % solver.SIZE] for i in range(136))
    for index, length in enumerate(solver.LENGTHS):
        pair = index * 13, 119 - index * 11
        observed = solver.encode(long_text[:length], pair)
        replay.verify([observed], [long_text[:length]], solver.key_orders(pair))
    tiny = ("A ÄBCDEF", "KLMÅ NOPQR", "ÖSSTUVXYZ HANS", "A BCAA SA ÖJKL M")
    fixed_orders = solver.key_orders((43, 74))
    observed = [replay.emit(body, fixed_orders) for body in tiny]
    grouped = solver.all_scores(tuple(map(solver.declock, observed)), list(tables.values()))
    for i, pair in enumerate(solver.ORDER_PAIRS):
        plaintext = [replay.inverse(body, solver.key_orders(pair)) for body in observed]
        for values, table in zip(grouped, tables.values()):
            assert values[i] == solver.direct_score(plaintext, table)
    return {"tiny_route_comparisons": compared,
            "tiny_scores_compared": len(tiny) * solver.MENU, "tiny_score_totals_compared": 2 * solver.MENU,
            "wrapped_length_replays": len(solver.LENGTHS)}


def develop():
    books = {language: Book(language) for language in solver.LANGUAGES}
    tables = {language: solver.train(book.training_sections()) for language, book in books.items()}
    for language, book in books.items():
        assert tables[language] == replay.trigram_table(book.training_sections())
    mechanics = preflight(tables)
    records = make_cohort(books, DEV_SEED, development=True)
    if failures := [case for case in records if "failure" in case]:
        write(RESULT / "development_failure.json", failures)
        raise ConstructionFailure("Development case failed")
    path = BULK / "development"
    write(path / "answers.json", records)
    provisional_path = path / "provisional_model.json"
    provisional = {"tables": tables, "thresholds": dict.fromkeys(solver.LANGUAGES, 0)}
    write(provisional_path, provisional)
    inputs = {}
    for case in records:
        case_id = case["id"]
        input_path = path / "inputs" / f"{case_id}.json"
        write(input_path, packet(case))
        inputs[case_id] = input_path
    preliminary = {case_id: solve(input_path, provisional_path) for case_id, input_path in inputs.items()}
    assert all(result["selection"]["status"] != "cap" for result in preliminary.values())
    thresholds, calibration = {}, {}
    for language in solver.LANGUAGES:
        positive = [solver.direct_score(case["plaintext"], tables[language])
                    for case in records if case["language"] == language and case["arm"] == "plant"]
        negative = [preliminary[case["id"]]["selection"]["best"][language]["score"]
                    for case in records if case["arm"] != "plant"
                    and preliminary[case["id"]]["selection"]["best"]]
        assert len(positive) == 2 and len(negative) == 4
        high_null, low_plant = max(negative), min(positive)
        threshold = (low_plant + high_null) // 2
        assert high_null < threshold <= low_plant
        thresholds[language] = threshold
        calibration[language] = {"true_key_scores": positive, "null_best_scores": negative,
                                 "lowest_true_key": low_plant, "highest_null": high_null}
    model_path = BULK / "scoring.json"
    model = {"tables": tables, "thresholds": thresholds}
    model_pin = write(model_path, model)
    development = []
    for case in records:
        case_id = case["id"]
        result = solve(inputs[case_id], model_path)
        selection = result["selection"]
        assert selection["status"] != "cap" and selection["menu"] == solver.MENU
        verify_best(case["ciphertext"], selection, model)
        if case["arm"] == "plant":
            replay.verify(case["ciphertext"], case["plaintext"], case["key"])
            assert selection["selected"] is not None
            best = selection["best"][selection["selected"]]
            assert best["plaintext"] == case["plaintext"]
        else:
            assert selection["selected"] is None
        write(path / "selections" / f"{case_id}.json", selection)
        development.append({**case_summary(case), **selection_summary(selection),
                            "cpu_seconds": result["cpu_seconds"], "wall_seconds": result["wall_seconds"]})
    write(RESULT / "development.json", {"utc": now(), "seed": DEV_SEED, "mechanics": mechanics,
                                       "calibration": calibration, "cases": development})
    freeze = {
        "utc": now(), "protocol_sha256": protocol_hash(), "score_model": model_pin,
        "thresholds": thresholds, "source_definitions": {lang: book.info() for lang, book in books.items()},
        "files": [pin(path) for path in (HERE / "solver.py", HERE / "replay.py", HERE / "gate.py", *SOURCES.values())],
        "python": sys.version.split()[0], "lengths": solver.LENGTHS, "alphabet": solver.ALPHABET,
        "modulus": solver.MODULUS, "menu": solver.MENU, "score_scale": solver.SCALE,
        "trigrams": solver.TRIGRAMS, "cpu_limit_seconds": solver.CPU_LIMIT,
        "fresh_draws": [f"{language}:{split}" for language in solver.LANGUAGES for split in ("fresh_1", "fresh_2")],
        "arms": ARMS, "prefix": PREFIX, "window_cap": WINDOW_CAP, "shuffle_cap": SHUFFLE_CAP,
        "palette_swap_steps": SWAP_STEPS, "minimum_correct": MINIMUM_CORRECT,
        "solver_command": "python3 -I -B -S scripts/work/W265/solver.py generated/work_W265/scoring.json < packet.json",
    }
    write(RESULT / "freeze.json", freeze)
    print(json.dumps({"utc": freeze["utc"], "thresholds": thresholds, "mechanics": mechanics}), flush=True)


def case_summary(case):
    return {key: value for key, value in case.items() if key not in ("ciphertext", "plaintext")}


def selection_summary(selection):
    return {**selection, "best": {lang: {key: value for key, value in best.items() if key != "plaintext"}
                                 for lang, best in selection["best"].items()}}


def check_freeze():
    freeze = json.loads((RESULT / "freeze.json").read_bytes())
    assert protocol_hash() == freeze["protocol_sha256"]
    for entry in freeze["files"]:
        assert pin(ROOT / entry["path"]) == entry
    model = checked(freeze["score_model"])
    assert model["thresholds"] == freeze["thresholds"]
    books = {language: Book(language) for language in solver.LANGUAGES}
    assert serialize({language: book.info() for language, book in books.items()}) == serialize(freeze["source_definitions"])
    return freeze, model, books


def audit_sources(cases, books):
    used = {language: [] for language in solver.LANGUAGES}
    for case in cases:
        if case["arm"] != "plant" or "failure" in case:
            continue
        language = case["language"]
        book = books[language]
        split_lo, split_hi = book.splits[case["split"]]
        for text, origin, n in zip(case["plaintext"], case["origins"], solver.LENGTHS):
            section, a, b = origin
            base = book.ends[section - 1] if section else 0
            assert not overlaps(origin, used[language])
            assert split_lo <= base + a < base + b <= split_hi
            assert 0 <= a < b <= len(book.sections[section]) and b - a == n
            assert text == book.sections[section][a:b]
            used[language].append(origin)
    return {language: len(origins) for language, origins in used.items()}


def grade(cases, results, review, model, books):
    report = []
    expected_plants = {(case["language"], case["plant_number"]): case
                       for case in cases if case["arm"] == "plant"}
    source_counts = audit_sources(cases, books)
    for case in cases:
        case_id = case["id"]
        observed = case.get("ciphertext")
        result = results[case_id]
        selection = result["selection"]
        candidate = selection["selected"]
        entry = {**case_summary(case), **selection_summary(selection),
                 "cpu_seconds": result.get("cpu_seconds"), "wall_seconds": result.get("wall_seconds"),
                 "review": review[case_id]}
        if observed is not None:
            verify_best(observed, selection, model)
        if case["arm"] == "plant":
            if observed is not None:
                replay.verify(observed, case["plaintext"], case["key"])
                assert all(no_doubles(row) for row in observed)
            if candidate:
                residuals = differences(case["plaintext"], selection["best"][candidate]["plaintext"])
                entry["residual_differences"] = residuals
                entry["correct"] = sum(solver.LENGTHS) - len(residuals)
                entry["exact_reencryption"] = True
                entry["certified_equivalent"] = True
                entry["qualified"] = entry["correct"] >= MINIMUM_CORRECT and (
                    not residuals or selection["distinct_plaintexts"] > 1)
            else:
                entry.update({"correct": 0, "qualified": False})
        else:
            if observed is not None:
                source = expected_plants[case["language"], case["plant_number"]]["ciphertext"]
                changes = replay.control(source, observed, case["arm"] == "palette_swap")
                assert changes == case["suffix_changes_by_rail"]
            entry["clean"] = observed is not None and selection["status"] != "cap" and all(
                not item["readable"] for item in review[case_id].values())
        report.append(entry)
    qualified = sum(entry.get("qualified", False) for entry in report)
    clean = sum(entry.get("clean", False) for entry in report)
    return {"utc": now(), "qualified_plants": qualified, "clean_nulls": clean,
            "gate": "passed" if qualified >= 3 and clean == 8 else "failed", "cases": report,
            "source_windows_by_language": source_counts}


def checked_review(results):
    review_path = BULK / "fresh" / "review.json"
    review = json.loads(review_path.read_bytes())
    assert set(review) == set(results)
    for case_id, assessments in review.items():
        candidates = results[case_id]["selection"]["best"]
        assert set(assessments) == set(candidates)
        for language, assessment in assessments.items():
            text = candidates[language]["plaintext"]
            assert assessment["body_count"] == len(text)
            assert assessment["text_sha256"] == digest(serialize(text))
            assert type(assessment["readable"]) is bool and assessment["observations"]
    return review


def fresh():
    freeze, model, books = check_freeze()
    path = BULK / "fresh"
    if path.exists():
        raise FileExistsError(path)
    master = secrets.randbits(256)
    cases = make_cohort(books, master, development=False)
    answers = {"master_seed": master, "cases": cases}
    inputs = {}
    for case in cases:
        if "failure" not in case:
            inputs[case["id"]] = write(path / "inputs" / f"{case['id']}.json", packet(case))
    release = {"utc": now(), "freeze": pin(RESULT / "freeze.json"), "inputs": inputs,
               "answers_sha256": digest(serialize(answers)), "seed_sha256": digest(str(master).encode())}
    write(RESULT / "release.json", release)
    results, selections = {}, {}
    for case in cases:
        case_id = case["id"]
        if case_id in inputs:
            result = solve(ROOT / inputs[case_id]["path"], ROOT / freeze["score_model"]["path"])
        else:
            result = {"selection": {"status": "construction_failed", "best": {}, "selected": None}}
        info = write(path / "selections" / f"{case_id}.json", result["selection"])
        selections[case_id] = {"artifact": info, "cpu_seconds": result.get("cpu_seconds"),
                               "wall_seconds": result.get("wall_seconds")}
        results[case_id] = result
    write(RESULT / "selection_seal.json", {"utc": now(), "selections": selections})
    print("Sealed 12 anonymous outputs. Read each candidate and supply review.json, then enter grade.", flush=True)
    for command in sys.stdin:
        if command.strip() != "grade":
            continue
        try:
            review = checked_review(results)
        except (AssertionError, KeyError, OSError, ValueError) as error:
            print(f"Review is incomplete or invalid: {error}", flush=True)
            continue
        write(RESULT / "readability_seal.json", {"utc": now(), "review": review})
        assert digest(serialize(answers)) == release["answers_sha256"]
        answer_pin = write(path / "answers.json", answers)
        report = grade(cases, results, review, model, books)
        report.update({"answers": answer_pin, "master_seed": master})
        write(RESULT / "receipt.json", report)
        print(json.dumps({key: report[key] for key in ("utc", "qualified_plants", "clean_nulls", "gate")}), flush=True)
        return
    raise RuntimeError("Answer reveal requires the sealed readability review")


def reproduce():
    _, model, books = check_freeze()
    report = json.loads((RESULT / "receipt.json").read_bytes())
    release = json.loads((RESULT / "release.json").read_bytes())
    seal = json.loads((RESULT / "selection_seal.json").read_bytes())
    review = json.loads((RESULT / "readability_seal.json").read_bytes())["review"]
    cases = make_cohort(books, report["master_seed"], development=False)
    answers = {"master_seed": report["master_seed"], "cases": cases}
    assert digest(serialize(answers)) == release["answers_sha256"] == report["answers"]["sha256"]
    assert digest(str(report["master_seed"]).encode()) == release["seed_sha256"]
    results = {}
    for case in cases:
        case_id = case["id"]
        info = seal["selections"][case_id]
        observed = checked(info["artifact"])
        if "ciphertext" in case:
            assert serialize(packet(case)) == serialize(checked(release["inputs"][case_id]))
            if observed["status"] != "cap":
                reconstructed = solver.fit(packet(case), model)
                assert serialize(reconstructed) == serialize(observed)
        results[case_id] = {"selection": observed, "cpu_seconds": info["cpu_seconds"],
                            "wall_seconds": info["wall_seconds"]}
    audit = grade(cases, results, review, model, books)
    assert serialize(audit["cases"]) == serialize(report["cases"])
    print(json.dumps({"utc": now(), "reproduced": len(cases), "gate": audit["gate"]}))


if __name__ == "__main__":
    {"develop": develop, "fresh": fresh, "reproduce": reproduce}[sys.argv[1]]()
