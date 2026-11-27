"""Train public-book language models and run the bounded separator oracle ladder."""

from hashlib import sha256
import json
import os
from resource import RUSAGE_CHILDREN, getrusage
from stat import S_IMODE
from subprocess import PIPE, run
import sys
from time import process_time

from ft1578_runtime import awake, environment, pin, read, verify, write
from ss1942_inputs import A, IDENTITY, LENGTHS, N, OUT, ROOT, SPACE, TAGS, TRAINING, WORK, begin, checkpoint

VERSION = "ss1942-v1"
CASE_CPU = 120
NATIVE_CPU = CASE_CPU - 0.3
SEED = 0x19425E9
HIST = 28
HOLE = 27
SOLVER = WORK / f"bin/{VERSION}"
STUDY = read(OUT / "START.json")
CLANG_FLAGS = ("-std=c++17", "-O3", "-Wall", "-Wextra", "-Wpedantic")
GRADING = {
    "from": "step 1938 / fl1887_intake.certify, with Separator16 legality and forward/inverse replay",
    "plant": "At least 1007 of 1027 characters plus nine exact legal replays. For each residual, the answer and candidate legal keys both reproduce the same full ciphertext; record every changed coordinate.",
    "null": "Reject any null yielding an exactly re-encrypting Separator16 key, or any decoded stretch of 40 consecutive symbols whose backed-off four-gram log probability meets the training-book fifth percentile for its selected language.",
    "pilot": "At least one qualifying b/c read on D1 or D2, and one common rung b or c whose highest physical objective per trie node beats both matched nulls strictly on both decks.",
    "panel": "At least three of four qualifying rung-c plants and zero exactly re-encrypting or readable nulls out of eight. Search failures remain unknown for family exclusion.",
}


