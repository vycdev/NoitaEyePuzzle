"""Run and checkpoint the first-glyph shared-opening practice experiment."""

from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import product
from math import prod, sqrt
from random import Random
import re
from shutil import disk_usage
import subprocess
import sys
from time import process_time

from fm1577_common import encrypt
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, write
from hi1827_model import (
    BRANCHES, CAPS, FIRST, LAWS, LENGTHS, N, NAMES, TRIGRAMS,
    branch_lengths, early_free_cipher, first_move_lengths, independent_lengths,
    key, opening_pairs, opening_splits, prefix_cipher, read_eye, roundtrip, source_builder,
)
from hi1827_sources import WORK, choose, load_sources

OUT = ROOT / "results/headerin_1827_20261126"
FRAME = ROOT / "results/commtrim_1761_20261125/PROTOCOL.json"
LEDGERS = ("notes/IDEAS.md", "data/research-map.json", "notes/EYE_FACTS.md")
LANGUAGES = ("en", "fi")
ARMS = ("book", "uniform")
GAPS = frozenset(range(4, 41, 3))
Z = 1.959963984540054
PREFLIGHT_CPU = process_time()


@cache
def start():
    return read(OUT / "START.json")


def elapsed():
    return awake() - start()["start_awake"]


def tick():
    limit = start()["hard_awake_seconds"]
    resume = read(OUT / "RESUME.json") if elapsed() >= limit else None
    if 0 <= elapsed() < limit:
        return
    if resume and awake() < resume["deadline_awake"]:
        return
    raise TimeoutError(f"Step 1827 exceeded its measured awake limit at {elapsed():.3f}s")


def checkpoint(name, **data):
    path = OUT / f"{name}.json"
    if path.exists():
        raise FileExistsError(path)
    tick()
    record = dict(utc=utc(), awake_seconds=round(elapsed(), 3),
                  cpu_seconds=round(process_time() - PREFLIGHT_CPU, 3), **data)
    write(path, record)
    print(name, record.get("status", ""), record["awake_seconds"], record["cpu_seconds"], flush=True)
    return record


def begin(name):
    tick()
    disk = disk_usage(ROOT).free
    assert disk > 6 * 2**30
    if not (OUT / f"{name}_START.json").exists():
        checkpoint(f"{name}_START", status="RUNNING", free_bytes=disk)


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args], cwd=ROOT,
                                   text=True, timeout=45).strip()


