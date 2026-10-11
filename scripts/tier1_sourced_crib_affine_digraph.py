#!/usr/bin/env python3
"""Exact F83 affine-digraph source-crib screen, with our reversible triple tail.

Standard library only. No historical module imports, optimization, scoring,
unknown coordinate fitting, padding, singleton completion or source fetching.
Prepare runs controls and pins sources without opening canonical messages.
Run requires the unchanged prepared source and passed controls.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import sys
from collections import Counter
from pathlib import Path

MOD = 83
SCRIPT = "scripts/tier1_sourced_crib_affine_digraph.py"
OUT = "results/tier1_sourced_crib_affine_digraph_20261011"
REGISTRY = "results/plaintext_alphabets_20261011/ALPHABETS.json"
PACKET = "results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json"
INSTANCES = "results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json"
MESSAGES = "data/derived/messages.json"
SOURCES = (
    "AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md",
    "data/research-map.json", "notes/CRIB_ATTACK_PLAN.md",
    "notes/DECRYPTION_ASSUMPTIONS.md", "notes/PLAINTEXT_ALPHABETS.md",
    "notes/SOURCED_OPENING_CRIBS.md", REGISTRY, PACKET, INSTANCES,
    "results/sourced_opening_cribs_20261011/INPUTS.json",
    "results/sourced_opening_cribs_20261011/RESULT.json",
)
GROUPS = (("G24", ("E1", "W1", "E2"), 24),
          ("G20", ("E4", "W4", "E5"), 20))
FRAME = "c0_metadata_c1_pair_phase0_header15_body_c16_carry"
TAIL = "odd_final_triple_D0_D1_C0_same_affine_key"


class UnsupportedLength(ValueError):
    pass


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pin(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": sha(data),
            "canonical_LF_sha256": sha(data.replace(b"\r\n", b"\n"))}


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8", newline="\n")


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def det(m):
    return (m[0][0] * m[1][1] - m[0][1] * m[1][0]) % MOD


def inverse(m):
    d = det(m)
    if not d:
        raise ValueError("singular matrix")
    q = pow(d, -1, MOD)
    return [[m[1][1] * q % MOD, -m[0][1] * q % MOD],
            [-m[1][0] * q % MOD, m[0][0] * q % MOD]]


def mv(m, x):
    return [(m[i][0] * x[0] + m[i][1] * x[1]) % MOD for i in range(2)]


def mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(2)) % MOD
             for j in range(2)] for i in range(2)]


def sub(x, y):
    return [(a - b) % MOD for a, b in zip(x, y)]


def forward_pair(x, m, b):
    return [(v + w) % MOD for v, w in zip(mv(m, x), b)]


def reverse_pair(y, mi, b):
    return mv(mi, sub(y, b))


def encrypt(values, m, b):
    n = len(values)
    if n == 1:
        raise UnsupportedLength("length1 has no declared singleton rule")
    inverse(m)  # This mode requires an invertible key, even for empty text.
    end = n if n % 2 == 0 else n - 3
    out = []
    for i in range(0, end, 2):
        out.extend(forward_pair(values[i:i + 2], m, b))
    if n % 2:
        c = forward_pair(values[-3:-1], m, b)
        d = forward_pair([values[-1], c[1]], m, b)
        out.extend([d[0], d[1], c[0]])
    return out


def decrypt(values, m, b):
    n = len(values)
    if n == 1:
        raise UnsupportedLength("length1 has no declared singleton rule")
    mi = inverse(m)
    end = n if n % 2 == 0 else n - 3
    out = []
    for i in range(0, end, 2):
        out.extend(reverse_pair(values[i:i + 2], mi, b))
    if n % 2:
        u = reverse_pair(values[-3:-1], mi, b)
        x = reverse_pair([values[-1], u[1]], mi, b)
        out.extend([x[0], x[1], u[0]])
    return out


def derive(plain, cipher):
    """Earliest lexicographic affine-independent complete-pair triple only."""
    xs = [plain[i:i + 2] for i in range(0, len(plain) - 1, 2)]
    ys = [cipher[i:i + 2] for i in range(0, len(plain) - 1, 2)]
    for a, b, c in itertools.combinations(range(len(xs)), 3):
        v, w = sub(xs[b], xs[a]), sub(xs[c], xs[a])
        u = [[v[0], w[0]], [v[1], w[1]]]
        if not det(u):
            continue
        v, w = sub(ys[b], ys[a]), sub(ys[c], ys[a])
        m = mm([[v[0], w[0]], [v[1], w[1]]], inverse(u))
        offset = sub(ys[a], mv(m, xs[a]))
        return {"basis_pair_indices": [a, b, c], "M": m,
                "b": offset, "det_M": det(m),
                "status": "IDENTIFIED" if det(m) else "SINGULAR_REJECT"}
    return {"status": "RANK_DEFICIENT_UNCLEAR", "basis_pair_indices": None,
            "M": None, "b": None, "det_M": None}


def whole_crib_check(plain, cipher, m, b):
    """Prefix is ordinary region; final odd crib slot checks known half only."""
    mi = inverse(m)
    for i in range(0, len(plain) - 1, 2):
        if forward_pair(plain[i:i + 2], m, b) != cipher[i:i + 2]:
            decoded = reverse_pair(cipher[i:i + 2], mi, b)
            j = i if decoded[0] != plain[i] else i + 1
            return {"matches": False, "first_mismatch_plain_index": j,
                    "checked_complete_pairs": i // 2 + 1,
                    "odd_known_half_checked": False}
    if len(plain) % 2:
        j = len(plain) - 1
        if len(cipher) <= j + 1:
            raise ValueError("observed mate of odd final crib character absent")
        decoded = reverse_pair(cipher[j:j + 2], mi, b)
        if decoded[0] != plain[j]:
            return {"matches": False, "first_mismatch_plain_index": j,
                    "checked_complete_pairs": len(plain) // 2,
                    "odd_known_half_checked": True}
    return {"matches": True, "first_mismatch_plain_index": None,
            "checked_complete_pairs": len(plain) // 2,
            "odd_known_half_checked": bool(len(plain) % 2)}


def prefix_ordinary_capacity(text_length, crib_length):
    ordinary = text_length if text_length % 2 == 0 else text_length - 3
    needed = crib_length + crib_length % 2
    return needed <= ordinary


def gauss_solution(rows, rhs):
    """Independent direct 3x3 point-system oracle used only by controls."""
    a = [[v % MOD for v in row] + [value % MOD]
         for row, value in zip(rows, rhs)]
    for col in range(3):
        pivot = next(i for i in range(col, 3) if a[i][col])
        a[col], a[pivot] = a[pivot], a[col]
        q = pow(a[col][col], -1, MOD)
        a[col] = [v * q % MOD for v in a[col]]
        for i in range(3):
            if i != col:
                q = a[i][col]
                a[i] = [(v - q * w) % MOD
                        for v, w in zip(a[i], a[col])]
    return [a[i][-1] for i in range(3)]


def scalar_oracle_encrypt(values, m, b):
    """Direct scalar tail equations, not a call to the production encoder."""
    if len(values) == 1:
        raise UnsupportedLength("length1")
    n, out = len(values), []
    end = n if n % 2 == 0 else n - 3
    for i in range(0, end, 2):
        x, y = values[i:i + 2]
        out.extend([(m[0][0] * x + m[0][1] * y + b[0]) % MOD,
                    (m[1][0] * x + m[1][1] * y + b[1]) % MOD])
    if n % 2:
        x, y, z = values[-3:]
        c0 = (m[0][0] * x + m[0][1] * y + b[0]) % MOD
        c1 = (m[1][0] * x + m[1][1] * y + b[1]) % MOD
        d0 = (m[0][0] * z + m[0][1] * c1 + b[0]) % MOD
        d1 = (m[1][0] * z + m[1][1] * c1 + b[1]) % MOD
        out.extend([d0, d1, c0])
    return out


def run_controls():
    specs = [([[1, 0], [0, 1]], [0, 0], 24),
             ([[0, 7], [12, 0]], [5, 77], 25),
             ([[2, 3], [5, 7]], [13, 17], 26),
             ([[11, 23], [31, 47]], [82, 0], 27)]
    receipts = []
    prefix = [0, 0, 1, 0, 2, 0, 0, 1] + list(range(4, 15))
    boundary_count = pair_count = 0
    for k, (m, b, n) in enumerate(specs):
        full = prefix + [(i * i + 17 * k + 23) % MOD for i in range(n - 19)]
        cy = encrypt(full, m, b)
        assert cy == scalar_oracle_encrypt(full, m, b)
        recovered = derive(full[:19], cy)
        assert recovered["basis_pair_indices"] == [0, 1, 3]
        assert recovered["M"] == m and recovered["b"] == b
        basis = recovered["basis_pair_indices"]
        rows = [full[2 * i:2 * i + 2] + [1] for i in basis]
        for j in range(2):
            solution = gauss_solution(rows, [cy[2 * i + j] for i in basis])
            assert solution == m[j] + [b[j]]
        assert whole_crib_check(full[:19], cy, m, b)["matches"]
        assert decrypt(cy, m, b) == full
        assert encrypt(decrypt(cy, m, b), m, b) == cy
        assert encrypt(full[14:], m, b) == cy[14:]
        # The unknown second half may change freely; only the supplied first
        # half of that pair participates in the unchanged 19-character crib.
        alternate = full[:]
        alternate[19] = (alternate[19] + 37) % MOD
        alternate_cy = encrypt(alternate, m, b)
        assert whole_crib_check(full[:19], alternate_cy, m, b)["matches"]
        changed_known = full[:]
        changed_known[18] = (changed_known[18] + 1) % MOD
        rejection = whole_crib_check(full[:19], encrypt(changed_known, m, b), m, b)
        assert not rejection["matches"]
        assert rejection["first_mismatch_plain_index"] == 18
        for length in (0, 2, 3, 4, 5, 16, 17, 18):
            p = [(13 * i + 3 * k) % MOD for i in range(length)]
            y = encrypt(p, m, b)
            assert y == scalar_oracle_encrypt(p, m, b)
            assert decrypt(y, m, b) == p
            assert encrypt(decrypt(y, m, b), m, b) == y
            if length >= 16:
                assert encrypt(p[14:], m, b) == y[14:]
            boundary_count += 1
        for x in range(MOD):
            for y in range(MOD):
                p = [x, y]
                assert reverse_pair(forward_pair(p, m, b), inverse(m), b) == p
                pair_count += 1
        receipts.append({"id": f"CONTROL{k + 1}", "M": m, "b": b,
                         "det_M": det(m), "full_plaintext": full,
                         "ciphertext": cy, "crib_length": 19,
                         "recovered_key": recovered, "exact_key": True,
                         "exact_full_plaintext": True,
                         "full_and_context_reencryption": True,
                         "earliest_basis_skips_collinear_triple": True,
                         "odd_known_half_reject_and_unknown_half_freedom": True})
    collinear = [v for i in range(10) for v in (i, 2 * i)]
    assert derive(collinear, encrypt(collinear, specs[0][0], specs[0][1]))["status"] == "RANK_DEFICIENT_UNCLEAR"
    singular = [[1, 2], [2, 4]]
    singular_cy = [v for i in range(0, 18, 2)
                   for v in forward_pair(prefix[i:i + 2], singular, [3, 6])]
    assert derive(prefix[:18], singular_cy)["status"] == "SINGULAR_REJECT"
    for fn in (encrypt, decrypt):
        try:
            fn([0], specs[0][0], specs[0][1])
            raise AssertionError("unsupported singleton accepted")
        except UnsupportedLength:
            pass
    assert prefix_ordinary_capacity(24, 19)
    assert prefix_ordinary_capacity(25, 19)
    assert not prefix_ordinary_capacity(21, 19)
    # Structural limitations are demonstrated, not sold as predictions.
    m, b, _ = specs[2]
    repeated = decrypt([41, 41], m, b)
    aba = decrypt([8, 41, 8], m, b)
    assert encrypt(repeated, m, b) == [41, 41]
    assert encrypt(aba, m, b) == [8, 41, 8]
    return {"status": "PASS", "fresh_exact_keys": 4,
            "fresh_exact_full_plaintexts": 4, "Eye_access": False,
            "controls": receipts, "boundary_inverse_checks": boundary_count,
            "all_F83_pair_inverse_checks": pair_count,
            "rank_deficient_and_singular_and_singleton_guards": "PASS",
            "known_odd_half_and_unknown_mate_controls": "PASS",
            "body_context_N17_crosses_triple_tail": "PASS",
            "universal_no_repeat": False,
            "repeat_witness_plaintext": repeated, "repeat_ciphertext": [41, 41],
            "ABA_witness_plaintext": aba, "ABA_ciphertext": [8, 41, 8]}


def assumptions():
    return {"cipher": "F(x)=M*x+b over F83, column-vector digraphs",
            "ciphertext_coordinates": "unchanged canonical numerical labels0..82",
            "alphabet": "all29 unchanged fixed P83 registry inventories/orders",
            "cribs": "all38 exact SOC strings; case and source escapes unchanged",
            "key": "six residues, complete M,b from earliest lexicographic affine-independent triple of complete plaintext pairs",
            "key_formula": "U=[Xb-Xa,Xc-Xa]; M=[Yb-Ya,Yc-Ya]*inverse(U); offset=Ya-M*Xa",
            "key_condition": "det(U)!=0 and det(M)!=0; no independent triple is UNCLEAR; singular map is rejected",
            "verification": "all complete crib pairs, then inverse-decode observed complete pair at final odd crib slot and check ONLY its known first component",
            "no_completion": "No guessed second plaintext half, missing matrix entry, arbitrary permutation, padding or singleton rule",
            "frame": FRAME, "reading": "full canonical forward label stream",
            "header": "c1..c15 is text p0..p14; body begins c16/p15; no reset",
            "reset": "same M,b; independent message start phase0 at c1; c0 preserved ignored metadata",
            "tail": TAIL,
            "tail_encoder": "for odd N>=3, last pair X plus singleton z: C=F(X), D=F((z,C1)); emit(D0,D1,C0)",
            "tail_inverse": "U=inverseF((D0,D1))=(z,C1); X=inverseF((C0,U1)); emit(X0,X1,U0)",
            "lengths": "N0 empty identity; N1 UNKNOWN/unsupported; even>=2 ordinary; odd>=3 triple tail",
            "body_context": "encrypt p[14:] starting aligned pair phase14, then drop its first output; retains final triple and compares c16..end; first context output checks c15",
            "prefix_guard": "odd crib observed mate must remain within ordinary region: m+(m%2)<=N for even N, <=N-3 for odd N",
            "shared_groups": [{"id": g, "messages": list(names), "shared_c1_labels": n}
                              for g, names, n in GROUPS],
            "group_evidence": "groups are separate crib hypotheses; identical prefixes repeat constraints, not independent confirmation",
            "dedup": "complete successful keys by(P83 ID,M,b,frame,tail); source/group aliases retained",
            "source_limit": "Current English tablet fields linked to October XML; wording not authenticated October2020; no Finnish column",
            "structure_limits": "Permits repeated adjacent labels and ABA; no universal no-repeat, flatness, mod101 or single-label isomorphism guarantee",
            "conditional_equality": "under identical key/phase, equal complete ordinary cipher pairs imply equal plaintext pairs; broader equality-pattern observations do not imply equal plaintext",
            "adaptation_attribution": "Our explicitly defined F83/triple-tail model; no published CTS compliance, published cipher equivalence or novelty claim",
            "success": "CRIB HIT only for unchanged whole source window; SIGNAL requires substantive coherent uncribbed Finnish/English with exact all-position from-text reencryption",
            "not_claimed": "No independent review, fitted solver, p-value, null, historical word-pair credit or blinding; all9 already exposed"}


def validate_source(registry, packet, instances, registry_pin):
    alphabets, cribs = registry["alphabets"], packet["cribs"]
    assert len(alphabets) == 29 and len(cribs) == 38
    assert packet["alphabet_registry_pin"]["sha256"] == registry_pin["sha256"]
    assert [a["id"] for a in alphabets] == [f"P83-{i:03d}" for i in range(1, 30)]
    assert [c["id"] for c in cribs] == [f"SOC{i:03d}" for i in range(1, 39)]
    assert len(instances["source_instances"]) == 56
    for a in alphabets:
        assert len(a["characters"]) == len(set(a["characters"])) == 83
        assert sha(a["characters"].encode("utf-8")) == a["UTF8_sha256"]
    for c in cribs:
        assert len(c["text"]) == c["length_codepoints"] <= 19
        assert sha(c["text"].encode("utf-8")) == c["UTF8_sha256"]
        eligible = [a["id"] for a in alphabets if set(c["text"]) <= set(a["characters"])]
        assert eligible == c["eligible_alphabet_ids"]
    return alphabets, cribs


def manifest(out):
    # Explicit owned file inventory: no search outside this generated directory.
    return [{"path": p.relative_to(out).as_posix(), **pin(p)}
            for p in sorted((out / "generated").iterdir()) if p.is_file()]


def prepare(root, input_root, out):
    if out.exists():
        raise ValueError("fresh output directory required for prepare")
    controls = run_controls()  # Controls do not read any external input.
    out.mkdir(parents=True)
    generated = out / "generated"
    generated.mkdir()
    (out / ".gitignore").write_text("generated/\n", encoding="utf-8")
    source_pins = []
    snapshots = {}
    for i, rel in enumerate(SOURCES):
        source = input_root / rel
        data = source.read_bytes()
        snapshot = f"generated/INPUT_{i:02d}_{source.name}"
        (out / snapshot).write_bytes(data)
        info = {"path": rel, "snapshot": snapshot, **pin(source)}
        source_pins.append(info)
        snapshots[rel] = info
    executed = generated / "EXECUTED_SOURCE.py"
    executed.write_bytes((root / SCRIPT).read_bytes())
    registry = load(out / snapshots[REGISTRY]["snapshot"])
    packet = load(out / snapshots[PACKET]["snapshot"])
    instances = load(out / snapshots[INSTANCES]["snapshot"])
    alphabets, cribs = validate_source(registry, packet, instances, snapshots[REGISTRY])
    dump(out / "CONTROLS.json", controls)
    dump(generated / "ASSUMPTIONS.json", assumptions())
    dump(out / "INPUTS.json", {"schema": "affine_digraph_sourced_crib_inputs_v1",
         "date": "2026-10-11", "assumptions": assumptions(),
         "source_inputs": source_pins, "script": {"path": SCRIPT, **pin(executed)},
         "owned_paths": [SCRIPT, OUT + "/"], "input_root": str(input_root),
         "canonical_messages_access": "only run, after these passed controls",
         "controls": {"path": "CONTROLS.json", **pin(out / "CONTROLS.json")},
         "dependencies": "Python3 standard library only", "seeds": None,
         "regeneration": ["python " + SCRIPT + " --root . --input-root . --out results/affine_digraph_FRESH_REGEN --stage prepare",
                          "python " + SCRIPT + " --root . --input-root . --out results/affine_digraph_FRESH_REGEN --stage run"],
         "prior_all9_information": "published no-adjacent repeats/ABA/shared groups/header boundary; all9 previously exposed, no reserved prediction"})
    dump(out / "RESULT.json", {"schema": "affine_digraph_sourced_crib_result_v1",
         "status": "READY_CONTROLS_PASS_NO_EYE_ACCESS", "is_SIGNAL": False,
         "counts": {"controls_exact_keys": 4, "controls_exact_fulltexts": 4,
                    "alphabets": len(alphabets), "cribs": len(cribs),
                    "actual_key_derivations": 0, "Eye_decodings": 0},
         "source_pin": pin(executed), "generated_manifest": manifest(out)})
    print(json.dumps({"status": "READY_CONTROLS_PASS_NO_EYE_ACCESS",
                      "source_pin": pin(executed), "controls": {
                          k: controls[k] for k in ("fresh_exact_keys", "fresh_exact_full_plaintexts", "boundary_inverse_checks", "all_F83_pair_inverse_checks")}}, indent=2))


def load_messages(path):
    """Accept only an unambiguous literal numerical-label list per named message."""
    obj = load(path)
    if isinstance(obj, dict) and "messages" in obj:
        obj = obj["messages"]
    items = list(obj.items()) if isinstance(obj, dict) else [(None, row) for row in obj]
    out = {}
    for name, row in items:
        if isinstance(row, dict):
            name = row.get("id", row.get("name", name))
            candidates = [(k, v) for k, v in row.items() if isinstance(v, list)
                          and v and all(type(x) is int and 0 <= x < MOD for x in v)]
            if len(candidates) != 1:
                raise ValueError(f"ambiguous numerical-label schema for {name}: {[k for k, _ in candidates]}")
            values = candidates[0][1]
        else:
            values = row
        if not isinstance(name, str) or not isinstance(values, list):
            raise ValueError("unnamed or non-list message")
        if not values or not all(type(x) is int and 0 <= x < MOD for x in values):
            raise ValueError(f"invalid literal labels in {name}")
        if name in out:
            raise ValueError("duplicate message")
        aliases = {f"east{i}": f"E{i}" for i in range(1, 6)}
        aliases.update({f"west{i}": f"W{i}" for i in range(1, 5)})
        canonical_name = aliases.get(name, name)
        if canonical_name in out:
            raise ValueError("duplicate canonical message")
        out[canonical_name] = values
    assert set(out) == {"E1", "E2", "E3", "E4", "E5", "W1", "W2", "W3", "W4"}
    return out


def run(root, input_root, out):
    inputs = load(out / "INPUTS.json")
    before = load(out / "RESULT.json")
    assert before["status"] == "READY_CONTROLS_PASS_NO_EYE_ACCESS"
    assert pin(root / SCRIPT) == {k: inputs["script"][k] for k in ("bytes", "sha256", "canonical_LF_sha256")}
    assert pin(out / "CONTROLS.json") == {k: inputs["controls"][k] for k in ("bytes", "sha256", "canonical_LF_sha256")}
    assert load(out / "CONTROLS.json")["status"] == "PASS"
    snapshots = {p["path"]: p for p in inputs["source_inputs"]}
    for info in snapshots.values():
        assert pin(out / info["snapshot"]) == {k: info[k] for k in ("bytes", "sha256", "canonical_LF_sha256")}
    alphabets, cribs = validate_source(load(out / snapshots[REGISTRY]["snapshot"]),
        load(out / snapshots[PACKET]["snapshot"]),
        load(out / snapshots[INSTANCES]["snapshot"]), snapshots[REGISTRY])
    message_source = input_root / MESSAGES
    messages = load_messages(message_source)  # FIRST canonical Eye access.
    (out / "generated" / "CANONICAL_MESSAGES.json").write_bytes(message_source.read_bytes())
    message_pin = {"path": MESSAGES, **pin(message_source)}
    group_receipts = []
    for gid, names, shared in GROUPS:
        ref = messages[names[0]]
        assert all(messages[name][1:shared + 1] == ref[1:shared + 1] for name in names)
        assert len({messages[name][shared + 1] for name in names}) == 3
        group_receipts.append({"id": gid, "names": list(names),
                               "shared_c1_labels": shared, "verified": True,
                               "independent_evidence": False})
    rows, keys = [], {}
    for a in alphabets:
        chars = a["characters"]
        lookup = {char: i for i, char in enumerate(chars)}
        for crib in cribs:
            for gid, names, shared in GROUPS:
                row = {"id": f"{a['id']}/{crib['id']}/{gid}",
                       "alphabet_id": a["id"], "crib_id": crib["id"],
                       "group_id": gid, "crib_length": len(crib["text"]),
                       "frame": FRAME, "tail": TAIL}
                missing = sorted(set(crib["text"]) - set(chars))
                if missing:
                    row.update(status="CAPACITY_SKIP", missing_characters=missing)
                    rows.append(row)
                    continue
                plain = [lookup[c] for c in crib["text"]]
                if not all(prefix_ordinary_capacity(len(messages[name]) - 1, len(plain)) for name in names):
                    row["status"] = "PREFIX_TAIL_OVERLAP_UNCLEAR"
                    rows.append(row)
                    continue
                observed = messages[names[0]][1:]
                key = derive(plain, observed)
                row.update(key)
                if key["status"] != "IDENTIFIED":
                    rows.append(row)
                    continue
                checks = {name: whole_crib_check(plain, messages[name][1:], key["M"], key["b"]) for name in names}
                row["group_checks"] = checks
                if not all(check["matches"] for check in checks.values()):
                    row["status"] = "WHOLE_CRIB_CONTRADICTION"
                else:
                    row["status"] = "CRIB_HIT"
                    token = (a["id"], tuple(v for r in key["M"] for v in r), tuple(key["b"]), FRAME, TAIL)
                    if token not in keys:
                        keys[token] = {"id": f"AK{len(keys) + 1:04d}",
                                       "alphabet_id": a["id"], "M": key["M"],
                                       "b": key["b"], "det_M": key["det_M"],
                                       "aliases": [], "frame": FRAME, "tail": TAIL}
                    keys[token]["aliases"].append(row["id"])
                    row["deduplicated_key_id"] = keys[token]["id"]
                rows.append(row)
    alphabet_map = {a["id"]: a for a in alphabets}
    decodings = []
    for key in keys.values():
        chars = alphabet_map[key["alphabet_id"]]["characters"]
        lookup = {c: i for i, c in enumerate(chars)}
        for name, cipher in messages.items():
            if len(cipher) - 1 == 1:
                decodings.append({"key_id": key["id"], "message": name,
                                  "status": "LENGTH1_UNKNOWN", "plaintext": None})
                continue
            values = decrypt(cipher[1:], key["M"], key["b"])
            text = "".join(chars[v] for v in values)
            # Ordinary FROM-TEXT re-encoding, not cached numerical replay.
            text_values = [lookup[c] for c in text]
            encoded = [cipher[0]] + encrypt(text_values, key["M"], key["b"])
            assert encoded == cipher
            body = text[15:]
            if len(values) >= 16:
                context = [lookup[c] for c in text[14:]]
                body_encoded = encrypt(context, key["M"], key["b"])
                assert body_encoded == cipher[15:]
                assert body_encoded[1:] == cipher[16:]
            else:
                body_encoded = []
                assert body == ""
            decodings.append({"key_id": key["id"], "message": name,
                 "status": "DECODED_AWAITING_READING", "plaintext": text,
                 "header15": text[:15], "body": body,
                 "ciphertext_metadata_c0": cipher[0],
                 "plaintext_length": len(values), "full_from_text_reencryption": True,
                 "body_context_reencryption": True,
                 "body_context_start_plain_index": 14})
    dump(out / "generated" / "KEY_TRIAL_ROWS.json", rows)
    dump(out / "generated" / "COMPLETE_CONSISTENT_KEYS.json", list(keys.values()))
    dump(out / "generated" / "FULL_DECODINGS.json", decodings)
    counts = Counter(row["status"] for row in rows)
    numerical = {"candidate_tuples": len(rows), "capacity_skips": counts["CAPACITY_SKIP"],
        "eligible_tuples": len(rows) - counts["CAPACITY_SKIP"],
        "identified_nonsingular_keys": sum(bool(row.get("det_M")) for row in rows),
        "rank_deficient": counts["RANK_DEFICIENT_UNCLEAR"],
        "singular_rejects": counts["SINGULAR_REJECT"],
        "prefix_tail_overlap": counts["PREFIX_TAIL_OVERLAP_UNCLEAR"],
        "whole_crib_contradictions": counts["WHOLE_CRIB_CONTRADICTION"],
        "crib_hits": counts["CRIB_HIT"], "deduplicated_consistent_keys": len(keys),
        "full_message_decodings": sum(d["plaintext"] is not None for d in decodings),
        "full_decoded_characters": sum(d.get("plaintext_length", 0) for d in decodings),
        "full_readings": 0, "body_readings": 0,
        "historical_literal_word_pair_credit": 0, "controls_exact_keys": 4,
        "controls_exact_fulltexts": 4}
    lines = ["# Exact affine-digraph source-crib tuples", "",
        "One unchanged F83 rule and triple-tail mode; c0 metadata, c1 pair phase0.",
        "Every group is a separate opening hypothesis; identical prefixes reuse constraints.",
        "Complete rejected key values and all source/alphabet assumptions are in manifest-pinned generated files.",
        "No partial key, output scoring, null, arbitrary completion or historical word-pair credit.", "",
        "| Tuple | Status | Basis pair indices | M row-major; b | First mismatch p index |", "|---|---|---|---|---|"]
    for row in rows:
        matrix = ",".join(str(v) for r in row.get("M") or [] for v in r)
        offset = ",".join(map(str, row.get("b") or []))
        mismatches = [c["first_mismatch_plain_index"] for c in row.get("group_checks", {}).values()
                      if c["first_mismatch_plain_index"] is not None]
        lines.append(f"| {row['id']} | {row['status']} | {row.get('basis_pair_indices', '')} | {matrix};{offset} | {min(mismatches) if mismatches else ''} |")
    (out / "KEY_TRIAL_ROWS.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    unknown = counts["RANK_DEFICIENT_UNCLEAR"] + counts["PREFIX_TAIL_OVERLAP_UNCLEAR"]
    status = "AWAITING_PLAINTEXT_INSPECTION" if keys else "UNCLEAR" if unknown else "NOTHING"
    result = {"schema": "affine_digraph_sourced_crib_result_v1", "date": "2026-10-11",
        "status": status, "is_SIGNAL": False, "counts": numerical,
        "status_counts": dict(counts), "canonical_messages_pin": message_pin,
        "source_pin": inputs["script"], "group_checks": group_receipts,
        "whole_crib_known_odd_half": "checked if all prior pairs match; observed mate retained, no unknown plaintext half fitted",
        "source_packet_unchanged": True, "all29_alphabets_all38_cribs_retained": True,
        "partial_keys_decrypted": 0, "no_repeat_guarantee": False,
        "reading": "zero displays when no complete consistent key; otherwise pending manual full/header/body inspection",
        "limits": ["Failure is scoped to this exact fixed-registry/38-source-crib/F83/digraph/frame/triple-tail tuple.",
                   "No exclusion of broader affine, Hill, alternative coordinate, framing or plaintext families.",
                   "Reencryption under a constructed key and repeated shared opening are checks, not independent readable-content evidence.",
                   "Not a published CTS implementation, independent review, null or fitted-solver reopening."],
        "generated_manifest": manifest(out), "regeneration": inputs["regeneration"]}
    dump(out / "RESULT.json", result)
    print(json.dumps({"status": status, "counts": numerical,
                      "canonical_messages_pin": message_pin}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--input-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path(OUT))
    parser.add_argument("--stage", choices=("prepare", "run"), required=True)
    args = parser.parse_args()
    root, input_root = args.root.resolve(), args.input_root.resolve()
    out = args.out.resolve() if args.out.is_absolute() else root / args.out
    if args.stage == "prepare":
        prepare(root, input_root, out)
    else:
        run(root, input_root, out)


if __name__ == "__main__":
    main()
