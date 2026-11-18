"""Recover the depth-first ancestry of the archived unscored puzzle traces."""
from collections import Counter
import heapq
import json

from st1402_run import (
    BUILD, FRESH, HIST, ROOT, RESULTS, checkpoint, input_pair, output,
    packet, pin, puzzle, read, run, suffix, verify_pin,
)

CASES = ("en0", "fi0", "fi1")
WITNESS_PREFIX = 128
TRACKER_FIELDS = {"truth", "truth_rank", "truth_depth", "truth_decided", "truth_priority", "legal_rows"}


def records(path):
    with path.open() as stream:
        for line in stream:
            yield json.loads(line)


def trace(case, step="1398"):
    if step == "1398":
        receipts = FRESH
        files = read(FRESH / f"SEAL_{case}.json")["files"]
        tag = case
    else:
        assert (step, case) == ("1393", "en0")
        receipts = ROOT / "results/freshgate716_1389_20261117"
        files = read(HIST / "BULK_MANIFEST.json")["files"]
        tag = "decode_en0_3600"
    archive = next(p for p in files if p["path"].endswith(f"/{tag}.json.expansions.jsonl"))
    frozen_output = next(p for p in files if p["path"].endswith(f"/{tag}.json"))
    for entry in archive, frozen_output:
        verify_pin(entry)
    summary = read(ROOT / frozen_output["path"])
    for field in ("scored_enqueues", "invalid_suffixes", "beam_pruned", "distinct_texts"):
        assert summary[field] == 0, (case, field)
    assert summary["status"] == "CAPPED"
    assert summary["expanded"] - summary["branch_nodes"] in (0, 1)
    original = ROOT / archive["path"]

    source, answer = input_pair(receipts, case)
    truth = read(answer)
    puzzle.verify(truth, puzzle.parse(source))
    binary = ROOT / verify_pin(read(BUILD)["binary"])["path"]
    tag = f"prefix_truth_{step}_{case}"
    child = run(tag, [binary, packet(tag, source, 30, tracker=truth, limit=WITNESS_PREFIX),
                      output(tag)], 35)
    assert read(output(tag))["status"] == "NODE_LIMIT"
    observed = list(records(suffix(tag, "expansions.jsonl")))
    assert len(observed) == WITNESS_PREFIX

    # A score/decided tie at every enqueue and no pruning reduce the frozen
    # priority to greatest depth, then oldest serial. A child recorded at this
    # point entered that queue, because the final invalid-suffix count is zero.
    # A compatible parent has exactly one compatible child. The short replay
    # tags that child's serial by its rank before each archived pop.
    queue = [(0, 0, None)]
    serial = 1
    expected_truth = None
    descendants = Counter()
    departures = {}
    deepest = -1
    for event in records(original):
        node = event["node"]
        assert event["priority"] == -3.5 and event["decided"] == 0
        if node <= WITNESS_PREFIX:
            witness = observed[node - 1]
            assert all(event[k] == witness[k] for k in event.keys() - TRACKER_FIELDS)
            assert witness["truth_rank"] > 0
            slot = sorted(queue)[witness["truth_rank"] - 1]
            assert -slot[0] == witness["truth_depth"]
            if expected_truth is None:
                expected_truth = slot[1]
            assert expected_truth == slot[1]

        neg_depth, popped, wrong_root = heapq.heappop(queue)
        depth = -neg_depth
        assert depth == event["depth"]
        if node <= WITNESS_PREFIX:
            assert (popped == expected_truth) == bool(witness["truth"])
        if popped == expected_truth:
            assert node < WITNESS_PREFIX, (case, "planted branch revisited outside tagged prefix", node)
            deepest = max(deepest, depth)
        elif wrong_root is None:
            wrong_root = popped
            departures[popped] = dict(node=node, depth=depth)
        if wrong_root is not None:
            descendants[wrong_root] += 1

        for _ in range(event["children"]):
            heapq.heappush(queue, (-depth - 1, serial, wrong_root))
            serial += 1
        assert len(queue) == event["frontier"]

        if popped == expected_truth:
            following = observed[node]
            slot = sorted(queue)[following["truth_rank"] - 1]
            assert slot[1] >= serial - event["children"]
            expected_truth = slot[1]

    assert node == summary["branch_nodes"] and expected_truth is not None
    if summary["expanded"] > node:
        # The final partial expansion was popped, and zero, one or two children
        # could have entered before the native cap interrupted propagation.
        neg_depth, popped, wrong_root = heapq.heappop(queue)
        assert popped != expected_truth, (case, "cap interrupted a planted pop")
        if wrong_root is None:
            wrong_root = popped
            departures[popped] = dict(node=node + 1, depth=-neg_depth)
        descendants[wrong_root] += 1
        pending_children = summary["enqueued"] - serial
        assert 0 <= pending_children <= 2
        for _ in range(pending_children):
            heapq.heappush(queue, (neg_depth - 1, serial, wrong_root))
            serial += 1
    assert summary["enqueued"] == serial
    rank, depth = next((rank, -item[0]) for rank, item in enumerate(sorted(queue), 1)
                       if item[1] == expected_truth)
    first = next(iter(departures))
    shallow_rank = 1 + sum(item[0] < -depth or (item[0] == -depth and item[1] < expected_truth)
                           for item in queue if -item[0] <= 25)
    return dict(
        archive=archive, frozen_summary=frozen_output, witness_prefix=pin(suffix(tag, "expansions.jsonl")),
        witness_child=child, first_departure=dict(**departures[first], expansions=descendants[first]),
        cap_subtree=dict(**departures[wrong_root], expansions=descendants[wrong_root]),
        cap_rank=rank, cap_rank_depth_le_25=shallow_rank, queued_planted_depth=depth,
        deepest_planted_depth=deepest, frozen_600_upper_bound=deepest,
        total_expansions=summary["expanded"], frontier_at_cap=len(queue),
        roots_visited=len(departures), archived_node_timestamps=False)


def stage1():
    assert read(RESULTS / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", stage_limit_seconds=1500, archived_cases=list(CASES),
               tagging_expansion_limit=WITNESS_PREFIX)
    traces = {}
    for case in CASES:
        traces[case] = trace(case)
        checkpoint(f"TRACE_1398_{case}", **traces[case])
    checkpoint("STAGE1", status="PASS", traces=traces)


if __name__ == "__main__":
    try:
        stage1()
    except Exception as exc:
        checkpoint("STAGE1", status="FAIL", error=repr(exc))
        raise
