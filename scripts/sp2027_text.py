"""Mine held-out shared headers and price their practice-sheet schedules."""
from collections import Counter, defaultdict
from bisect import bisect_left, insort
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
from random import Random
import re
from statistics import mean, median
import unicodedata

import numpy as np
from pysat.examples.rc2 import RC2
from pysat.formula import WCNF

from cz1759_sources import normalize
from ft1578_runtime import ROOT, read, write
from fs1883_geometry import forks
from ls1748_data import encode as tokens
from nj1775_run import parse_body
import wl2011_cases

from sp2027_model import (
    MAX_WORD, SCALE, Schedule, clock_cut, edges, ends_for, fork_cells, prefix_edges,
    transition_table,
)
from sp2027_run import (
    ALPHA, BINARY, DRAWS, OUT, RUNGS, WORK, begin, books, check, geometry,
    pack, pin, rank, receipt, save_sheet, seed, source, tie_audit, utc,
)

DEPTHS = (2, 5, 9, 20, 24)
TOLERANCE = 2
MAX_GROUPS = 200
MIN_GROUPS = 20
REPLICATES = 1999
KEY_DRAWS = 32
TIER_NAMES = ("heading/sentence/paragraph", "printed line", "word start", "any letter")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)


@dataclass(slots=True)
class Edition:
    name: str
    text: str
    starts: list


@cache
def edition(label):
    raw = source(books()["plant_specs"][label]["raw"])
    _, body, _ = re.split(r"^\*\*\*[^\S\n]*(?:START|END) OF [^\n]+\*\*\*[^\S\n]*$",
                          raw, maxsplit=2, flags=re.M)
    decomposed = unicodedata.normalize("NFKD", body)
    bare = "".join(c for c in decomposed if not unicodedata.combining(c))
    matches = list(re.finditer(r"[a-z]+", bare, re.IGNORECASE | re.ASCII))
    words, refs = [], []
    last_end = offset = 0
    for match in matches:
        gap = bare[last_end:match.start()]
        word = match[0].lower()
        formulaic = (not words or re.search(r"[.!?…]", gap) or re.search(r"\n\s*\n", gap)
                     or re.search(r"\n\s*[0-9]+[.)]", gap))
        tier = 0 if formulaic else 1 if "\n" in gap else 2
        refs.append((offset, tier))
        words.append(word)
        offset += len(word) + 1
        last_end = match.end()
    text = " ".join(words)
    assert text == normalize(body)
    return Edition(label, text, refs)


def span(book, arm):
    mid = len(book.text) // 2
    return (0, mid - 150) if arm == "measure" else (mid + 150, len(book.text))


def pick_pool(language, arm, tier):
    for label in (language + "0", language + "1"):
        book = edition(label)
        lo, hi = span(book, arm)
        for t, kind in book.starts:
            if lo <= t <= hi - max(LENGTHS) and kind <= tier:
                yield book.text[t:t + DEPTHS[-1] + TOLERANCE + 1], label, t
        if tier == 3:
            for t in range(lo + 1, hi - max(LENGTHS) + 1):
                if book.text[t - 1] != " " and book.text[t] != " ":
                    yield book.text[t:t + DEPTHS[-1] + TOLERANCE + 1], label, t


@dataclass(slots=True)
class Node:
    depth: int
    lo: int
    hi: int
    children: list


def trie(pool, lo, hi, depth=0):
    a, b = pool[lo][0], pool[hi - 1][0]
    while depth < len(a) and a[depth] == b[depth]:
        depth += 1
    children = []
    if depth < len(a):
        start = lo
        for stop in range(lo + 1, hi):
            if pool[stop][0][depth] == pool[start][0][depth]:
                continue
            children.append(trie(pool, start, stop, depth + 1))
            start = stop
        children.append(trie(pool, start, hi, depth + 1))
    return Node(depth, lo, hi, children)


