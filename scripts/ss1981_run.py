"""Freeze, generate and grade the six practice support-ranking panels."""

from collections import Counter
from hashlib import sha256
from random import Random
from secrets import randbits
from statistics import median
import sys

from ft1578_runtime import ROOT, environment, pin, read, verify, write
from su1981_run import OUT, SH, WORK, begin, checkpoint, move_support, native

FRESH = ("EN1", "EN2", "FI1", "FI2")
DEV = ("EN1", "FI1")
TOP = 24
K = 24
PLAN = OUT / "STAGE2_FREEZE.json"
SCORE = ROOT / "scripts/ss1981_score.py"
PRACTICE = ROOT / "results/recoverafter_1941_20261127"
PRIOR = SH / "STAGE0.json"


def normalized_support(pull, space):
    return sorted((site - space) % len(pull) for site in move_support(pull))


def score_input(cipher, words, n, a, k=K, width=16):
    from jl1966_cases import pattern

    prefixes, _ = pattern([line[:k] for line in words], a - 1)
    crib = [prefix + [None] * (len(line) - len(prefix))
            for prefix, line in zip(prefixes, cipher, strict=True)]
    return dict(n=n, a=a, width=width, ciphertext=cipher, crib=crib)


def validate():
    from ss1981_score import (match_probabilities, rank_support)
    from su1981_toys import derangements, physical_encode, toy
    from itertools import combinations

    checks = 0
    for n, width in ((6, 3), (6, 4)):
        supports = list(combinations(range(n), width))
        for src, dst, site in ((p, q, i) for p in range(n) for q in range(n) for i in range(n)):
            total = [0, 0]
            matches = [0, 0]
            for support in supports:
                group = int(site in support)
                for pull in derangements(n, support):
                    total[group] += 1
                    matches[group] += pull[dst] == src
            expected = matches[1] / total[1], matches[0] / total[0]
            actual = match_probabilities(n, width, int(src == dst == site),
                                         int(src != dst and site in (src, dst)), int(src == dst), 1)
            assert all(abs(p - q) < 1e-12 for p, q in zip(expected, actual, strict=True))
            checks += 1
    toys = []
    for i in range(12):
        n, a, reset, sites, pull, words = toy(i)
        cipher = physical_encode(words, reset, pull, sites)
        planted = normalized_support(pull, sites[-1])
        clues = score_input(cipher, words, n, a, 9, len(planted))
        result = rank_support(clues)
        assert result["status"] == "RANKED", (i, result)
        assert set(result["required"]) <= set(planted)
        assert not set(result["excluded"]) & set(planted)
        assert sorted(result["order"]) == list(range(n))
        rotated = [(p + 3) % n for p in sites]
        shifted_q = tuple(reset[(p - 3) % n] for p in range(n))
        shifted_pull = [(pull[(p - 3) % n] + 3) % n for p in range(n)]
        assert physical_encode(words, shifted_q, shifted_pull, rotated) == cipher
        assert normalized_support(shifted_pull, rotated[-1]) == planted
        toys.append(dict(seed=19810000 + i, force=len(result["required"]),
                         exclude=len(result["excluded"])))
    checkpoint("STAGE2_TOYS", status="PASS", probability_checks=checks, toys=toys)


