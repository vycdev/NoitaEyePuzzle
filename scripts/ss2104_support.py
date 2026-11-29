"""Rank, count, and test ciphertext-only supports for the second mover."""

from collections import Counter
from functools import cache
from itertools import combinations
from math import comb, isfinite, sqrt
from pathlib import Path
from random import Random
import sys
import time

from dh2050_build import FLAGS
from wm2068_sheets import seed

from ss2104_runtime import (BUILD, DEV, OUT, PRIOR, ROOT, ROOT_SEED, WORK, begin, book_source, check,
                            checkpoint, configure, copy_local, model, pin, read, runtime, verify, write)

PROGRAM = BUILD / "ss2104-v1"
WIDTHS = tuple(range(4, 13))
OPENED = ((2099, PRIOR / "STAGE2_INPUTS.json", ("P-EN1", "P-EN2", "G-EN2", "P-FI1", "G-FI1", "R-FI")),
          (2096, DEV / "STAGE1_INPUTS.json", model.DEV))


def projection(packet):
    return {key: packet[key] for key in ("glyphs", "space", "space_pull", "extra")}


def wire(packet):
    bodies = packet["glyphs"]
    rows = [(packet["space"], packet["extra"], len(bodies)), packet["space_pull"],
            *((len(body), *body) for body in bodies)]
    return "\n".join(" ".join(map(str, row)) for row in rows) + "\n"


def quantize(votes):
    mean = sum(votes) / len(votes)
    sd = sqrt(sum((value - mean) ** 2 for value in votes) / len(votes))
    return [round(20 * (value - mean) / sd - 12) if sd > 1e-15 else -12 for value in votes]


def best_supports(weights, widths=WIDTHS, limit=10):
    pools = [[] for _ in range(max(widths) + 1)]
    pools[0] = [(0, ())]
    for site, value in enumerate(weights):
        for size in range(min(site + 1, max(widths)), 0, -1):
            choices = [(score + value, slots + (site,)) for score, slots in pools[size - 1]]
            pools[size] = sorted(pools[size] + choices, key=lambda row: (-row[0], row[1]))[:limit]
    return sorted(((-value, size, slots) for size in widths for value, slots in pools[size]))[:limit]


def exact_rank(weights, support, widths=WIDTHS):
    """Count higher-scoring or lexicographically earlier supports by subset-sum DP."""
    score = sum(weights[i] for i in support)
    hist = [Counter() for _ in range(max(widths) + 1)]
    hist[0][0] = 1
    for site, value in enumerate(weights):
        for size in range(min(site + 1, max(widths)), 0, -1):
            for subtotal, count in hist[size - 1].items():
                hist[size][subtotal + value] += count
    assert all(sum(hist[size].values()) == comb(len(weights), size) for size in widths)
    ahead = sum(count for size in widths for points, count in hist[size].items()
                if points > score or (points == score and size < len(support)))

    @cache
    def tied(start, remaining, value):
        if remaining == 0:
            return int(value == 0)
        if len(weights) - start < remaining or value < minimum[start][remaining] or value > maximum[start][remaining]:
            return 0
        return tied(start + 1, remaining, value) + tied(start + 1, remaining - 1, value - weights[start])

    minimum, maximum = [], []
    for start in range(len(weights) + 1):
        ordered = sorted(weights[start:])
        minimum.append([sum(ordered[:k]) for k in range(len(support) + 1)])
        maximum.append([0] + [sum(ordered[-k:]) for k in range(1, len(support) + 1)])
    start, remaining, value = 0, len(support), score
    for site in support:
        ahead += sum(tied(i + 1, remaining - 1, value - weights[i]) for i in range(start, site))
        start, remaining, value = site + 1, remaining - 1, value - weights[site]
    return ahead + 1


def run_rank(packet, folder, label, end):
    output, timing = runtime.sm.native([str(PROGRAM)], wire(packet), folder, label, end)
    eligible, compatible, *values = output.read_text().split()
    votes = list(map(float, values))
    assert len(votes) == model.N and all(isfinite(value) for value in votes)
    weights = quantize(votes)
    top = [dict(score=-score, support=list(support)) for score, _, support in best_supports(weights)]
    return dict(weights=weights, top10=top, margin=top[0]["score"] - top[1]["score"],
                comparisons=int(eligible), compatible=int(compatible), **timing)


