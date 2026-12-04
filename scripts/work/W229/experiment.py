"""Generate opaque W229 menus, seal scored holdouts, and evaluate supplied charts."""
import argparse
from collections import Counter
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
CODE = ROOT / "scripts/work/W229"
BULK = ROOT / "generated/work_W229"
RESULTS = ROOT / "results/work/W229"
NOTE = ROOT / "notes/work/WORK_W229.md"
sys.path.insert(0, str(ROOT / "scripts/work/W089"))
from decoys import BOOKS, LENGTHS, WindowDraws, book_runes

sys.path.insert(0, str(ROOT / "scripts"))
from lag4_isomorph_precision import EulerSampler

MOD = 83
DRIFTS = (1, -1, 3)
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (LETTERS + "".join(chr(i) for i in range(32, 127) if chr(i) not in LETTERS))[:MOD]
RANKS = {character: index for index, character in enumerate(ALPHABET)}
TEST = (6, 7, 8)
SEED = 20261203229
TOLERANCE = 1e-8
ARMS = ("relative3", "relative4", "relative_blend", "absolute3", "absolute4", "absolute_blend")


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def stream(*parts):
    return random.Random("|".join(map(str, ("W229", SEED, *parts))))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n").encode()


def save(path, value):
    with path.open("xb") as out:
        out.write(json_bytes(value))
    return digest(path)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def protocol_digest():
    protocol = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## What was run", 1)[0].split("\n### Follow-up", 1)[0]
    return hashlib.sha256(protocol.rstrip().encode()).hexdigest()


def training_path(language):
    return BULK / f"training_{language}.txt"


def freeze():
    assert len(ALPHABET) == len(set(ALPHABET)) == MOD and ALPHABET[-1] == "o"
    for language in BOOKS:
        runes, _ = book_runes(language)
        with training_path(language).open("x") as out:
            print(25, file=out)
            for rune in runes[:25]:
                print(len(rune), *(RANKS[character] for character in rune), file=out)
    sources = [
        "data/reference_texts/kalevala_manifest.json",
        *BOOKS.values(),
        "scripts/work/W089/decoys.py",
        "scripts/work/W028/hidden_cuts.py",
        "scripts/lag4_isomorph_precision.py",
        "scripts/class_xgak.py",
        "scripts/work/W229/experiment.py",
        "scripts/work/W229/score.cpp",
        *(str(training_path(language).relative_to(ROOT)) for language in BOOKS),
    ]
    record = dict(utc=utc(), seed=SEED, menu=(1, 31, 32), widths=LENGTHS,
                  alphabet=ALPHABET, protocol=protocol_digest(), python=sys.version.split()[0],
                  sources={name: digest(ROOT / name) for name in sources})
    save(RESULTS / "freeze.json", record)


def verify_freeze():
    record = load(RESULTS / "freeze.json")
    assert record["protocol"] == protocol_digest()
    assert all(digest(ROOT / path) == expected for path, expected in record["sources"].items())


def canonical(chart):
    return tuple((value - chart[0]) % MOD for value in chart)


def swap_chart(chart, left, right):
    changed = list(chart)
    changed[left], changed[right] = changed[right], changed[left]
    return canonical(changed)


def encode(bodies, inverse, bases, drift):
    forward = [None] * MOD
    for glyph, coordinate in enumerate(inverse):
        forward[coordinate] = glyph
    return [list(forward[(rank + base + drift * pos) % MOD] for pos, rank in enumerate(body))
            for body, base in zip(bodies, bases)]