def plans(root, tolerance):
    """Index the two deep triples by the compatible shallow branch routes."""
    left, right = defaultdict(list), defaultdict(list)

    def near(node, d, degree):
        return node.depth >= 1 and abs(node.depth - d) <= tolerance and len(node.children) >= degree

    def visit(n, ancestors):
        if near(n, 24, 3):
            for split, child in ancestors:
                if near(split, 2, 2):
                    left[split.lo, split.hi, split.depth].append((child, n))
        if near(n, 20, 3):
            for i, (split, child) in enumerate(ancestors):
                if not near(split, 2, 2):
                    continue
                for j, (five, bchild) in enumerate(ancestors[i + 1:], i + 1):
                    if not near(five, 5, 3):
                        continue
                    for nine, cchild in ancestors[j + 1:]:
                        if near(nine, 9, 2):
                            right[split.lo, split.hi, split.depth].append(
                                (child, five, bchild, nine, cchild, n))
        for child in n.children:
            visit(child, (*ancestors, (n, child)))

    visit(root, ())
    out = []
    for node, left_runs in left.items():
        for achild, a in left_runs:
            for bchild, five, r5, nine, r9, twenty in right.get(node, ()):
                if achild is not bchild:
                    out.append((node[2], five, r5, nine, r9, twenty, a))
    return out


def describe(rows):
    glyphs = [edition(book).text[offset:offset + 27] for book, offset in rows]
    d = {(i, j): f for i, j, f in forks(glyphs)}
    actual = [d[0, 3], d[3, 4], d[4, 6], d[6, 7], d[0, 1]]
    expected = geometry()[0]["opening_pairs"]
    target_at = dict(zip(DEPTHS, actual, strict=True))
    assert all(d[i, j] == target_at[depth] for i, j, depth in expected)
    return actual, [(glyphs[i][:depth]) for i, depth in zip((0, 3, 4, 6, 0), actual)]


def source_groups(language, arm, goal):
    """Greedily take nonoverlapping passages and unique deep header pairs."""
    accepted, exploration = [], []
    used_templates = set()
    offsets = defaultdict(list)

    def overlaps(a, used):
        # Every passage can be emitted at the longest body length.
        idx = bisect_left(used, a - max(LENGTHS) + 1)
        return idx < len(used) and used[idx] < a + max(LENGTHS)

    for tier in range(len(TIER_NAMES)):
        if len(accepted) >= goal:
            return accepted, exploration
        check()
        pool = sorted(pick_pool(language, arm, tier))
        tree = trie(pool, 0, len(pool))
        for tolerance in (0, TOLERANCE):
            if len(accepted) >= goal:
                return accepted, exploration
            routes = plans(tree, tolerance)
            rng = Random(seed(f"groups/{language}/{arm}/{tier}/{tolerance}"))
            rng.shuffle(routes)
            initial = len(accepted)
            tried = Counter()
            for index, (root, five, r5, nine, r9, twenty, twentyfour) in enumerate(routes):
                if index % 1024 == 0:
                    check()
                template = (pool[twenty.lo][0][:twenty.depth], pool[twentyfour.lo][0][:twentyfour.depth])
                if template in used_templates or tried[template] >= 8:
                    continue
                tried[template] += 1
                for _ in range(12):
                    a = rng.sample(twentyfour.children, 3)
                    b, c = rng.sample([n for n in five.children if n is not r5], 2)
                    d = rng.choice([n for n in nine.children if n is not r9])
                    e = rng.sample(twenty.children, 3)
                    refs = []
                    for n in (*a, b, d, c, *e):
                        ref = None
                        start = rng.randrange(n.lo, n.hi)
                        for look in range(min(30, n.hi - n.lo)):
                            _, book, offset = pool[n.lo + (start - n.lo + look) % (n.hi - n.lo)]
                            if (not overlaps(offset, offsets[book])
                                and not any(label == book and abs(offset - t) < max(LENGTHS)
                                            for label, t in refs)):
                                ref = (book, offset)
                                break
                        if ref is None:
                            break
                        refs.append(ref)
                    if len(refs) != len(LENGTHS):
                        continue
                    actual, headers = describe(refs)
                    assert actual == [root, five.depth, nine.depth, twenty.depth, twentyfour.depth]
                    accepted.append(dict(rows=refs, depths=actual, tier=tier, tolerance=tolerance,
                                         header_hash=sha256("\n".join(headers).encode()).hexdigest()))
                    used_templates.add(template)
                    for book, offset in refs:
                        insort(offsets[book], offset)
                    break
                if len(accepted) >= goal:
                    break
            exploration.append(dict(tier=tier, tolerance=tolerance, candidates=len(pool),
                                    structural_routes=len(routes), templates_tried=len(tried),
                                    max_routes_per_template=8, added=len(accepted) - initial))
            print(language, arm, tier, tolerance, len(pool), len(routes), len(accepted), flush=True)
        del tree, pool
    return accepted, exploration


