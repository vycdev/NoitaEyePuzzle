"""Replay retained puzzle packets from their seeds and summarize worker usage."""
from itertools import combinations
import json
import sys

import lp1722_run as run
from ft1578_runtime import ROOT, awake, pin, read
from lp1722_packets import cuts_for, tag_for, vault_for


def native_parity():
    import numpy as np

    from lp1722_pair import PairScores, int_array
    from ss1686_moves import prefix_hits

    checks = 0
    cases = run.historical_cases()
    for tag in run.MISS:
        paths, _, selection = cases[tag]
        packet = read(paths[0])
        guess = read(run.file_of(selection["proposal"]))
        native = PairScores(packet, guess["q"], run.TMP / "lp1722_pair.dylib")
        rows = int_array(guess["T"])
        width = sum(x is not None for body in packet["crib"] for x in body)
        for x, y in list(combinations(range(1, 7), 2)):
            left = int_array(guess["rankings"][x][:3])
            right = int_array(guess["rankings"][y][:3])
            actual = native.matches(rows, x, y, left, right, 0)
            expected = np.empty_like(actual)
            for i, a in enumerate(left):
                for j, b in enumerate(right):
                    edited = guess["T"].copy()
                    edited[x], edited[y] = a.tolist(), b.tolist()
                    expected[i, j] = prefix_hits(packet, dict(T=edited, q=guess["q"]))
            assert np.array_equal(actual, expected)
            floor = width-1
            assert np.array_equal(native.matches(rows, x, y, left, right, floor),
                                  np.where(expected < floor, -1, expected))
            checks += actual.size*2
    return checks


def check_draw(mode, rung):
    from unittest.mock import patch

    from dt1568_prepare import audit_root
    from cl1466_engine import load_case
    from lp1722_packets import labels_for
    from nj1606_common import mask, protected_positions, replay, shuffle
    import px1695_packets as law
    from sp1665_search import prefix_case

    intake = read(run.WORK / f"{mode}-{rung}-intake.json")
    works = read(run.file_of(intake["source_commitment"]))["works"]
    geometry = read(ROOT / law.GEOMETRY)
    branches = read(ROOT / law.CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    labels = labels_for(mode)
    cuts = cuts_for(rung)
    protected = protected_positions()
    rows = {}
    for label in labels:
        tag = tag_for(mode, rung, label)
        work = works[label]
        answer = read(run.file_of(intake["commitments"][tag]))
        with patch.multiple(law, SEED=answer["base_seed"], LABELS=labels):
            packet, key, draws, provenance = law.source_and_packet(label, work, 57, geometry, branches)
        assert all(key[field] == answer[field] for field in ("plaintext", "q", "T"))
        assert json.dumps(draws, sort_keys=True) == json.dumps(answer["draw"], sort_keys=True)
        assert json.dumps(provenance, sort_keys=True) == json.dumps(answer["provenance"], sort_keys=True)
        paths = run.pair_of(intake["inputs"][tag])
        assert json.dumps(mask(packet, cuts), sort_keys=True) == json.dumps(read(paths[0]), sort_keys=True)
        assert all(replay(mask(packet, cuts), key, "L1249").values())
        audit_root(read(paths[1]), prefix_case(load_case(paths[0])), key)
        null = intake["inputs"].get(tag+"-shuffle")
        if null:
            shuffled, _ = shuffle(mask(packet, cuts), cuts, protected, draws["seeds"]["shuffle"])
            assert json.dumps(shuffled, sort_keys=True) == json.dumps(
                read(run.file_of(null["packet"])), sort_keys=True)
        rows[tag] = dict(base_seed=answer["base_seed"], derived_seeds=draws["seeds"],
                         source=work["id"], source_body=work["body"], raw_source=work["raw"],
                         packet=intake["inputs"][tag], key_commitment=intake["commitments"][tag],
                         shuffle=null, nine_messages_replayed=True)
    return rows


def resources():
    from collections import Counter

    records = [read(path) for path in sorted(run.TMP.glob("*.timing.json"))]
    assert all(row["reaped"] for row in records)
    stage_cpu = Counter()
    for row in records:
        label = row["label"]
        group = ("opened" if label.startswith("opened-") else "sealed" if label.startswith("sealed-")
                 else "development" if label.startswith(("oracle-", "dev-", "57-")) else "precheck")
        stage_cpu[group] += row["cpu_seconds"]
    return dict(children=len(records), every_child_reaped=True,
                cpu_seconds=round(sum(stage_cpu.values()), 3),
                cpu_by_phase={name: round(value, 3) for name, value in sorted(stage_cpu.items())},
                peak_rss_bytes=max(row["peak_rss_bytes"] for row in records),
                peak_sampled_threads=max(row["peak_sampled_threads"] for row in records),
                minimum_free_bytes=min(row["free_bytes_before"] for row in records),
                exits=dict(Counter(str(row["watchdog"] or row["returncode"]) for row in records)))


def close():
    needed = {}
    end = run.hard_end()
    if read(run.OUT / "STAGE1.json") is not None:
        native_checks = native_parity()
    else:
        native_checks = None
    for rung in (899, 840):
        if read(run.OUT / f"OPENED_{rung}.json") is not None:
            needed[f"opened-{rung}"] = check_draw("opened", rung)
    third = read(run.OUT / "STAGE3.json") or {}
    if "plants" in third:
        rung = third["rung"]
        corpora = run.WORK / f"sealed-{rung}-corpora"
        for path in corpora.iterdir():
            if path.is_dir():
                path.chmod(0o700)
        needed[f"sealed-{rung}"] = check_draw("sealed", rung)
    assert awake() < end
    run.checkpoint("VERIFICATION", status="PASS", native_counts_compared=native_checks,
                   regenerated_cases=needed,
                   exact_regeneration="PATH=/Users/vycdev/eyeloop/venv/bin:$PATH "
                                      "python -B scripts/lp1722_verify.py check-draw MODE RUNG")
    run.checkpoint("RESOURCES", status="COMPLETE", **resources())
    bulk = [path for path in run.WORK.rglob("*") if path.is_file()]
    retained = [pin(path) for path in sorted(run.WORK.glob("*-intake.json"))]
    retained.extend(pin(run.TMP / f"lp1722_{name}.dylib") for name in ("pair", "memory"))
    run.checkpoint("RETENTION", status="KEPT", files=len(bulk),
                   total_bytes=sum(path.stat().st_size for path in bulk), manifest=retained,
                   root=str(run.WORK.relative_to(ROOT)),
                   contents="Solver and evaluator packets, local corpora extracts, selected proposals, "
                            "other starts, and worker receipts. The input seals list each packet and root.",
                   binary_regeneration="xcrun clang -O3 -Wall -Wextra -dynamiclib scripts/lp1722_pair.c "
                                       "-o generated/ladder57_1722/tmp/lp1722_pair.dylib; "
                                       "xcrun clang -O2 -Wall -Wextra -dynamiclib scripts/lp1722_memory.c "
                                       "-o generated/ladder57_1722/tmp/lp1722_memory.dylib")


if __name__ == "__main__":
    run.initialize()
    if sys.argv[1] == "check-draw":
        print(check_draw(sys.argv[2], int(sys.argv[3])))
    else:
        close()
