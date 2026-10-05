#!/usr/bin/env python3
"""Independent verifier for one fixed-Q triangle screen result."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPECTED = "f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa"
INPUT = ROOT / "scratch/luna_first_eight_input_v1.json"
PRODUCER = ROOT / "results/wheel_triangle_actual_v1/result.json"
MOD = 83
P = frozenset(range(33, 59))
Q = frozenset({0, *P})


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def need(ok: bool, msg: str) -> None:
    if not ok:
        raise AssertionError(msg)


def literal_step_arithmetic():
    mutual_d = [d for d in range(1, MOD) if d in P and (-d) % MOD in P]
    forward_d = []
    reverse_d = []
    forward_support = {}
    reverse_support = {}
    for d in mutual_d:
        fs = [(b, c) for b in P for c in P if (d + b + c) % MOD == 0]
        rs = [(b, c) for b in P for c in P if (-d + b + c) % MOD == 0]
        if fs:
            forward_d.append(d)
            forward_support[str(d)] = [list(x) for x in fs]
        if rs:
            reverse_d.append(d)
            reverse_support[str(d)] = [list(x) for x in rs]
    need(mutual_d == list(range(33, 51)), "unexpected mutual-step differences")
    need(forward_d == [50] and reverse_d == [33], "triangle orientation arithmetic mismatch")
    need(forward_support == {"50": [[58, 58]]}, "forward triangle does not force both remaining steps to 58")
    need(reverse_support == {"33": [[58, 58]]}, "reverse triangle does not force both remaining steps to 58")
    return {
        "modulus": MOD,
        "effective_unequal_edge_steps": sorted(P),
        "mutual_edge_differences": mutual_d,
        "forward_triangle_compatible_differences": forward_d,
        "forward_remaining_steps": forward_support,
        "reverse_triangle_compatible_differences": reverse_d,
        "reverse_remaining_steps": reverse_support,
        "same_orientation_two_witness_result": "both witnesses map to the same coordinate, contradicting injectivity",
        "both_orientation_result": "impossible because a mutual difference cannot be both 33 and 50",
        "loop_rule": "0 is permitted only on self-edges; injectivity makes distinct-label edges unequal-coordinate edges",
    }


def rebuild_from_input():
    raw = INPUT.read_bytes()
    observed = sha(raw)
    need(observed == EXPECTED, f"input SHA-256 mismatch: {observed}")
    root = json.loads(raw)
    rows = root["body_rows"]
    need(len(rows) == 8, "input does not contain exactly eight bodies")
    need(sum(len(body) for _, body in rows) == 914, "input body-row event total mismatch")
    need(len({name for name, _ in rows}) == 8, "body names are not unique")
    labels = {v for _, body in rows for v in body}
    need(labels == set(range(83)), "observed label set differs from 0..82")
    need(all(type(v) is int and 0 <= v < 83 for _, body in rows for v in body), "invalid label value")
    # Independently collect every unique directed transition and its first source position.
    provenance = {}
    for name, body in rows:
        for i in range(len(body) - 1):
            edge = (body[i], body[i + 1])
            provenance.setdefault(edge, {"body": name, "from_index": i, "to_index": i + 1})
    edges = set(provenance)
    return observed, rows, labels, edges, provenance


def enumerate_certificates(edges):
    out = {u: set() for e in edges for u in e}
    inc = {u: set() for e in edges for u in e}
    for u, v in edges:
        out[u].add(v)
        inc[v].add(u)
    all_mutual = []
    qualifying = []
    for u in sorted(out):
        for v in sorted(out[u]):
            if u >= v or u not in out.get(v, set()):
                continue
            all_mutual.append((u, v))
            f = sorted((out[v] & inc[u]) - {u, v})
            r = sorted((out[u] & inc[v]) - {u, v})
            if len(f) >= 2:
                witnesses = f[:2]
                kind = "two_forward_witnesses"
            elif len(r) >= 2:
                witnesses = r[:2]
                kind = "two_reverse_witnesses"
            elif f and r:
                witnesses = [f[0], r[0]]
                kind = "both_orientations"
            else:
                continue
            if kind == "two_forward_witnesses":
                cert_edges = {(u, v), (v, u)} | {(v, w) for w in witnesses} | {(w, u) for w in witnesses}
            elif kind == "two_reverse_witnesses":
                cert_edges = {(u, v), (v, u)} | {(u, w) for w in witnesses} | {(w, v) for w in witnesses}
            else:
                fw, rw = witnesses
                cert_edges = {(u, v), (v, u), (v, fw), (fw, u), (u, rw), (rw, v)}
            qualifying.append({
                "kind": kind,
                "anchors": [u, v],
                "witnesses": witnesses,
                "edges": [list(e) for e in sorted(cert_edges)],
                "forward_count": len(f),
                "reverse_count": len(r),
            })
    return all_mutual, qualifying


def main():
    arithmetic = literal_step_arithmetic()
    input_sha, rows, labels, edges, provenance = rebuild_from_input()
    all_mutual, expected_certs = enumerate_certificates(edges)

    # Only after independently validating the allowed input do we open the producer result.
    producer_raw = PRODUCER.read_bytes()
    producer = json.loads(producer_raw)
    need(producer.get("status") == "PASS", "producer status is not PASS")
    need(producer.get("scope") == "Reused first eight bodies, initial markers omitted", "producer scope mismatch")
    need(producer.get("input_sha256") == input_sha, "producer reports a different input digest")
    need(producer.get("bodies") == 8 and producer.get("events") == 914, "producer dimensions mismatch")
    need(producer.get("outcome") == "EXCLUDED_FIXED_Q", "producer did not report fixed-Q exclusion")
    need(producer.get("distinct_edges") == len(edges), "producer distinct edge count mismatch")
    need(producer.get("mutual_anchor_pairs") == len(all_mutual), "producer mutual-anchor count mismatch")
    pcerts = producer.get("certificates", [])
    need(len(pcerts) == len(expected_certs), "producer certificate count differs from independent enumeration")
    need(len(expected_certs) == 37, "independent qualifying-anchor count not 37")

    verified = []
    for expected, observed in zip(expected_certs, pcerts):
        for key in ("kind", "anchors", "witnesses", "edges", "forward_count", "reverse_count"):
            need(observed.get(key) == expected[key], f"certificate mismatch at {expected['anchors']}: {key}")
        exp_prov = [dict(source=u, target=v, **provenance[(u, v)]) for u, v in expected["edges"]]
        need(observed.get("edge_provenance") == exp_prov,
             f"edge-position provenance mismatch at {expected['anchors']}")
        # Every certificate edge is literally present at the cited body/index and has the stated endpoints.
        for rec in observed["edge_provenance"]:
            body = next(b for name, b in rows if name == rec["body"])
            i, j = rec["from_index"], rec["to_index"]
            need(j == i + 1 and 0 <= i < len(body)-1, "invalid adjacent position")
            need(body[i] == rec["source"] and body[j] == rec["target"], "position does not encode cited edge")
        verified.append({"anchors": expected["anchors"], "kind": expected["kind"],
                         "witnesses": expected["witnesses"], "edge_count": len(expected["edges"])})

    result = {
        "status": "PASS",
        "scope": "Independent audit of fixed Q={0,33..58}, shared static injective coordinate map, arbitrary body starts; no plaintext equality assumptions.",
        "input_sha256": input_sha,
        "producer_result_sha256": sha(producer_raw),
        "input_dimensions": {"bodies": len(rows), "events": sum(len(b) for _, b in rows),
                             "distinct_labels": len(labels), "labels": [min(labels), max(labels)],
                             "distinct_directed_edges": len(edges)},
        "independent_graph_rebuild": {"mutual_anchor_pairs": len(all_mutual),
                                      "qualifying_anchors": len(expected_certs),
                                      "producer_certificates_checked": len(pcerts),
                                      "omitted_qualifying_anchors": 0,
                                      "all_certificate_positions_verified": True},
        "step_arithmetic": arithmetic,
        "certificates": verified,
        "interpretation": "The 37 finite graph certificates each contradict the declared fixed-Q injective model. This does not exclude other step sets, time-varying/noninjective models, or any plaintext hypothesis.",
    }
    out = Path(__file__).resolve().parent
    (out / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    completion = {"status": result["status"], "source_sha256": sha(Path(__file__).read_bytes()),
                 "input_sha256": input_sha, "producer_result_sha256": result["producer_result_sha256"],
                 "result_sha256": sha((out / "result.json").read_bytes()),
                 "input_access": "first-eight input only", "ninth_or_other_private_data_read": False}
    (out / "COMPLETION.json").write_text(json.dumps(completion, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], **result["input_dimensions"],
                      **result["independent_graph_rebuild"], "input_sha256": input_sha,
                      "result_sha256": completion["result_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
