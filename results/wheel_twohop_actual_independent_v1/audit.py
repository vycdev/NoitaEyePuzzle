#!/usr/bin/env python3
"""Independent first-eight audit of the pooled two-hop support certificate."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPECTED = "f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa"
INPUT = ROOT / "scratch/luna_first_eight_input_v1.json"
PRODUCER = ROOT / "results/wheel_twohop_actual_v1/result.json"
M = 83


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def need(ok: bool, message: str) -> None:
    if not ok:
        raise AssertionError(message)


def prove_interval_bound_finite():
    cases = 0
    max_bound_gap = 0
    for k in range(1, M + 1):
        bound = min(M, 2 * k - 1)
        for offset in range(M):
            interval = {(offset + j) % M for j in range(k)}
            # Optional zero is discarded for loop-free edges; checking this subset
            # also verifies it cannot increase the two-step sumset.
            for steps in (interval, interval - {0}):
                sums = {(a + b) % M for a in steps for b in steps}
                need(len(sums) <= bound, f"interval sumset violation at k={k}, offset={offset}")
                max_bound_gap = max(max_bound_gap, bound - len(sums))
            cases += 1
    return {
        "modulus": M,
        "interval_widths": M,
        "cyclic_offsets_per_width": M,
        "checked_interval_width_offset_cases": cases,
        "also_checked_zero_removed_subsets": True,
        "all_sumset_sizes_le_min_83_2k_minus_1": True,
        "proof": "For I={a,...,a+k-1} cyclically, I+I={2a,...,2a+2k-2} cyclically, with cardinality min(83,2k-1). Loop-free adjacent edges join distinct labels; under an injective coordinate map their differences cannot be zero, so optional 0 is immaterial (equivalently use I\\{0} subset I). A common nonzero scalar can be absorbed into coordinates y=s*x mod83, preserving bijectivity and making transformed differences lie in I.",
    }


def rebuild(rows):
    out = {i: set() for i in range(M)}
    locations = {}
    for name, body in rows:
        for i in range(len(body) - 1):
            u, v = body[i], body[i + 1]
            if u == v:
                continue
            out[u].add(v)
            locations.setdefault((u, v), {"body": name, "from_index": i, "to_index": i + 1})

    supports = {}
    chosen_middle = {}
    for anchor in range(M):
        targets = set()
        via_first = {}
        for middle in sorted(out[anchor]):
            for target in out[middle]:
                targets.add(target)
                via_first.setdefault(target, middle)
        supports[anchor] = targets
        chosen_middle[anchor] = via_first
    maximum = max(map(len, supports.values()))
    anchor = min(i for i in range(M) if len(supports[i]) == maximum)
    cert = []
    for target in sorted(supports[anchor]):
        middle = chosen_middle[anchor][target]
        cert.append({
            "target": target,
            "middle": middle,
            "first_edge": {"source": anchor, "target": middle, **locations[(anchor, middle)]},
            "second_edge": {"source": middle, "target": target, **locations[(middle, target)]},
        })
    return out, locations, supports, anchor, cert


def main():
    math_receipt = prove_interval_bound_finite()

    raw = INPUT.read_bytes()
    input_sha = sha(raw)
    need(input_sha == EXPECTED, f"input digest mismatch: {input_sha}")
    document = json.loads(raw)
    rows = document["body_rows"]
    need(len(rows) == 8, "expected exactly eight bodies")
    need(len({name for name, _ in rows}) == 8, "body names are not unique")
    need(sum(len(body) for _, body in rows) == 914, "event count mismatch")
    labels = {x for _, body in rows for x in body}
    need(labels == set(range(M)), "expected every label 0..82")
    need(all(type(x) is int and 0 <= x < M for _, body in rows for x in body), "bad label value")
    out, locations, supports, anchor, certificate = rebuild(rows)
    counts = {str(i): len(supports[i]) for i in range(M)}

    # Producer numerical result is opened only after the allowed input is gated and rebuilt.
    producer_raw = PRODUCER.read_bytes()
    producer = json.loads(producer_raw)
    need(producer.get("status") == "PASS", "producer status mismatch")
    need(producer.get("scope") == "Reused first eight bodies, markers omitted", "producer scope mismatch")
    need(producer.get("input_sha256") == input_sha, "producer/input digest mismatch")
    need(producer.get("labels") == M and producer.get("loop_free_edges") == len(locations), "producer graph dimensions mismatch")
    need(producer.get("per_label_twohop_counts") == counts, "per-label two-hop counts differ")
    need(producer.get("max_twohop_targets") == len(supports[anchor]), "maximum count differs")
    need(producer.get("anchor") == anchor, "selected anchor or tie-break differs")
    need(producer.get("required_interval_width") == (len(supports[anchor]) + 2) // 2,
         "reported width lower bound differs")
    pc = producer.get("certificate", [])
    need(pc == certificate, "selected maximum-anchor certificate differs")
    need(len(certificate) == len(supports[anchor]), "not every selected endpoint is certified")

    # Check both cited adjacent positions independently against the literal row.
    checked_positions = 0
    body_by_name = {name: body for name, body in rows}
    for item in pc:
        for field in ("first_edge", "second_edge"):
            edge = item[field]
            body = body_by_name[edge["body"]]
            i, j = edge["from_index"], edge["to_index"]
            need(j == i + 1 and 0 <= i < len(body) - 1, "bad cited edge indices")
            need(body[i] == edge["source"] and body[j] == edge["target"], "cited edge does not match row")
            need(edge["source"] != edge["target"], "certificate used a self-loop")
            checked_positions += 1
        need(item["first_edge"]["target"] == item["second_edge"]["source"], "certificate path is not composable")
        need(item["first_edge"]["source"] == anchor, "certificate path begins at wrong anchor")
        need(item["second_edge"]["target"] == item["target"], "certificate endpoint mismatch")

    r = len(supports[anchor])
    required = (r + 2) // 2
    need(r == 78 and required == 40, "expected bound 78 endpoints => width at least 40")
    result = {
        "status": "PASS",
        "scope": "Independent pooled loop-free two-hop support audit on the first eight only.",
        "input_sha256": input_sha,
        "producer_result_sha256": sha(producer_raw),
        "input_dimensions": {"bodies": 8, "events": 914, "distinct_labels": 83,
                             "loop_free_directed_edges": len(locations)},
        "support_audit": {"all_83_counts_checked": True, "counts": counts,
                          "selected_anchor": anchor, "selected_maximum": r,
                          "certificate_paths_checked": len(pc), "adjacent_positions_checked": checked_positions,
                          "all_endpoints_distinct_and_certified": True},
        "interval_bound": {**math_receipt, "required_width_for_78_endpoints": required,
                            "excluded_widths": list(range(1, required))},
        "model_scope": "One shared static injective coordinate map on Z83, arbitrary per-body starts, loop-free directed adjacency graph. Each edge difference may lie in any one cyclic interval of width k, with optional zero (irrelevant on distinct-label edges) or under one common nonzero scalar after coordinate rescaling. No plaintext correspondence assumed.",
        "limitation": "This proves no model with interval width at most 39 under the declared common-map model. It does not prove any model of width 40 or greater feasible, and does not exclude arbitrary step sets.",
    }
    dest = Path(__file__).resolve().parent
    (dest / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    completion = {"status": "PASS", "source_sha256": sha(Path(__file__).read_bytes()),
                  "input_sha256": input_sha, "producer_result_sha256": result["producer_result_sha256"],
                  "result_sha256": sha((dest / "result.json").read_bytes()),
                  "ninth_or_other_data_read": False}
    (dest / "COMPLETION.json").write_text(json.dumps(completion, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", **result["input_dimensions"], "max_anchor": anchor,
                      "max_twohop": r, "width_lower_bound": required,
                      "certificate_paths": len(pc), "edge_positions": checked_positions,
                      "input_sha256": input_sha, "result_sha256": completion["result_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
