"""Generate and replay paired Separator puzzle sheets with the archived rules."""

from collections import Counter
from itertools import pairwise
from random import Random
import sys
from time import process_time
from unittest.mock import patch

from bc2121_protocol import (
    GEN, LABELS, OUT, ROOT, SIZES, awake, check, checkpoint, deadline, freeze, import_lane2,
    pin, read, verify, write,
)


def common_length(a, b):
    return next((t for t, (x, y) in enumerate(zip(a, b, strict=True)) if x != y), len(a))


def draw(plan, end):
    import_lane2()
    import cd2089_run as generator
    import sf2097_cases as practice
    import sr2120_model as branch
    from dr2012_model import LENGTHS, N, SPACE, legal, support
    from ft1578_runtime import environment
    from jl1966_cases import pattern

    assert branch.__file__ == str(ROOT / "scripts/sr2120_model.py")
    with patch("ft1578_runtime.ROOT", ROOT):
        environment(GEN / "tmp")
    rng = Random(generator.seed(plan["master_seed"], "sizes"))
    sizes = {label: rng.choice(SIZES) for label in LABELS}
    geometry = read(ROOT / plan["geometry"]["path"])
    layout = read(ROOT / plan["branch_freeze"]["path"])["layout"]
    assert geometry["opening_tree"] == layout["opening_tree"]
    assert geometry["opening_pairs"] == [row[:3] for row in layout["opening_pairs"]]
    assert geometry["lengths"] == layout["lengths"] == LENGTHS
    assert N == geometry["n"] == layout["n"]
    first_fork = layout["opening_tree"][0][0]
    leaf_forks = [max(d for d, children in layout["opening_tree"]
                      if any(body in group for group in children))
                  for body in range(len(LENGTHS))]
    forks = [row[:3] for row in layout["opening_pairs"]]

    rows = {}
    for label, width in sizes.items():
        check(end)
        with patch.object(practice, "time_left", lambda: end - awake() + practice.RESERVE):
            plant = practice.draw(plan["master_seed"], label, plan["books"][label], width)
        plain, shared, key = (plant[k] for k in ("plaintext", "glyphs", "key"))
        assert legal(key) and key["advance"] == 1 and support(key) == width
        replay_key = dict(q=key["physical"], sites=key["sites"],
                          moves=[list(range(N))] * SPACE + [key["row"]])
        branch_seed = branch.seed(f"{plan['master_seed']}/{label}/null")
        histories, attempts = branch.branch_maps(
            shared, layout["opening_tree"], Random(branch_seed), lambda: check(end))
        separate = [[history[-1][1][g] for g in row]
                    for row, history in zip(shared, histories, strict=True)]
        for previous, current in zip(shared, separate, strict=True):
            assert sorted(Counter(previous).values()) == sorted(Counter(current).values())
        for i, row in enumerate(shared):
            parent = list(range(N))
            for clock, mapping in histories[i]:
                assert sorted(mapping) == list(range(N))
                assert all(mapping[g] == parent[g] for g in row[:clock])
                parent = mapping
        divergence = [common_length(a, b) for a, b in zip(shared, separate, strict=True)]
        assert all(first_fork <= d < 30 for d in divergence)
        cribs = [row[:30] for row in plain]
        crib, _ = pattern(cribs, SPACE)
        opaque = {}
        for arm, cipher, switches in (("shared", shared, [[] for _ in shared]),
                                      ("branch", separate, histories)):
            branch.audit_basics(cipher, LENGTHS, forks)
            assert all(a != b for line in cipher for a, b in pairwise(line))
            decoded = branch.replay(replay_key, cipher, switches, decode=True)
            assert decoded == plain and branch.replay(replay_key, decoded, switches) == cipher
            path = GEN / "sheets" / f"{label}-{arm}.json"
            practice.packet_at(path, cipher, crib)
            opaque[arm] = pin(path)
        truth = GEN / "truth" / f"{label}.json"
        write(truth, dict(plant, branch_histories=histories, branch_attempts=attempts,
                          cross_arm_divergence=divergence, branch_seed=branch_seed))
        rows[label] = dict(sheets=opaque, truth=pin(truth), size=width,
                           roundtrip_characters={"shared": sum(LENGTHS), "branch": sum(LENGTHS)},
                           adjacent_doubles={"shared": 0, "branch": 0},
                           shared_root_clocks=first_fork, leaf_fork_clocks=leaf_forks,
                           crib_cells_at_or_after_leaf_fork=[30-d for d in leaf_forks],
                           cross_arm_divergence=divergence,
                           crib_cells_at_or_after_pair_divergence=[30-d for d in divergence],
                           actual_crib_glyph_changes=[sum(x != y for x, y in zip(a[:30], b[:30]))
                                                      for a, b in zip(shared, separate, strict=True)],
                           branch_attempts=attempts, branch_seed=branch_seed,
                           book_id=plan["books"][label]["id"])
    return rows


def main():
    start = process_time()
    if not (OUT / "STAGE0_START.json").exists():
        checkpoint("STAGE0_START", status="RUNNING")
    plan = read(OUT / "FREEZE.json") if (OUT / "FREEZE.json").exists() else freeze()
    for spec in [*plan["harness"], *plan["generator_sources"], *plan["engine_sources"]]:
        verify(spec)
    rows = draw(plan, deadline())
    checkpoint("STAGE0", status="PASS", rows=rows, stage_cpu_s=process_time() - start)


if __name__ == "__main__":
    assert sys.argv[1:] == []
    main()