def near_boundary(text, depth, left):
    """At a space, use the following letter. Otherwise use the fork letter."""
    return (text[depth] == " " or text[depth - 1] == " "
            or (text[depth - 2] if depth >= 2 else left) == " ")


def fork_rates(groups, seed_label):
    """One vote per fork, then per group, with labels shuffled within each group."""
    tree = geometry()[0]["opening_tree"]
    rows = [([branch[0] for branch in children], depth) for depth, children in tree]
    events = [(i, b, len(children)) for i, (children, _) in enumerate(rows) for b in children]
    n = len(groups)
    if not n:
        return None
    truth = np.array([[[near_boundary(text, depths[i], left) for text, left in zip(lines, context)]
                       for i, _, _ in events] for lines, depths, context in groups], np.float64)
    event_ids = np.arange(len(events))
    roles = np.array([b for _, b, _ in events])
    weights = np.array([1 / (5 * children) for _, _, children in events])
    group_stats = truth[:, event_ids, roles] @ weights
    expected = truth.mean(axis=2) @ weights
    observed = float(group_stats.mean())
    control = float(expected.mean())
    rng = np.random.default_rng(seed(seed_label))
    exceed = 0
    for _ in range(REPLICATES):
        perms = rng.permuted(np.broadcast_to(np.arange(9), (n, 9)), axis=1)
        result = (truth[np.arange(n)[:, None], event_ids[None, :], perms[:, roles]] @ weights).mean()
        exceed += result >= observed - 1e-12
    per_fork = []
    for i, (_, target) in enumerate(rows):
        chosen = [j for j, (f, _, _) in enumerate(events) if f == i]
        per_fork.append(dict(eye_depth=target,
                             observed=float(truth[:, chosen, roles[chosen]].mean()),
                             shuffled_control=float(truth[:, chosen, :].mean())))
    return dict(groups=n, observed=observed, shuffled_control=control, difference=observed - control,
                upper_p=(exceed + 1) / (REPLICATES + 1), per_fork=per_fork)


def pilot(language):
    """Run the matched shuffle analysis on a planted 200-group positive control."""
    rng = Random(seed(f"boundary-pilot/{language}"))
    original, _ = geometry()
    tree = original["opening_tree"]
    groups = []
    for _ in range(MAX_GROUPS):
        lines = [[""] * 40 for _ in range(9)]
        # Each prefix class has one symbol. Fork children draw unequal symbols.
        forced = {i: {depth - 1 for depth, children in tree for c in children if i in c}
                  for i in range(9)}
        splits = {depth: {i: "xyz"[j] for j, child in enumerate(children) for i in child}
                  for depth, children in tree}
        classes = [list(range(9))]
        for t in range(40):
            if t in splits:
                groups_here = defaultdict(list)
                for i in range(9):
                    signature = tuple(lines[i][:t]), splits[t].get(i, "")
                    groups_here[signature].append(i)
                classes = list(groups_here.values())
            for members in classes:
                marked = [t in forced[i] for i in members]
                assert len(set(marked)) == 1
                value = " " if marked[0] else splits.get(t, {}).get(members[0], rng.choice("abcdefghi"))
                for i in members:
                    lines[i][t] = value
        lines = list(map("".join, lines))
        assert forks(lines) == list(map(tuple, original["opening_pairs"]))
        groups.append((lines, DEPTHS, [" "] * 9))
    result = fork_rates(groups, f"pilot-shuffled/{language}")
    assert result["observed"] == 1
    result["passed"] = result["upper_p"] <= .01 and result["difference"] >= .10
    return result


def material(group):
    return [edition(book).text[offset:offset + length]
            for (book, offset), length in zip(group["rows"], LENGTHS, strict=True)]


def with_context(group):
    return (material(group), group["depths"],
            [edition(book).text[offset - 1] if offset else " " for book, offset in group["rows"]])