def relabel(packet, label, per_body=True):
    rng = Random(seed(ROOT_SEED, "relabel", label, per_body))
    permutation = rng.sample(range(model.N), model.N)
    bodies = []
    for body in packet["glyphs"]:
        if per_body:
            permutation = rng.sample(range(model.N), model.N)
        bodies.append([permutation[value] for value in body])
    return dict(packet, glyphs=bodies)


def audit_schedules(output, schedules, sheet):
    key = sheet["key"]
    second = sheet["movers"][1]
    support = model.pull_support(key["moves"][second])
    reset = key["physical"]
    reset_slot = {glyph: p for p, glyph in enumerate(reset)}
    lines = iter(output.read_text().splitlines())
    options, comparisons = [], 0
    for schedule in schedules:
        fired, *relative = map(int, next(lines).split())
        pre, post = [[(int(a, 16) << 64) | int(b, 16)
                      for a, b in zip(fields[::2], fields[1::2], strict=True)]
                     for fields in (next(lines).split(), next(lines).split())]
        assert len(pre) == len(post) == model.N
        assert all(pre[glyph] & (1 << reset_slot[glyph]) for glyph in model.IDENTITY)
        if fired >= 0:
            assert schedule[fired] == "X"
            before = reset[:]
            for t in range(fired + 1):
                before = before[1:] + before[:1]
                if schedule[t] == "S":
                    before = [before[p] for p in key["moves"][model.SPACE]]
            assert relative == [reset_slot[glyph] for glyph in before]
            after = [before[p] for p in key["moves"][second]]
            assert all(post[glyph] & (1 << p) for p, glyph in enumerate(after))
        else:
            assert "X" not in schedule and not relative
        options.append((pre, post, relative))
    nonempty = 0
    for i, (pre, post, relative) in enumerate(options):
        if not relative:
            continue
        for j, (reference, _, _) in enumerate(options):
            if i == j:
                continue
            for glyph in model.IDENTITY:
                joined = pre[glyph] & reference[glyph]
                before = {p for p, base in enumerate(relative) if joined & (1 << base)}
                after = {p for p in model.IDENTITY if post[glyph] & (1 << p)}
                assert before and after
                if not before & after:
                    nonempty += 1
                    assert before & support and after & support
                comparisons += 1
    assert next(lines) == "PASS"
    assert next(lines, None) is None
    return dict(exact_support_implications=nonempty, cross_reset_glyph_checks=comparisons)


def proof_checks(end):
    cpu = 0.
    toy_count = 0
    widths = (2, 3, 4)
    for index in range(10):
        rng = Random(index + 2104)
        weights = [rng.randrange(-4, 5) for _ in range(9)]
        brute = sorted((-sum(weights[j] for j in support), size, support)
                       for size in widths for support in combinations(range(len(weights)), size))
        assert best_supports(weights, widths) == brute[:10]
        for position, (_, _, slots) in enumerate(brute, 1):
            assert exact_rank(weights, slots, widths) == position
            toy_count += 1
    sheet = model.load_sheet(WORK / "intake/roundtrip.json")
    packet = projection(model.packet(sheet, "STAGE0", "known-key", true=True))
    second = sheet["movers"][1]
    schedules = []
    for body in sheet["plain"]:
        path = []
        for letter in body[:52]:
            event = "X" if letter == second else "S" if letter == model.SPACE else "P"
            if event == "X" and "X" in path:
                break
            path.append(event)
        schedules.append("".join(path))
    folder = WORK / "rank-checks"
    out, timing = runtime.sm.native([str(PROGRAM), *schedules], wire(packet), folder, "known-schedule", end)
    checks = audit_schedules(out, schedules, sheet)
    cpu += timing["cpu_s"]
    original = run_rank(packet, folder, "original", end)
    renamed = run_rank(relabel(packet, "global-smoke", per_body=False), folder, "global-permutation", end)
    assert original["weights"] == renamed["weights"] and original["top10"] == renamed["top10"]
    cpu += original["cpu_s"] + renamed["cpu_s"]
    return dict(exact_subset_ranks=toy_count, known_schedule_clocks=sum(map(len, schedules)),
                known_schedule_bodies=len(schedules), global_glyph_permutation_invariant=True,
                cpu_s=cpu, **checks)


