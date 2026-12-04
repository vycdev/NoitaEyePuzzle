"""Feed checked role-specific prices into a full deterministic exact search."""
import time

from decision_runner import OUT, read_json, save, utc
from followups import inputs, memberships


def run():
    arm = "first9"
    original = read_json(OUT / "first9_priced_roles.json")
    pending = set(original["still_unknown"])
    e = 8
    routes, groups, old_cuts = inputs(arm)
    checked = {}
    recovered, refuted = {}, {}
    spend = 0.0
    start = time.process_time()
    # Reserve the main runs, verification, shared qualification, and closeout.
    cap = min(300, 1200 - original["cpu_seconds"] - 155 - 91 - 50)
    for a in sorted(pending):
        if a in recovered or a in refuted or spend >= cap - 15:
            continue
        fixture = OUT / f"priced_role{a}_artificial.json"
        if not fixture.exists():
            continue
        tested = read_json(fixture)
        price = tested["certificate"]
        if price is None:
            continue
        assert tested["decision"] == "UNKNOWN" and price["target"] == 1
        assert tested["independent_price_replay"]["columns"] == 3_398_066
        weights = price["weights"].copy()
        weights[a] += price["charge_price"]
        assert price["total"] == sum(weights) + 27 * price["slot_price"]
        name = f"first9_role_cut{a}"
        cuts = [*old_cuts, (price["slot_price"], price["scale"], weights)]
        seconds = min(30, (cap - spend) / 2)
        result = memberships(name, arm, 83, 27, e, cuts, ["role", a, 1],
                             routes, groups, seconds, seconds)
        spend += result["search_cpu"] + result.get("replay_cpu", 0) + result["python_cpu"]
        checked[name] = result
        if result["decision"] == "YES":
            actual = {glyph for row in result["replay_witness"]["witness"] if row["lead"] == 2
                      for glyph in row["bag"]}
            assert a in actual
            for glyph in pending.intersection(actual):
                recovered.setdefault(glyph, name)
        if result["decision"] == "NO":
            refuted[a] = name
        print(name, result["decision"], result["search_cpu"], result.get("replay_cpu"), flush=True)
    save("first9_conditioned_roles", {
        "utc": utc(), "admitted_role_prices_replayed": len(checked), "scope": sorted(pending),
        "witnessed": recovered, "excluded": refuted,
        "still_unknown": sorted(pending - recovered.keys() - refuted.keys()),
        "queries": checked, "cpu_seconds": spend, "driver_cpu": time.process_time() - start,
    }, compact=True)


if __name__ == "__main__":
    run()
