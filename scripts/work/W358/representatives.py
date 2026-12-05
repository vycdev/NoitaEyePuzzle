"""Follow-up 5: preserve the first ten fingerprints and replace only their representatives."""

from collections import Counter, defaultdict
from itertools import groupby
import time

from design import (
    BULK, CASE_CPU, Cap, DOMAINS, NOTE, OFFSETS, RESULTS, ROOT, SIZE, WIDTH,
    ALPHABET, catalogue, check, cpu, dump, fingerprint, hidden_names, historical, load,
    physical, pin, plant, rng, sample, sha, sources, utc,
)
from anchor import center, packed_center
from coverage import block_fingerprint
from run import emit, frozen
from training_cross import budget

SIZES = (10, 20, 40, "all")


def groups_at(vectors, hidden, crop, profile, independent=False):
    groups = defaultdict(list)
    if independent:
        pairs = []
        for vector in vectors:
            fragment = vector[crop]
            counts = Counter(fragment)
            if sorted(counts[s] for s in hidden) == profile:
                pairs.append((block_fingerprint(fragment), vector))
        for pattern, members in groupby(sorted(pairs), key=lambda row: row[0]):
            groups[pattern] = [v for _, v in members]
    else:
        for vector in vectors:
            fragment = vector[crop]
            if sorted(fragment.count(s) for s in hidden) == profile:
                groups[fingerprint(fragment)].append(vector)
    return {pattern: sorted(v) for pattern, v in groups.items()}


def run():
    start, begun = cpu(), time.monotonic()
    primary = load(RESULTS / "primary.json")
    pool = load(RESULTS / "pool.json")
    anchor = load(RESULTS / "anchor.json")
    cross = load(RESULTS / "cross.json")
    remaining, spent_scored = budget()
    coverage = load(RESULTS / "coverage.json")
    remaining -= sum(cross["costs"][phase] for phase in ("score", "replay"))
    spent = {row["case"]: row["spent"] for row in anchor["rows"]}
    spent.update({row["case"]: row["aggregate_cpu"] for row in coverage["rows"]})
    spent.update(spent_scored)
    spent.update({row["case"]: row["spend"] for row in cross["rows"]})
    remaining -= sum(pool["costs"][phase] for phase in ("prepare", "score", "replay"))
    for row in pool["rows"]:
        spent[row["case"]] = row["cost"]
    original = frozen()
    native = ROOT / original["native"]["absolute"]["path"]
    assert pin(native) == original["native"]["absolute"]
    note = BULK / "representatives_protocol.md"
    note.write_bytes(NOTE.read_bytes())
    freeze = emit("representatives_freeze", dict(protocol=pin(note), script=pin(ROOT / "scripts/work/W358/representatives.py"),
                                                  parent=pin(RESULTS / "primary.json"), prior=pin(RESULTS / "pool.json")))
    training, books = sources(independent=True)
    names = hidden_names(training, ALPHABET)
    encoder = historical()
    stock = {d: {section: text for section, _, text in parts} for d, parts in books.items()}
    outcomes = []
    for prior in primary["rows"]:
        selection = prior.get("selector", {})
        if selection.get("fingerprints", 0) < SIZE or prior["replay"]["status"] != "verified":
            continue
        genre, draw, case = prior["genre"], prior["draw"], prior["case"]
        base = cpu()
        paid = spent.get(case, prior["replay"]["aggregate_cpu"])
        end = min(start + remaining, base + CASE_CPU - paid)
        result = dict(case=case, genre=genre, status="verified")
        try:
            check(end)
            text = [stock[genre][section][offset:offset + width] for section, offset, width in prior["positions"]]
            key, ring, truth, cipher, hidden = plant(encoder, text, names, genre, draw)
            stats, catalogue_rows = catalogue(native, key, ring, cipher, truth, hidden, names, encoder, end)
            assert stats == prior["catalogue"] and sha(b"".join(sorted(catalogue_rows))) == prior["catalogue_sha256"]
            at = OFFSETS[selection["body"]] + selection["offset"]
            crop = slice(at, at + WIDTH)
            profile = selection["profile"]
            groups = groups_at(frozenset(catalogue_rows), hidden, crop, profile)
            assert groups == groups_at(sorted(catalogue_rows, reverse=True), hidden, crop, profile, independent=True)
            assert len(groups) == selection["fingerprints"]
            _, distances = center(catalogue_rows)
            assert distances == packed_center(catalogue_rows, end)[1]
            r = rng("representatives", genre, draw)
            patterns = sorted(groups)
            uniform = {pattern: r.choice(groups[pattern]) for pattern in patterns}
            distance = {pattern: min(groups[pattern], key=lambda v: (distances[v], v)) for pattern in patterns}
            rng("order", genre, draw).shuffle(patterns)
            ordered_uniform = [uniform[p] for p in patterns]
            assert sha(b"".join(ordered_uniform[:SIZE])) == selection["menu"]
            assert ordered_uniform == sample((None, groups), genre, draw, independent=True)
            ordered_distance = [distance[p] for p in patterns]
            framed = physical(key, ring, truth, None)
            replayed = set(ordered_uniform) | set(ordered_distance)
            assert all(physical(key, ring, vector, catalogue_rows[vector]) == framed for vector in replayed)
            matching = next((p for p, members in groups.items() if truth in members), None)
            result.update(menu_size=len(patterns), actual_group_rank=patterns.index(matching) + 1 if matching is not None else None,
                          truth_group=matching is not None, replayed=len(replayed), arms={})
            for size in SIZES:
                k = len(patterns) if size == "all" else size
                if k <= len(patterns):
                    result["arms"][size] = dict(group=matching in patterns[:k], uniform=truth in ordered_uniform[:k],
                                                distance=truth in ordered_distance[:k])
            check(end)
        except Cap:
            result["status"] = "cpu-cap"
        result.update(cpu=cpu() - base, total=paid + cpu() - base)
        outcomes.append(result)
    groups = {}
    for genre in DOMAINS:
        subset = [r for r in outcomes if r["genre"] == genre]
        complete = [r for r in subset if r["status"] == "verified"]
        menus = {}
        for size in SIZES:
            totals = Counter()
            for row in complete:
                if size in row["arms"]:
                    totals.update(available=1, **{k: int(v) for k, v in row["arms"][size].items()})
            menus[size] = totals
        groups[genre] = dict(complete=len(complete), capped=len(subset) - len(complete), menus=menus,
                             witnesses=sum(r["replayed"] for r in complete))
    costs = dict(cpu=cpu() - start, wall=time.monotonic() - begun)
    met = all(group["menus"][10]["distance"] >= 12 for group in groups.values())
    dump(RESULTS / "representatives.json", dict(utc=utc(), groups=groups, meets_cut=met, rows=outcomes,
                                                 budget=costs, freeze=freeze))
    print(groups, met, costs, flush=True)


if __name__ == "__main__":
    run()