def menu(chart, ciphertext, rng, swaps=32):
    seen = {glyph for body in ciphertext[:3] for glyph in body[:8]}
    eligible = list(combinations((glyph for glyph in range(MOD) if glyph not in seen), 2))
    nearby = {swap_chart(chart, *pair) for pair in eligible}
    assert len(nearby) == len(eligible) and chart not in nearby
    randoms = set()
    rows = [(chart, "true", None)]
    while len(randoms) < 31:
        candidate = canonical(rng.sample(range(MOD), MOD))
        if candidate not in nearby and candidate != chart and candidate not in randoms:
            randoms.add(candidate)
            rows.append((candidate, "random", None))
    rows.extend((swap_chart(chart, *pair), "swap", pair) for pair in rng.sample(eligible, swaps))
    rng.shuffle(rows)
    return rows, len(eligible)


def coordinates(language, last_stage):
    runes, _ = book_runes(language)
    draws = WindowDraws(runes[25:])
    for stage in ("development", "qualification"):
        rng = stream(language, stage, "source")
        for index in range(24):
            windows = [draws.draw(length, rng) for length in LENGTHS]
            if stage == last_stage:
                yield index, [tuple(RANKS[ch] for ch in body) for body, _ in windows], [offset for _, offset in windows]
        if stage == last_stage:
            return
    raise ValueError(last_stage)


def opaque_id(language, stage, index, kind):
    return f"{stream(language, stage, index, kind, 'case').getrandbits(128):032x}"


def draw_null(bodies, rng):
    randomized = [tuple(EulerSampler(body).draw(rng)) for body in bodies]
    assert randomized != bodies, "Degenerate packet"
    for before, after in zip(bodies, randomized):
        assert len(before) == len(after)
        assert before[0] == after[0] and before[-1] == after[-1]
        assert Counter(zip(before, before[1:])) == Counter(zip(after, after[1:]))
    return randomized


def stage_packets(stage):
    public, answers = {}, {}
    for language in BOOKS:
        for index, bodies, offsets in coordinates(language, stage):
            keys = stream(language, stage, index, "key")
            drift = keys.choice(DRIFTS)
            bases = [keys.randrange(MOD) for _ in LENGTHS]
            chart = canonical(keys.sample(range(MOD), MOD))
            null_source = draw_null(bodies, stream(language, stage, index, "euler"))
            kinds = [("null", null_source)] if stage == "development" else [("natural", bodies), ("null", null_source)]
            for kind, source in kinds:
                ciphertext = encode(source, chart, bases, drift)
                rows, eligible = menu(chart, ciphertext, stream(language, stage, index, kind, "menu"))

                def add(case_kind, case_ciphertext, case_bases):
                    packet_id = opaque_id(language, stage, index, case_kind)
                    public[packet_id] = dict(language=language, bodies=case_ciphertext,
                                             charts=[candidate for candidate, _, _ in rows])
                    answers[packet_id] = dict(
                        kind=case_kind, index=index, language=language, drift=drift, bases=case_bases,
                        chart=chart, offsets=offsets, original=bodies, source=source,
                        types=[role for _, role, _ in rows], swaps=[pair for _, _, pair in rows],
                        eligible=eligible,
                    )

                add(kind, ciphertext, bases)
                if kind == "natural":
                    baseline_rng = stream(language, stage, index, "new-bases")
                    baseline = [baseline_rng.randrange(MOD) for _ in LENGTHS]
                    add("rebased", encode(source, chart, baseline, drift), baseline)
    assert len(public) == len(answers) == (48 if stage == "development" else 144)
    return public, answers


def filenames(stage):
    return (BULK / f"{stage}_input.json", BULK / f"{stage}_scores.json", RESULTS / f"{stage}_seal.json")


def prepare(stage):
    verify_freeze()
    if stage == "qualification":
        verify_cutoffs()
    public, answers = stage_packets(stage)
    in_path, _, _ = filenames(stage)
    source_commit = hashlib.sha256(json_bytes(answers)).hexdigest()
    pin = save(in_path, public)
    save(RESULTS / f"{stage}_release.json", dict(utc=utc(), input_sha256=pin, answers_sha256=source_commit,
                                                  packets=len(public)))


