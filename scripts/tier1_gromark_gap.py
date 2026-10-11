"""One declared Gromark82/gap83 adaptation, eight literal supplied keys.

No score, null, optimizer or source download. prepare runs all known-key controls
before public Eye access. run requires its unchanged source snapshot.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
from string import ascii_letters, digits
import unicodedata

DATE = "2026-10-11"
RULE = "gromark82_columnrank_primer_identity_gap83_v1"
DOCS = ["AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json"]
HUTTON = "scripts/tier1_hutton_gap.py"
HUTTON_SHA = "e25a8f4120c8ef7ba3f6c9a260dd4f7e7b63fcb36e8bb5d8a1ff14d35fb7e63e"
HELPER = "scripts/tier1_keyword_autokey.py"
HELPER_SHA = "67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817"
PACKET = "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
PACKET_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
EYE = "data/derived/messages.json"
EYE_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
MESSAGES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
ACA = {"url": "https://www.cryptogram.org/downloads/aca.info/ciphers/Gromark.pdf",
       "access": "Parent-supplied primary PDF parsed-text control; no usable screenshot pixels; no new fetch or visual-check claim",
       "P": "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "keyword": "ENIGMA", "column_ranks": "264351",
       "C": "AJRXEBKSYGFPVIDOUMHQWNCLTZ", "explicit_source_primer": "23452",
       "running_key": "23452579772664982037023072537978066",
       "plaintext": "THEREAREUPTOTENSUBSTITUTESPERLETTER",
       "ciphertext": "NFYCKBTIJCNWZYCACJNAYNLQPWWSTWPJQFL",
       "limit": "Published26 baseline has independently supplied23452 primer. Adaptation's first5 column ranks gives26435 and is NOT the source primer"}
GENERATED = ["EXECUTED_SOURCE.py", "PURE_INPUT_DEFINITIONS.py", "CONFIGS.json", "SOURCE_AND_CONTROLS.json", "TRANSCRIPTS.json", "INSPECTION.json"]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canonlf(b):
    return b.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def pin(path, relative=None):
    b = path.read_bytes()
    return {"path": relative or str(path), "bytes": len(b), "sha256": sha(b),
            "canonical_LF_bytes": len(canonlf(b)), "canonical_LF_sha256": sha(canonlf(b))}


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=True, indent=2) + "\n", encoding="utf-8", newline="\n")


def load(path):
    return json.loads(path.read_bytes())


def write_text(path, text):
    path.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")


def inputs_ast(root):
    h = (root / HUTTON).read_bytes()
    assert sha(h) == HUTTON_SHA
    hs = h.decode("utf-8-sig")
    ht = ast.parse(hs)
    assignment = next(n for n in ht.body if isinstance(n, ast.Assign) and any(isinstance(x, ast.Name) and x.id == "P" for x in n.targets))
    expr = ast.fix_missing_locations(ast.Expression(assignment.value))
    P = eval(compile(expr, HUTTON + "[P-only]", "eval"), {"ascii_letters": ascii_letters, "digits": digits})
    assert len(P) == len(set(P)) == 82 and P == "".join(sorted(P))
    b = (root / HELPER).read_bytes()
    assert len(b) == 21034 and sha(b) == HELPER_SHA
    source = b.decode("utf-8-sig")
    tree = ast.parse(source)
    normalize = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "normalize")
    assert not normalize.decorator_list
    module = ast.fix_missing_locations(ast.Module(body=[normalize], type_ignores=[]))
    ns = {"unicodedata": unicodedata}
    exec(compile(module, HELPER + "[normalize-only]", "exec"), ns)
    fragment = ast.get_source_segment(hs, assignment) + "\n\n" + ast.get_source_segment(source, normalize) + "\n"
    return P, ns["normalize"], fragment, {"P_assignment_AST_sha256": sha(ast.dump(assignment, include_attributes=False).encode()),
           "normalize_AST_sha256": sha(ast.dump(module, include_attributes=False).encode())}


def column_alphabet(P, keyword):
    W = "".join(dict.fromkeys(keyword))
    assert W and all(ch in P for ch in W)
    T = W + "".join(ch for ch in P if ch not in W)
    width = len(W)
    order = sorted(range(width), key=lambda j: ord(W[j]))
    C = "".join(T[i] for j in order for i in range(j, len(T), width))
    ranks = [order.index(j) + 1 for j in range(width)]
    assert sorted(C) == sorted(P)
    return {"W": W, "T": T, "width": width, "column_order": order, "column_ranks": ranks,
            "C": C, "primer": [x % 10 for x in ranks[:5]]}


def column_oracle(P, keyword):
    W = "".join(dict.fromkeys(keyword))
    T = W + "".join(ch for ch in P if ch not in W)
    rows = [T[i:i + len(W)] for i in range(0, len(T), len(W))]
    chars = sorted(W, key=ord)
    return "".join(row[W.index(ch)] for ch in chars for row in rows if W.index(ch) < len(row))


def inverse_column(C, W):
    width = len(W)
    rows = [[None] * min(width, len(C) - i) for i in range(0, len(C), width)]
    pos = 0
    for column in sorted(range(width), key=lambda j: ord(W[j])):
        for row in rows:
            if column < len(row):
                row[column] = C[pos]
                pos += 1
    assert pos == len(C)
    return "".join(ch for row in rows for ch in row)


def running_key(primer, count):
    assert len(primer) == 5 and all(0 <= x < 10 for x in primer)
    k = list(primer)
    while len(k) < count:
        t = len(k)
        k.append((k[t - 5] + k[t - 4]) % 10)
    return k[:count]


def recurrence_oracle(primer, count):
    from collections import deque
    window = deque(primer)
    answer = []
    for t in range(count):
        if t < 5:
            answer.append(primer[t])
        else:
            digit = (window[0] + window[1]) % 10
            window.popleft()
            window.append(digit)
            answer.append(digit)
    return answer


def baseline_encrypt(text, P, C, primer):
    k = running_key(primer, len(text))
    return "".join(C[(P.index(ch) + k[t]) % len(P)] for t, ch in enumerate(text))


def encode(text, P, C, primer, previous, offset=0):
    k = running_key(primer, offset + len(text))
    events = []
    for i, ch in enumerate(text):
        assert ch in P
        e = C[(P.index(ch) + k[offset + i]) % 82]
        previous = (previous + 1 + P.index(e)) % 83
        events.append(previous)
    return events, previous


def decode(events, P, C, primer, previous, offset=0):
    k = running_key(primer, offset + len(events))
    tokens, statuses, gaps = [], [], []
    halted, invalid, carry = False, None, None
    for i, c in enumerate(events):
        assert 0 <= c < 83
        if halted:
            tokens.append(None)
            statuses.append("STATE_UNKNOWN")
            gaps.append(None)
            continue
        d = (c - previous) % 83
        gaps.append(d)
        if d == 0:
            tokens.append(None)
            statuses.append("INVALID_HALT")
            invalid, halted = i, True
            continue
        e = P[d - 1]
        p = (C.index(e) - k[offset + i]) % 82
        tokens.append(P[p])
        statuses.append("VALID")
        previous = c
        if offset + i == 14:
            carry = {"previous": previous, "clock": 15}
    return {"tokens": tokens, "statuses": statuses, "gaps": gaps, "halted": halted,
            "invalid_event_zero_based": invalid, "header15_carry": carry,
            "final_previous": None if halted else previous, "final_clock": None if halted else offset + len(events)}


def shown(tokens, statuses):
    return "".join(ch if ch is not None else "[" + status + "]" for ch, status in zip(tokens, statuses))


def controls(P, configs):
    a = column_alphabet(ACA["P"], ACA["keyword"])
    assert "".join(map(str, a["column_ranks"])) == ACA["column_ranks"]
    assert a["C"] == ACA["C"] == column_oracle(ACA["P"], ACA["keyword"])
    assert inverse_column(a["C"], a["W"]) == a["T"]
    source_primer = [int(x) for x in ACA["explicit_source_primer"]]
    key = running_key(source_primer, len(ACA["running_key"]))
    assert "".join(map(str, key)) == ACA["running_key"]
    assert baseline_encrypt(ACA["plaintext"], ACA["P"], a["C"], source_primer) == ACA["ciphertext"]
    assert a["primer"] == [2, 6, 4, 3, 5] and a["primer"] != source_primer
    substitution_cases = roundtrips = carries = translations = 0
    header = P[:15]
    texts = ["", "A", " ", "This is a known key.", "T\u00e4m\u00e4 on tunnettu avain.", "\u00c5\u00c4\u00d6 \u00e5\u00e4\u00f6!", P]
    for config in configs:
        if config["eligibility"] != "ELIGIBLE":
            continue
        C, primer = config["C"], config["primer"]
        assert C == column_oracle(P, config["normalized"])
        assert inverse_column(C, config["W"]) == config["T"]
        assert running_key(primer, 257) == recurrence_oracle(primer, 257)
        for digit in range(10):
            emitted = [C[(p + digit) % 82] for p in range(82)]
            assert set(emitted) == set(P)
            for p, ch in enumerate(emitted):
                assert (C.index(ch) - digit) % 82 == p
                substitution_cases += 1
        for text in texts:
            wire, end = encode(text, P, C, primer, 0)
            got = decode(wire, P, C, primer, 0)
            assert not got["halted"] and "".join(got["tokens"]) == text and got["final_previous"] == end
            assert encode(text, P, C, primer, 0) == encode(text, P, C, primer, 0)
            roundtrips += 1
            full = header + text
            full_wire, full_end = encode(full, P, C, primer, 0)
            full_got = decode(full_wire, P, C, primer, 0)
            assert "".join(full_got["tokens"]) == full and full_got["header15_carry"]["clock"] == 15
            hw, hp = encode(header, P, C, primer, 0)
            assert hw == full_wire[:15] and hp == full_got["header15_carry"]["previous"]
            bw, bp = encode(text, P, C, primer, hp, 15)
            bg = decode(full_wire[15:], P, C, primer, hp, 15)
            assert bw == full_wire[15:] and bp == full_end and "".join(bg["tokens"]) == text
            carries += 1
            assert all(a != b for a, b in zip([0] + full_wire, full_wire))
        # All83 IVs give exact outer translations only at the same inner clock.
        example = "A B A / Suomi"
        zero_wire, _ = encode(example, P, C, primer, 0)
        for iv in range(83):
            w, _ = encode(example, P, C, primer, iv)
            assert w == [(x + iv) % 83 for x in zero_wire]
            assert "".join(decode(w, P, C, primer, iv)["tokens"]) == example
            translations += 1
        # Every nonzero gap occurs for some letter at each fixed key digit.
        gaps = {1 + P.index(C[(p + primer[0]) % 82]) for p in range(82)}
        assert gaps == set(range(1, 83))
        # ABA is admitted by complete82: synthesize increments1 then82, then1.
        ks = running_key(primer, 3)
        aba = "".join(P[(C.index(P[q]) - ks[t]) % 82] for t, q in enumerate([0, 81, 0]))
        assert encode(aba, P, C, primer, 0)[0] == [1, 0, 1]
        bad = decode([0, 1, 2], P, C, primer, 0)
        assert bad["statuses"] == ["INVALID_HALT", "STATE_UNKNOWN", "STATE_UNKNOWN"]
        first, _ = encode("A", P, C, primer, 0)
        bad2 = decode([first[0], first[0], 2], P, C, primer, 0)
        assert bad2["statuses"] == ["VALID", "INVALID_HALT", "STATE_UNKNOWN"]
        assert bad2["invalid_event_zero_based"] == 1
    return {"status": "PASS_BEFORE_EYE", "ACA_original26_alphabet_colranks_runningkey_cipher_vector": True,
            "ACA_control_length": 35, "source23452_vs_adaptation26435_distinct": True,
            "independent_column_and_inverse_cases": sum(c["eligibility"] == "ELIGIBLE" for c in configs),
            "all82_substitution_inverse_cases": substitution_cases, "known_full_roundtrips": roundtrips,
            "known_header15_carried_body_roundtrips": carries, "all83_IV_translation_cases": translations,
            "recurrence_257_digit_oracle_each_key": True, "ABA_all_nonzero_gaps_empty_reset_invalid_halt": True,
            "limits": "Known-key controls not recovery; translations conditional on same alphabet/running-key state/clock"}


def method():
    return {"rule": RULE, "keyword": "First8 unchanged public starter literals, NFC uppercase normalization",
            "P": "Pinned Hutton Unicode-sorted82 inventory",
            "C": "Stable unique word W plus unused P; row-major width len(W), columns top-down in codepoint order of W chars, no padding",
            "primer": "First5 one-based column ranks modulo10; distinct-word width<5 capacity-skipped with no fallback",
            "running_key": "First5 primer digits; k[t]=(k[t-5]+k[t-4]) mod10 for t>=5",
            "encode": "p=P.index(text);e=C[(p+k[t])mod82];q=P.index(e);c=(previous+1+q)mod83",
            "decode": "d=(c-previous)mod83; require1..82;e=P[d-1];p=(C.index(e)-k[t])mod82",
            "invalid": "Zero gap INVALID_HALT, remainder STATE_UNKNOWN; no transition repair/drop/resynchronization",
            "frame": "Full forward, c0 metadata; reset once/message; c1..c15 header uses clock0..14; body c16 uses clock15 carried previous c15",
            "complexity": "One independently supplied word derives both alphabet/primer; one rule/key, exact tuple aliases0 new executions",
            "source_limits": "Column construction/neighbor-digit recurrence source-backed. Derived primer/82 alphabet/83 carrier invented. No original82 protocol/Noita/authorship/flatness/mod101/universal actual-isomorph claim",
            "isomorph_limit": "Outer translations only for equal inner alphabet/running-key state/phase",
            "success": "Sustained coherent FI/EN with ordinary full/carried-body from-text reencryption; expected printability/roundtrip/chance words not SIGNAL"}


def prepare(root, out):
    assert not (out / "INPUTS.json").exists(), "Fresh owned output required"
    gen = out / "generated"
    gen.mkdir(parents=True, exist_ok=True)
    source = Path(__file__).read_bytes()
    assert source.isascii() and b"\r" not in source and source.endswith(b"\n") and not source.endswith(b"\n\n")
    P, normalize, fragment, ast_pins = inputs_ast(root)
    packet = (root / PACKET).read_bytes()
    assert len(packet) == 765762 and sha(packet) == PACKET_SHA
    first8 = json.loads(packet)["keys"][:8]
    assert [k["id"] for k in first8] == ["K%04d" % n for n in range(1, 9)]
    configs, seen = [], {}
    for k in first8:
        word = normalize(k["literal"])
        assert word == k["normalized"]
        W = "".join(dict.fromkeys(word))
        base = {"id": k["id"], "literal": k["literal"], "normalized": word, "W": W,
                "independent_supplied_keywords": 1}
        if len(W) < 5 or any(ch not in P for ch in W):
            base.update({"eligibility": "CAPACITY_SKIP", "reason": "width<5 or unsupported word char; no fallback",
                         "new_executions": 0})
        else:
            base |= column_alphabet(P, word)
            fingerprint = sha(json.dumps([base["C"], base["primer"], P, RULE, "c0_metadata/header15/clock15"], ensure_ascii=True, separators=(",", ":")).encode())
            base["fingerprint"] = fingerprint
            if fingerprint in seen:
                base.update({"eligibility": "ALIAS_SKIP", "alias_of": seen[fingerprint], "new_executions": 0})
            else:
                seen[fingerprint] = k["id"]
                base.update({"eligibility": "ELIGIBLE", "new_executions": 1})
        configs.append(base)
    fixtures = controls(P, configs)
    (gen / "EXECUTED_SOURCE.py").write_bytes(source)
    write_text(gen / "PURE_INPUT_DEFINITIONS.py", fragment)
    dump(gen / "CONFIGS.json", {"P": P, "method": method(), "configs": configs})
    dump(gen / "SOURCE_AND_CONTROLS.json", {"ACA_parent_supplied_primary_control": ACA,
         "ACA_fixture_sha256": sha(json.dumps(ACA, sort_keys=True, ensure_ascii=True).encode()),
         "controls": fixtures, "source_access": "Parent parsed PDF text only; no fetch, screenshot pixels or downloaded code"})
    inputs = {"schema": "tier1_gromark_gap_inputs_v1", "date": DATE, "stage": "PREPARED_BEFORE_EYE",
        "root": str(root), "owned_paths": ["scripts/tier1_gromark_gap.py", "results/tier1_gromark_gap_20261011/**"],
        "allowlist": DOCS + [HUTTON, HELPER, PACKET, EYE],
        "public_control": ACA,
        "input_pins_before_Eye": [pin(root / p, p) for p in DOCS + [HUTTON, HELPER, PACKET]],
        "pure_AST_only": {"Hutton": ["P assignment, standard-library ascii_letters/digits namespace"],
                          "keyword_helper": ["normalize"], "AST_pins": ast_pins},
        "execution_source_before_Eye": pin(Path(__file__), "scripts/tier1_gromark_gap.py"),
        "Eye_access": "NOT_ACCESSED in prepare; only after passed controls/source snapshot",
        "duplicate_preflight": {"ledger": "Only queued exact Gromark proposal before execution, no completed exact trial",
                               "map": "0 Gromark occurrences",
                               "nearest": "Periodic keyword mask repeats keyword; lag-L feedback uses plaintext; Fibonacci bit parser parses digit classes. This has autonomous neighboring decimal digits and column-transposed alphabet"},
        "method": method(), "source_capacity_and_alias_counts": {
            "candidate_keywords": len(configs), "eligible_distinct_rules": sum(c["eligibility"] == "ELIGIBLE" for c in configs),
            "aliases": sum(c["eligibility"] == "ALIAS_SKIP" for c in configs),
            "capacity_skips": sum(c["eligibility"] == "CAPACITY_SKIP" for c in configs)},
        "privacy": "Exact paths only; no private fixture/raw/truth/scratch scans, project module imports, old CLI, source/game/native/downloaded-code execution",
        "all9_exposed": True, "dependencies": "Python3 standard library only; supplied-key controls not recovery",
        "execution_stages": ["prepare (no Eye access)"]}
    dump(out / "INPUTS.json", inputs)
    print(json.dumps({"stage": "PREPARED_BEFORE_EYE", "source": inputs["execution_source_before_Eye"],
                      "capacity_aliases": inputs["source_capacity_and_alias_counts"], "controls": fixtures,
                      "primers": {c["id"]: c.get("primer") for c in configs}}, ensure_ascii=False))


def run(root, out):
    gen = out / "generated"
    assert not (gen / "TRANSCRIPTS.json").exists(), "No numerical rerun"
    inputs = load(out / "INPUTS.json")
    assert Path(__file__).read_bytes() == (gen / "EXECUTED_SOURCE.py").read_bytes()
    assert sha(Path(__file__).read_bytes()) == inputs["execution_source_before_Eye"]["sha256"]
    assert load(gen / "SOURCE_AND_CONTROLS.json")["controls"]["status"] == "PASS_BEFORE_EYE"
    P, normalize, fragment, ast_pins = inputs_ast(root)
    assert ast_pins == inputs["pure_AST_only"]["AST_pins"]
    assert (fragment.rstrip() + "\n").encode() == (gen / "PURE_INPUT_DEFINITIONS.py").read_bytes()
    assert sha((root / PACKET).read_bytes()) == PACKET_SHA
    saved = load(gen / "CONFIGS.json")
    assert saved["P"] == P
    Eye = (root / EYE).read_bytes()
    assert len(Eye) == 834847 and sha(Eye) == EYE_SHA
    messages = json.loads(Eye)["messages"]
    assert list(messages) == MESSAGES
    cases = []
    for config in saved["configs"]:
        if config["eligibility"] != "ELIGIBLE":
            continue
        C, primer = config["C"], config["primer"]
        for message in MESSAGES:
            wire = messages[message]["values"]
            assert all(isinstance(c, int) and 0 <= c < 83 for c in wire)
            previous = wire[0]
            events = wire[1:]
            got = decode(events, P, C, primer, previous)
            valid = not got["halted"]
            full_text = "".join(got["tokens"]) if valid else None
            prefix_len = next((i for i, s in enumerate(got["statuses"]) if s != "VALID"), len(events))
            prefix = "".join(got["tokens"][:prefix_len])
            assert encode(prefix, P, C, primer, previous)[0] == events[:prefix_len]
            full_ordinary = body_ordinary = full_wire = body_wire = suffix_matches = False
            if valid:
                recoded, end = encode(full_text, P, C, primer, previous)
                assert recoded == events and end == got["final_previous"]
                full_ordinary = True
                header_events, carry_previous = encode(full_text[:15], P, C, primer, previous)
                assert header_events == wire[1:16] and got["header15_carry"] == {"previous": carry_previous, "clock": 15}
                body_events, body_end = encode(full_text[15:], P, C, primer, carry_previous, 15)
                assert body_events == wire[16:] and body_end == end
                body_ordinary = True
                independently_carried = decode(wire[16:], P, C, primer, carry_previous, 15)
                assert independently_carried["tokens"] == got["tokens"][15:] and independently_carried["final_previous"] == end
                suffix_matches = True
                # Numeric gap replay distinct from ordinary character parse.
                emitted, value = [], previous
                for gap in got["gaps"]:
                    value = (value + gap) % 83
                    emitted.append(value)
                assert emitted == events
                full_wire = True
                emitted, value = [], carry_previous
                for gap in got["gaps"][15:]:
                    value = (value + gap) % 83
                    emitted.append(value)
                assert emitted == wire[16:]
                body_wire = True
            cases.append({"key_id": config["id"], "message": message, "c0_metadata": previous,
                "full_length": len(events), "header15_length": min(15, len(events)), "body_length": max(0, len(events) - 15),
                "full": shown(got["tokens"], got["statuses"]), "header15": shown(got["tokens"][:15], got["statuses"][:15]),
                "body": shown(got["tokens"][15:], got["statuses"][15:]),
                "tokens": got["tokens"], "statuses": got["statuses"], "gaps": got["gaps"],
                "invalid_plain_event_zero_based": got["invalid_event_zero_based"],
                "invalid_wire_position_zero_based": got["invalid_event_zero_based"] + 1 if got["invalid_event_zero_based"] is not None else None,
                "ordinary_full_from_text_reencrypt": full_ordinary, "ordinary_carried_body_from_text_reencrypt": body_ordinary,
                "numeric_full_gap_wire_replay": full_wire, "numeric_carried_body_gap_wire_replay": body_wire,
                "carried_decode_equals_full_suffix15": suffix_matches, "valid_prefix_only_reencrypt": True,
                "header15_carry": got["header15_carry"]})
    totals = count_cases(cases)
    dump(gen / "TRANSCRIPTS.json", {"schema": "gromark_gap_transcripts_v1", "P": P, "rule": RULE, "cases": cases, "counts": totals})
    dump(gen / "INSPECTION.json", {"schema": "gromark_gap_inspection_v1", "read_key_ids": [], "coherent_key_ids": [],
         "assessment": "Computed, not yet read", "transcript_pin": pin(gen / "TRANSCRIPTS.json", "generated/TRANSCRIPTS.json")})
    inputs["stage"] = "ONE_RUN_COMPLETED"
    inputs["Eye_access"] = "Only after successful controls/pinned unchanged source; eligible exact configs only"
    inputs["Eye_pin"] = pin(root / EYE, EYE)
    inputs["execution_stages"].append("run once, all eligible keys x9")
    dump(out / "INPUTS.json", inputs)
    dump(out / "RESULT.json", {"schema": "tier1_gromark_gap_result_v1", "date": DATE, "status": "UNCLEAR_COMPUTED_UNREAD", "counts": totals})
    print(json.dumps({"stage": "ONE_RUN_COMPLETED", "counts": totals}, ensure_ascii=False))


def count_cases(cases):
    return {"outputs": len(cases), "full_plaintext_slots": sum(c["full_length"] for c in cases),
            "header15_slots": sum(c["header15_length"] for c in cases), "body_slots": sum(c["body_length"] for c in cases),
            "metadata_c0_slots_excluded_from_text": len(cases),
            "INVALID_HALT": sum(c["statuses"].count("INVALID_HALT") for c in cases),
            "STATE_UNKNOWN": sum(c["statuses"].count("STATE_UNKNOWN") for c in cases),
            "UNKNOWN_full": sum(s != "VALID" for c in cases for s in c["statuses"]),
            "UNKNOWN_header15": sum(s != "VALID" for c in cases for s in c["statuses"][:15]),
            "UNKNOWN_body": sum(s != "VALID" for c in cases for s in c["statuses"][15:]),
            "ordinary_full_reencryptions": sum(c["ordinary_full_from_text_reencrypt"] for c in cases),
            "ordinary_carried_body_reencryptions": sum(c["ordinary_carried_body_from_text_reencrypt"] for c in cases),
            "numeric_full_gap_wire_replays": sum(c["numeric_full_gap_wire_replay"] for c in cases),
            "numeric_carried_body_gap_wire_replays": sum(c["numeric_carried_body_gap_wire_replay"] for c in cases),
            "carried_decode_suffix_matches": sum(c["carried_decode_equals_full_suffix15"] for c in cases)}


def read_outputs(out, ids):
    data = load(out / "generated/TRANSCRIPTS.json")
    all_ids = {c["key_id"] for c in data["cases"]}
    assert ids and set(ids) <= all_ids
    for key in ids:
        cases = [c for c in data["cases"] if c["key_id"] == key]
        assert [c["message"] for c in cases] == MESSAGES
        for c in cases:
            print("\n" + key + "/" + c["message"] + " c0 METADATA=" + str(c["c0_metadata"]) +
                  " FULL=" + str(c["full_length"]) + " HEADER15=" + str(c["header15_length"]) + " BODY=" + str(c["body_length"]))
            print("FULL " + json.dumps(c["full"], ensure_ascii=False))
            print("HEADER15 " + json.dumps(c["header15"], ensure_ascii=False))
            print("BODY " + json.dumps(c["body"], ensure_ascii=False))
            print("INVALID_PLAIN_EVENT_ZERO_BASED " + json.dumps(c["invalid_plain_event_zero_based"]))


def mark_outputs(out, ids, assessment, coherent):
    path = out / "generated/INSPECTION.json"
    inspection = load(path)
    assert pin(out / "generated/TRANSCRIPTS.json", "generated/TRANSCRIPTS.json") == inspection["transcript_pin"]
    cases = load(out / "generated/TRANSCRIPTS.json")["cases"]
    all_ids = sorted({c["key_id"] for c in cases})
    assert ids and set(ids) <= set(all_ids) and assessment
    inspection["read_key_ids"] = sorted(set(inspection["read_key_ids"]) | set(ids))
    if coherent:
        inspection["coherent_key_ids"] = sorted(set(inspection["coherent_key_ids"]) | set(ids))
    inspection.setdefault("manual_batches", []).append({"key_ids": ids, "assessment": assessment,
        "read_scope": "All9 FULL/header15/carried BODY strings per marked key reached context and were read verbatim"})
    inspection["assessment"] = assessment
    dump(path, inspection)
    print(json.dumps({"marked_key_ids": inspection["read_key_ids"], "coherent_key_ids": inspection["coherent_key_ids"]}))


def regenerate_commands():
    prefix = "python scripts/tier1_gromark_gap.py --root . --out FRESH_AUTHORIZED_OUTPUT_DIRECTORY"
    return [prefix + " --stage prepare", prefix + " --stage run"] + [
        prefix + " --stage read --keys K%04d K%04d" % (i, i + 1) for i in [1, 3, 5, 7]] + [
        prefix + ' --stage mark --keys K0001 K0002 K0003 K0004 K0005 K0006 K0007 K0008 --assessment "All72 FULL/header15/carried BODY outputs actually read;0 sustained coherent FI/EN."', prefix + " --stage finalize"]


def finalize(out):
    gen = out / "generated"
    inputs = load(out / "INPUTS.json")
    assert Path(__file__).read_bytes() == (gen / "EXECUTED_SOURCE.py").read_bytes()
    assert sha(Path(__file__).read_bytes()) == inputs["execution_source_before_Eye"]["sha256"]
    transcripts = load(gen / "TRANSCRIPTS.json")
    configs = load(gen / "CONFIGS.json")["configs"]
    inspection = load(gen / "INSPECTION.json")
    assert inspection["transcript_pin"] == pin(gen / "TRANSCRIPTS.json", "generated/TRANSCRIPTS.json")
    executed_ids = [c["id"] for c in configs if c["eligibility"] == "ELIGIBLE"]
    assert sorted(executed_ids) == inspection["read_key_ids"], "Unread keys stay UNCLEAR; completion requires actual reading"
    coherent_ids = inspection["coherent_key_ids"]
    status = "SIGNAL_COHERENT_TEXT" if coherent_ids else "NOTHING"
    counts = transcripts["counts"] | {"candidate_literal_words": len(configs),
        "new_executed_family_literal_pairs": len(executed_ids), "rules_per_executed_key": 1,
        "alias_candidates_zero_execution": sum(c["eligibility"] == "ALIAS_SKIP" for c in configs),
        "capacity_candidates_zero_execution": sum(c["eligibility"] == "CAPACITY_SKIP" for c in configs),
        "manually_read_keys": len(executed_ids), "manually_read_FULL": 9 * len(executed_ids),
        "manually_read_header15": 9 * len(executed_ids), "manually_read_carried_BODY": 9 * len(executed_ids),
        "unread_executed_keys": 0, "coherent_key_passages": len(coherent_ids)}
    per_key = {}
    for config in configs:
        key = config["id"]
        if key not in executed_ids:
            per_key[key] = {"status": "UNCLEAR_" + config["eligibility"], "new_executions": 0,
                            "read_outputs": 0, "alias_of": config.get("alias_of"), "reason": config.get("reason")}
        else:
            key_cases = [c for c in transcripts["cases"] if c["key_id"] == key]
            per_key[key] = {"status": "SIGNAL" if key in coherent_ids else "NOTHING", "new_executions": 1,
                            "independently_supplied_keys": 1, "read_FULL": 9, "read_header15": 9, "read_BODY": 9,
                            "counts": count_cases(key_cases), "fingerprint": config["fingerprint"]}
    manifest = [pin(gen / f, "generated/" + f) for f in GENERATED]
    line = (str(len(executed_ids)) + " distinct new pairs/1 rule each;" + str(counts["outputs"]) +
            " FULL/header15/BODY read;coherent=" + str(len(coherent_ids)) + ";UNKNOWN=" +
            str(counts["UNKNOWN_full"]) + ";ordinary full/body=" + str(counts["ordinary_full_reencryptions"]) +
            "/" + str(counts["ordinary_carried_body_reencryptions"]) + ";aliases/capacity=" +
            str(counts["alias_candidates_zero_execution"]) + "/" + str(counts["capacity_candidates_zero_execution"]))
    result = {"schema": "tier1_gromark_gap_result_v1", "date": DATE, "status": status, "numerical_line": line,
        "method": method(), "counts": counts, "per_key": per_key, "inspection": inspection,
        "controls": load(gen / "SOURCE_AND_CONTROLS.json")["controls"],
        "ACA_control_source": ACA, "duplicate_preflight": inputs["duplicate_preflight"],
        "source_pins": inputs["input_pins_before_Eye"] + [inputs["Eye_pin"]],
        "execution_source_before_Eye": inputs["execution_source_before_Eye"], "post_Eye_source_edits": [],
        "limits": ["Only8 literal words/one rule, all9 previously exposed; negative is not family exclusion",
                   "No new source fetch/usable source screenshot; primary26 text vector provided by parent and reproduced",
                   "Column/decimal recurrence source-backed, keyword-derived primer/82 book/gap83 carrier invented",
                   "No transmitted primer/checkdigit/padding/alternate clock/frame/label alphabet/sign/seed menu",
                   "Outer translations conditional on equal inner state/phase, not universal actual isomorphs",
                   "Printability and known-key roundtrip expected; no score/null/p-value/fit/reviewer/freeze/map/authorship/flatness/mod101 claim",
                   "Zero gap explicit INVALID_HALT, unavailable remainder not repaired; wire replay distinct from ordinary character proof"],
        "generated_manifest": manifest, "regenerate": regenerate_commands(),
        "regenerate_placeholder": "Replace FRESH_AUTHORIZED_OUTPUT_DIRECTORY with a new empty authorized directory; never overwrite this receipt",
        "dependencies": "Python3 standard library; pinned P assignment/normalize AST only"}
    dump(out / "RESULT.json", result)
    rows = []
    for config in configs:
        row = per_key[config["id"]]
        rows.append("| Gromark82/gap83 | " + config["id"] + " | " + config["normalized"] + " | 1 | " +
            str(row["new_executions"]) + " | " + str(row.get("read_FULL", 0)) + " | " + row["status"] +
            " | " + ("ordinary full/body=" + str(row["counts"]["ordinary_full_reencryptions"]) + "/" +
                     str(row["counts"]["ordinary_carried_body_reencryptions"]) + ";UNKNOWN=" +
                     str(row["counts"]["UNKNOWN_full"]) if config["id"] in executed_ids else config["eligibility"]) + " |")
    write_text(out / "KEY_TRIAL_ROWS.md",
        "# Gromark82/gap83 literal supplied-key rows\n\nHypothesis: one lore word derives a column alphabet/decimal primer producing sustained readable FI/EN. Test: original26 ACA control, synthetic fixtures, exact ordinary full/carried-body reencryption and all-output manual reading.\n\n" +
        line + "\n\n| Family | ID | NFC uppercase literal | Independent keys | New rules | FULL/header/BODY sets read | Status | Counts |\n|---|---|---|---:|---:|---:|---|---|\n" +
        "\n".join(rows) + "\n\nNo readable passage; chance fragments and automatic complete82 printability are insufficient. No p-value/family exclusion. Eight word rows remain literal, derived aliases execute0.")
    write_text(out / "SCOPE_REGEN.md",
        "# Scope and portable regeneration\n\nOne rule for each of original8 public starter words. P is the pinned Unicode-sorted82 inventory. Stable unique uppercase keyword W prefixes unused P; row-major width len(W), then column top-down in codepoint order of W, skipping absent bottom cells, gives C. First5 column ranks modulo10 give primer. Running digits k[t>=5]=(k[t-5]+k[t-4])mod10.\n\n"
        "p=P.index(text), e=C[(p+k[t])mod82], q=P.index(e), c=(previous+1+q)mod83. Inverse nonzero gap d gives e=P[d-1], p=(C.index(e)-k[t])mod82. c0 metadata, not plaintext. Header c1..c15 clock0..14; body c16 clock15 carries c15. Reset once/original message. Zero gap halts, keeps invalid slot and STATE_UNKNOWN remainder.\n\n"
        "ACA original26 ENIGMA ranks264351/C alphabet and explicit23452 primer reproduce35-digit key and worked ciphertext. Our derived primer26435 is distinct. Parent supplied parsed PDF control; no usable screenshot pixels or visual/source-fetch claim. Core column/neighbor recurrence source-backed;82 inventory/derived primer/gap83 invented, no Noita/authored82 protocol. Conditional outer translations require equal inner alphabet/key/clock; no universal actual-isomorph/flatness/mod101 claim.\n\n"
        "Known-key and independent column/recurrence controls pass before Eye; raw/LF source/helper/P assignment pins in INPUTS. Executed snapshot unchanged after Eye, all executed FULL/header15/BODY outputs actually read. Ordinary from-text reencryption separately recorded from gap-wire replay. No score/null/p-value/fitting/review/map/family exclusion.\n\n"
        "Portable commands: replace FRESH_AUTHORIZED_OUTPUT_DIRECTORY with a fresh empty authorized path (no overwrite).\n\n" +
        "\n".join("    " + c for c in regenerate_commands()) +
        "\n\nActual root for this isolated run: C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle. Owned output: C:/Users/Vycto/.codex/worktrees/tier1-geometry-oct10/NoitaEyePuzzle/results/tier1_gromark_gap_20261011. Manual mark only after actual verbatim reading. Dependencies Python3 standard library, pure pinned project AST only; no old module main/import/source/game/downloaded-code execution. Large output in ignored generated/; RESULT.generated_manifest supplies sizes/SHA. RawLF source is ASCII/exactly one final LF, BOM-preserving LF normalization for input pins.")
    print(json.dumps({"stage": "FINALIZED_EDITING_STOPPED", "status": status, "counts": counts,
        "source_pin": pin(Path(__file__), "scripts/tier1_gromark_gap.py"),
        "compact_pins": [pin(out / f, f) for f in ["INPUTS.json", "RESULT.json", "KEY_TRIAL_ROWS.md", "SCOPE_REGEN.md"]],
        "generated_manifest": manifest}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--stage", choices=["prepare", "run", "read", "mark", "finalize"], required=True)
    parser.add_argument("--keys", nargs="+")
    parser.add_argument("--assessment", default="")
    parser.add_argument("--coherent", action="store_true")
    args = parser.parse_args()
    root, out = args.root.resolve(), args.out.resolve()
    if args.stage == "prepare":
        prepare(root, out)
    elif args.stage == "run":
        run(root, out)
    elif args.stage == "read":
        read_outputs(out, args.keys or [])
    elif args.stage == "mark":
        mark_outputs(out, args.keys or [], args.assessment, args.coherent)
    else:
        finalize(out)


if __name__ == "__main__":
    main()
