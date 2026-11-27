"""Filter pinned prose witnesses on the Noita return ties and matched locations."""

from collections import defaultdict
import gzip
import json
from random import Random
from statistics import median
from unittest.mock import patch

import numpy as np

from ft1578_runtime import pin, read, verify
from rh1951_runtime import ROOT, WORK, remaining


TREE = ROOT / "results/treescan_1875_20261126"
PHRASE = ROOT / "results/phrasescan_1877_20261127"
SCRIPTURE = ("Douay", "Finnish 1933/38", "King James", "Book of Common Prayer")


def asset(spec):
    relative = spec["path"]
    for checkout in (ROOT, ROOT.with_name("NoitaEyePuzzle")):
        path = checkout / relative
        if path.is_file():
            verify(spec, path)
            return path
    raise FileNotFoundError(relative)


def matched_draws(ties, lengths, forks, seed):
    rng = Random(seed)
    positions = defaultdict(list)
    for (i, t), (j, u) in ties:
        assert t == u
        positions[i, j].append(t)
    bounds = {(i, j): range(fork + 1, min(lengths[i], lengths[j])) for i, j, fork in forks}
    assert all(len(clocks) == len(set(clocks)) and set(clocks) <= set(bounds[pair])
               for pair, clocks in positions.items())
    return {pair: [clocks, *(sorted(rng.sample(bounds[pair], len(clocks))) for _ in range(1000))]
            for pair, clocks in sorted(positions.items())}


def rows_as_array(rows, lengths):
    result = []
    for texts in rows:
        padded = np.zeros((len(lengths), max(lengths)), dtype=np.int32)
        for m, (text, length) in enumerate(zip(texts, lengths, strict=True)):
            padded[m, :min(len(text), length)] = [0 if char is None else ord(char) + 1
                                                 for char in text[:length]]
        result.append(padded)
    return np.stack(result) if result else np.zeros((0, len(lengths), max(lengths)), dtype=np.int32)


def price(candidates, ties, draws, lengths):
    ids, texts = zip(*candidates, strict=True) if candidates else ([], [])
    array = rows_as_array(texts, lengths)
    count = len(candidates)
    rejected = np.zeros((count, 1001), dtype=bool)
    incomplete = np.zeros(count, dtype=bool)
    for (i, j), positions in draws.items():
        left, right = array[:, i], array[:, j]
        known = (left != 0) & (right != 0)
        different = known & (left != right)
        rejected |= different[:, positions].any(axis=2)
        incomplete |= (~known[:, positions[0]]).any(axis=1)
    counts = rejected.sum(axis=0).tolist()
    shuffles = counts[1:]
    fail, unresolved, survive = [], [], []
    for index, identifier in enumerate(ids):
        if rejected[index, 0]:
            fail.append(identifier)
        elif incomplete[index] or not ties:
            unresolved.append(identifier)
        else:
            survive.append(identifier)
    return dict(candidates=count, rejected=counts[0], unresolved_count=len(unresolved),
                fully_agreeing_count=len(survive), failed_ids=fail, unresolved_ids=unresolved,
                fully_agreeing_ids=survive, shuffle_rejections=shuffles,
                shuffle_summary=dict(min=min(shuffles), median=median(shuffles), max=max(shuffles),
                                     greater_equal=sum(n >= counts[0] for n in shuffles),
                                     lower_equal=sum(n <= counts[0] for n in shuffles)))


def tree_candidates():
    stage = read(TREE / "ts1875_stage3.json")
    path = TREE / "ts1875_crib_supply.json"
    promoted = read(path)
    rows = promoted["candidates"] if promoted else []
    assert len(rows) == stage["candidates"]
    return rows, stage


def tree_samples(stage):
    from ts1875_run import checked_pools, normalized

    # Resolve the explicit rank indexes in the saved arrays. No Eye scan runs here.
    paths = [asset(spec) for spec in stage["result"]["sample_archives"]]
    pools = checked_pools()
    occupied = {(row["pool"], row["normalization"]): row for row in stage["result"]["cells"]
                if row["rank_count"]}
    sources = {}
    for key, row in occupied.items():
        index, mode = key
        _, texts, digest = next(item for item in normalized(pools[index]) if item[0] == mode)
        assert digest == row["text_sha256"]
        sources[key] = texts
    out = []
    for path in paths:
        remaining()
        with gzip.open(path, "rt") as rows:
            for line in rows:
                row = json.loads(line)
                key = row["pool"], row["mode"]
                assert 0 <= row["rank"] < occupied[key]["rank_count"]
                texts = sources[key]
                out.append(([row["pool"], row["mode"], row["rank"]],
                            [texts[index] for index in row["indexes"]]))
    assert len(out) == sum(row["sample_size"] for row in occupied.values())
    return out


