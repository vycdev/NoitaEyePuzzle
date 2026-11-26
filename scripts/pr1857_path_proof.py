"""Certify unchanged first-move counts from the paths in each open prefix."""

from hashlib import sha256
from time import process_time

from p61851_solver import Replay, order_of
from pr1857_run import export
from pr1857_runtime import OUT, TAGS, begin, checkpoint, pinned, read
from pr1857_solver import routes_for


def certificate(inp, planted, baseline, size):
    start = process_time()
    p, reset = inp["packet"], inp["q"]
    replay = Replay(p, reset)
    order = order_of(replay.crib, inp["unknown"])
    cuts = replay.cuts(order)
    earliest = routes_for(replay, order[:1], cuts[1], p["a"])
    window = order[:size]
    routes = routes_for(replay, window, cuts[size], p["a"])
    assert {path for path in routes if max(path.letters) == 0} == set(earliest)

    # For each new row, identical preceding permutations map distinct start
    # sites to distinct sources. Its listed destinations are also distinct.
    # Close open directed chains on the union of the moved endpoints.
    later = []
    for i in range(1, size):
        uses = [path for path in routes if max(path.letters) == i]
        assert uses and all(path.letters[-1] == i and all(x < i for x in path.letters[:-1])
                            for path in uses)
        histories = {(path.letters[:-1], path.transfers) for path in uses}
        starts = sorted(path.start for path in uses)
        ends = sorted(path.end for path in uses)
        assert len(histories) == 1 and len(starts) == len(set(starts)) == len(set(ends))
        assert 2 * len(uses) <= 6
        preceding, transfers = next(iter(histories))
        later.append(dict(row=window[i], preceding=[window[x] for x in preceding], starts=starts,
                          ends=ends, fixed_transfer_sha256=[sha256(bytes(fwd)).hexdigest()
                                                           for fwd, _ in transfers],
                          max_completion_support=2 * len(uses)))
    for row in window:
        replay.set_row(row, planted["T"][row])
    assert not replay.check(cuts[size])
    return dict(status="EXACT_MENU", count=baseline, baseline_count=baseline, reduction_fold=1,
                planted_joint_present=True, qualifies=False, window=window, cuts=cuts[size],
                earliest_only_paths=len(earliest), all_glyph_paths=len(routes),
                new_reads=sum(cuts[size]) - sum(cuts[0]), later_rows=later,
                cpu_seconds=round(process_time() - start, 6))


def main():
    begin("path_proof")
    prior = read(OUT / "pr1857_stage0.json")["cases"]
    results = {"2": {}, "3": {}}
    for tag in TAGS:
        case = prior[tag]
        inp = export(case["archive_requests"]["8"])
        planted = pinned(case["key"])
        for size in (2, 3):
            results[str(size)][tag] = certificate(inp, planted, case["1855_count"], size)
    checkpoint("path_proof", status="PASS", trials=results, exact=8, directly_replayed_plant_prefixes=8,
               elementary_proof="A partial bijection with k prescribed arcs extends by closing "
                                "each open directed path on its endpoints. It moves at most 2k sites.")
    for size, trials in results.items():
        print(size, [(tag, row["count"], row["cpu_seconds"]) for tag, row in trials.items()])


if __name__ == "__main__":
    main()