def assets():
    from nj1775_run import parse_body
    import numpy as np

    model_files, calibration = {}, {}
    tracked_provenance = read(ROOT / "results/near_class_replication_20261025/SOURCES.json")["corpora"]
    for lang, (number, path) in TRAINING.items():
        assert tracked_provenance[lang]["book"] == number
        source = ROOT / path
        verify(tracked_provenance[lang], source)
        _, prose = parse_body(source.read_text(encoding="utf-8-sig"))
        values = np.fromiter((SPACE if c == " " else ord(c) - 97 for c in prose),
                             dtype=np.int64, count=len(prose))
        assert 0 <= values.min() <= values.max() < A
        prior = (np.bincount(values, minlength=A) + 1.0) / (len(values) + A)
        context_counts = [None]
        for order in (1, 2, 3):
            size = len(values) - order
            code = values[:size].copy()
            for j in range(1, order + 1):
                code = code * A + values[j:j + size]
            context_counts.append(np.bincount(code, minlength=A ** (order + 1)).reshape(-1, A))
        table = np.zeros((HIST**3, A), dtype=np.float64)
        for index in range(HIST**3):
            context = (index // HIST**2, index // HIST % HIST, index % HIST)
            prob = prior
            code = 0
            for order, letter in enumerate(reversed(context), 1):
                if letter == HOLE:
                    break
                code += letter * A ** (order - 1)
                counts = context_counts[order][code]
                smoothing = (0, 24, 48, 80)[order]
                prob = (counts + smoothing * prob) / (counts.sum() + smoothing)
            # Bound overconfidence on the synthetic copy joins and source forks.
            table[index] = np.log(0.985 * prob + 0.015 / A)
        path = WORK / "bin" / f"ss1942-{lang}.lm"
        table.astype("<f4").tofile(path)
        # Deterministic, disjoint 40-symbol slices for the null readability flag.
        means = []
        for i in range(0, len(prose) - 39, 137):
            context = HIST**3 - 1
            total = 0.0
            for a in values[i:i + 40]:
                total += float(table[context, a])
                context = (context % HIST**2) * HIST + int(a)
            means.append(total / 40)
        model_files[lang] = pin(path)
        calibration[lang] = dict(edition=number, chars=len(prose), spans=len(means),
                                 min_logprob_per_char=float(np.quantile(means, .05)))
    return dict(languages=model_files, calibration=calibration, numpy=np.__version__)


def build():
    run(["clang++", *CLANG_FLAGS, ROOT / "scripts/ss1942_solver.cpp", "-o", SOLVER],
        cwd=ROOT, check=True, timeout=75)
    return pin(SOLVER)


def packet(spec):
    verify(spec)
    cipher = [list(map(int, row.split())) for row in (ROOT / spec["path"]).read_text().splitlines()]
    assert tuple(map(len, cipher)) == LENGTHS and all(0 <= g < N for row in cipher for g in row)
    return cipher


def assert_legal(key, width=16):
    reset, sites, move = (key[x] for x in ("reset", "sites", "space"))
    assert sorted(reset) == sorted(move) == IDENTITY
    assert len(sites) == len(set(sites)) == A and set(sites) <= set(IDENTITY)
    assert all((s + 1) % N not in sites for s in sites)
    assert sum(a != b for a, b in enumerate(move)) == width


def physical_decode(cipher, key):
    """Independent layout, including the search's diagnostic rule at a hole."""
    assert_legal(key)
    lookup = {s: a for a, s in enumerate(key["sites"])}
    result = []
    for row in cipher:
        deck = key["reset"][:]
        decoded = []
        for glyph in row:
            a = lookup.get(deck.index(glyph), HOLE)
            decoded.append(a)
            deck = deck[1:] + deck[:1]
            if a == SPACE:
                deck = [deck[k] for k in key["space"]]
        result.append(decoded)
    return result


def certify(cipher, key, decoded):
    """Replay forward and backwards using the full candidate schedule."""
    assert_legal(key)
    assert tuple(map(len, decoded)) == LENGTHS
    assert all(0 <= a < A for row in decoded for a in row)
    for row, glyphs in zip(decoded, cipher, strict=True):
        deck = key["reset"][:]
        for a, glyph in zip(row, glyphs, strict=True):
            assert deck[key["sites"][a]] == glyph
            deck = deck[1:] + deck[:1]
            if a == SPACE:
                deck = [deck[s] for s in key["space"]]
        for a, glyph in zip(reversed(row), reversed(glyphs), strict=True):
            if a == SPACE:
                rotated = [0] * N
                for dest, source in enumerate(key["space"]):
                    rotated[source] = deck[dest]
                deck = rotated
            deck = deck[-1:] + deck[:-1]
            assert deck[key["sites"][a]] == glyph
        assert deck == key["reset"]
    assert physical_decode(cipher, key) == decoded
    return dict(messages=len(cipher), glyphs=sum(map(len, cipher)), forward=True, inverse=True)


def truth_key(truth):
    plant = truth["keys"]["plant"]
    assert plant["rows"][:-1] == [IDENTITY] * (A - 1)
    return dict(reset=plant["reset"], sites=plant["sites"], space=plant["rows"][-1])


def load_truth(spec, heldout=False):
    path = ROOT / spec["path"]
    if heldout:
        assert S_IMODE(path.stat().st_mode) == 0 and not os.access(path, os.R_OK)
        path.chmod(0o400)
    try:
        verify(spec)
        return read(path)
    finally:
        if heldout:
            path.chmod(0)


def child_cpu():
    rusage = getrusage(RUSAGE_CHILDREN)
    return rusage.ru_utime + rusage.ru_stime


def run_case(tag, name, rung, spec, lm, deadline, supplied=None):
    cipher = packet(spec)
    path = WORK / "solve/ciphertext.txt"
    path.write_bytes((ROOT / spec["path"]).read_bytes())
    models = [ROOT / lm["languages"][lang]["path"] for lang in ("en", "fi")]
    command = [SOLVER, rung, path, *models]
    if rung != "a":
        command += [str(NATIVE_CPU), str(SEED)]
    if rung in ("a", "b"):
        oracle = WORK / "solve" / f"{tag}-{rung}.oracle.txt"
        rows = [supplied["space"]] if rung == "b" else [supplied[k] for k in ("reset", "sites", "space")]
        oracle.write_text("".join(" ".join(map(str, row)) + "\n" for row in rows))
        command.append(oracle)
    else:
        assert supplied is None
    left = deadline - awake()
    if left < 1:
        raise TimeoutError("Awake stage limit before native dispatch")
    started, used = awake(), child_cpu()
    proc = run(command, cwd=WORK / "solve", stdout=PIPE, stderr=PIPE, check=True, timeout=left)
    cost = child_cpu() - used
    output = json.loads(proc.stdout)
    chosen = output["selected"]
    assert_legal(chosen["key"])
    if rung == "b":
        assert chosen["key"]["space"] == supplied["space"]
    independent = physical_decode(cipher, chosen["key"])
    assert independent == chosen["decoded"]
    assert chosen["covered"] == sum(a != HOLE for row in independent for a in row)
    prefix = [next((i for i, a in enumerate(row) if a == HOLE), len(row)) for row in independent]
    assert chosen["prefix"] == prefix
    exact = certify(cipher, chosen["key"], independent) if chosen["covered"] == sum(LENGTHS) else None
    decision_path = WORK / "solve" / f"{tag}-{name}-{rung}.json"
    write(decision_path, output)
    result = dict(status="EXACT_REPLAY" if exact else "BUDGET_WITH_HOLES", packet=spec,
                  output=pin(decision_path), replay=exact, covered=chosen["covered"],
                  score=output.get("best_score", chosen["score_per_node"]), language=chosen["language"],
                  prefix_without_holes=prefix, cpu_seconds=round(cost, 5),
                  native_search_cpu_seconds=output["cpu_seconds"], case_awake_seconds=round(awake()-started, 4),
                  width=16)
    if rung != "a":
        result["objectives"] = sum(x["physical_counts"]["objectives"] + x["warm_counts"]["objectives"]
                                   for x in output["language_fits"])
        result["budget_met"] = cost <= CASE_CPU
    print(tag, name, rung, result["status"], chosen["covered"],
          f"score={result['score']:.6f} CPU={cost:.3f}s", flush=True)
    return result


def align(guess, planted):
    support = {p for p in IDENTITY if planted["space"][p] != p}
    guessed_support = {p for p in IDENTITY if guess["space"][p] != p}

    def at_shift(d):
        cards = sum(guess["reset"][p] == planted["reset"][(p + d) % N] for p in IDENTITY)
        letters = sum((a + d) % N == b for a, b in zip(guess["sites"], planted["sites"], strict=True))
        bank = len({(p + d) % N for p in guess["sites"]} & set(planted["sites"]))
        moved = len({(p + d) % N for p in guessed_support} & support)
        arcs = sum((guess["space"][p] + d) % N == planted["space"][(p + d) % N]
                   for p in guessed_support)
        return dict(rotation=d, reset_cards=cards, named_sites=letters, reader_bank_overlap=bank,
                    space_support_overlap=moved, space_arcs=arcs,
                    space_site_correct=(N - len(support | {(p + d) % N for p in guessed_support}) + arcs))

    gauges = [at_shift(d) for d in IDENTITY]
    return dict(anchor=gauges[0], best=max(gauges, key=lambda r: (
        r["reset_cards"] + r["named_sites"] + r["space_arcs"], r["reset_cards"], -r["rotation"])))


def decoded_grade(decision, truth):
    output = read(ROOT / verify(decision["output"])["path"])
    candidate = output["selected"]
    expected = truth["plaintext"]
    guessed = candidate["decoded"]
    planted = truth_key(truth)
    exact = bool(decision["replay"])
    differences = [[m, t] for m, (actual, target) in enumerate(zip(guessed, expected, strict=True))
                   for t, (x, y) in enumerate(zip(actual, target, strict=True)) if x != y]
    correct = sum(LENGTHS) - len(differences)
    eligible = False
    if exact:
        cipher = packet(decision["packet"])
        # Two fully legal witnesses certify every differing coordinate together.
        certify(cipher, planted, expected)
        certify(cipher, candidate["key"], guessed)
        eligible = correct * 100 >= 98 * sum(LENGTHS) and decision.get("budget_met", True)
    first = [row.index(SPACE) if SPACE in row else len(row) for row in expected]
    measures = dict(correct=correct, total=sum(LENGTHS), read=eligible,
                    certified_differences=differences if exact else None,
                    before_plant_first_space_correct=sum(x == y for i, (a, b) in enumerate(zip(guessed, expected))
                                                         for x, y in zip(a[:first[i]], b[:first[i]])),
                    before_plant_first_space_total=sum(first),
                    correct_in_valid_prefix=sum(x == y for l, a, b in zip(
                        decision["prefix_without_holes"], guessed, expected, strict=True)
                        for x, y in zip(a[:l], b[:l])),
                    spaces_correct=sum(x == y == SPACE for a, b in zip(guessed, expected)
                                       for x, y in zip(a, b)),
                    spaces_total=sum(row.count(SPACE) for row in expected),
                    exact_key=bool(exact and candidate["key"] == planted),
                    keys=align(candidate["key"], planted))
    if "language_fits" in output:
        measures["progressive_alignments"] = {
            fit["warm_best"]["language"]: align(fit["warm_best"]["key"], planted)["best"]
            for fit in output["language_fits"]
        }
    return measures


def readability(decision, lm):
    import numpy as np

    candidate = read(ROOT / verify(decision["output"])["path"])["selected"]
    language = candidate["language"]
    table = np.fromfile(ROOT / lm["languages"][language]["path"], dtype="<f4").reshape(-1, A)
    threshold = lm["calibration"][language]["min_logprob_per_char"]
    strongest = None
    for row in candidate["decoded"]:
        for t in range(len(row) - 39):
            span = row[t:t + 40]
            if HOLE in span:
                continue
            ctx, total = HIST**3 - 1, 0.0
            for a in span:
                total += float(table[ctx, a])
                ctx = (ctx % HIST**2) * HIST + a
            strongest = max(strongest if strongest is not None else -float("inf"), total / 40)
    return dict(readable=strongest is not None and strongest >= threshold,
                best_span_logprob=strongest, language=language, threshold=threshold)


def save_decision(tag, case, rung, decision):
    return checkpoint(f"DECISION_{tag}_{case}_{rung}", **decision)


def ladder(cpu=CASE_CPU):
    assert cpu == CASE_CPU
    end = begin("STAGE1", 3600)
    stage = read(OUT / "STAGE0.json")
    assert stage["status"] == "PASS"
    decks = stage["decks"]
    binary = build()
    lm = assets()
    verify(binary)
    checkpoint("PILOT_SETTINGS", status="FIXED_FOR_DEVELOPMENT", binary=binary, models=lm,
               budget_cpu_seconds=CASE_CPU, workers=1, native_schedule_budget=NATIVE_CPU,
               search_seed=SEED, grading=GRADING,
               compiler_flags=CLANG_FLAGS, solver_source=pin(ROOT / "scripts/ss1942_solver.cpp"),
               b_controls="Use the matched Separator16 plant's space move in all three arms.")
    opened = {tag: load_truth(decks[tag]["answer"]) for tag in ("D1", "D2")}
    correctness, oracle = {}, {}
    for tag, truth in opened.items():
        spec = decks[tag]["packets"]["plant"]
        key = truth_key(truth)
        oracle[tag] = key
        row = save_decision(tag, "plant", "a", run_case(tag, "plant", "a", spec, lm, end, key))
        correctness[tag] = row | decoded_grade(row, truth)
        assert correctness[tag]["correct"] == 1027 and correctness[tag]["read"]
    checkpoint("RUNG_A", status="PASS", results=correctness)

    decisions = {}
    for rung in ("b", "c"):
        for tag in ("D1", "D2"):
            for case in ("plant", "n1", "n2"):
                spec = decks[tag]["packets"][case]
                decision = run_case(tag, case, rung, spec, lm, end, oracle[tag] if rung == "b" else None)
                decisions[rung, tag, case] = save_decision(tag, case, rung, decision)
    checkpoint("PILOT_SEAL", status="SEALED_BEFORE_GRADING",
               outputs={f"{rung}/{tag}/{case}": decision["output"]
                        for (rung, tag, case), decision in decisions.items()})

    results, power = {}, {}
    for rung in ("b", "c"):
        results[rung], power[rung] = {}, {}
        for tag, truth in opened.items():
            cells = {}
            for case in ("plant", "n1", "n2"):
                row = decisions[rung, tag, case]
                extra = decoded_grade(row, truth) if case == "plant" else readability(row, lm)
                cells[case] = row | extra
            results[rung][tag] = cells
            plant_score = cells["plant"]["score"]
            power[rung][tag] = dict(plant=plant_score, n1=cells["n1"]["score"], n2=cells["n2"]["score"],
                                    separates=all(plant_score > cells[n]["score"] for n in ("n1", "n2")))
    cpu_ok = all(d["budget_met"] for d in decisions.values())
    reads = {r: sum(deck["plant"]["read"] for deck in scores.values()) for r, scores in results.items()}
    passes = (cpu_ok and sum(reads.values()) > 0 and
              any(all(x["separates"] for x in rung.values()) for rung in power.values()))
    checkpoint("STAGE1", status="PASS" if passes else "STOP", correctness=correctness,
               results=results, reads=reads, power=power, settings=pin(OUT / "PILOT_SETTINGS.json"),
               cpu_seconds=round(sum(d["cpu_seconds"] for d in decisions.values()) +
                                 sum(d["cpu_seconds"] for d in correctness.values()), 4))


def checked_freeze():
    from ss1942_inputs import git

    freeze_path = OUT / "FREEZE.json"
    assert git("show", f"origin/main:{freeze_path.relative_to(ROOT)}") == freeze_path.read_bytes()
    freeze = read(freeze_path)
    assert freeze["grading"] == GRADING and freeze["case_cpu_seconds"] == CASE_CPU
    verify(freeze["binary"])
    for spec in [*freeze["code"], *freeze["models"]["languages"].values()]:
        verify(spec)
    verify(freeze["intake"])
    return freeze


def heldout():
    end = begin("STAGE3", STUDY["awake_start"] + 14400 - awake() - 120)
    freeze = checked_freeze()
    lm = freeze["models"]
    decisions = {}
    for tag, deck in freeze["panel"].items():
        answer = ROOT / deck["answer"]["path"]
        assert S_IMODE(answer.stat().st_mode) == 0 and not os.access(answer, os.R_OK)
        for case, spec in deck["packets"].items():
            decision = run_case(tag, case, "c", spec, lm, end)
            save_decision(tag, case, "c", decision)
            decisions[f"{tag}/{case}"] = dict(output=decision["output"],
                                             receipt=pin(OUT / f"DECISION_{tag}_{case}_c.json"))
    checkpoint("PANEL_SEAL", status="SEALED_BEFORE_REVEAL", decisions=decisions)


def grade_heldout():
    from ss1942_inputs import git

    begin("STAGE3_GRADE", 180)
    freeze = checked_freeze()
    lm, panel = freeze["models"], freeze["panel"]
    lock_path = OUT / "PANEL_SEAL.json"
    assert git("show", f"origin/main:{lock_path.relative_to(ROOT)}") == lock_path.read_bytes()
    lock = read(lock_path)
    assert set(lock["decisions"]) == {f"{tag}/{case}" for tag in panel for case in ("plant", "n1", "n2")}
    decisions = {}
    for label, spec in lock["decisions"].items():
        tag, case = label.split("/")
        row = read(ROOT / verify(spec["receipt"])["path"])
        assert row["packet"] == panel[tag]["packets"][case] and row["output"] == spec["output"]
        verify(spec["output"])
        decisions[tag, case] = row
    results = {}
    for tag, deck in panel.items():
        truth = load_truth(deck["answer"], heldout=True)
        results[tag] = {case: row | (decoded_grade(row, truth) if case == "plant" else readability(row, lm))
                        for (label, case), row in decisions.items() if label == tag}
    reads = sum(cases["plant"]["read"] for cases in results.values())
    nulls = [row for cases in results.values() for case, row in cases.items() if case != "plant"]
    clean = all(not d["replay"] and not d["readable"] for d in nulls)
    on_budget = all(d["budget_met"] for d in decisions.values())
    checkpoint("STAGE3", status="PASS" if reads >= 3 and clean and on_budget else "FAIL",
               reads=reads, null_replays=sum(bool(d["replay"]) for d in nulls),
               null_readable=sum(d["readable"] for d in nulls), budget_met=on_budget,
               cpu_seconds=round(sum(row["cpu_seconds"] for row in decisions.values()), 4), results=results)


def freeze_record():
    begin("STAGE2", 1200)
    ladder = read(OUT / "STAGE1.json")
    assert ladder["status"] == "PASS"
    pilot = read(OUT / "PILOT_SETTINGS.json")
    intake = read(OUT / "STAGE0.json")
    checkpoint("FREEZE", status="FIXED_BEFORE_HELDOUT_SOLVE_OR_REVEAL", version=VERSION,
               case_cpu_seconds=CASE_CPU, native_schedule_budget=NATIVE_CPU, workers=1, seed=SEED,
               compiler_flags=CLANG_FLAGS, binary=pilot["binary"], models=pilot["models"],
               grading=GRADING, intake=pin(OUT / "STAGE0.json"),
               panel={k: v for k, v in intake["decks"].items() if k.startswith("T")},
               code=[pin(ROOT / "scripts" / name) for name in (
                   "ss1942_solver.cpp", "ss1942_inputs.py", "ss1942_run.py", "ss1942_generator.cpp")])
    checkpoint("STAGE2", status="READY_TO_PUSH_BEFORE_T", freeze=pin(OUT / "FREEZE.json"))


if __name__ == "__main__":
    environment(WORK / "tmp")
    {"pilot": ladder, "freeze": freeze_record, "heldout": heldout,
     "grade-heldout": grade_heldout}[sys.argv[1]]()
