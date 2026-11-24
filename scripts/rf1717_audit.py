"""Use the opened answer to check membership in the reset search's exact domains."""

from collections import Counter

from eh1708_solver import bits, minimal_cores
from fl1714_develop import cpu_seconds
from nj1606_common import grade, replay
from rf1717_diagnosis import rank
from rf1717_fallback import active_key, advanced, lift, score
from rf1717_preflight import HISTORIC
from rf1717_runtime import ASSETS, OUT, RUNS, WORK, at, checkpoint, pin, read, setup

LAW = "L1249"


def scope_audit():
    row = read(HISTORIC)["cases"]["fi-720"]
    data, truth = (read(at(row["input"][key])) for key in ("packet", "answer"))
    decision = row["result"]["decision"]
    key = active_key(decision)
    opening = data["crib"][0][0]
    n = data["n"]
    fixed = set(decision["pins"]) | dict(data["moves"]).keys()
    used = Counter(
        x for body in data["crib"] for x in body[1:-1] if x is not None
    )
    variable = [x for x in range(1, data["a"]) if x not in fixed and (x == opening or used[x] <= 1)]
    changed = [x for x in range(data["a"]) if truth["T"][x] != key["T"][x]]
    effective = advanced(key["q"], key["T"][opening])
    lifted = lift(effective, truth["T"][opening])
    assert lifted == truth["q"] and set(changed) <= set(variable)
    assert advanced(lifted, truth["T"][opening]) == effective
    physical = replay(data, dict(truth, q=lifted), LAW)

    # Each exact supplied route yields a sufficient set of unpinned rows for
    # rejecting a different name at its reset slot. Keep inclusion-minimal sets.
    cores = {s: set() for s in range(n)}
    for crib, cipher in zip(data["crib"], data["ciphertext"], strict=True):
        for i, (letter, glyph) in enumerate(zip(crib, cipher, strict=True)):
            if letter is None:
                break
            source = data["sites"][letter]
            dependencies = 0
            for x in reversed(crib[:i]):
                if x not in fixed:
                    dependencies |= 1 << x
                source = (key["T"][x][source] + 1) % n
            assert key["q"][source] == glyph
            cores[source].add(dependencies)
    minimal = {s: minimal_cores(masks) for s, masks in cores.items()}
    shortest = {s: min(mask.bit_count() for mask in masks) for s, masks in minimal.items()}
    breadth = {s: len(masks) for s, masks in minimal.items()}
    reset = [
        dict(slot=s, core_count_rank=rank(breadth, s), shortest_core_rank=rank(shortest, s, low=True),
             cores=[list(bits(mask)) for mask in minimal[s]])
        for s in range(n) if key["q"][s] != truth["q"][s]
    ]

    results = read(OUT / "rf1717_stage1.json")
    fallback = results["plants"]["fi-720"]["fallback"]
    trace = dict(line.split() for line in at(fallback["timing"]["log"]).read_text().splitlines())
    assert fallback["selected_sum_log2"] == fallback["base_sum_log2"]
    assert fallback["variable_rows"] == variable
    assert set(trace) == {"prefix_leaves", "skipped_suffixes"}
    assert int(trace["skipped_suffixes"]) > 0
    assert score(data, truth, "fi")[0] > fallback["selected_sum_log2"]
    return dict(
        physical=physical, frozen_rows_matched=True, planted_in_uncapped_search_domain=True,
        released_rows=variable, planted_changed_rows=changed, shared_opening=opening,
        supplied_continuation_occurrences={x: used[x] for x in variable},
        supplied_reset_cores=reset, prefix_leaves=int(trace["prefix_leaves"]),
        suffix_node_limited_leaves=int(trace["skipped_suffixes"]),
        suffix_nodes_limit_per_prefix=4096,
        scope="Post-run membership proof from the opened answer; no new candidate search.",
    )



def verify_opened():
    history = read(HISTORIC)
    result = read(OUT / "rf1717_stage1.json")
    sources = [pin(HISTORIC)]
    for tag, row in history["cases"].items():
        sources.extend(row["input"][k] for k in ("packet", "root", "answer"))
        sources.append(row["result"]["decision"]["snapshot"])
        sources.append(row["result"]["decision"]["ending"]["snapshot"])
        if tag == "fi-720":
            sources.extend(item["candidate"] for item in row["result"]["proposal"]["multi"]["scores"]
                           if item["status"] == "COMPLETE")
        current = result["plants"][tag]
        data, truth = (read(at(row["input"][k])) for k in ("packet", "answer"))
        checked = grade(data, truth, read(at(current["selected"])), LAW)
        assert all(checked[k] == v for k, v in current["grade"].items())
    for lang, row in history["shuffles"].items():
        plant = history["cases"][f"{lang}-{row['rung']}"]
        sources.append(plant["result"]["proposal"]["proposal"]["proposal"])
        sources.extend(row["input"][k] for k in ("packet", "root"))
        attempts = result["shuffles"][lang]["decision"]["attempts"]
        assert len(attempts) == len(row["decision"]["attempts"]) == 14
        assert all(abs(a["timing"]["cap_awake_seconds"] - a["nominal_cap"]) < 0.1
                   for a in attempts)
    sources.extend(pin(ASSETS / name) for name in
                   ("joint_endings", "joint-en.bin", "joint-fi.bin", "deadline.dylib"))
    unique = {spec["path"]: spec for spec in sources}
    for spec in unique.values():
        at(spec)
    return list(unique.values())

def audit():
    setup()
    inputs = verify_opened()
    checkpoint("domain_audit", status="PASS", **scope_audit())
    checkpoint("verification", status="PASS", opened_selected_keys_replayed=4,
               explicit_synthetic_inputs_read=inputs, opened_shuffles_with_full_budgets=2,
               no_eye_permission=True)
    timings = sorted(WORK.glob("**/rf1717_*.timing.json"))
    used = list(map(read, timings))
    assert used and all(r["reaped"] for r in used)
    selected = sorted(RUNS.glob("*/rf1717_selected_replay.json"))
    checkpoint(
        "resources", status="PASS", workers=1, children_reaped=len(used),
        cpu_seconds=cpu_seconds(used), peak_rss_bytes=max(t["peak_rss_bytes"] for t in used),
        max_sampled_threads=max(t["peak_sampled_threads"] for t in used),
        minimum_free_bytes=min(t["free_bytes_before"] for t in used),
        timing_receipts=[pin(path) for path in timings],
        selected_replay_keys=list(map(pin, selected)),
    )


if __name__ == "__main__":
    audit()