def freeze():
    end = begin("STAGE1_FREEZE")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    source = ROOT / "scripts/ss2104_rank.cpp"
    runtime.build.command([*FLAGS, str(source), "-o", str(PROGRAM)], end)
    started = time.process_time()
    checks = proof_checks(end)
    checks["parent_cpu_s"] = time.process_time() - started
    books = {book: book_source(book) for _, _, names in OPENED for book in names}
    checkpoint("STAGE1_PROTOCOL", status="FROZEN", solver="ss2104-v1", seed_namespace=ROOT_SEED,
               opened_cases={str(step): list(books) for step, _, books in OPENED},
               inputs=["glyphs", "space site", "space pull", "second site", "advance fixed at one"],
               shadow=dict(cuts=[12, 20, 28, 36, 44, 52], beam_per_stratum=64, retain_per_stratum=8,
                           action_prior=dict(passive=.76, space=.17, extra=.07), min_post_fire_clocks=4,
                           max_word=20, cross_pair_weight="(2 + min(observed common prefix, 8)) / 10",
                           evidence="Intersect reset-coordinate masks across consistent prefix histories, and "
                                    "post-fire masks when a common prefix includes the hypothesized first fire. "
                                    "Vote for pre/post slot candidates when cross-body narrowing yields an overlap "
                                    "deficit relative to random slots. Discount broad masks and subtract a .15-weight "
                                    "vote for unchanged coincident singletons."),
               rank=dict(widths=WIDTHS, units="round(20 * per-card z-score - 12), or -12 for a flat vector",
                         order="descending additive support score, smaller width, lexicographic slots",
                         candidate_count=sum(comb(model.N, width) for width in WIDTHS), exact_true_rank=True),
               controls=dict(independent_glyph_permutation="Each body gets a fresh uniform permutation.",
                             separator16="One independently drawn width-16 space-only sheet per opened case, "
                                         "matched by book. A deterministic uniform eligible passive site is the decoy."),
               bar=dict(min_opened_hits=10, max_relabel_hits=3, sheets=14, top_k=10,
                        hit="one support covers at least 75% of true support cards",
                        separator16="report only: no true support exists",
                        early="second mover first fires by one-based clock 20 in at least five bodies"),
               seals="Seal ciphertext-only ranker outputs for all arms before evaluating opened truths.",
               checks=checks, books=books, pins=[*map(pin, (Path(__file__), source, PROGRAM,
                                             ROOT / "scripts/ss2104_runtime.py", OUT / "STAGE0.json",
                                             model.GEOMETRY, model.BOOK_INDEX, model.FINNISH_BOOK,
                                             ROOT / "scripts/tm2073_sheets.py", ROOT / "scripts/wc2048_sheets.py",
                                             *(path for _, path, _ in OPENED)))])


def archive_cases():
    for step, manifest, books in OPENED:
        specs = read(manifest)["cases"]
        for book in books:
            entry = specs[book]
            yield f"{step}-{book}", book, entry


def entry_json(spec):
    return read(ROOT / verify(spec)["path"])


def first_clocks(sheet):
    second = sheet["movers"][1]
    return [body.index(second) + 1 if second in body else None for body in sheet["plain"]]


def evaluate(row, support):
    overlaps = [len(set(option["support"]) & support) for option in row["top10"]]
    true_rank = exact_rank(row["weights"], tuple(sorted(support)))
    if true_rank <= 10:
        assert set(row["top10"][true_rank - 1]["support"]) == support
    covered = support & {card for option in row["top10"] for card in option["support"]}
    return dict(true_rank=true_rank, overlaps=overlaps, best_recall=max(overlaps) / len(support),
                union_recall=len(covered) / len(support), hit=any(4 * n >= 3 * len(support) for n in overlaps),
                hits=sum(4 * n >= 3 * len(support) for n in overlaps))


