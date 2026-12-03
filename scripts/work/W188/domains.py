"""Independent exhaustive one-action domains and legal negative acceptance."""

import argparse
from collections import Counter
import math
import os
from pathlib import Path
import subprocess
import time

from verify import LiteralModel
from experiment import ALPHABETS, BULK, DENOMINATOR, EPSILON, LENGTHS, RESULTS, ROOT, apply_key, bodies, dump, historical, load, pin, plaintext, read_runes, stamp
from models import ARMS

HERE = Path(__file__).parent
REFERENCE = ROOT / "scripts/ring_plaintext_identifiability_20261027.cpp"


def compile_reference():
    original = REFERENCE.read_text(encoding="utf-8")
    headers = original.split("#define WIN32_LEAN_AND_MEAN", 1)[0]
    definitions = original[original.index("template<class T>"):original.index("struct Record")]
    tail = (HERE / "reference_tail.cpp").read_text(encoding="utf-8")
    source = BULK / "reference.cpp"
    with source.open("x", encoding="utf-8") as handle:
        handle.write(headers)
        handle.write("#include <ctime>\nusing namespace std;\n")
        handle.write("double awake() { return static_cast<double>(std::clock()) / CLOCKS_PER_SEC; }\n")
        handle.write(definitions)
        handle.write(tail)
    exe = BULK / "reference"
    subprocess.run(["clang++", "-std=c++17", "-O3", str(source), "-o", str(exe)], cwd=BULK,
                   env=dict(os.environ, TMPDIR=str(BULK / "tmp")), timeout=60, check=True)
    return exe


def create_input(row, alpha):
    ring = row["ring"]
    lines = [[83, len(alpha), len(LENGTHS)], LENGTHS, ring["phi"], ring["bank"], ring["x"], ring["y"],
             ring["lambda_"], *row["ciphertext"]]
    path = BULK / "reference.in"
    with path.open("w", encoding="ascii") as handle:
        handle.write("".join(" ".join(map(str, line)) + "\n" for line in lines))
    return path


def oracle(positive, negative, cutoff):
    count = math.ceil(0.75 * len(positive))
    feasible = [t for t in (set(positive) | set(negative)) if sum(x >= t for x in positive) >= count]
    best = sorted(positive, reverse=True)[count - 1]
    assert max(feasible) == best
    min_accepted = sum(v >= best for v in negative)
    assert min_accepted == min(sum(x >= t for x in negative) for t in feasible)
    return dict(packets=len(positive), retain_required=count, positives=sum(x >= cutoff for x in positive),
                alarms=sum(x >= cutoff for x in negative), best_cutoff=best, min_wrong_alarms=min_accepted,
                tied_thresholds=len(feasible), passes=min_accepted <= 2)


def best_wrong(row, model, alpha):
    ring = row["ring"]
    names = {site: alpha[i] for site, i in enumerate(ring["lambda_"]) if i >= 0}
    original = model.record(row["original"])["scores"]
    matches = row["alternatives"] if row["stats"]["matched"] else []
    scores = [model.record(rival["text"])["scores"] for rival in matches]
    if not scores:
        return None
    wrong_maxima = [max(col) for col in zip(*scores)]
    witnesses = [[r["draw"] for r, score in zip(matches, scores) if maximum - score[i] <= EPSILON]
                 for i, maximum in enumerate(wrong_maxima)]
    return dict(positive=[value / DENOMINATOR for value in original], negative=[value / DENOMINATOR for value in wrong_maxima],
                draws=witnesses)


