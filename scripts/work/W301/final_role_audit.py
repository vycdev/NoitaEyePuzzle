"""Check price absorption across both complete catalogs and the interior mass."""
import time

import numpy as np

from decision_runner import OUT, read_json, save, utc
from followups import catalogue, inputs, member, memberships, packed
from price_charge import residual


def run():
    start = time.process_time()
    arm = "first9"
    original = read_json(OUT / "first9_conditioned_roles.json")
    audit = {}
    for source in ("physical", "csv"):
        data = catalogue(arm, source, 2)
        keys = packed(data)
        strict = np.sort(packed(catalogue(arm, source, 1)))
        exception = ~member(keys, strict)
        numbers = {}
        for a in original["scope"]:
            report = read_json(OUT / f"priced_role{a}_artificial.json")
            cost = report["certificate"]
            seen = np.any(data[:, 1:] == a, axis=1)
            eligible = ~seen | exception
            before = residual(data, exception, seen & exception, cost["weights"],
                              cost["charge_price"]) - cost["slot_price"]
            assert np.all(before >= 0)
            weights = cost["weights"].copy()
            weights[a] += cost["charge_price"]
            after = residual(data, exception, np.zeros(len(data), dtype=np.uint8),
                             weights, 0) - cost["slot_price"]
            assert np.array_equal(before[eligible], after[eligible])
            assert int(after[eligible].min()) >= 0
            numbers[a] = {"all_rows": len(data), "admitted_rows": int(eligible.sum()),
                          "forbidden_strict_rows": int((~eligible).sum()),
                          "minimum_admitted_slack": int(after[eligible].min())}
        audit[source] = numbers
    assert audit["physical"] == audit["csv"]
    save("first9_absorbed_price_replay", {"utc": utc(), "routes": audit,
                                         "cpu_seconds": time.process_time() - start})
    routes, groups, cuts = inputs(arm)
    stem = "first9_mass39"
    checked = memberships(stem, arm, 83, 27, 8, cuts, ["mass", 39, 39], routes, groups, 15, 15)
    save(stem, checked)
    print("first-nine mass 39", checked["decision"], checked["search_cpu"], flush=True)


if __name__ == "__main__":
    run()