def seed(*parts):
    label = "/".join(map(str, ("HEADERIN1827", *parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "big")


@cache
def frame():
    return read(FRAME)["framing"]


def stage0():
    begin("STAGE0")
    pattern = (r"first[- ](glyph|move|letter)|header.{0,38}(same deck|first move|surviv|encipher)"
               r"|enciphered by the same deck|header values encode the message length"
               r"|header sets a ring-clock offset|literal RNG seed|1228-LITERAL_HEADER_GRAY"
               r"|the shared deck decodes c0")
    candidates = []
    for path in LEDGERS:
        with (ROOT / path).open() as stream:
            for number, line in enumerate(stream, 1):
                match = re.search(pattern, line, re.I)
                if match:
                    candidates.append(dict(path=path, line=number, match=match.group(0)))
    lines = read_eye(25)
    glyphs = tuple(line[0] for line in lines)
    assert glyphs == FIRST and len(set(glyphs)) == 9
    assert all(line[1] == 66 for line in lines)
    body = [line[1:] for line in lines]
    splits = opening_splits(body, opening_pairs(body))
    assert [list(pair) for pair in opening_pairs(body)] == frame()["opening_pairs"]
    assert splits == frame()["opening_tree"] and tuple(frame()["lengths"]) == LENGTHS
    assert tuple((depth, tuple(sorted(i for group in groups for i in group))) for depth, groups in splits) == BRANCHES
    # Known-key fixtures on deterministic synthetic text, separate from the frozen experiment.
    generate = source_builder(frame())
    corpus = [Random(seed("fixture", i)).randrange(27) for i in range(512)]
    text, _ = generate(corpus, seed("fixture", "source"), "P")
    text = [[i, *line] for i, line in enumerate(text)]
    controls = {}
    for law in ("L1249", "W4"):
        inputs = key(law, seed("fixture", law, "bank"), seed("fixture", law, "key"))
        cipher = roundtrip(text, *inputs)
        assert [line[:cap + 1] for line, cap in zip(cipher, CAPS)] == prefix_cipher(text, *inputs)
        controls[law] = dict(messages=len(cipher), glyphs=sum(map(len, cipher)), exact=True)
    checkpoint("STAGE0", status="PASS", ledger_ref=git("rev-parse", "HEAD"), ledger_candidates=candidates,
               exact_repeat=False,
               nearest_prior="Opaque-header bootstrap and carried LC4 used other decks/cribs and did not measure survival of nine distinct first moves.",
               first_glyphs=dict(zip(NAMES, glyphs)), common_next=66, pairs=frame()["opening_pairs"],
               openings=splits, frame_pin=pin(FRAME), controls=controls)


def freeze():
    begin("FREEZE")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    audit = choose(git("rev-parse", "HEAD"), tick)
    checkpoint("SOURCES", status="PASS", **audit)
    protocol = dict(
        stages="Only Stage 0's supplied-key fixtures predate this freeze. All trial streams are disjoint by seed labels.",
        pins=[pin(ROOT / f"scripts/{name}.py") for name in (
            "hi1827_run", "hi1827_model", "hi1827_sources", "el1774_model", "nj1775_model",
            "eg1279_generator", "cz1760_packets", "cz1759_sources", "fm1577_common")],
        frame=pin(FRAME), input=pin(TRIGRAMS), sources=pin(OUT / "SOURCES.json"),
        survival="All five branch groups visibly agree through their full observed lengths. Fork inequality and exact glyph identities are outside this event. Lengths are censored at each target.",
        branches=BRANCHES, laws=LAWS, languages=LANGUAGES, arms=ARMS,
        layout="Uniform labeled 27-site non-adjacent 83-cycle bank from 1775, one shuffled common reset deck, emit then +1 then row perturbation. Raw laws, with no adjacent-double filtering.",
        moves="Use raw 1774 priors. L1249 samples uniformly over identity, a 3-cycle, or two swaps with cycle-shape multiplicities. W4/W6/W8 choose an exact support and uniform derangement. All four bounded laws pin letter a to identity. Free has independent uniform permutations for every letter.",
        text="Two audited works per language, alternated by index. Use the middle half, NFKD a-z plus space, and 1279 P-tree prose with forced unequal sibling letters at forks. Book arm samples nine distinct a-z letters without replacement, weighting each step by remaining sentence-initial frequencies in the same book. Uniform arm uses nine distinct a-z letters with uniform weights.",
        validation_per_law=200,
        validation="Full 1,036-glyph reference encryption vs truncated rotating array, pairwise ciphertext counter, and backward shared-site clause. Validate 50 of each language/header-arm cell per law.",
        allocation_n=2000, rare_allocation_trigger=0.02, primary_n=8000, rare_primary_n=20000,
        allocation="Per cell, the separate 2,000-draw stream routes rates <=2% to 20,000 fresh primary draws and all others to 8,000. Only the primary stream enters Wilson intervals.",
        wilson_z=Z, incompatibility_upper=0.001,
        incompatibility="Evaluate per language and arm. Call a rule incompatible for both primary languages only if both primary Wilson upper limits are <=0.001. The uniform-distinct arm is sensitivity. Quote point event-probability ratios to L1249 where the baseline has hits.",
        fresh_l1249_n=60000,
        correctness="For each language, its fresh book-weighted L1249 point estimate must fall in the corresponding main Wilson interval. Fresh seeds are distinct from allocation, calibration and pilot.",
        pilot_n=10, pilot_cutoff=4, pilot_pass_inside=8, pilot_pass_outside=9,
        pilot="Every practice cell pairs INSIDE and OUTSIDE via the same reset, rows, bank and book-opening bodies. INSIDE inserts the nine weighted distinct first letters with moves. OUTSIDE draws nine distinct glyphs uniformly independent of the deck and prepends them without moves. Both use the first 40 body glyphs and unconditioned decks.",
        pilot_statistic="Score = two times the number of first-glyph returns at gaps 4,7,...,40 minus the number in other gaps 1–40. INSIDE clears at >=4; OUTSIDE clears below 4. Require all four law/language cells.",
        eye_null="On pilot pass only, compute the score once on the nine Eye prefixes. Enumerate the exact one-sided tail over uniformly assigned ordered distinct first glyphs, holding the observed body prefixes fixed.",
        seed_scheme="First unsigned big-endian 64 bits of SHA-256 of slash-joined HEADERIN1827 and labels in the frozen scripts.",
    )
    checkpoint("PROTOCOL", status="FROZEN", **protocol)


@cache
def protocol():
    config = read(OUT / "PROTOCOL.json")
    commit = git("log", "-1", "--format=%H", "--", str(OUT.relative_to(ROOT) / "PROTOCOL.json"))
    assert commit, "Commit the protocol before drawing decks"
    paths = [*config["pins"], config["frame"], config["input"], config["sources"]]
    assert all(pin(ROOT / spec["path"]) == spec for spec in paths)
    return config


def distinct_weighted(rng, weights):
    available = list(range(26))
    weights = list(weights)
    result = []
    for _ in range(9):
        index = rng.choices(range(len(weights)), weights=weights)[0]
        weights.pop(index)
        result.append(available.pop(index))
    return result


@cache
def sources():
    return load_sources(read(OUT / "SOURCES.json"))


@cache
def builder(lengths):
    return source_builder(frame(), lengths)


def practice(stage, law, language, arm, index, full=False, pilot=False):
    # Pair language/arm draws across rules and use distinct streams for each stage.
    label = (stage, language, arm, index)
    corpus, weights = sources()[language][index % len(sources()[language])]
    lengths = LENGTHS if full else (40,) * 9 if pilot else tuple(cap + 1 for cap in CAPS)
    if not full and not pilot:
        # Each longest branch needs one extra body cell to witness its exact fork.
        assert min(lengths) >= 6
    # Keep all source draws and fork assignments invariant under truncation.
    text, _ = builder(LENGTHS)(corpus, seed(*label, "opening"), "P")
    rng = Random(seed(*label, "first"))
    first = distinct_weighted(rng, weights) if arm == "book" else rng.sample(range(26), 9)
    assert len(set(first)) == 9
    text = [[header, *line[:size]] for header, line, size in zip(first, text, lengths, strict=True)]
    inputs = key(law, seed(*label, "bank"), seed(*label, law, "moves"))
    return text, inputs


def validate():
    p = protocol()
    begin("VALIDATION")
    results = {}
    for law in LAWS:
        digest = sha256()
        cells, glyphs = 0, 0
        for language, arm in product(LANGUAGES, ARMS):
            for i in range(p["validation_per_law"] // 4):
                tick()
                full, inputs = practice("validation", law, language, arm, i, full=True)
                short, _ = practice("validation", law, language, arm, i)
                assert short == [line[:cap + 2] for line, cap in zip(full, CAPS, strict=True)]
                cipher = roundtrip(full, *inputs)
                expected = [line[:cap + 1] for line, cap in zip(cipher, CAPS)]
                assert expected == prefix_cipher(short, *inputs)
                count = branch_lengths(expected)
                if law == "free":
                    assert count == branch_lengths(early_free_cipher(short, *inputs))
                assert count == independent_lengths(cipher) == first_move_lengths(full, inputs[1], inputs[2])
                digest.update(bytes(count))
                cells += 1
                glyphs += sum(map(len, cipher))
        results[law] = dict(decks=cells, full_glyphs=glyphs, branch_length_sha256=digest.hexdigest())
    checkpoint("VALIDATION", status="PASS", laws=results)


def wilson(count, n):
    rate = count / n
    d = 1 + Z**2 / n
    midpoint = (rate + Z**2 / (2*n)) / d
    radius = Z * sqrt(rate*(1-rate)/n + Z**2/(4*n*n)) / d
    return [max(0.0, midpoint - radius), min(1.0, midpoint + radius)]


def simulate(stage, law, language, arm, n):
    depths = tuple(depth for depth, _ in BRANCHES)
    hist = [[0] * (depth + 1) for depth in depths]
    digest = sha256()
    successes = 0
    run_cipher = early_free_cipher if law == "free" else prefix_cipher
    cpu_start = process_time()
    for index in range(n):
        if index % 128 == 0:
            tick()
        text, inputs = practice(stage, law, language, arm, index)
        lengths = branch_lengths(run_cipher(text, *inputs))
        digest.update(bytes(lengths))
        successes += lengths == depths
        for bins, length in zip(hist, lengths):
            bins[length] += 1
    assert all(sum(bins) == n for bins in hist)
    return dict(n=n, hits=successes, rate=successes/n, wilson95=wilson(successes, n),
                branch_histograms=hist, branch_length_sha256=digest.hexdigest(),
                cpu_seconds=round(process_time() - cpu_start, 3))


def cell_name(law, language, arm):
    return f"{language}/{arm}/{law}"


def stage1():
    p = protocol()
    assert read(OUT / "VALIDATION.json")["status"] == "PASS"
    begin("STAGE1")
    cells = {}
    for language, arm, law in product(LANGUAGES, ARMS, LAWS):
        label = cell_name(law, language, arm)
        allocation = simulate("allocation", law, language, arm, p["allocation_n"])
        n = p["rare_primary_n"] if allocation["rate"] <= p["rare_allocation_trigger"] else p["primary_n"]
        result = simulate("primary", law, language, arm, n)
        result["incompatible"] = result["wilson95"][1] <= p["incompatibility_upper"]
        cells[label] = dict(allocation=allocation, primary=result)
        print(label, f'{result["hits"]}/{n}', flush=True)
    correctness = {}
    for language in LANGUAGES:
        fresh = simulate("known-l1249", "L1249", language, "book", p["fresh_l1249_n"])
        lower, upper = cells[cell_name("L1249", language, "book")]["primary"]["wilson95"]
        fresh["within_primary_interval"] = lower <= fresh["rate"] <= upper
        correctness[language] = fresh
    for language, arm, law in product(LANGUAGES, ARMS, LAWS):
        baseline = cells[cell_name("L1249", language, arm)]["primary"]["rate"]
        row = cells[cell_name(law, language, arm)]["primary"]
        row["ratio_to_l1249"] = row["rate"] / baseline if baseline else None
    passes = all(row["within_primary_interval"] for row in correctness.values())
    checkpoint("STAGE1", status="PASS" if passes else "CALIBRATION_MISS", cells=cells,
               fresh_l1249=correctness, exact_free_bound=1/N**8)


def weight(header, body):
    return sum((2 if t in GAPS else -1) for t, glyph in enumerate(body, 1) if glyph == header)


def return_score(cipher):
    assert all(len(row) == 41 for row in cipher)
    return sum(weight(row[0], row[1:]) for row in cipher)


def distinct_null(bodies, observed):
    """Count header assignments by exact subset and total score."""
    n = len(bodies)
    all_assigned = (1 << n) - 1
    table = [Counter() for _ in range(1 << n)]
    table[0][0] = 1
    for glyph in range(N):
        scores = [weight(glyph, body) for body in bodies]
        for mask in range(all_assigned - 1, -1, -1):
            if not table[mask]:
                continue
            for i, score in enumerate(scores):
                bit = 1 << i
                if not mask & bit:
                    out = table[mask | bit]
                    for prior, count in table[mask].items():
                        out[prior + score] += count
    distribution = table[all_assigned]
    assert sum(distribution.values()) == prod(range(N-n+1, N+1))
    return sum(count for score, count in distribution.items() if score >= observed), distribution


def stage2():
    p = protocol()
    begin("STAGE2")
    pilot = {}
    for language, law in product(LANGUAGES, ("L1249", "W4")):
        inside, outside = [], []
        for index in range(p["pilot_n"]):
            tick()
            text, inputs = practice("premise", law, language, "book", index, pilot=True)
            inside.append(return_score(encrypt(text, *inputs)))
            bodies = encrypt([line[1:] for line in text], *inputs)
            headers = Random(seed("premise", language, index, "outside")).sample(range(N), 9)
            outside.append(return_score([[header, *body] for header, body in zip(headers, bodies)]))
        above = sum(score >= p["pilot_cutoff"] for score in inside)
        below = sum(score < p["pilot_cutoff"] for score in outside)
        pilot[f"{language}/{law}"] = dict(
            inside_scores=inside, outside_scores=outside, inside_at_or_above=above, outside_below=below,
            passed=above >= p["pilot_pass_inside"] and below >= p["pilot_pass_outside"],
        )
    passed = all(row["passed"] for row in pilot.values())
    checkpoint("PILOT", status="PASS" if passed else "UNPOWERED", cells=pilot)
    eye = None
    if passed:
        tick()
        cipher = read_eye(40)
        observed = return_score(cipher)
        bodies = [line[1:] for line in cipher]
        tail, distribution = distinct_null(bodies, observed)
        total = sum(distribution.values())
        enriched = sum(line[0] == line[gap] for line in cipher for gap in GAPS)
        other = sum(line[0] == line[gap] for line in cipher for gap in set(range(1, 41)) - GAPS)
        eye = dict(enriched=enriched, other=other, score=observed, numerator=tail,
                   denominator=total, p=tail/total, distribution=distribution)
    checkpoint("STAGE2", status="MEASURED" if passed else "EYE_COUNT_CLOSED", eye=eye)


def stage3():
    protocol()
    begin("STAGE3")
    main = read(OUT / "STAGE1.json")
    stage2_result = read(OUT / "STAGE2.json")
    cuts = {label: dict(n=cell["primary"]["n"], hits=cell["primary"]["hits"],
                        kept=cell["primary"]["rate"], wilson95=cell["primary"]["wilson95"],
                        removed=1-cell["primary"]["rate"])
            for label, cell in main["cells"].items() if label.rsplit("/", 1)[1] in ("W4", "W6")}
    checkpoint("STAGE3", status="PASS", width_cuts=cuts, premise_pilot=stage2_result["status"],
               clause="The first moves of the nine distinct header letters leave unchanged every card read during each branch's shared opening, relative to one another along that branch.",
               exact="For every branch and every common body letter, trace the reader back through the preceding common body moves to the post-first-move site s. The first-row pull values T_h[s] are equal for all messages in that branch.",
               no_key_fit=True, readable_eye_text=False)


if __name__ == "__main__":
    environment(WORK)
    commands = {"stage0": stage0, "freeze": freeze, "validate": validate,
                "stage1": stage1, "stage2": stage2, "stage3": stage3}
    commands[sys.argv[1]]()
