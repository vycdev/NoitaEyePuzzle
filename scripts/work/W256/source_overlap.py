#!/usr/bin/env python3
"""Measure exact cross-source opening-tree support under the rival sampler."""

import itertools
import sys
import time
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

from late_banks import SEEDS as LATE_SEEDS, path_for
from prose import WIDTH, model, pools
from study_prose import BULK, RESULT, SEEDS, bounded, protocol_pin, ticket
from run import file_pin, load, save
from study import CpuCap


def tree_plan(cribs):
    edges = []

    def walk(node, prefix, forbidden):
        leaf = isinstance(node, int)
        endpoint = WIDTH if leaf else node[0]
        if endpoint == len(prefix):
            return None
        panel = node
        while not isinstance(panel, int):
            panel = panel[1][0]
        segment = cribs[panel][len(prefix):endpoint]
        assert segment and segment[0] not in forbidden
        edges.append((prefix, segment, tuple(sorted(forbidden))))
        if not leaf:
            used = set()
            for child in node[1]:
                first = walk(child, prefix + segment, used)
                if first is not None:
                    used.add(first)
        return segment[0]

    walk(model.TREE, "", ())
    return edges


class TextIndex:
    def __init__(self, chunks):
        self.chunks = chunks

    @lru_cache(maxsize=256)
    def positions(self, context, word_start):
        occurrences = []
        size = len(context)
        for k, row in enumerate(self.chunks):
            if context:
                start = row.find(context)
                while start >= 0:
                    offset = start + size
                    if offset < len(row):
                        occurrences.append((k, offset))
                    start = row.find(context, start + 1)
            else:
                occurrences.extend((k, offset) for offset, ch in enumerate(row)
                                   if not word_start or (ch != " " and (offset == 0 or row[offset - 1] == " ")))
        return occurrences

    @lru_cache(maxsize=8192)
    def eligible(self, context, width, root, forbidden):
        return sum(
            offset + width <= len(self.chunks[k]) and self.chunks[k][offset] not in forbidden
            for k, offset in self.positions(context, root)
        )

    def exact(self, context, segment, word_start):
        count = 0
        width = len(context)
        for row in self.chunks:
            pos = row.find(context + segment)
            while pos >= 0:
                start = pos + width
                count += not word_start or (row[start] != " " and (start == 0 or row[start - 1] == " "))
                pos = row.find(context + segment, pos + 1)
        return count

    def edge(self, prefix, segment, forbidden):
        for width in range(min(len(prefix), 2), -1, -1):
            context = prefix[-width:] if width else ""
            options = self.eligible(context, len(segment), not prefix, forbidden)
            if options:
                assert segment[0] not in forbidden
                return options, self.exact(context, segment, not prefix), width
        return 0, 0, None


def scope(plan, pool, indexed):
    total_support = 0
    base = Fraction(1)
    records = []
    for prefix, segment, forbidden in plan:
        options, width = pool.matches(prefix, len(segment), not prefix, forbidden)
        exact = sum(pool.chunks[row].startswith(segment, offset) for row, offset in options)
        assert indexed.edge(prefix, segment, forbidden) == (len(options), exact, width)
        total_support += exact > 0
        base *= Fraction(exact, len(options)) if options else 0
        records.append([len(prefix), len(segment), width, exact, len(options)])
    return {"possible": bool(base), "probability": str(base), "edge_support": total_support,
            "edge_count": len(plan), "counts": records}


def study():
    start = time.process_time()
    early, _, verse, _ = pools()
    indexed = (TextIndex(early.chunks), TextIndex(verse.chunks))
    sources = (early, verse)
    labels = ("early_prose", "verse")
    rows = []
    for seed, path in itertools.chain(
        ((seed, ticket(seed)) for seed in SEEDS), ((seed, path_for(seed)) for seed in LATE_SEEDS)
    ):
        score_path = path / "score.json"
        if not score_path.is_file():
            rows.append({"seed": seed, "unknown": "source ticket unavailable"})
            continue
        score, prefix = load(score_path), load(path / "prefix.json.gz")
        truth = score["truth"] if seed in SEEDS else load(path / "answers.json.gz")["truth"]
        cribs = prefix["bank"][truth]
        model.check_tree(cribs, clipped=True)
        plan = tree_plan(cribs)
        rows.append({
            "seed": seed, **{name: scope(plan, pool, index)
                             for name, pool, index in zip(labels, sources, indexed)},
        })
    totals = {
        source: Counter({
            "whole_trees": sum(row[source]["possible"] for row in rows if source in row),
            "supported_edges": sum(row[source]["edge_support"] for row in rows if source in row),
            "all_edges": sum(row[source]["edge_count"] for row in rows if source in row),
        })
        for source in labels
    }
    save(RESULT / "source_overlap.json", {
        "totals": totals, "rows": rows, "cpu_seconds": time.process_time() - start,
        "protocol": protocol_pin(
            "### Follow-up 6 — Check literal source overlap at the tree level\n", "\n## Results\n"
        ),
        "script": file_pin(Path(__file__)),
    })
    print("source overlap", totals, flush=True)


if __name__ == "__main__":
    try:
        bounded(BULK, "source_overlap", 240, study)
    except CpuCap:
        sys.exit(124)