def freeze():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    assert not PLAN.exists()
    begin("STAGE2", 2700)
    validate()
    from ra1941_practice import FRAME

    specs = read(PRACTICE / "PRACTICE_FREEZE.json")["book_pins"]
    books = {tag: verify(specs[tag]["raw"], SH / "generated" / f"pg{specs[tag]['id']}.txt")
             for tag in FRESH}
    paths = [ROOT / FRAME, PRACTICE / "PRACTICE_FREEZE.json", PRIOR,
             OUT / "STAGE1.json", OUT / "STAGE2_TOYS.json", SCORE,
             ROOT / "scripts/ss1981_run.py", ROOT / "scripts/su1981_run.py"]
    paths.extend(ROOT / f"scripts/{name}.py" for name in (
        "bc1958_run", "jl1966_cases", "ra1941_practice", "ra1941_model", "nj1775_run", "cz1760_packets",
        "eg1279_generator", "cd1917_intake", "cz1759_model", "ft1578_runtime"))
    plants = read(PRIOR)["plants"]
    historical = [plants[tag]["answer"] for tag in DEV] + [
        plants[tag]["packets"][kind] for tag in DEV for kind in ("plant", "W4")]
    draw = {tag: {field: randbits(64) for field in
                  ("source", "bank", "move", "shuffle_bank", "shuffle_move", "shuffle",
                   "w4_bank", "w4_move", "w4_reference")}
            for tag in (["dev-" + x for x in DEV] + ["fresh-" + x for x in FRESH])}
    write(PLAN, dict(solver="ss1981-v1", k=K, candidate_size=TOP, seeds=draw, books=books,
                     source_pins=[pin(p) for p in paths], development_pins=historical,
                     coordinate="Set the space reader to zero by rotation. No planted coordinates enter the scorer.",
                     score=("Use exact ordinary-run reader offsets and pairwise spacing constraints. "
                            "For each distinct one-space glyph match/mismatch, average over compatible "
                            "pair placements and a uniform 16-position derangement. "
                            "Sum log likelihood ratios for membership, ranking forced positions first "
                            "and excluded positions last. Break ties by ascending relative coordinate. "
                            "Inconsistent controls have no evidence and all ranks are tied before tie-break."),
                     controls=("For each case, encode the same source with an independently planted Separator16 "
                               "key, then shuffle post-fork glyphs including opening cells where mutable. "
                               "Preserve the opening tree, glyph multiset and adjacent equality counts. Grade "
                               "against this independent move's support. W4 uses an independent uniform 16-slot "
                               "reference for comparison and reports ranks of any true W4 space-move cards."),
                     gate=("Pass if 4 of 6 true supports lie entirely in the top 24 and the median top-16 "
                           "count exceeds each matched-control median by at least 4. Seal scores before grading. "
                           "If passed, use the top 24 as a joint support candidate universe."),
                     deadline_awake_seconds=2700, workers=1))


