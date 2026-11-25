"""Check the shared guards against full reduced-key enumeration."""

from dataclasses import asdict
from itertools import combinations

from cl1466_checks import toy_root
from c83_1754_model import copy_constraints, independent_key_search, infer
from c83_1754_runtime import WORK, checkpoint, deadline, read, sync_write
from c83_1754_solver import solve_case
from jp1746_checks import toy_cases


def check(*, reduce_links=False):
    end = deadline()
    measured = []
    for case, geometry, resets, banks in toy_cases():
        label = f"compact-check-{case.n}" + ("-reduced" if reduce_links else "")
        output = WORK / "exactness" / label
        packet = output / "packet.json"
        root = output / "root.json"
        window = geometry["windows"][0]
        cuts = [(window["i"], window["s"]), (window["i"], window["s"] + 1),
                (window["j"], window["t"] + 1)]
        geometry = geometry | dict(edits=[[], *[[cell] for cell in cuts], *combinations(cuts, 2)])
        branches, _ = infer(case, geometry["windows"], geometry["edits"])
        assert len(branches) > 1
        letters, glyphs = copy_constraints(case, branches)
        assert any(len(group) > 1 for group in glyphs.values())
        assert any(1 < len(group) < len(branches) for group in glyphs.values())
        expected = independent_key_search(asdict(case), branches, banks, resets)
        full = asdict(case)
        full.update(names=list(case.names.items()), moves=list(case.moves.items()))
        sync_write(packet, full)
        sync_write(root, toy_root(case))
        spec = dict(packet=str(packet), root=str(root), enumerate_keys=True, reduce_links=reduce_links)
        state = solve_case(spec, output, geometry, wall=end, cpu_budget=90,
                           resume=(output / "PROGRESS.json").exists())
        assert state["status"] == "EXHAUSTED"
        observed = {}
        for i in range(state["witness_count"]):
            key = read(output / f"witness_{i}.json")["key"]
            sig = tuple(key["q"]), tuple(map(tuple, key["T"]))
            assert sig not in observed
            observed[sig] = tuple(map(tuple, key["plaintext"]))
        assert observed == expected
        trials = len(resets)
        for bank in banks:
            trials *= len(bank)
        measured.append(dict(cards=case.n, branches=len(branches), exhaustive_keys=len(expected), trials=trials,
                             distinct_letter_links=len(letters), distinct_glyph_links=len(glyphs),
                             cpu_seconds=state["cpu_seconds"]))
    from sh1723_read_compat import check as check_widths

    return checkpoint("COMPACT_EXACTNESS_REDUCED" if reduce_links else "COMPACT_EXACTNESS",
                      status="PASS", cases=measured, position_masks=check_widths())


if __name__ == "__main__":
    check()
