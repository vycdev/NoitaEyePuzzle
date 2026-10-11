"""Exact unchanged complete82 shared-B deck; 25 current-English whole-field keys.

Only pinned pure AST definitions from the previous rule are loaded. No old CLI,
context reader, generated plaintext, archive, scorer, or transitive import runs.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import time
import unicodedata

DEFAULT_ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
OUT_NAME = "tier1_shared_swap_localized_tablets_20261011"
KEY_PATH = "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
KEY_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
TABLET_DIR = "results/tier1_tablet_localization_keys_20261011"
TABLET_SHA = "ffd5e7b43bba238b6be5bafed8fdb6073f3add7921cdbcefde0dcea8dc61693a"
PRIOR_DIR = "results/tier1_shared_swap_complete82_20261011"
PRIOR_SCRIPT_SHA = "4183f88d76e33a82e55288551ca34f0a82de24a8b9cf4c4256c36362b59c08af"
PRIOR_PREFLIGHT_SHA = "412c04afb2eea8c8d300f2a8ba3f0f50f9dcc1434a9029b7fc298c9e3106ad1b"
ALPHABET_PATH = "scripts/tier1_keyword_autokey.py"
ALPHABET_LF_SHA = "67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817"
SHARED_PATH = "scripts/tier1_keyword_shared_swap_deck.py"
SHARED_LF_SHA = "6df3a684f7e9572775e4d213ab1fd71fdbb6e5016a56468967669a11c82a52b4"
SHARED_DIR = "results/tier1_keyword_shared_swap_deck_20261011"
P82_PATH = "scripts/tier1_keyword_lc4_rectangle.py"
P82_LF_SHA = "2b8b7790073a4b3045ddda8ac93e1b101f71adb0ea2b90965e56c5795ec8e352"
EYE_PATH = "data/derived/messages.json"
EYE_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
TABLET_IDS = [f"LT{i:03d}" for i in range(1, 29) if i not in (6, 10, 20)]
SOURCE_PATHS = ["AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json",
                ALPHABET_PATH, SHARED_PATH, SHARED_DIR+"/INPUTS.json", SHARED_DIR+"/RESULT.json",
                SHARED_DIR+"/IMPORT_NOTE.md", P82_PATH, KEY_PATH,
                TABLET_DIR+"/INPUTS.json", TABLET_DIR+"/RESULT.json", TABLET_DIR+"/generated/KEYS.json",
                "scripts/tablet_localization_key_packet.py"]
METHOD = {
    "family": "unchanged complete82 shared-B fixed-hold swap deck; localized whole-field keys",
    "keys": "Exactly25 new current-English whole localized tablet fields from pinned packet; one keyword each",
    "normalization": "Existing NFC uppercase NFC, whitespace collapse; unsupported normalized characters cause source-capacity skip, never stripping/substitution",
    "D": "Unchanged alphabet(K,numeric_mixed): dedup ord(c)%83 then remaining0..82",
    "B": "Unchanged [0]+sorted(1..82,key=(ord(K[(i-1)%len(K)]),i)); same gather after every card",
    "P82": "Exact82-character BASE from pinned LC4 script. Unique normalized keyword characters followed by remaining Unicode-sorted BASE",
    "plaintext_ranks": "ALL physical nonhold positions1..82; character=P82[rank-1]",
    "update": "Observe/emit D[r], swap D[0]/D[r], then newdeck[i]=swapped[B[i]]. Emitted card stays held at0",
    "UNKNOWN": "Held rank0 is explicit [UNKNOWN]; its actual rank0 still undergoes identical swap/B update",
    "framing": "Full canonical forward, identical deck reset for each original message; c0 IS decoded card, no IV/observed seed convention",
    "header_body": "Decode and update first16 cards. Body=full_plaintext[16:] using deck after c15, no body reset",
    "capacity": "Complete82 support intersects every nonhold B cycle; old Finnish30 capacity-only skips add no evidence here",
    "alias": "Exact(D,P82,B) tuple deduplication against prior20 and within current25 before Eyes; literal aliases add zero executions",
    "inspection": "Read ALL executed full strings including16-slot header and complete carried-state body; no score selection",
    "success": "Substantive coherent Finnish/English and exact ordinary full/body plaintext reencryption. Validity or tiny words are insufficient",
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(data):
    # The previous IMPORT_NOTE LF pin preserves its UTF-8 BOM; only CRLF changes.
    return data.replace(b"\r\n", b"\n")


def pin(path):
    data = path.read_bytes()
    result = {"path": str(path.resolve()), "bytes": len(data), "sha256": sha(data)}
    try:
        result["canonical_LF_sha256"] = sha(canonical(data))
    except UnicodeDecodeError:
        pass
    return result


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=True, indent=2)+"\n", encoding="utf-8", newline="\n")


def guarded(root, relative, expected, names, environment):
    path = root/relative
    raw = path.read_bytes()
    text = canonical(raw).decode("utf-8-sig")
    assert sha(canonical(raw)) == expected
    tree = ast.parse(text)
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes} == set(names)
    forbidden = {"open", "eval", "exec", "compile", "__import__", "read_text", "read_bytes"}
    for n in nodes:
        assert not n.decorator_list
        for a in ast.walk(n):
            assert not isinstance(a, (ast.Import, ast.ImportFrom))
            if isinstance(a, ast.Call):
                assert not (isinstance(a.func, ast.Name) and a.func.id in forbidden)
                assert not (isinstance(a.func, ast.Attribute) and a.func.attr in forbidden)
    namespace = dict(environment)
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])), str(path)+":pure-defs", "exec"), namespace)
    source = "\n\n".join(ast.get_source_segment(text, n) for n in nodes)+"\n"
    return namespace, {"source": pin(path), "canonical_LF_sha256": expected,
                       "definitions": names, "AST_sha256": {n.name: sha(ast.dump(n, include_attributes=False).encode()) for n in nodes},
                       "whole_module_executed": False, "transitive_reads_or_imports": False}, source


def source_inventory(root):
    path = root/P82_PATH
    raw = path.read_bytes()
    assert sha(canonical(raw)) == P82_LF_SHA
    text = canonical(raw).decode("utf-8-sig")
    tree = ast.parse(text)
    node = next(n for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "BASE" for t in n.targets))
    assert isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute)
    assert node.value.func.attr == "join" and ast.literal_eval(node.value.func.value) == ""
    inside = node.value.args[0]
    assert isinstance(inside, ast.Call) and isinstance(inside.func, ast.Name) and inside.func.id == "sorted"
    literal = ast.literal_eval(inside.args[0])
    assert isinstance(literal, str)
    base = "".join(sorted(literal))
    assert len(base) == len(set(base)) == 82
    return base, {"source": pin(path), "BASE_AST_sha256": sha(ast.dump(node, include_attributes=False).encode()),
                  "BASE_definition": ast.get_source_segment(text, node), "exact_inventory": base,
                  "inventory_sha256": sha(base.encode()), "module_or_LC4_code_executed": False}


def load_sources(root):
    helper, helper_pin, helper_source = guarded(root, ALPHABET_PATH, ALPHABET_LF_SHA,
                                               ["normalize", "alphabet", "invert"], {"unicodedata": unicodedata})
    core, core_pin, core_source = guarded(root, SHARED_PATH, SHARED_LF_SHA,
        ["derive", "cycles", "reachable", "step", "oracle_step", "encode_ranks", "encode_text", "decode", "render"],
        {"sha": sha, "ALPHABET": "ABCDEFGHIJKLMNOPQRSTUVWXYZ \u00c5\u00c4\u00d6"})
    base, base_pin = source_inventory(root)
    prior_base = Path(__file__).resolve().parents[1]
    prior_script = prior_base/"scripts/tier1_shared_swap_complete82.py"
    assert sha(canonical(prior_script.read_bytes())) == PRIOR_SCRIPT_SHA
    prior_inputs = json.loads((prior_base/PRIOR_DIR/"INPUTS.json").read_bytes())
    prior_result = json.loads((prior_base/PRIOR_DIR/"RESULT.json").read_bytes())
    prior_path = prior_base/PRIOR_DIR/"generated/SOURCE_PREFLIGHT.json"
    prior_raw = prior_path.read_bytes()
    for receipt in (prior_inputs, prior_result):
        m = receipt["generated_manifest"]["generated/SOURCE_PREFLIGHT.json"]
        assert len(prior_raw) == m["bytes"] == 59249 and sha(prior_raw) == m["sha256"] == PRIOR_PREFLIGHT_SHA
    prior = json.loads(prior_raw)
    assert prior_result["status"] == "NOTHING_ALL_EXECUTED_FULL_OUTPUTS_INSPECTED"
    assert len(prior["models"]) == 20 and prior_result["new_actual_literal_family_key_pairs"] == 20
    assert prior_result["inspection"]["full_read"] == 180
    helper["_prior_models"] = prior["models"]
    original_raw = (root/KEY_PATH).read_bytes()
    assert len(original_raw) == 765762 and sha(original_raw) == KEY_SHA
    original = json.loads(original_raw)
    assert len(original["keys"]) == 1176
    old_normalized = {x["normalized"] for x in original["keys"]}
    tablet_raw = (root/(TABLET_DIR+"/generated/KEYS.json")).read_bytes()
    assert len(tablet_raw) == 57905 and sha(tablet_raw) == TABLET_SHA
    packet = json.loads(tablet_raw)
    keys = packet["keys"]
    assert [x["id"] for x in keys] == TABLET_IDS
    assert packet["prior_packet"]["sha256"] == KEY_SHA
    assert packet["current_not_October_wording"] and packet["runtime_escape_handling_unverified"]
    assert len(keys) == len({x["normalized"] for x in keys}) == 25
    assert not (set(x["normalized"] for x in keys) & old_normalized)
    packet_meta = json.loads((root/TABLET_DIR/"RESULT.json").read_bytes())
    assert packet_meta["new_unique_keys"] == 25 and packet_meta["duplicates_skipped"] == 3
    assert [x["duplicate_of"] for x in packet_meta["rows"] if x["duplicate_of"]] == ["K1169", "K0989", "K1088"]
    prior_pins = {"script": pin(prior_script), "INPUTS": pin(prior_base/PRIOR_DIR/"INPUTS.json"),
                  "RESULT": pin(prior_base/PRIOR_DIR/"RESULT.json"), "source_preflight": pin(prior_path),
                  "plaintext_artifacts_read": False, "prior_models": 20}
    return helper, core, base, keys, {"alphabet": helper_pin, "shared_swap": core_pin, "inventory": base_pin,
                                      "prior_complete82": prior_pins}, helper_source, core_source


def derive_models(keys, helper, core, base):
    models, rows = {}, []
    seen = {m["fingerprint"]: kid for kid, m in helper["_prior_models"].items()}
    prior_fingerprints = set(seen)
    for row in keys:
        k = row["normalized"]
        assert helper["normalize"](row["literal"]) == k and sha(k.encode()) == row["normalization_sha256"]
        unsupported = sorted(set(k)-set(base))
        source = "current_English_whole_localized_tablet_field"
        record = {"key_id": row["id"], "literal_preview": row["literal"][:64], "source_pool": source,
                  "normalized_sha256": row["normalization_sha256"], "normalized_length": len(k),
                  "unsupported_characters": unsupported, "source_capacity_eligible": not unsupported,
                  "literal_alias_count": len(row.get("literal_aliases", [])),
                  "localization_keys": [x["localization_key"] for x in row["origins"]],
                  "source_raw_field_id": row["source_raw_field_id"],
                  "source_literal_newline_escapes": row["source_literal_newline_escapes"]}
        if unsupported:
            record.update(representative=None, derived_alias=False, status="UNCLEAR_SOURCE_CAPACITY_ZERO_EXECUTION")
            rows.append(record)
            continue
        old = core["derive"](row, helper)
        # D/P82/B are exactly the completed previous rule; only literal supplied keys differ.
        front = "".join(dict.fromkeys(k))
        P = front+"".join(c for c in base if c not in front)
        D, B = old["D"], old["B"]
        assert len(P) == len(set(P)) == 82 and set(P) == set(base)
        assert D == helper["alphabet"](k, "numeric_mixed")
        assert B == [0]+sorted(range(1, 83), key=lambda i: (ord(k[(i-1) % len(k)]), i))
        assert B[0] == 0 and sorted(B) == sorted(D) == list(range(83))
        assert core["reachable"](B, range(1, 83)) == set(range(83))
        fingerprint = sha(json.dumps([D, P, B], ensure_ascii=True, separators=(",", ":")).encode())
        prior_alias = fingerprint in prior_fingerprints
        rep = seen.setdefault(fingerprint, row["id"])
        record.update(representative=rep, derived_alias=rep != row["id"], alias_to_prior20=prior_alias, fingerprint=fingerprint,
                      B_cycle_lengths=sorted(map(len, core["cycles"](B))), all83_source_capacity=True,
                      status="NOTHING_PRIOR_MODEL_ALL9_ALREADY_READ_ZERO_NEW_EXECUTION" if prior_alias else "UNCLEAR_ALIAS_ZERO_NEW_EXECUTION" if rep != row["id"] else "PREPARED_NOT_EXECUTED")
        models[row["id"]] = {"D": D, "P": P, "B": B, "fingerprint": fingerprint}
        rows.append(record)
    return models, rows


def fixtures(models, core):
    counts = Counter()
    for n in (3, 4, 5):
        for tail in itertools.permutations(range(1, n)):
            B = [0]+list(tail)
            for D in [list(range(n)), list(reversed(range(n)))]:
                for p, q in itertools.product(range(1, n), repeat=2):
                    wire, end = core["encode_ranks"]([p, q], D, B)
                    assert (wire, end) == core["encode_ranks"]([p, q], D, B, True)
                    assert wire[0] != wire[1]
                    counts["small_shared_B_pair_independent_relocation_checks"] += 1
    header = "Header text! 01A"
    assert len(header) == 16
    for cfg in models.values():
        D, P, B = cfg["D"], cfg["P"], cfg["B"]
        for body in ["This is a test. Same key, same rule.", "T\u00e4m\u00e4 on koe. \u00c4\u00e4 \u00d6\u00f6 \u00c5\u00e5 0123!", P]:
            text = header+body
            wire, end = core["encode_text"](text, D, P, B)
            decoded = core["decode"](wire, D, P, B)
            assert decoded == core["decode"](wire, D, P, B, True)
            assert decoded["plain"] == list(text) and decoded["final_deck"] == end
            assert core["encode_text"](text, D, P, B)[0] == wire
            assert core["encode_text"](body, decoded["after_header16"], P, B)[0] == wire[16:]
            suffix = core["decode"](wire[16:], decoded["after_header16"], P, B)
            assert suffix["plain"] == list(body) and suffix["final_deck"] == end
            assert all(a != b for a, b in zip(wire, wire[1:]))
            assert core["encode_text"](header+body[::-1], D, P, B)[0][:16] == wire[:16]
            for substitution in [lambda c: (c+17) % 83, lambda c: 82-c]:
                renamed = list(map(substitution, D))
                other, _ = core["encode_text"](text, renamed, P, B)
                assert other == list(map(substitution, wire))
                assert core["decode"](other, renamed, P, B)["plain"] == list(text)
                counts["common_action_fixed_label_substitution_checks"] += 1
            counts["known_supplied_key_literal_full_carried_body_reset_checks"] += 1
        first_possible = {core["encode_ranks"]([p], D, B)[0][0] for p in range(1, 83)}
        after = core["step"](D, 1, B)
        initial_hold_position = after.index(D[0])
        assert initial_hold_position != 0
        initial_hold_wire, _ = core["encode_ranks"]([1, initial_hold_position], D, B)
        assert initial_hold_wire[-1] == D[0] and first_possible | {D[0]} == set(range(83))
        counts["all83_direct_or_two_action_reach_checks"] += 1
        for r in range(1, 83):
            after = core["step"](D, r, B)
            assert after == core["oracle_step"](D, r, B) and after[0] == D[r]
            assert all(after[p] != D[r] for p in range(1, 83))
            counts["emitted_at_hold_all_next82_nonrepeat_checks"] += 1
        for ranks in ([0, 31, 82, 1, 30, 0, 32], [], [1]):
            wire, end = core["encode_ranks"](ranks, D, B)
            decoded = core["decode"](wire, D, P, B)
            assert decoded == core["decode"](wire, D, P, B, True)
            assert decoded["ranks"] == list(ranks) and decoded["final_deck"] == end
            assert [x is None for x in decoded["plain"]] == [r == 0 for r in ranks]
            assert core["encode_ranks"](decoded["ranks"], D, B)[0] == wire
            counts["empty_singleton_zero_UNKNOWN_actual_rank_update_checks"] += 1
    return {"status": "PASS", **dict(counts), "before_Eye_access": True,
            "scope": "Known-key implementation fixtures, not recovery benchmark or blind tests"}


def artifact_manifest(out):
    names = ["SOURCE_PREFLIGHT.json", "FIXTURES.json", "EXECUTED_SCRIPT.py", "GUARDED_ALPHABET.py",
             "GUARDED_SHARED_SWAP.py", "TRANSCRIPTS.json", "TRANSCRIPTS.txt", "COUNTS.json", "MANUAL_INSPECTION.json"]
    return {"generated/"+n: pin(out/"generated"/n) for n in names if (out/"generated"/n).exists()}


def prepare(root, out):
    assert not (out/"RESULT.json").exists(), "Preserve completed receipt; regenerate into a new --out directory"
    helper, core, base, keys, guarded_pins, helper_source, core_source = load_sources(root)
    models, rows = derive_models(keys, helper, core, base)
    gate = fixtures(models, core)
    gen = out/"generated"
    gen.mkdir(parents=True, exist_ok=True)
    (gen/"EXECUTED_SCRIPT.py").write_bytes(Path(__file__).read_bytes())
    (gen/"GUARDED_ALPHABET.py").write_text(helper_source, encoding="utf-8", newline="\n")
    (gen/"GUARDED_SHARED_SWAP.py").write_text(core_source, encoding="utf-8", newline="\n")
    save(gen/"SOURCE_PREFLIGHT.json", {"rows": rows, "models": models})
    save(gen/"FIXTURES.json", gate)
    counts = {"literal_candidate_keys": len(rows), "source_capacity_only_skips": sum(not r["source_capacity_eligible"] for r in rows),
              "derived_aliases": sum(r["derived_alias"] for r in rows),
              "distinct_eligible_models": len({r["fingerprint"] for r in rows if r["source_capacity_eligible"]}),
              "prior20_derived_aliases": sum(r.get("alias_to_prior20", False) for r in rows),
              "eligible_literal_keys": len(models), "new_executed_pairs_if_run": sum(r["source_capacity_eligible"] and not r["derived_alias"] for r in rows)}
    inputs = {"date": "2026-10-11", "phase": "Source capacity, exact aliases and known-key controls before Eye access",
              "Eye_input_accessed": False, "method": METHOD, "source_pins": {n: pin(root/n) for n in SOURCE_PATHS},
              "exact_read_allowlist": [str(root/n) for n in SOURCE_PATHS]+
                  [p["path"] for k,p in guarded_pins["prior_complete82"].items() if isinstance(p,dict)]+
                  [str(root/EYE_PATH)+" ONLY after persisted controls"],
              "owned_paths": [str(Path(__file__).resolve()), str(out)], "guarded_sources": guarded_pins,
              "preparation_correction": "No decoder/menu correction. Reuse previous BOM-preserving CRLF-to-LF guard convention; source packet already applies ONLY literal backslash+n to LF before unchanged key normalization.",
              "original_execution_source": pin(Path(__file__)), "counts_before_Eye": counts, "controls": gate,
              "key_ids": [r["key_id"] for r in rows], "duplicate_check": "Exact ledger/map/source check: completed same P82/shared-B rule used20 keys; current25 literal fields are new vs1176 packet. Exact(D,P82,B) prior20/within25 alias checks precede Eye. No new cipher rule or general novelty claim.",
              "source_provenance": "Exactly25 whole current-English fields from pinned source-only packet. ONLY literal backslash+n to LF, then existing normalization. Three exact old quotes omitted at source preparation. Current wording/escape interpretation is not authenticated October emitted text; no Finnish column or new archive/source extraction.",
              "scope_limits": ["Only25 supplied whole current-English field keys under the EXACT completed complete82 decoder", "Validity is expected with complete82 and is not SIGNAL", "All9 messages already exposed; no holdout/blinding", "Observed isomorphs do not establish equal plaintext; common-action label substitution is conditional", "No source author claim, flatness/mod101 proof, optimizer, scorer, null, p-value, review or map entry", "The old P30 capacity skips were zero execution, and do not exclude this complete82 support", "UNKNOWN wire replay is distinct from ordinary plaintext validation; body proof is conditional on the actual header wire state"],
              "regeneration": ["python scripts/tier1_shared_swap_localized_tablets.py prepare --root . --out <new-output-directory>",
                               "python scripts/tier1_shared_swap_localized_tablets.py run --root . --out <new-output-directory>",
                               "python scripts/tier1_shared_swap_localized_tablets.py finalize --out <new-output-directory> --manual <pinned-manual-inspection.json>"],
              "dependencies": "Python3.12 standard library", "RNG_seeds": None, "generated_manifest": artifact_manifest(out)}
    save(out/"INPUTS.json", inputs)
    print(json.dumps({"phase": "PRE_EYE", "counts": counts, "controls": gate}), flush=True)


def row_table(out, rows):
    lines = ["# Current-English whole-field shared-B complete82 trial", "", "One unchanged complete82 shared-B rule; one independently supplied whole current-English field per row.",
             "c0 is decoded; all16 header moves carry into body. [UNKNOWN] is retained heldrank0.", "",
             "| ID | Source / literal preview | Capacity / alias | New rule / messages | Valid full / body | Read full / header / body | Status |",
             "| --- | --- | --- | ---: | ---: | ---: | --- |"]
    for r in rows:
        preview = r["literal_preview"].replace("|", "\\|").replace("\n", " ")
        capacity = "unsupported "+repr(r["unsupported_characters"]) if not r["source_capacity_eligible"] else "alias "+r["representative"] if r["derived_alias"] else "eligible"
        lines.append(f"| {r['key_id']} | {r['source_pool']}: {preview} | {capacity} | {r.get('new_rules',0)} / {r.get('messages',0)} | "
                     f"{r.get('valid_full',0)} / {r.get('valid_body',0)} | {r.get('read_full',0)} / {r.get('read_header',0)} / {r.get('read_body',0)} | {r['status']} |")
    lines += ["", "Expected: substantive coherent Finnish/English plus exact ordinary plaintext reencryption, not validity or chance words.",
              "Prior-model/within-packet derived aliases add zero new execution. Current wording/runtime escapes are unverified for October. Numeric rank-tape replay is not plaintext validation."]
    (out/"KEY_TRIAL_ROWS.md").write_text("\n".join(lines)+"\n", encoding="utf-8", newline="\n")


def run(root, out):
    began = time.monotonic()
    assert not (out/"RESULT.json").exists(), "Refuse experiment rerun over completed receipt"
    inputs = json.loads((out/"INPUTS.json").read_bytes())
    assert inputs["controls"]["status"] == "PASS" and not inputs["Eye_input_accessed"]
    assert pin(Path(__file__))["sha256"] == inputs["original_execution_source"]["sha256"]
    helper, core, base, keys, _, _, _ = load_sources(root)
    models, rows = derive_models(keys, helper, core, base)
    source = json.loads((out/"generated/SOURCE_PREFLIGHT.json").read_bytes())
    assert models == source["models"] and rows == source["rows"]
    # First actual-input read/hash only after the persisted source/control gate.
    eye_raw = (root/EYE_PATH).read_bytes()
    assert sha(eye_raw) == EYE_SHA
    messages = json.loads(eye_raw)["messages"]
    assert list(messages) == NAMES
    assert all(len(m["values"]) >= 16 and all(type(c) is int and 0 <= c < 83 for c in m["values"]) for m in messages.values())
    inputs.update(Eye_input_accessed=True, phase="One shared-B complete82 rule executed; inspection pending", Eye=pin(root/EYE_PATH))
    save(out/"INPUTS.json", inputs)
    readouts, totals = [], Counter()
    for row in rows:
        if not row["source_capacity_eligible"] or row["derived_alias"]:
            continue
        cfg = models[row["key_id"]]
        D, P, B = cfg["D"], cfg["P"], cfg["B"]
        local = Counter()
        for name in NAMES:
            wire = messages[name]["values"]
            decoded = core["decode"](wire, D, P, B)
            plain = decoded["plain"]
            header = decoded["after_header16"]
            assert len(plain) == len(wire) and header is not None
            carried = core["decode"](wire[16:], header, P, B)
            assert carried["plain"] == plain[16:] and carried["final_deck"] == decoded["final_deck"]
            assert core["encode_ranks"](decoded["ranks"], D, B) == (wire, decoded["final_deck"])
            assert core["encode_ranks"](decoded["ranks"][16:], header, B) == (wire[16:], decoded["final_deck"])
            full_ok = not any(c is None for c in plain)
            body_ok = not any(c is None for c in plain[16:])
            if full_ok:
                assert core["encode_text"]("".join(plain), D, P, B)[0] == wire
            if body_ok:
                assert core["encode_text"]("".join(plain[16:]), header, P, B)[0] == wire[16:]
            unknown = [t for t, c in enumerate(plain) if c is None]
            counts = {"messages": 1, "full_slots": len(plain), "header_slots": 16, "body_slots": len(plain)-16,
                      "UNKNOWN_full": len(unknown), "UNKNOWN_header": sum(t < 16 for t in unknown),
                      "UNKNOWN_body": sum(t >= 16 for t in unknown), "initial_hold_UNKNOWN": int(0 in unknown),
                      "later_hold_UNKNOWN": sum(t > 0 for t in unknown), "valid_full": int(full_ok), "valid_body": int(body_ok),
                      "numeric_full_rank_replays": 1, "numeric_carried_body_rank_replays": 1,
                      "ordinary_full_plaintext_reencryptions": int(full_ok), "ordinary_carried_body_plaintext_reencryptions": int(body_ok)}
            local.update(counts)
            readouts.append({"case_id": row["key_id"]+"/"+name, "key_id": row["key_id"], "message": name,
                             "source_pool": row["source_pool"], "normalized_sha256": row["normalized_sha256"],
                             "full": core["render"](plain), "header16": core["render"](plain[:16]), "body": core["render"](plain[16:]),
                             "UNKNOWN_indices": unknown, "counts": counts,
                             "ordinary_full_plaintext_reencrypt_exact": True if full_ok else None,
                             "ordinary_carried_body_plaintext_reencrypt_exact": True if body_ok else None})
        row.update(dict(local), new_rules=1, status="UNCLEAR_INSPECTION_PENDING")
        totals.update(local)
    gen = out/"generated"
    save(gen/"TRANSCRIPTS.json", {"method": METHOD, "readouts": readouts})
    save(gen/"COUNTS.json", {"rows": rows, "totals": dict(totals)})
    lines = ["ALL executed outputs; [UNKNOWN] is one retained heldrank0 slot, distinct from printable '?'",
             "FULL includes c0 decoded as card and first16 header events; BODY carries the updated deck. No source key text is a decryption claim.", ""]
    for r in readouts:
        lines += [f"=== {r['case_id']} | {r['source_pool']} ===", "HEADER16: "+r["header16"], "FULL: "+r["full"], "BODY: "+r["body"], ""]
    (gen/"TRANSCRIPTS.txt").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    result = {"date": "2026-10-11", "tier": 1, "status": "UNCLEAR_ALL_EXECUTED_OUTPUTS_AWAITING_MANUAL_INSPECTION",
              "method": METHOD, "source_counts": inputs["counts_before_Eye"],
              "new_actual_literal_family_key_pairs": sum(r.get("new_rules", 0) for r in rows),
              "settings_per_key": 1, "totals": dict(totals), "rows": rows,
              "controls": inputs["controls"], "original_execution_source": inputs["original_execution_source"],
              "source_guarded_definitions": inputs["guarded_sources"], "Eye": inputs["Eye"],
              "elapsed_decoder_seconds": round(time.monotonic()-began, 4),
              "limitations": inputs["scope_limits"], "regeneration": inputs["regeneration"],
              "generated_manifest": artifact_manifest(out)}
    save(out/"RESULT.json", result)
    row_table(out, rows)
    print(json.dumps({"new_pairs": result["new_actual_literal_family_key_pairs"], "totals": dict(totals), "selected_for_ALL_inspection": len(readouts)}), flush=True)


def finalize(out, manual_path):
    result = json.loads((out/"RESULT.json").read_bytes())
    inputs = json.loads((out/"INPUTS.json").read_bytes())
    transcripts = json.loads((out/"generated/TRANSCRIPTS.json").read_bytes())["readouts"]
    manual = json.loads(manual_path.read_bytes())
    assert manual["transcripts_sha256"] == pin(out/"generated/TRANSCRIPTS.json")["sha256"]
    read = {r["case_id"]: r for r in manual["assessments"]}
    assert len(read) == len(transcripts) and set(read) == {r["case_id"] for r in transcripts}
    assert all(read[r["case_id"]]["key_id"] == r["key_id"] and read[r["case_id"]]["full_read"] and
               read[r["case_id"]]["header_read"] and read[r["case_id"]]["body_read"] for r in transcripts)
    coherent = sum(r["coherent_passage"] for r in read.values())
    for row in result["rows"]:
        chosen = [r for r in read.values() if r["key_id"] == row["key_id"]]
        row.update(read_full=len(chosen), read_header=len(chosen), read_body=len(chosen))
        if chosen:
            row["status"] = "SIGNAL" if any(r["coherent_passage"] for r in chosen) else "NOTHING_ALL9_FULL_HEADER_BODY_READ"
    result.update(status="SIGNAL" if coherent else "NOTHING_ALL_EXECUTED_FULL_OUTPUTS_INSPECTED",
                  inspection={"full_read": len(read), "header_read": len(read), "body_read": len(read),
                              "distinct_keys_read": len({r["key_id"] for r in read.values()}),
                              "full_slots_read": sum(r["counts"]["full_slots"] for r in transcripts),
                              "header_slots_read": sum(r["counts"]["header_slots"] for r in transcripts),
                              "body_slots_read": sum(r["counts"]["body_slots"] for r in transcripts),
                              "coherent_passages": coherent, "ALL_executed_frames_read": True,
                              "manual_record": pin(manual_path), "summary": manual["summary"]},
                  generated_manifest=artifact_manifest(out))
    row_table(out, result["rows"])
    save(out/"RESULT.json", result)
    inputs.update(phase="Completed unchanged P82/shared-B rule with25 current-English field keys and ALL-output manual inspection",
                  final_script=pin(Path(__file__)), generated_manifest=artifact_manifest(out))
    save(out/"INPUTS.json", inputs)
    print(json.dumps({"status": result["status"], "inspection": result["inspection"]}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["prepare", "run", "finalize"])
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1]/"results"/OUT_NAME)
    parser.add_argument("--manual", type=Path)
    args = parser.parse_args()
    if args.mode == "prepare":
        prepare(args.root.resolve(), args.out.resolve())
    elif args.mode == "run":
        run(args.root.resolve(), args.out.resolve())
    else:
        assert args.manual is not None
        finalize(args.out.resolve(), args.manual.resolve())