def reference(row, exe, model, alpha, helpers):
    case = row["case"]
    path = create_input(row, alpha)
    try:
        run = subprocess.run([exe, path], cwd=BULK, text=True, capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        return dict(case=case, cap="wall")
    if "reference CPU cap" in run.stderr:
        return dict(case=case, cap="cpu")
    run.check_returncode()
    records = run.stdout.splitlines()
    mark, tested, quiet, visible, unique, cpu = records.pop().split()
    assert mark == "DONE"
    sites = {}
    vectors = []
    for line in records:
        kind, site, x, y, value = line.split()
        witness = int(site), int(x), int(y)
        if kind == "A":
            sites[witness] = int(value)
        else:
            assert kind == "T"
            vectors.append((value, witness))
    expected = row["stats"]
    assert [int(quiet), int(visible)] == expected["domains"]
    assert int(tested) == expected["tested"]
    assert int(unique) == len(vectors)
    for kind, mutations, _ in row["proposals"]:
        assert sites[tuple(mutations[0])] == 1
        assert sites[tuple(mutations[1])] == int(kind == 0)
    origin = bytes.fromhex(row["original_vector"])
    ring = row["ring"]
    names = {i: alpha[v] for i, v in enumerate(ring["lambda_"]) if v >= 0}
    baseline = model.record(row["original"])["scores"][0]
    # Score the short model only. Prefix counts come from the explicit separate replay.
    log = {}

    def score(texts):
        values = []
        for text in texts:
            for i in range(len(text) - 2):
                gram = text[i:i + 3]
                if gram not in log:
                    log[gram] = math.log((model.counts[3][gram] + 1) / (model.counts[2][gram[:2]] + len(alpha)))
                values.append(log[gram])
        return math.fsum(values)

    matches, tied = 0, 0
    closest = None
    for vector, witness in vectors:
        tokens = bytes.fromhex(vector)
        alternative = plaintext(tokens, names)
        delta = score(alternative) - baseline
        matches += abs(delta) <= 2 + EPSILON
        tied += abs(delta) <= EPSILON
        distance = sum(a != b for a, b in zip(origin, tokens))
        key = abs(delta), distance, vector
        if closest is None or key < closest[0]:
            closest = key, witness, delta
    result = dict(case=case, tested=int(tested), quiet=int(quiet), visible=int(visible), distinct=int(unique),
                  cpu=float(cpu), matches=matches, exact_ties=tied, main_matches=expected["matched"], closest=None)
    if closest is not None:
        (gap, distance, vector), witness, delta = closest
        changed = apply_key(ring, [witness])
        assert helpers["ring_legal"](changed)
        assert helpers["encrypt_ring"](changed, list(bodies(bytes.fromhex(vector)))) == row["ciphertext"]
        result["closest"] = dict(score_gap=delta, distance=distance, witness=witness)
    return result


def run():
    start = time.monotonic()
    dump(BULK / "reference_freeze.json", {"utc": stamp(), "files": [pin(p) for p in
         (HERE / "domains.py", HERE / "reference_tail.cpp", REFERENCE, ROOT / "notes/work/WORK_W188.md", BULK / "seal.json")]})
    exe = compile_reference()
    answers = load(BULK / "evaluator.json")
    helpers = historical()
    grades = load(RESULTS / "primary.json")
    reports = {}
    for language, alpha in ALPHABETS.items():
        model = LiteralModel(read_runes(language)[0][:20], alpha)
        candidates = [s for s in answers if s["language"] == language]
        wrongs = {row["case"]: best_wrong(row, model, alpha) for row in candidates}
        eligible = [row for row in wrongs.values() if row is not None]
        cutoffs = grades["summary"][language]["cutoffs"]
        cutoff_table = {name: oracle([r["positive"][i] for r in eligible], [r["negative"][i] for r in eligible], cutoffs[i])
                        for i, name in enumerate(ARMS)}
        rows = [reference(row, exe, model, alpha, helpers) for row in candidates]
        matching = [r for r in rows if "cap" not in r and r["matches"]]
        missing = [row for row in candidates if not row["stats"]["matched"]]
        opportunities = sum(r["main_matches"] == 0 for r in matching)
        summary = dict(near_one_action=len(matching), no_primary_matches=len(missing), rescued=opportunities,
                       two_action_substantial=opportunities * 2 >= len(missing), wrong_cutoffs=cutoff_table,
                       caps=sum("cap" in r for r in rows), cpu=sum(r.get("cpu", 0) for r in rows),
                       tested=sum(r.get("tested", 0) for r in rows), exhaustive_ties=sum(r.get("exact_ties", 0) for r in rows))
        reports[language] = dict(summary=summary, rows=rows, strongest_wrong=wrongs)
        print(language, summary, flush=True)
    dump(RESULTS / "domains.json", dict(utc=stamp(), seconds=time.monotonic() - start, editions=reports))


if __name__ == "__main__":
    run()