def single_control(book, label, source, end):
    info = model.books()[book]
    copy_local(source, WORK / "books" / f"pg{info['id']}.txt")
    model.tm.book_assets = model.local_book
    sheet = model.tm.draw(f"{ROOT_SEED}/separator16", label, book, lambda: check(end), extra=0)
    rng = Random(seed(ROOT_SEED, "decoy-site", label))
    decoy = rng.choice(sheet["eligible"])
    key = sheet["key"]
    packet = dict(glyphs=sheet["glyphs"], space=key["sites"][model.SPACE],
                  space_pull=key["moves"][model.SPACE], extra=key["sites"][decoy])
    return packet, sheet


def pilot():
    end = begin("STAGE1")
    frozen = read(OUT / "STAGE1_PROTOCOL.json")
    assert frozen["status"] == "FROZEN" and not (OUT / "STAGE1_SEAL.json").exists()
    for spec in (*frozen["pins"], *frozen["books"].values()):
        verify(spec)
    started = time.process_time()
    folder = WORK / "power"
    folder.mkdir(parents=True, exist_ok=True)
    output, total_cpu = {}, 0.
    for label, book, entry in archive_cases():
        packet = projection(entry_json(entry["packet"]))
        single, control = single_control(book, label, frozen["books"][book], end)
        control_path = folder / f"{label}-separator16-certificate.json"
        write(control_path, control)
        output[label] = {}
        for arm, supplied in (("opened", packet), ("relabelled", relabel(packet, label)), ("separator16", single)):
            result = run_rank(supplied, folder, f"{label}-{arm}", end)
            total_cpu += result["cpu_s"]
            path = folder / f"{label}-{arm}.json"
            write(path, result)
            output[label][arm] = pin(path)
        output[label]["separator16_certificate"] = pin(control_path)
        checkpoint("STAGE1_PROGRESS", status="RUNNING", completed=len(output), rank_cpu_s=total_cpu)
    checkpoint("STAGE1_SEAL", status="SEALED", outputs=output)

    rows = {}
    strata = {"early": Counter(), "late": Counter()}
    for label, _, entry in archive_cases():
        check(end)
        sheet = model.load_sheet(ROOT / verify(entry["answer"])["path"])
        clocks = first_clocks(sheet)
        early = sum(clock is not None and clock <= 20 for clock in clocks)
        support = model.pull_support(sheet["key"]["moves"][sheet["movers"][1]])
        arm_rows = {arm: entry_json(output[label][arm]) for arm in ("opened", "relabelled", "separator16")}
        row = dict(first_clocks=clocks, bodies_by_clock20=early, true_support=sorted(support),
                   answer=entry["answer"])
        for arm, result in arm_rows.items():
            compact = {key: result[key] for key in ("margin", "comparisons", "compatible", "cpu_s")}
            compact["first"] = result["top10"][0]
            if arm != "separator16":
                compact.update(evaluate(result, support))
            row[arm] = compact
        group = strata["early" if early >= 5 else "late"]
        group.update(sheets=1, opened_hits=row["opened"]["hit"], relabelled_hits=row["relabelled"]["hit"])
        rows[label] = row
    opened_hits = sum(row["opened"]["hit"] for row in rows.values())
    relabelled_hits = sum(row["relabelled"]["hit"] for row in rows.values())
    passed = opened_hits >= 10 and relabelled_hits <= 3
    checkpoint("STAGE1", status="PASS" if passed else "FAIL", rows=rows, opened_hits=opened_hits,
               relabelled_hits=relabelled_hits, separator16_sheets=len(rows), ranks_cpu_s=total_cpu,
               parent_cpu_s=time.process_time() - started, strata=strata)


if __name__ == "__main__":
    configure()
    assert len(sys.argv) == 2 and sys.argv[1] in ("freeze", "pilot")
    {"freeze": freeze, "pilot": pilot}[sys.argv[1]]()