def cases(plan):
    from bc1958_run import load_case
    from ra1941_practice import (A, FRAME, N, adjacent_count, encode, key, parse_body,
                                 practice_recipe, prefix_lengths, shuffle_match, tokens)

    prior = read(PRIOR)
    frame = read(ROOT / FRAME)["framing"]
    openings = [tuple(row) for row in frame["opening_pairs"]]
    recipe = practice_recipe(openings, frame["opening_tree"])
    recipe["A"] = A
    books = read(PRACTICE / "PRACTICE_FREEZE.json")["book_pins"]
    used_sources, used_resets = [], []
    labels = [("dev-" + label, label) for label in DEV] + [
        ("fresh-" + label, label) for label in FRESH]
    for tag, label in labels:
        seeds = plan["seeds"][tag]
        if tag.startswith("dev"):
            base, answer = load_case(prior, label, "plant")
            w4, _ = load_case(prior, label, "W4")
            cipher, words = base["ciphertext"], answer["plaintext"]
            reset, space, pull = answer["q"], answer["sites"][-1], answer["separator_row"]
            w4_cipher = w4["ciphertext"]
            true_w4 = None
            metadata = {"source": "pinned development plant"}
        else:
            book = ROOT / verify(plan["books"][label])["path"]
            body = parse_body(book.read_text(encoding="utf-8-sig"))[1]
            assert sha256(body.encode()).hexdigest() == books[label]["normalized_sha256"]
            sample = tokens(body[len(body)//4:3*len(body)//4])
            words, offsets = recipe["tree_source"](sample, seeds["source"], "P")
            reset, rows, sites = key("Separator16", seeds["bank"], seeds["move"])
            space, pull = sites[-1], rows[-1]
            cipher = encode(sites, reset, rows, words)
            q4, w4_rows, w4_sites = key("W4", seeds["w4_bank"], seeds["w4_move"])
            w4_cipher = encode(w4_sites, q4, w4_rows, words)
            true_w4 = normalized_support(w4_rows[-1], w4_sites[-1])
            metadata = dict(source=plan["books"][label], offsets=offsets)
        source_signature = tuple(map(tuple, words))
        reset_signature = tuple(reset)
        assert source_signature not in used_sources and reset_signature not in used_resets
        used_sources.append(source_signature)
        used_resets.append(reset_signature)
        assert list(map(len, cipher)) == frame["lengths"]
        assert prefix_lengths(words) == prefix_lengths(cipher) == openings
        yield tag, score_input(cipher, words, N, A), dict(
            kind="plant", support=normalized_support(pull, space), metadata=metadata)

        shuffle_q, shuffle_rows, shuffle_sites = key(
            "Separator16", seeds["shuffle_bank"], seeds["shuffle_move"])
        source_cipher = encode(shuffle_sites, shuffle_q, shuffle_rows, words)
        shuffled, attempts = shuffle_match(source_cipher, [], openings, seeds["shuffle"])
        assert any(x[:K] != y[:K] for x, y in zip(shuffled, source_cipher, strict=True))
        for x, y in zip(shuffled, source_cipher, strict=True):
            assert Counter(x) == Counter(y) and adjacent_count(x) == adjacent_count(y)
        yield tag + "-shuffle", score_input(shuffled, words, N, A), dict(
            kind="shuffle", support=normalized_support(shuffle_rows[-1], shuffle_sites[-1]),
            metadata={"shuffle_draw_attempts": attempts})

        reference = sorted(Random(seeds["w4_reference"]).sample(range(N), 16))
        yield tag + "-W4", score_input(w4_cipher, words, N, A), dict(
            kind="W4", support=reference, metadata={"true_width4_space_support": true_w4})


def run():
    from bc1958_run import pushed_commit

    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    end = begin("STAGE2", 2700)
    freeze_commit = pushed_commit(PLAN)
    plan = read(PLAN)
    for spec in plan["source_pins"] + plan["development_pins"]:
        verify(spec)
    generated = WORK / "support-rank"
    frozen_inputs = {}
    for tag, packet, answer in cases(plan):
        directory = generated / tag
        directory.mkdir(parents=True, exist_ok=True)
        input_path, score_path = directory / "input.json", directory / "score.json"
        evaluator = directory / "grade.json"
        write(input_path, packet)
        write(evaluator, answer)
        frozen_inputs[tag] = dict(packet=pin(input_path), evaluator=pin(evaluator),
                                  score=score_path)
    results = {}
    for tag, spec in frozen_inputs.items():
        native([sys.executable, "-B", SCORE, ROOT / spec["packet"]["path"], spec["score"]], end)
        results[tag] = {"input": spec["packet"], "score": pin(spec["score"])}
    checkpoint("STAGE2_SEAL", status="SEALED", freeze_commit=freeze_commit, cases=results)

    rows = {}
    for tag, specs in results.items():
        answer = read(ROOT / verify(frozen_inputs[tag]["evaluator"])["path"])
        score = read(ROOT / verify(specs["score"])["path"])
        ranks = {p: r for r, p in enumerate(score["order"], 1)}
        support = answer["support"]
        if answer["kind"] == "plant":
            assert score["status"] == "RANKED", (tag, score)
            assert set(score["required"]) <= set(support)
            assert not set(score["excluded"]) & set(support)
        true_w4 = answer["metadata"].get("true_width4_space_support")
        rows[tag] = dict(kind=answer["kind"], input=specs["input"], score=specs["score"],
                         evaluation=frozen_inputs[tag]["evaluator"],
                         status=score["status"], cpu_seconds=score["cpu_seconds"],
                         support_ranks=[[p, ranks[p]] for p in support],
                         max_rank=max(ranks[p] for p in support),
                         top16=sum(ranks[p] <= 16 for p in support),
                         top24=sum(ranks[p] <= TOP for p in support),
                         required=score["required"], excluded=score["excluded"],
                         fixed_observed_readers=score.get("fixed_observed_readers"),
                         repeated_glyph_factors=score.get("repeated_glyph_factors"),
                         true_w4_space_ranks=[[p, ranks[p]] for p in true_w4] if true_w4 is not None else None,
                         metadata=answer["metadata"])
    statistics = {kind: dict(count=len(panel), top16_median=median(r["top16"] for r in panel),
                             captured_top24=sum(r["top24"] == 16 for r in panel))
                  for kind in ("plant", "shuffle", "W4")
                  if (panel := [r for r in rows.values() if r["kind"] == kind])}
    plants = statistics["plant"]
    passed = (plants["captured_top24"] >= 4 and all(
        plants["top16_median"] >= statistics[kind]["top16_median"] + 4 for kind in ("shuffle", "W4")))
    checkpoint("STAGE2", status="PASS" if passed else "FAIL", cases=rows,
               statistics=statistics, freeze_commit=freeze_commit, candidate_size=TOP)


if __name__ == "__main__":
    environment(WORK / "cache")
    if sys.argv[1:] == ["freeze"]:
        freeze()
    elif sys.argv[1:] == ["run"]:
        run()
    else:
        raise SystemExit("usage: ss1981_run.py {freeze|run}")