def phrase_candidates(lengths):
    import ps1877_sources as source_module
    from ps1877_sources import Text, cells

    aggregate = read(PHRASE / "EYE.json")
    manifests = {row["id"]: row for row in read(PHRASE / "SOURCES.json")["cells"]}
    witnesses = []
    for spec in aggregate["cell_receipts"]:
        witnesses.extend(read(asset(spec)))
    generated_sources = None
    all_rows, scripture, promoted = [], [], []
    for row in sorted(witnesses, key=lambda item: item["id"]):
        remaining()
        manifest = manifests[row["id"]]
        try:
            text, starts, chunks = [asset(spec) for spec in manifest["cache"]]
            starts, remaining_lengths = np.load(starts, allow_pickle=False)
            source = Text(text.read_text(), starts, remaining_lengths, read(chunks))
        except FileNotFoundError:
            # Reconstruct the normalized cell from the pinned public assets.
            if generated_sources is None:
                prior = read(PHRASE / "SOURCES.json")["assets"]
                kjv_spec = next(spec for spec in prior if spec["path"].endswith("ps1877_kjv.zip"))
                with patch.object(source_module, "WORK", asset(kjv_spec).parent):
                    generated_sources = source_module.sources()[0]
            public = next(item for item in generated_sources
                          if item.edition == manifest["edition"] and item.layout == manifest["layout"])
            _, source, digest = next(item for item in cells(public) if item[0] == manifest["mode"])
            assert digest == manifest["normalized_sha256"]
        seen = set()
        for arm in ("best_full", "best_trimmed"):
            witness = row[arm]
            ordinals = tuple(witness["ordinals"])
            if ordinals in seen:
                continue
            seen.add(ordinals)
            assert all(index is None or isinstance(index, int) and index >= 0 for index in ordinals)
            texts = ["" if index is None else source.passage(index, length)
                     for index, length in zip(ordinals, lengths, strict=True)]
            ident = [row["id"], arm, row["edition"], row["mode"]]
            candidate = (ident, texts)
            all_rows.append(candidate)
            if any(row["edition"].startswith(name) for name in SCRIPTURE):
                scripture.append(candidate)
            if arm == "best_full" and row["id"] in aggregate["candidate_cells"]:
                promoted.append(candidate)
    assert len(promoted) == len(aggregate["candidate_cells"])
    return all_rows, scripture, promoted, aggregate["cell_receipts"]


def run(tie_receipt, seed):
    ties, lengths, forks = (tie_receipt[key] for key in ("released", "lengths", "forks"))
    draws = matched_draws(ties, lengths, forks, seed)
    tree_rows, tree_stage = tree_candidates()
    sources = {"1875_promoted": [(index, [row["letters_by_message"][name]
                                         for name in tie_receipt["message_order"]])
                                  for index, row in enumerate(tree_rows)]}
    blocked = {}
    try:
        sources["1875_rank_sample"] = tree_samples(tree_stage)
    except (FileNotFoundError, ModuleNotFoundError) as error:
        blocked["1875_rank_sample"] = repr(error)
    all_rows, scripture, promoted, phrase_pins = phrase_candidates(lengths)
    sources.update({"1877_promoted": promoted, "1877_scripture_witnesses": scripture,
                    "1877_all_witnesses": all_rows})
    return dict(sets=1000, seed=seed, compared={name: price(rows, ties, draws, lengths)
                                              for name, rows in sources.items()},
                blocked=blocked, historical_pins=[pin(TREE / "ts1875_stage3.json"), *phrase_pins],
                original_1875_catalog_size=tree_stage["rank_catalog"]["exact_count"],
                pair_distribution={f"{i}/{j}": len(positions[0]) for (i, j), positions in draws.items()})