def write_native_input(path, training, public, ids, selection):
    with path.open("xb") as out:
        out.write(training.read_bytes())
        out.write(f"{len(ids)}\n".encode())
        for name in ids:
            packet = public[name]
            charts = packet["charts"]
            bodies = [packet["bodies"][index] for index in selection]
            out.write(f"{len(charts)} {len(bodies)}\n".encode())
            for chart in charts:
                out.write((" ".join(map(str, chart)) + "\n").encode())
            for body in bodies:
                out.write((str(len(body)) + " " + " ".join(map(str, body)) + "\n").encode())


def rank(values):
    order = sorted(range(len(values)), key=lambda index: (-values[index], index))
    peak, second = values[order[0]], values[order[1]]
    tied = sum(peak - values[index] <= TOLERANCE for index in order)
    return order, peak - second, tied


def run_scorer(prefix, public, selection=TEST, training_files=None):
    if training_files is None:
        training_files = {language: training_path(language) for language in BOOKS}
    table = {}
    timings = {}
    for language in BOOKS:
        ids = sorted(name for name, packet in public.items() if packet["language"] == language)
        native = BULK / f"{prefix}_{language}.in"
        write_native_input(native, training_files[language], public, ids, selection)
        started = perf_counter()
        with native.open("rb") as input_file:
            scored = subprocess.run([str(BULK / "score")], stdin=input_file, check=True,
                                    capture_output=True, text=True, timeout=600)
        timings[language] = round(perf_counter() - started, 6)
        entries = iter(scored.stdout.splitlines())
        for name in ids:
            candidate_count = len(public[name]["charts"]) * len(DRIFTS)
            rows = [list(map(float, next(entries).split())) for _ in range(candidate_count)]
            assert all(len(row) == len(ARMS) and all(map(math.isfinite, row)) for row in rows)
            # Save the complete scores and score orders before any evaluator joins.
            table[name] = dict(scores=rows, ranking=[rank(values)[0] for values in zip(*rows)])
        assert next(entries, None) is None
    return table, timings


def score(stage):
    verify_freeze()
    if stage == "qualification":
        verify_cutoffs()
    in_path, scores_path, seal_path = filenames(stage)
    release = load(RESULTS / f"{stage}_release.json")
    assert release["input_sha256"] == digest(in_path)
    public = load(in_path)
    table, timings = run_scorer(stage, public)
    save(seal_path, dict(utc=utc(), scores_sha256=save(scores_path, table), input_sha256=digest(in_path),
                         arms=ARMS, selection=TEST, packet_count=len(table), timings_seconds=timings,
                         hypotheses=sum(len(case["scores"]) for case in table.values()),
                         binary_sha256=digest(BULK / "score")))


def checked_scores(stage):
    in_path, scores_path, seal_path = filenames(stage)
    seal = load(seal_path)
    assert seal["scores_sha256"] == digest(scores_path)
    assert seal["input_sha256"] == digest(in_path)
    public = load(in_path)
    scores = load(scores_path)
    assert public.keys() == scores.keys()
    return public, scores, seal


def calibrate():
    verify_freeze()
    _, scores, seal = checked_scores("development")
    assert len(scores) == 48
    gaps = {arm: sorted(rank(list(zip(*case["scores"]))[i])[1] for case in scores.values())
            for i, arm in enumerate(ARMS)}
    save(RESULTS / "cutoffs.json", dict(utc=utc(), cutoffs={arm: values[45] for arm, values in gaps.items()},
                                        all_sorted_gaps=gaps, scores_sha256=seal["scores_sha256"]))


def verify_cutoffs():
    _, _, seal = checked_scores("development")
    receipt = load(RESULTS / "cutoffs.json")
    assert receipt["scores_sha256"] == seal["scores_sha256"]
    return receipt["cutoffs"]