def stage2():
    begin(2)
    receipt("BOUNDARY_RULE", status="FROZEN", positive_groups=MAX_GROUPS,
            power_gate="At least 10 percentage points above matched shuffle, upper p <= .01.",
            empirical_gate="At least 20 disjoint groups per language, upper p <= .025 in both.",
            primary_start_tiers=TIER_NAMES[:3],
            fallback="Mid-word excerpts can supplement pricing only.",
            allowed_depth_deviation=TOLERANCE, common_prefix_minimum=1,
            check="One weight per fork and group; within-group role shuffles; 1,999 replications.")
    pilots = {language: pilot(language) for language in ("en", "fi")}
    raw, holdout, details = {}, {}, {}
    for language in pilots:
        if pilots[language]["passed"]:
            raw[language], trial = source_groups(language, "measure", MAX_GROUPS)
        else:
            raw[language], trial = [], []
        holdout[language], extraction = source_groups(language, "price", 4)
        notes = dict(measurement_search=trial, holdout_search=extraction)
        primary = [g for g in raw[language] if g["tier"] < 3]
        if primary:
            notes["rates"] = fork_rates(list(map(with_context, primary)), f"real-shuffled/{language}")
        if len(primary) < len(raw[language]):
            notes["fallback_rates"] = fork_rates(list(map(with_context, raw[language])),
                                                  f"real-shuffled-fallback/{language}")
        details[language] = notes
    admissible = all(pilots[language]["passed"]
                     and sum(g["tier"] < 3 for g in raw[language]) >= MIN_GROUPS
                     and details[language]["rates"]["upper_p"] <= .025
                     and details[language]["rates"]["difference"] > 0 for language in pilots)
    write(WORK / "GROUPS.json", dict(measurement=raw, price=holdout))
    receipt("STAGE2", status="PASS", pilot=pilots, by_language=details, use_fork_prior=admissible,
            heldout_counts={lang: len(rows) for lang, rows in holdout.items()},
            groups=pin(WORK / "GROUPS.json"), tolerance=TOLERANCE,
            measurement_min_per_language=MIN_GROUPS,
            tiers=TIER_NAMES, depth_matching="Within-group line shuffle at each observed fork depth")


def length_model(language):
    specs = books()["training_pins"][language]
    model = [[0] * (MAX_WORD + 2) for _ in range(5)]
    chars = spaces = 0
    for spec in specs.values():
        _, body = parse_body(source(spec))
        chars += len(body)
        spaces += body.count(" ")
        previous = 0
        for word in body.split():
            length = min(len(word), MAX_WORD + 1)
            model[previous][length] += 1
            previous = next(i for i, cutoff in enumerate((3, 6, 10, MAX_WORD + 1), 1)
                            if length <= cutoff)

    unconditional = [sum(row[age] for row in model) for age in range(MAX_WORD + 2)]
    hazard = []
    for row in model:
        values = [(spaces + .5) / (chars + 1)]
        for age in range(1, MAX_WORD + 2):
            pooled = (unconditional[age] + .5) / (sum(unconditional[age:]) + 1)
            values.append((row[age] + 32 * pooled) / (sum(row[age:]) + 32))
        hazard.append(values)
    return dict(pins=specs, chars=chars, spaces=spaces, length_bigram_counts=model, hazard=hazard)


