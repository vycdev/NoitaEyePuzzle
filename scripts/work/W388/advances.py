"""Attested W388 openings, independently checked over every fixed numeric advance."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
import json
from pathlib import Path
from random import Random
from time import perf_counter

from replay import load_physical, pattern, reconstitute
from run import revalue
from screen import GLYPHS, MAXIM, PANEL_NAMES, RANK, RESULTS, bind
from screen import branch_labels, freeze_digest, letters, load_csv, placements


SEED = 2026120538803
SIZE = len(GLYPHS)
INVOCATION = letters("IN NOMINE SANCTE ET INDIVIDUAE TRINITATIS")
TITLE_SUFFIX = letters("DIVINA FAVENTE CLEMENTIA REX")
TITLE = "HEINRICUS" + TITLE_SUFFIX
LAYOUTS = (
    "rank-seam", "rank-immediate", "title-immediate", "title-seam",
    "invocation-title-immediate", "invocation-title-seam", "variable-issuer-attested-title",
)


@dataclass(frozen=True)
class Span:
    start: int
    text: str

    def clocks(self):
        return tuple(range(self.start, self.start + len(self.text)))


@dataclass(frozen=True)
class Trial:
    layout: str
    panel: int
    title: Span
    maxim: Span

    @property
    def key(self):
        return self.layout, self.panel, self.title.start, self.maxim.start


def observed(trial, panel):
    return tuple(tuple(panel[t + 1].glyph for t in s.clocks()) for s in (trial.title, trial.maxim))


def native_starts(panel):
    first = {}
    for raw, cell in enumerate(panel):
        first.setdefault(cell.row_pair, raw - 1)
    return tuple(start for start in sorted(first.values()) if start > 0)


def menu(panels):
    trials = [
        Trial("rank-" + row.arm, row.panel, Span(row.rank_start, RANK), Span(row.maxim_start, MAXIM))
        for row in placements(panels)
    ]
    for panel_index, panel in enumerate(panels):
        latest = len(panel) - 1 - len(MAXIM)
        for label, title in (("title", TITLE), ("invocation-title", INVOCATION + TITLE)):
            end = 1 + len(title)
            if end <= latest:
                trials.append(Trial(label + "-immediate", panel_index, Span(1, title), Span(end, MAXIM)))
            seam = next((t for t in native_starts(panel) if end <= t <= latest), None)
            if seam is not None:
                trials.append(Trial(label + "-seam", panel_index, Span(1, title), Span(seam, MAXIM)))
        for start in range(2, 13):
            end = start + len(TITLE_SUFFIX)
            if end <= latest:
                trials.append(Trial(LAYOUTS[-1], panel_index, Span(start, TITLE_SUFFIX), Span(end, MAXIM)))
    return tuple(trials)


def verify_menu(panels, trials):
    # Rebuild native starts by cumulative physical row-pair sizes.
    keys = set()
    for i, panel in enumerate(panels):
        counts = Counter(row.row_pair for row in panel)
        cumulative = 0
        starts = []
        for pair in sorted(counts):
            if cumulative:
                starts.append(cumulative - 1)
            cumulative += counts[pair]
        assert cumulative == len(panel)
        assert tuple(starts) == native_starts(panel)
        end_limit = len(panel) - 1
        for layout in LAYOUTS:
            if layout.startswith("rank-"):
                starts_and_titles = [(n, len(RANK)) for n in range(2, 9)]
            elif layout == LAYOUTS[-1]:
                starts_and_titles = [(n, len(TITLE_SUFFIX)) for n in range(2, 13)]
            else:
                width = len(TITLE) + (len(INVOCATION) if layout.startswith("invocation-") else 0)
                starts_and_titles = [(1, width)]
            for start, width in starts_and_titles:
                bound = start + width
                if layout == "rank-seam":
                    ends = [t for t in starts[:1] if bound <= t <= 32]
                elif layout.endswith("-seam"):
                    ends = [t for t in starts if t >= bound][:1]
                else:
                    ends = [bound]
                keys.update((layout, i, start, t) for t in ends if t + len(MAXIM) <= end_limit)
    assert keys == {trial.key for trial in trials}


def rotations(max_time):
    table = []
    for step in range(SIZE):
        circles = []
        for t in range(max_time):
            # Step the emission cycle forward, then look up its inverse.
            offset = step * t % SIZE
            circle = GLYPHS[offset:] + GLYPHS[:offset]
            circles.append(tuple(slot for _, slot in sorted(zip(circle, GLYPHS))))
        table.append(circles)
    return table


def solve(source, glyphs, clocks, table):
    signature = pattern(source)
    exhaustive = [
        step for step, view in enumerate(table)
        if pattern(tuple(view[t][glyph] for t, glyph in zip(clocks, glyphs))) == signature
    ]

    anchor = next((a, b) for a, b in combinations(range(len(source)), 2)
                  if source[a] == source[b] and (clocks[b] - clocks[a]) % SIZE)
    a, b = anchor
    step = (glyphs[b] - glyphs[a]) * pow((clocks[b] - clocks[a]) % SIZE, -1, SIZE) % SIZE
    corrected = tuple((glyph - step * t) % SIZE for glyph, t in zip(glyphs, clocks))
    chart, error = bind(source, corrected)
    assert exhaustive == ([step] if chart is not None else [])
    if chart is not None:
        assert tuple((chart[c] + step * t) % SIZE for c, t in zip(source, clocks)) == glyphs
    else:
        _, j = error
        assert any((source[i] == source[j]) != (corrected[i] == corrected[j]) for i in range(j))
    return (step, chart) if chart is not None else None


def assess(trial, panel, table):
    title, maxim = observed(trial, panel)
    first, second = trial.title, trial.maxim
    return (solve(first.text, title, first.clocks(), table),
            solve(second.text, maxim, second.clocks(), table),
            solve(first.text + second.text, title + maxim, first.clocks() + second.clocks(), table))


def pairs(survivors, branches):
    grouped = defaultdict(list)
    for trial, (step, chart) in survivors:
        grouped[(trial.layout, step, tuple(sorted(chart.items())))].append(trial)
    return [
        (a.key, b.key) for group in grouped.values() for a, b in combinations(group, 2)
        if branches[a.panel] != branches[b.panel]
    ]


def controls(panels, coordinates, shapes, trials, table):
    rng = Random(SEED)
    controls = []
    for i, layout in enumerate(LAYOUTS):
        group = [trial for trial in trials if trial.layout == layout]
        for j, step in enumerate((0, *rng.sample(GLYPHS[1:], 4))):
            a = group[(i + 17 * j) % len(group)]
            b = next(trial for trial in reversed(group) if trial.panel != a.panel)
            words = a.title.text + a.maxim.text
            alphabet = "".join(sorted(set(words)))
            chart = dict(zip(alphabet, rng.sample(GLYPHS, len(alphabet))))
            challenge = next(c for c in MAXIM if c not in a.title.text)
            special = next(g for g in GLYPHS if g not in chart.values())
            alternate = {**chart, challenge: special}
            local = {}
            for trial, branch in ((a, 11), (b, 23)):
                panel = panels[trial.panel]
                glyphs = [panel[0].glyph, 66, branch] + rng.choices(GLYPHS, k=len(panel) - 3)
                for span in (trial.title, trial.maxim):
                    for t, letter in zip(span.clocks(), span.text):
                        glyphs[t + 1] = (chart[letter] + t * step) % SIZE
                local[trial.panel] = tuple(revalue(cell, g) for cell, g in zip(panel, glyphs))
            all_panels = tuple(local.get(i, panel) for i, panel in enumerate(panels))
            # The historical title starts at body 1 and forces the same glyph on both panels.
            # Make the next unscored cell differ for the seam layouts. The start clocks of
            # identical immediate historical titles are a local-only positive when two
            # panels follow the same first branch, so also test the chart on the two-panel
            # cohort at its first split (the physical filler after the maxim).
            successes = []
            for trial in (a, b):
                held = reconstitute(local[trial.panel], coordinates[trial.panel], shapes[trial.panel])
                found = assess(trial, held, table)[2]
                assert found == (step, chart)
                successes.append((trial, found))
            _, branches = branch_labels(tuple(local[t.panel] for t in (a, b)))
            branch_keys = {a.panel: branches[0], b.panel: branches[1]}
            assert pairs(successes, branch_keys) == [(a.key, b.key)]
            mutant = list(local[b.panel])
            for t, letter in zip(b.maxim.clocks(), b.maxim.text):
                mutant[t + 1] = revalue(mutant[t + 1], (alternate[letter] + t * step) % SIZE)
            physical_mutant = reconstitute(tuple(mutant), coordinates[b.panel], shapes[b.panel])
            damaged = assess(b, physical_mutant, table)[2]
            assert damaged == (step, alternate)
            assert not pairs([successes[0], (b, damaged)], branch_keys)

            wrong_panels = (*all_panels[:b.panel], physical_mutant, *all_panels[b.panel + 1:])
            _, mixed_branches = branch_labels(wrong_panels)
            whole_menu = []
            for trial in menu(wrong_panels):
                if trial.layout != layout:
                    continue
                title_cells, maxim_cells = observed(trial, wrong_panels[trial.panel])
                clock = trial.title.clocks() + trial.maxim.clocks()
                values = tuple((g - step * t) % SIZE for g, t in zip(title_cells + maxim_cells, clock))
                fit, _ = bind(trial.title.text + trial.maxim.text, values)
                if fit is not None:
                    whole_menu.append((trial, (step, fit)))
            controls.append({"layout": layout, "step": step, "positive_placements": (a.key, b.key),
                             "split_chart_pair_count": len(pairs(whole_menu, mixed_branches))})
    return controls


def serial_fit(item):
    return None if item is None else item[0]


def contradiction(span, panel):
    """Keep the repeat that forces the advance and a distinct failing equation."""
    cells = [(t, panel[t + 1].glyph, name) for t, name in span]
    pair = next((a, b) for a, b in combinations(cells, 2)
                if a[2] == b[2] and (b[0] - a[0]) % SIZE)
    a, b = pair
    step = (b[1] - a[1]) * pow((b[0] - a[0]) % SIZE, -1, SIZE) % SIZE
    failed = next(((a, b) for a, b in combinations(cells, 2)
                   if (a[2] == b[2]) != ((a[1] - step*a[0]) % SIZE == (b[1] - step*b[0]) % SIZE)),
                  None)
    return {"forced_advance": step, "forcing_repeat": pair, "contradiction": failed}


def run(started_utc):
    start_time = perf_counter()
    indexed = load_csv()
    physical, coordinates, shapes = load_physical()
    assert indexed == physical
    trials = menu(indexed)
    verify_menu(physical, trials)
    tables = rotations(max(map(len, indexed)) - 1)
    qualified = controls(indexed, coordinates, shapes, trials, tables)
    cohorts = defaultdict(Counter)
    fits = []
    witnesses = []
    _, branches = branch_labels(indexed)
    for trial in trials:
        values = observed(trial, indexed[trial.panel])
        assert values == observed(trial, physical[trial.panel])
        left, right, joint = assess(trial, indexed[trial.panel], tables)
        count = cohorts[trial.layout]
        count["geometry"] += 1
        count["title"] += left is not None
        count["maxim"] += right is not None
        count["independent_both"] += left is not None and right is not None
        count["joint"] += joint is not None
        title = tuple(zip(trial.title.clocks(), trial.title.text))
        maxim = tuple(zip(trial.maxim.clocks(), trial.maxim.text))
        evidence = [contradiction(span, physical[trial.panel]) for span in (title, maxim, title + maxim)]
        assert all((case["contradiction"] is None) == (solved is not None)
                   for case, solved in zip(evidence, (left, right, joint)))
        witnesses.append((trial.key, evidence))
        if joint is not None:
            fits.append((trial, joint))
    bare = []
    bare_hits = []
    bare_witnesses = []
    for i, panel in enumerate(physical):
        for t in range(len(panel) - len(MAXIM)):
            clocks = Span(t, MAXIM).clocks()
            glyphs = tuple(panel[c + 1].glyph for c in clocks)
            fit = solve(MAXIM, glyphs, clocks, tables)
            bare.append((i, t))
            witness = contradiction(zip(clocks, MAXIM), panel)
            assert (witness["contradiction"] is None) == (fit is not None)
            bare_witnesses.append((PANEL_NAMES[i], t, witness))
            if fit is not None:
                bare_hits.append((PANEL_NAMES[i], t, serial_fit(fit)))
    receipt = {"started_utc": started_utc, "seconds": perf_counter() - start_time,
               "freeze_sha256": freeze_digest("advances_freeze.md"), "control_seed": SEED,
               "advances": SIZE, "controls": qualified, "placement_counts": cohorts,
               "joint_pairs": pairs(fits, branches), "bare_windows": len(bare), "bare_hits": bare_hits,
               "local_witnesses": witnesses, "bare_witnesses": bare_witnesses}
    (RESULTS / "advances.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n",
                                          encoding="utf-8")
    print("seconds", receipt["seconds"], "controls", len(qualified), "bare", len(bare), bare_hits)
    for key, counts in cohorts.items():
        print(key, dict(counts))
    print("joint pairs", receipt["joint_pairs"],
          "split-chart packets with whole-menu transfer",
          sum(row["split_chart_pair_count"] > 0 for row in qualified))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True, help="UTC from date -u")
    run(parser.parse_args().started_utc)