def grade_packet(public, answer, record, cutoffs):
    candidate = public["charts"].index(list(answer["chart"]))
    truth = 3 * candidate + DRIFTS.index(answer["drift"])
    rows = {}
    for i, (arm, values) in enumerate(zip(ARMS, zip(*record["scores"]))):
        order, gap, tied = rank(values)
        assert order == record["ranking"][i]
        best = order[0]
        best_rival = next(index for index in order if index != truth)
        call = tied == 1 and gap + TOLERANCE >= cutoffs[arm]
        rows[arm] = dict(
            best=best, kind=answer["types"][best // 3], drift=DRIFTS[best % 3],
            unique=tied == 1, tied=tied, called=call, gap=gap, origin_score=values[truth],
            true_rank=1 + sum(value > values[truth] + TOLERANCE for value in values),
            exact=tied == 1 and best == truth,
            true_margin=values[truth] - values[best_rival], best_rival=best_rival,
            best_rival_type=answer["types"][best_rival // 3],
        )
    return rows


def reveal():
    verify_freeze()
    cutoffs = verify_cutoffs()
    result = {}
    scores_by_stage = {}
    for stage in ("development", "qualification"):
        public, scores, seal = checked_scores(stage)
        regenerated, answers = stage_packets(stage)
        release = load(RESULTS / f"{stage}_release.json")
        assert hashlib.sha256(json_bytes(answers)).hexdigest() == release["answers_sha256"]
        assert json_bytes(public) == json_bytes(regenerated)
        save(BULK / f"{stage}_answers.json", answers)
        scores_by_stage[stage] = seal["scores_sha256"]
        cases = {}
        invariant = 0.0
        for name, packet in public.items():
            answer = answers[name]
            rows = grade_packet(packet, answer, scores[name], cutoffs)
            if answer["kind"] == "rebased":
                natural_id = opaque_id(answer["language"], stage, answer["index"], "natural")
                for chart_index in range(3 * packet["charts"].index(list(answer["chart"])),
                                         3 * packet["charts"].index(list(answer["chart"])) + 3):
                    differences = [abs(a - b) for a, b in zip(scores[name]["scores"][chart_index],
                                                              scores[natural_id]["scores"][chart_index])]
                    invariant = max(invariant, *differences)
                assert invariant <= TOLERANCE
            amount_changed = sum(a != b for source, original in zip(answer["source"], answer["original"])
                                 for a, b in zip(source, original))
            cases[name] = dict(index=answer["index"], language=answer["language"], kind=answer["kind"],
                               base=answer["bases"], drift=answer["drift"], windows=answer["offsets"],
                               scored_source_changes=amount_changed, eligible_swaps=answer["eligible"], arms=rows)
        stats = {}
        for language in BOOKS:
            stats[language] = {}
            for kind in sorted({case["kind"] for case in cases.values()}):
                group = [case["arms"] for case in cases.values() if case["language"] == language and case["kind"] == kind]
                stats[language][kind] = {
                    arm: dict(exact=sum(row[arm]["exact"] for row in group),
                              retained=sum(row[arm]["exact"] and row[arm]["called"] for row in group),
                              calls=sum(row[arm]["called"] for row in group),
                              ties=sum(not row[arm]["unique"] for row in group))
                    for arm in ARMS
                }
        result[stage] = dict(summary=stats, cases=cases, maximum_true_base_score_change=invariant)
    save(RESULTS / "primary.json", dict(utc=utc(), cutoff=cutoffs, seals=scores_by_stage, stages=result))
    print(json.dumps({stage: record["summary"] for stage, record in result.items()}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "prepare", "score", "calibrate", "reveal"))
    parser.add_argument("stage", nargs="?", choices=("development", "qualification"))
    arguments = parser.parse_args()
    action = globals()[arguments.action]
    if arguments.action in ("prepare", "score"):
        if arguments.stage is None:
            parser.error("this action requires a stage")
        action(arguments.stage)
    else:
        action()


if __name__ == "__main__":
    main()