def frozen_prior():
    stage2 = read(OUT / "STAGE2.json")
    lang = {lang: length_model(lang) for lang in ("en", "fi")}
    use_forks = stage2["use_fork_prior"]
    for language, model in lang.items():
        ratio = [1, 1]
        if use_forks:
            row = stage2["by_language"][language]["rates"]
            groups = row["groups"]
            p, q = [(row[k] * groups + .5) / (groups + 1) for k in ("observed", "shuffled_control")]
            ratio = [(1 - p) / (1 - q), p / q]
        model["fork_likelihood_ratio"] = ratio
    return dict(status="FROZEN", utc=utc(), awake_seconds=round(check(), 3), by_language=lang,
                fork_prior=use_forks, score_unit_bits=1 / SCALE, max_word=MAX_WORD,
                score="Word-length bigram hazards, previous-length bins 1–3/4–6/7–10/11+, "
                      "32 unconditional pseudowords per age. Each tied bit is scored once in its "
                      "first clock/body context, with bigram state inherited along the canonical forest. "
                      "The summed quantized negative log weight ranks legal assignments.",
                ranks="Distinct assignments on the fixed historical clock/body extent through kth true "
                      "shared-prefix space, with no restriction on alternative terminal flag or count. "
                      "Full includes the ordinary tail. Report log2(1+strictly-better assignments).",
                practice_key_selection="For each selected source, use the first of 32 deterministic "
                                       "keys with at least 46 distinct shared-prefix space nodes "
                                       "inside the native detected-window cuts. If all 32 miss, "
                                       "keep the initial key and mark longer rungs unavailable. "
                                       "Selection does not score any candidate or truth.",
                copies="All 246 repaired pairs at their fixed Eye clocks, including equality paths "
                       "through cells outside the scored cut. No-adjacent and max-word apply inside the cut.",
                confidence="A deterministic tree tilt by mean score, with bounded weighting and "
                           "randomized Bernoulli acceptance. Exact Clopper–Pearson limits, "
                           "Bonferroni across all 48 planned ranks. An exact pruned enumeration "
                           "is used whenever it completes within 500,000 visits.",
                alpha_one_rank=ALPHA, draws=DRAWS, run_k=RUNGS,
                viability="At least three of four full ranks at or below 17 bits in each language.",
                branches=dict(cpu_seconds=345600, move_supplied_deck_cpu_seconds_approx=3,
                              threshold_log2=17),
                holdout=stage2["groups"], ties=pin(OUT / "TIES.json"), binary=pin(BINARY),
                scripts=[pin(ROOT / "scripts" / name) for name in
                         ("sp2027_run.py", "sp2027_model.py", "sp2027_text.py", "sp2027_rank.cpp")])


def project(lines, original, depths):
    """Preserve every native header and plant the specified copies in later text."""
    mapping = dict(zip(DEPTHS, depths, strict=True))
    layout = original | {
        "opening_pairs": [(i, j, mapping[d]) for i, j, d in original["opening_pairs"]],
        "opening_tree": [(mapping[d], children) for d, children in original["opening_tree"]],
    }
    raw = [list(tokens(text, 27)) for text in lines]
    groups, flags, split = wl2011_cases.source_parts(layout)
    fixed = {}
    for i, j, depth in layout["opening_pairs"]:
        for b in (i, j):
            for t in range(depth + 1):
                ident = flags[b, t]
                assert fixed.get(ident, raw[b][t]) == raw[b][t]
                fixed[ident] = raw[b][t]
    problem = WCNF()
    for clause in wl2011_cases.word_clauses(layout, flags, split, MAX_WORD):
        problem.append(list(clause))
    for g, cells in enumerate(groups, 1):
        if g in fixed:
            problem.append([g if fixed[g] == 26 else -g])
            continue
        yes = sum(raw[i][t] == 26 for i, t in cells)
        no = len(cells) - yes
        if yes:
            problem.append([g], weight=yes)
        if no:
            problem.append([-g], weight=no)
    with RC2(problem, solver="cadical195") as solver:
        assigns = solver.compute()
        if assigns is None:
            raise ValueError("Natural header and copy layout have no legal word schedule")
        space = {x for x in assigns if x > 0}
        edits = solver.cost
    choice = {}
    for g, cells in enumerate(groups, 1):
        if g in fixed:
            choice[g] = fixed[g]
        elif g in space:
            choice[g] = 26
        else:
            options = Counter(raw[i][t] for i, t in cells if raw[i][t] != 26)
            choice[g] = options.most_common(1)[0][0] if options else 0
    plain = [[choice[flags[i, t]] for t in range(len(row))] for i, row in enumerate(raw)]
    assert all(plain[i][t] == raw[i][t] for i, j, depth in layout["opening_pairs"]
               for i in (i, j) for t in range(depth + 1))
    assert forks(plain) == list(map(tuple, layout["opening_pairs"]))
    changed = [(i, t) for i, row in enumerate(raw) for t, a in enumerate(row) if plain[i][t] != a]
    changed_space = [(i, t) for i, t in changed if (raw[i][t] == 26) != (plain[i][t] == 26)]
    assert len(changed_space) == edits
    return plain, layout, changed, changed_space


def summarize(rows):
    summary = {}
    for language in ("en", "fi"):
        eligible = [row for row in rows if row["language"] == language]
        by_rung = {}
        for k in ("8", "16", "24", "32", "46", "full"):
            values = [row["ranks"][k] for row in eligible if k in row["ranks"]]
            by_rung[k] = dict(n=len(values), at_most_17=sum(v["band"][1] <= 17 for v in values),
                              above_17=sum(v["band"][0] > 17 for v in values))
            if values:
                by_rung[k].update(median=median(v["log2_position"] for v in values),
                                  band=[median(v["band"][b] for v in values) for b in (0, 1)])
        full = [row["ranks"]["full"] for row in eligible]
        if len(full) == 4:
            by_rung["full"]["third_best_minus_budget"] = sorted(v["log2_position"] for v in full)[2] - 17
        summary[language] = by_rung
    return summary


