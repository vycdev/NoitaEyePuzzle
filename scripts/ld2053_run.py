"""Run the synthetic Separator deck basin and verify the selected reads."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import re
import subprocess
from time import CLOCK_UPTIME_RAW, clock_gettime, sleep

import numpy as np

from cd1917_intake import encode as independent_encrypt
from cz1759_sources import normalize
from el1774_model import universal_no_double
from fm1577_common import decrypt, encrypt
from ls1748_data import encode
from os2049_practice import Practice, digest, geometry, inverse, mask_cells, shuffled
from pl1988_model import Sheets
from sz1996_practice import GEOMETRY, book_specs
from ws1993_cases import separator_key

OUT = Path("results/deckbasin_2053_20261129")
WORK = OUT / "generated"
BUILD = WORK / "build"
READER = BUILD / "ld2053-v1"
ORDER = BUILD / "os2049-native"
ARCHIVE = Path("/Users/vycdev/code/NoitaEyePuzzle-lane3/results/cipheronly_2000_20261128/generated")
SOURCES = ARCHIVE.parents[2] / "generated/eyelike_1774/sources"
CO2000 = Path("results/cipheronly_2000_20261128/PROTOCOL.json")
OS2049 = Path("results/orderscan_2049_20261128/FREEZE.json")
START = json.loads((OUT / "START.json").read_text())
DEADLINE = START["awake"] + START["limit_awake_s"] - 90
STAGE0_DEADLINE = min(DEADLINE, START["awake"] + 1800)
N, SPACE, CELLS, FIRST_PASS = 83, 26, 1027, 1007
IDENTITY = list(range(N))
SIZES = (4, 8, 16)
LANGS = ("en", "fi")
STARTS = ("k4", "k16", "k48", "learned", "random")
PILOT_CPU, FRESH_CPU = 300, 1200
DEV_BOOKS = {"en": "en0", "fi": "fi0"}
FRESH_BOOKS = {"en": (5186, Path("data/reference_texts/kalevala_english_pg5186.txt")),
               "fi": (7000, Path("data/reference_texts/kalevala_finnish_pg7000.txt"))}
GUARD_S = 0.25


def read(path):
    return json.loads(path.read_text())


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = WORK / "tmp" / (path.name + ".tmp")
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_text(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
    tmp.replace(path)


def pin(path):
    data = path.read_bytes()
    return {"path": str(path), "bytes": len(data), "sha256": sha256(data).hexdigest()}


def now():
    return clock_gettime(CLOCK_UPTIME_RAW)


def checkpoint(stage, event, **fields):
    row = dict(stage=stage, event=event, utc=datetime.now(timezone.utc).isoformat(),
               awake_s=round(now() - START["awake"], 3), **fields)
    with (OUT / "CLOCK.jsonl").open("a") as stream:
        print(json.dumps(row, sort_keys=True), file=stream)
    print(json.dumps(row, sort_keys=True), flush=True)


def check(stop=DEADLINE):
    if now() >= stop:
        raise TimeoutError("measured awake deadline")


def seed(label):
    return int.from_bytes(sha256(f"ld2053-v1/{label}".encode()).digest()[:8], "big")


def git(*args):
    return subprocess.check_output(["git", *args], text=True, timeout=45).strip()


def lm(language):
    return ARCHIVE / f"{language}.lm"


def build():
    BUILD.mkdir(parents=True, exist_ok=True)
    for src, target in [("ld2053_v1.cpp", READER), ("os2049_native.cpp", ORDER)]:
        subprocess.run(["clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror",
                        f"scripts/{src}", "-o", str(target)], check=True, timeout=45)


def wire(mode, bodies, reset, size, random_seed, budget=0, key=None, deadline=DEADLINE):
    lines = [[mode, size, random_seed, budget, deadline], reset]
    lines.extend([len(body), *body] for body in bodies)
    if key:
        lines.extend([key["readers"], key["row"]])
    return "".join(" ".join(map(str, line)) + "\n" for line in lines)


def split(flat, bodies):
    result = []
    at = 0
    for body in bodies:
        result.append(flat[at:at + len(body)])
        at += len(body)
    assert at == len(flat)
    return result


def candidate(lines, bodies):
    label, count, bits = lines[0].split()
    reset, readers, row, text = [list(map(int, line.split())) for line in lines[1:5]]
    return dict(label=label, coverage=int(count), bits=float(bits), reset=reset,
                readers=readers, row=row, text=split(text, bodies))


def parse_search(path, bodies):
    lines = path.read_text().splitlines()
    tag, cpu, decks, sweeps, inner, capped = lines[0].split()
    assert tag == "search" and len(lines) == 11
    return dict(cpu_s=float(cpu), deck_proposals=int(decks), sweeps=int(sweeps),
                reader_proposals=int(inner), awake_cap=capped == "1",
                selected=candidate(lines[1:6], bodies), ranked=candidate(lines[6:11], bodies))


def legal(key, size):
    q, readers, row = (key[field] for field in ("reset", "readers", "row"))
    return (sorted(q) == sorted(row) == IDENTITY and len(readers) == SPACE + 1
            and all(0 <= p < N for p in readers)
            and len(set(readers)) == len(readers)
            and all((p + 1) % N not in readers for p in readers)
            and sum(i != p for i, p in enumerate(row)) == size
            and universal_no_double(row, SPACE, readers))


def physical_read(glyphs, key, size):
    assert legal(key, size)
    by_site = {p: i for i, p in enumerate(key["readers"])}
    result = []
    for body in glyphs:
        deck = key["reset"].copy()
        letters = []
        for g in body:
            letter = by_site.get(deck.index(g), SPACE + 1)
            letters.append(letter)
            deck = deck[1:] + deck[:1]
            if letter == SPACE:
                deck = [deck[p] for p in key["row"]]
        result.append(letters)
    return result


def verify(glyphs, key, size):
    assert physical_read(glyphs, key, size) == key["text"]
    count = sum(letter <= SPACE for body in key["text"] for letter in body)
    assert count == key["coverage"]
    if count != sum(map(len, glyphs)):
        return False
    rows = [IDENTITY] * SPACE + [key["row"]]
    replay = independent_encrypt(key["readers"], key["reset"], rows, key["text"])
    assert replay == glyphs
    assert decrypt(glyphs, key["reset"], rows, key["readers"]) == key["text"]
    return True


def fixed_model_bits(text, language):
    model = np.fromfile(lm(language), dtype="<f4", count=28**3 * 27).reshape(-1, 27)
    score = 0.0
    for body in text:
        context = 28**3 - 1
        for letter in body:
            if letter == SPACE + 1:
                score -= np.log2(27)
                context = 28**3 - 1
            else:
                score += float(model[context, letter])
                context = (context * 28 + letter) % 28**3
    return float(score)


def objective(row):
    # Equivalent to a seven-bit erasure penalty after subtracting the cell-count constant.
    return row["bits"] - 7 * (CELLS - row["coverage"])


def compare_text(left, right):
    return sum(a == b for x, y in zip(left, right, strict=True)
               for a, b in zip(x, y, strict=True))


def transpositions(deck, label, k):
    rng = Random(seed(label))
    other = deck.copy()
    swaps = []
    for _ in range(k):
        a, b = rng.sample(range(N), 2)
        other[a], other[b] = other[b], other[a]
        swaps.append([a, b])
    return other, swaps


def distance(deck, truth):
    map_to_truth = inverse(truth)
    positions = [map_to_truth[g] for g in deck]
    seen = set()
    cycles = 0
    for i in range(N):
        if i in seen:
            continue
        cycles += 1
        while i not in seen:
            seen.add(i)
            i = positions[i]
    return N - cycles


def deck_metrics(deck, truth):
    succ = {g: truth[(i + 1) % N] for i, g in enumerate(truth)}
    agreements = [sum(truth[(i + shift) % N] == g for i, g in enumerate(deck))
                  for shift in range(N)]
    shift = max(range(N), key=agreements.__getitem__)
    return dict(raw_positions=agreements[0], rotation_aligned_positions=agreements[shift],
                grading_rotation=shift, directed_neighbours=sum(
                    succ[g] == deck[(i + 1) % N] for i, g in enumerate(deck)),
                raw_transposition_distance=distance(deck, truth))


def local_read(payload, language, binary=READER, timeout=15):
    return subprocess.run([str(binary), str(lm(language))], input=payload, text=True,
                          capture_output=True, timeout=timeout, check=True).stdout


def toy(label, size):
    check(STAGE0_DEADLINE)
    rng = Random(seed(label))
    for i in range(100):
        reset, rows, readings = separator_key(seed(f"{label}/bank"), seed(f"{label}/{i}"), size)
        if universal_no_double(rows[SPACE], SPACE, readings):
            break
    else:
        raise RuntimeError("toy draw cap")
    text = [[rng.randrange(SPACE + 1) for _ in range(10 + j)] for j in range(9)]
    for body in text:
        body[2] = SPACE
    glyphs = encrypt(text, reset, rows, readings)
    assert all(a != b for body in glyphs for a, b in zip(body, body[1:]))
    key = dict(reset=reset, readers=readings, row=rows[SPACE])
    payload = wire("decode", glyphs, reset, size, seed(label), key=key)
    out = local_read(payload, "en")
    result = candidate(out.splitlines(), glyphs)
    assert result["text"] == text and verify(glyphs, result, size)
    assert abs(result["bits"] - fixed_model_bits(text, "en")) < 1e-7
    (WORK / "archive" / f"{label}.in").write_text(payload)
    return dict(label=label, size=size, chars=sum(map(len, text)), replay=True)


def archive_check():
    report = read(CO2000)
    for language in LANGS:
        declared = report["model_pins"][language]["pin"]
        model = pin(lm(language))
        assert all(model[field] == declared[field] for field in ("bytes", "sha256"))
    answer_file = ARCHIVE / "stage1/evaluator/en2.json"
    archived_read = ARCHIVE / "stage1/solver/en2.out"
    rebuilt = WORK / "archive/en2.out"
    archive_key = read(answer_file)

    def extract(path):
        lines = path.read_text().splitlines()
        assert lines[2].startswith("selected 1027 ")
        reset, readers, row = [list(map(int, line.split())) for line in lines[3:6]]
        glyphs = archive_key["glyphs"]
        key = dict(reset=reset, readers=readers, row=row, coverage=CELLS)
        key["text"] = physical_read(glyphs, key, 16)
        key["bits"] = float(lines[2].split()[2])
        assert verify(glyphs, key, 16)
        assert abs(key["bits"] - fixed_model_bits(key["text"], "en")) < 1e-7
        return key, float(lines[1].split()[1])

    archived, _ = extract(archived_read)
    # The archived winner was selected in the earlier glyph-only run. Replay it with the
    # rebuilt reader even if a CPU-timed re-search takes a different stochastic path.
    adv = archive_key["key"]["advance"]
    physical = [archived["reset"][i * pow(adv, -1, N) % N] for i in range(N)]
    fields = [[-1, adv, 0, 0, DEADLINE], physical]
    fields.extend([len(body), *body] for body in archive_key["glyphs"])
    fields.extend([archived["readers"], archived["row"]])
    payload = "".join(" ".join(map(str, row)) + "\n" for row in fields)
    out = local_read(payload, "en", BUILD / "co2000-v1").splitlines()
    decoded = split(list(map(int, out[1].split())), archive_key["glyphs"])
    assert decoded == archived["text"] == archive_key["plain"]
    assert out[0].startswith("decode 1027 ")
    (WORK / "archive/en2-replay.in").write_text(payload)
    extension = None
    if rebuilt.is_file() and len(rebuilt.read_text().splitlines()) == 14:
        headers = rebuilt.read_text().splitlines()
        extension = dict(cpu_s=float(headers[1].split()[1]),
                         coverage=int(headers[2].split()[1]), exact_replay=False,
                         characters_correct=None)
        if headers[2].startswith("selected 1027 "):
            rerun, _ = extract(rebuilt)
            extension.update(exact_replay=True,
                             characters_correct=compare_text(rerun["text"], decoded))
    return (dict(archive=pin(archived_read), rebuilt=pin(BUILD / "co2000-v1"),
                 replay_characters=CELLS, exact_replay=True, independent_search=extension),
            archive_key, archived)


def rank_check(archive, warm):
    glyphs = archive["glyphs"]
    bank = {name: warm[name] for name in ("readers", "row")}
    groups = []
    for k in (1, 8):
        pairs = []
        for i in range(10):
            check(STAGE0_DEADLINE)
            draws = []
            for arm in ("a", "b"):
                label = f"rank/k{k}/{i}/{arm}"
                deck, swaps = transpositions(warm["reset"], label, k)
                run_seed = seed(f"rank/k{k}/{i}")
                payload = wire("rank", glyphs, deck, 16, run_seed, key=bank)
                tag, proxy, full, proxy_cov, full_cov = local_read(payload, "en").split()
                assert tag == "rank"
                draws.append(dict(swaps=swaps, distance=distance(deck, warm["reset"]),
                                  proxy=float(proxy), full=float(full),
                                  proxy_coverage=int(proxy_cov), full_coverage=int(full_cov)))
            a, b = draws
            sign = lambda x: (x > 0) - (x < 0)
            concordant = sign(a["proxy"] - b["proxy"]) == sign(a["full"] - b["full"])
            pairs.append(dict(arms=draws, concordant=concordant))
        groups.append(dict(k=k, concordant=sum(pair["concordant"] for pair in pairs), pairs=pairs))
    return groups


def stage0():
    check(STAGE0_DEADLINE)
    replay, archive, warm = archive_check()
    labels = [("toy-m4", 4), ("toy-m16", 16)]
    toys = [toy(label, size) for label, size in labels]
    rank = rank_check(archive, warm)
    start = WORK / "archive/true-start.out"
    check(STAGE0_DEADLINE)
    search = parse_search(start, archive["glyphs"])
    winner = search.pop("selected")
    ranked = search.pop("ranked")
    replayed = verify(archive["glyphs"], winner, 16)
    assert verify(archive["glyphs"], ranked, 16) == (ranked["coverage"] == CELLS)
    correct = compare_text(archive["plain"], winner["text"])
    true_start = dict(**search, coverage=winner["coverage"], exact_replay=replayed,
                      correct=correct, deck=deck_metrics(winner["reset"], warm["reset"]))
    passed = replayed and correct == CELLS and all(row["concordant"] >= 9 for row in rank)
    report = dict(passed=passed, archive_replay=replay, toys=toys, rank=rank,
                  true_start=true_start, frozen_build=pin(READER))
    save(OUT / "STAGE0.json", report)
    checkpoint(0, "finished", pass_gate=passed, true_start=correct,
               rank=[group["concordant"] for group in rank], exact_replay=replayed)


def public_book(path):
    raw = path.read_text(encoding="utf-8-sig")
    _, body, _ = re.split(r"^\*\*\*[ \t]*(?:START|END) OF [^\n]+\*\*\*[ \t]*$",
                         raw, maxsplit=2, flags=re.M)
    normalized = normalize(body)
    corpus = encode(normalized, SPACE + 1)
    return list(corpus[len(corpus) // 4:3 * len(corpus) // 4]), sha256(normalized.encode()).hexdigest()


class Draws(Practice):
    def __init__(self, phase):
        self.check = check
        self.frame = geometry()["frame"]
        self.source = Sheets(self.frame, ())
        self.books = {}
        self.pins = {}
        for language in LANGS:
            if phase == "pilot":
                spec = book_specs()[DEV_BOOKS[language]]
                book = spec["id"]
                path = SOURCES / f"pg{book}.txt"
                raw = pin(path)
                assert all(raw[field] == spec["raw"][field] for field in ("bytes", "sha256"))
            else:
                book, path = FRESH_BOOKS[language]
                raw = pin(path)
            corpus, normalized = public_book(path)
            if phase == "pilot":
                assert normalized == spec["normalized_sha256"]
            self.books[language] = corpus
            self.pins[language] = dict(book=book, raw=raw, normalized_sha256=normalized)


def fit_order(glyphs):
    check()
    freeze = read(OS2049)
    kept, _ = mask_cells()
    assert digest(kept) == freeze["mask_sha256"]
    cfg = freeze["config"]
    events = [(glyphs[i][t], t) for i, t in kept]
    args = [str(ORDER), "fit", cfg["objective"], str(cfg["depth"]), str(cfg["per_start"]),
            str(cfg["cpu_budget_s"]), str(2**63 - 1), str(freeze["optimizer_seed"])]
    payload = f"{len(events)}\n" + "".join(f"{g} {t}\n" for g, t in events)
    proc = subprocess.run(args, input=payload, text=True, capture_output=True, check=True,
                          timeout=min(30, max(1, DEADLINE - now())))
    header, positions = proc.stdout.splitlines()
    value, proposals, starts, cpu = header.split()
    positions = list(map(int, positions.split()))
    assert positions[0] == 0 and sorted(positions) == IDENTITY
    counts = [0] * N
    for g, t in events:
        if t < cfg["depth"]:
            counts[(positions[g] - t) % N] += 1
    assert cfg["objective"] == "pair"
    assert int(value) == sum(n * (n - 1) // 2 for n in counts)
    assert float(cpu) <= cfg["cpu_budget_s"] + .05
    return inverse(positions), dict(score=int(value), cpu_s=float(cpu), proposals=int(proposals),
                                    restarts=int(starts), mask_events=len(events))


def prepare_case(phase, sheet, width, arm, cpu, answers):
    raw = f"{sheet['label']}--{arm}".replace("/", "-")
    slot = WORK / phase
    glyphs = sheet["glyphs"]
    if arm == "learned":
        deck, fit = fit_order(glyphs)
        aux = {"order_fit": fit}
    elif arm == "random":
        deck = Random(seed(raw)).sample(IDENTITY, N)
        aux = {}
    else:
        deck, swaps = transpositions(sheet["reset"], raw, int(arm[1:]))
        aux = {"swaps": swaps}
    packet = slot / "solver" / f"{raw}.in"
    packet.parent.mkdir(parents=True, exist_ok=True)
    packet.write_text(wire("search", glyphs, deck, width, seed(f"run/{raw}"), cpu))
    return dict(id=raw, packet=pin(packet), answer=answers, phase=phase, language=sheet["language"],
                size=width, arm=arm, role=sheet["arm"], budget_cpu_s=cpu,
                glyph_sha256=digest(glyphs), **aux)


def protect_answer(phase, sheet):
    label = sheet["label"].replace("/", "-")
    path = WORK / phase / "evaluator" / f"{label}.json"
    save(path, sheet)
    return pin(path)


def time_batch(rows):
    # Only native processes are workers. The controller sleeps between status checks.
    active = []
    todo = iter(rows)
    exhausted = False
    output = []
    try:
        while not exhausted or active:
            while len(active) < 2 and not exhausted:
                row = next(todo, None) if now() < DEADLINE else None
                if row is None:
                    exhausted = True
                    break
                stem = Path(row["packet"]["path"]).with_suffix("")
                out = stem.with_suffix(".out")
                log = stem.with_suffix(".log")
                with Path(row["packet"]["path"]).open() as stdin, out.open("w") as stdout, log.open("w") as stderr:
                    proc = subprocess.Popen([str(READER), str(lm(row["language"]))],
                                            stdin=stdin, stdout=stdout, stderr=stderr)
                active.append((proc, row, out, log))
            for item in active[:]:
                proc, row, out, log = item
                status = proc.poll()
                if status is not None:
                    active.remove(item)
                    record = dict(id=row["id"], returncode=status, output=pin(out), log=pin(log))
                    output.append(record)
                    receipt = OUT / f"{row['phase'].upper()}_RUNS.jsonl"
                    with receipt.open("a") as stream:
                        print(json.dumps(record, sort_keys=True), file=stream)
                    checkpoint(row["phase"], "run_finished", id=row["id"], returncode=status)
            if active:
                sleep(GUARD_S)
    finally:
        for proc, *_ in active:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
    return output


def grade(entries, seals):
    common = {r["id"]: r for r in seals}
    results = []
    for row in entries:
        seal = common.get(row["id"])
        basic = {name: row[name] for name in ("id", "role", "language", "size", "arm", "budget_cpu_s")}
        if seal is None or seal["returncode"] != 0:
            results.append(dict(**basic, status="NOT_STARTED" if seal is None else "PROCESS_ERROR"))
            continue
        answer_file = Path(row["answer"]["path"])
        assert pin(answer_file) == row["answer"]
        answer = read(answer_file)
        assert digest(answer["glyphs"]) == row["glyph_sha256"]
        answer_key = answer if row["role"] == "plant" else {}
        wire_lines = Path(row["packet"]["path"]).read_text().splitlines()
        start = list(map(int, wire_lines[1].split()))
        out = Path(seal["output"]["path"])
        assert pin(out) == seal["output"]
        tested = parse_search(out, answer["glyphs"])
        selected, ranked = tested.pop("selected"), tested.pop("ranked")
        verified = verify(answer["glyphs"], selected, row["size"])
        assert verify(answer["glyphs"], ranked, row["size"]) == (ranked["coverage"] == CELLS)
        for candidate_key in (selected, ranked):
            assert abs(fixed_model_bits(candidate_key["text"], row["language"]) - candidate_key["bits"]) < 1e-7
        complete = not tested["awake_cap"] and tested["cpu_s"] >= row["budget_cpu_s"] - .05
        metrics = dict(start=deck_metrics(start, answer_key["reset"]),
                       final=deck_metrics(selected["reset"], answer_key["reset"]),
                       correct=compare_text(answer_key["text"], selected["text"])) if answer_key else {}
        results.append(dict(**basic, **tested, **metrics,
                            status="COMPLETE" if complete else "AWAKE_CAP",
                            exact_replay=verified, selected_coverage=selected["coverage"],
                            selected_model_bits=selected["bits"], ranked_coverage=ranked["coverage"],
                            ranked_language_bits=objective(ranked), selected_anchor=selected["readers"][SPACE],
                            passes=bool(complete and verified and metrics.get("correct", 0) >= FIRST_PASS)))
    return results


def pilot_setup():
    check()
    checkpoint(1, "starting")
    draws = Draws("pilot")
    entries = []
    order_cpu = 0
    for size in SIZES:
        for language in LANGS:
            for i in (1, 2):
                tag = f"pilot-m{size}-{language}{i}"
                sheet = draws.plant(tag, language, size)
                seal = protect_answer("pilot", sheet)
                for arm in STARTS:
                    row = prepare_case("pilot", sheet, size, arm, PILOT_CPU, seal)
                    entries.append(row)
                    order_cpu += row.get("order_fit", {}).get("cpu_s", 0)
    save(OUT / "PILOT_INPUTS.json", dict(entries=entries, books=draws.pins, order_cpu_s=order_cpu))


def finish_gate(entries, runs, controls, control_runs, cutoff):
    plants = grade(entries, runs)
    nulls = grade(controls, control_runs)
    for row in nulls:
        if "ranked_language_bits" in row:
            row["cutoff_bits"] = cutoff["language_bits"][row["language"]]
            row["above_cutoff"] = row["ranked_language_bits"] > row["cutoff_bits"]
    clean = (len(nulls) == 4 and all(r["status"] == "COMPLETE" and
                                    not r["exact_replay"] and not r["above_cutoff"] for r in nulls))
    counts = {m: {a: dict(qualified=sum(r["passes"] for r in plants
                                         if r["size"] == m and r["arm"] == a and "passes" in r),
                          completed=sum(r["status"] == "COMPLETE" for r in plants
                                        if r["size"] == m and r["arm"] == a))
                  for a in STARTS} for m in SIZES}
    passing = [m for m in (4, 8) if counts[m]["k16"]["qualified"] >= 3
               and counts[m]["k16"]["completed"] == 4]
    chosen = min(passing, default=None) if clean else None
    summary = dict(gate_b=chosen is not None, passing_size=chosen, controls_clean=clean,
                   nulls_width=cutoff.get("size"),
                   plants=plants, controls=nulls, counts=counts,
                   total_native_cpu_s=sum(r.get("cpu_s", 0) for r in plants + nulls))
    save(OUT / "STAGE1.json", summary)
    checkpoint(1, "finished", pass_gate=chosen is not None, passing_size=chosen, controls_clean=clean,
               complete_plants=sum(r["status"] == "COMPLETE" for r in plants),
               complete_controls=sum(r["status"] == "COMPLETE" for r in nulls),
               cpu_s=summary["total_native_cpu_s"])
    return summary


def pilot():
    assert read(OUT / "STAGE0.json")["passed"]
    check()
    pilot_setup()
    entries = read(OUT / "PILOT_INPUTS.json")["entries"]
    # Prioritize the decision and the control calibration, then balance the rest of the grid.
    primary = [r for r in entries if r["size"] in (4, 8) and r["arm"] in ("k4", "k16")]
    tail = [r for arm in ("learned", "k4", "k16", "k48", "random")
            for r in entries if r["arm"] == arm and r not in primary]
    save(OUT / "PILOT_SCHEDULE.json", dict(primary=[r["id"] for r in primary],
                                          tail=[r["id"] for r in tail], workers=2))
    runs = time_batch(primary)
    save(OUT / "PILOT_PRIMARY_SEAL.json", runs)
    primary_grades = grade(primary, runs)
    complete = all(r["status"] == "COMPLETE" for r in primary_grades)
    controls, control_runs, cutoff = [], [], {}
    if complete and now() < DEADLINE:
        first = next((m for m in (4, 8) if sum(r["passes"] for r in primary_grades
                                               if r["size"] == m and r["arm"] == "k16") >= 3), 8)
        cutoff = dict(size=first,
                      rule="Per language, minimum of the two ranked k4 plant scores at the selected size",
                      language_bits={language: min(r["ranked_language_bits"] for r in primary_grades
                                                  if r["arm"] == "k4" and r["language"] == language
                                                  and r["size"] == first) for language in LANGS})
        save(OUT / "CONTROL_CUTOFF.json", cutoff)
        checkpoint(1, "cutoff_frozen", move_size=first, language_bits=cutoff["language_bits"])
        draw = Draws("pilot")
        for language in LANGS:
            parent = next(r for r in primary if r["size"] == first and r["language"] == language)
            parent = read(Path(parent["answer"]["path"]))
            papers = [draw.w4(parent), shuffled(parent["glyphs"], f"{parent['label']}/shuffle", language)]
            for sheet in papers:
                seal = protect_answer("controls", sheet)
                controls.append(prepare_case("controls", sheet, first, "learned", PILOT_CPU, seal))
        save(OUT / "CONTROL_INPUTS.json", controls)
        control_runs = time_batch(controls)
        save(OUT / "PILOT_CONTROL_SEAL.json", control_runs)
        checkpoint(1, "controls_sealed", outputs=len(control_runs))
    if now() < DEADLINE:
        runs.extend(time_batch(tail))
    save(OUT / "PILOT_SEAL.json", runs)
    finish_gate(entries, runs, controls, control_runs, cutoff)


def fresh_plan():
    check()
    pilot_grades = read(OUT / "STAGE1.json")
    assert pilot_grades["gate_b"] and pilot_grades["controls_clean"]
    m = pilot_grades["passing_size"]
    counts = pilot_grades["counts"][str(m)]
    arm = ("learned" if counts["learned"]["qualified"] else
           max((a for a in ("k4", "k16", "k48") if counts[a]["qualified"] >= 3),
               key=lambda a: int(a[1:])))
    staged = [
        pin(Path("scripts/ld2053_v1.cpp")), pin(Path("scripts/ld2053_run.py")),
        pin(Path("scripts/os2049_native.cpp")), pin(OS2049), pin(CO2000), pin(GEOMETRY),
        pin(READER), pin(ORDER), pin(OUT / "STAGE1.json"), *(pin(lm(lang)) for lang in LANGS)
    ]
    books = {lang: dict(id=book, raw=pin(path)) for lang, (book, path) in FRESH_BOOKS.items()}
    all_ids = {spec["id"] for spec in book_specs().values()}
    assert not {row["id"] for row in books.values()} & all_ids
    result = dict(solver="ld2053-v1", size=m, arm=arm, budget_cpu_s=FRESH_CPU, max_workers=2,
                  books=books, pins=staged, labels=[f"fresh-m{m}-{lang}{i}" for lang in LANGS for i in (1, 2)],
                  generation="ld2053-v1 PRNG namespaces, committed os2049 public-book practice generator",
                  pass_rule="Four plants each complete; at least 3 recover 1007 of 1027 characters and a legal exact nine-body replay; all four matched W4 and shuffle controls must finish keyless.",
                  control_rule="Two matched controls per language on parent 1, starting from each control's own learned order.",
                  seal_rule="Run input only enters the native executable; verify all output and answer hashes before grading.")
    save(OUT / "FRESH_FREEZE.json", result)
    checkpoint(2, "freeze_ready", size=m, arm=arm)


def fresh(revision):
    check()
    path = OUT / "FRESH_FREEZE.json"
    frozen = read(path)
    assert git("show", f"{revision}:{path}").encode() == path.read_bytes().rstrip(b"\n")
    git("fetch", "origin", "main")
    subprocess.run(["git", "merge-base", "--is-ancestor", revision, "origin/main"], check=True)
    for stamp in frozen["pins"]:
        assert pin(Path(stamp["path"])) == stamp
    checkpoint(2, "starting", published_freeze=revision)
    draw = Draws("fresh")
    entries = []
    for index, label in enumerate(frozen["labels"]):
        language = LANGS[index // 2]
        sheet = draw.plant(label, language, frozen["size"])
        seal = protect_answer("fresh", sheet)
        entries.append(prepare_case("fresh", sheet, frozen["size"], frozen["arm"], FRESH_CPU, seal))
        if index % 2 == 0:
            for control in (draw.w4(sheet), shuffled(sheet["glyphs"], f"{label}/shuffle", language)):
                seal = protect_answer("fresh", control)
                entries.append(prepare_case("fresh", control, frozen["size"], "learned", FRESH_CPU, seal))
    entries.sort(key=lambda r: r["role"] != "plant")
    save(OUT / "FRESH_INPUTS.json", entries)
    seals = time_batch(entries)
    save(OUT / "FRESH_SEAL.json", seals)
    rows = grade(entries, seals)
    passed = (all(r["status"] == "COMPLETE" for r in rows) and
              sum(r["passes"] for r in rows if r["role"] == "plant") >= 3 and
              not any(r["exact_replay"] for r in rows if r["role"] != "plant"))
    save(OUT / "STAGE2.json", dict(freeze_commit=revision, rows=rows, passed=passed,
                                  native_cpu_s=sum(r.get("cpu_s", 0) for r in rows)))
    checkpoint(2, "finished", passed=passed, complete=sum(r["status"] == "COMPLETE" for r in rows))


def retention():
    kept = [pin(p) for p in sorted(WORK.rglob("*")) if p.is_file() and not any(
        d in ("tmp", "cache") for d in p.relative_to(WORK).parts)]
    save(OUT / "RETAINED.json", dict(items=kept, bytes=sum(row["bytes"] for row in kept),
                                    why="Frozen builds, generated synthetic sheets, wire inputs, raw outputs and logs support replay."))
    checkpoint("closeout", "retained", files=len(kept), bytes=sum(row["bytes"] for row in kept))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["build", "stage0", "pilot", "fresh-plan", "fresh", "retention"])
    parser.add_argument("--revision")
    args = parser.parse_args()
    if args.command == "fresh":
        if not args.revision:
            parser.error("fresh needs --revision for the pushed freeze")
        fresh(args.revision)
    else:
        {"build": build, "stage0": stage0, "pilot": pilot, "fresh-plan": fresh_plan,
         "retention": retention}[args.command]()


if __name__ == "__main__":
    main()