def stage3():
    begin(3)
    prior_path = OUT / "FREEZE.json"
    if prior_path.exists():
        frozen = read(prior_path)
        for spec in (*frozen["scripts"], frozen["binary"], frozen["holdout"], frozen["ties"]):
            assert pin(ROOT / spec["path"]) == spec
    else:
        frozen = frozen_prior()
        write(prior_path, frozen)
    group_file = read(WORK / "GROUPS.json")["price"]
    original, trimmed = geometry()
    copies = edges(trimmed["windows"])
    results = []
    for language, groups in group_file.items():
        model = frozen["by_language"][language]
        table = transition_table(model["hazard"], model["fork_likelihood_ratio"])
        for idx, group in enumerate(groups, 1):
            check()
            label = f"price-{language}{idx}"
            partial = WORK / f"{label}-ranks.json"
            if partial.exists():
                results.append(read(partial))
                continue
            lines = material(group)
            plain, layout, changed, changed_space = project(lines, original, group["depths"])
            prefix = prefix_edges(layout["opening_pairs"])
            attempts = []
            first = None
            for attempt in range(KEY_DRAWS):
                check()
                packet, answer = pack(f"{label}/key/{attempt}", plain, original["windows"])
                glyphs = packet["ciphertext"]
                ends = ends_for(glyphs, packet["windows"])
                reference = Schedule(glyphs, ends, prefix, ())
                total_spaces = sum(reference.truth(plain))
                if first is None:
                    first = packet, answer, ends, total_spaces
                attempts.append(dict(ends=ends, shared_space_nodes=total_spaces))
                if total_spaces >= 46:
                    break
            selected = attempt
            if total_spaces < 46:
                packet, answer, ends, total_spaces = first
                selected = 0
            audit = tie_audit(packet, answer, layout)
            assert all(not a for a in audit["mismatch"].values())
            detail = dict(group=group, changed_source_cells=len(changed),
                          changed_space_cells=len(changed_space), tie_audit=audit)
            sheet = save_sheet(label, packet, answer, detail)
            glyphs = packet["ciphertext"]
            forks_here = fork_cells(layout["opening_tree"])
            row = dict(language=language, label=label, sheet=sheet, detail=detail, cuts=ends,
                       raw_cells=sum(ends), shared_space_nodes=total_spaces,
                       key_attempts=attempts, selected_key_attempt=selected,
                       changed_space_cells_in_cut=sum(t < ends[i] for i, t in changed_space),
                       ranks={}, unscored=[])
            for k in RUNGS:
                check()
                cut, stop = clock_cut(glyphs, ends, plain, k)
                if cut is None:
                    row["unscored"].append(k)
                    continue
                schedule = Schedule(glyphs, cut, prefix, copies, forks_here)
                truth = schedule.truth(plain)
                assert schedule.legal(truth)
                key = "full" if k is None else str(k)
                row["ranks"][key] = dict(nodes=len(truth), raw_cells=sum(cut), ends=cut, last_clock=stop,
                                         **rank(schedule, truth, table, DRAWS, f"{label}/{key}"))
                print(label, key, round(row["ranks"][key]["log2_position"], 3), flush=True)
            write(partial, row)
            results.append(row)
    overview = summarize(results)
    verdict = "INCOMPLETE"
    if len(results) == 8:
        qualifying = [by_rung["full"]["at_most_17"] for by_rung in overview.values()]
        failing = [by_rung["full"]["above_17"] for by_rung in overview.values()]
        verdict = "VIABLE" if min(qualifying) >= 3 else "CLOSED" if max(failing) >= 2 else "INCONCLUSIVE"
    receipt("STAGE3", status="PASS" if len(results) == 8 else "INCOMPLETE",
            verdict=verdict, rows=results, by_language=overview, frozen=pin(prior_path),
            heldout_sheets=len(results), recovery_gate_credit=0, eye_fit=False, readable_eye_text=False)
