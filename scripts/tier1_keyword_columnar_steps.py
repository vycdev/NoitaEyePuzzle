"""One supplied-key cyclic GAK rule; source preflight precedes Eye access.

No CLI from a historical script is executed. Only three SHA-pinned pure AST
definitions are reused. Whole-protocol exclusions do not exclude a different
body-only protocol with nontext header opcodes. Python standard library only.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import time
import unicodedata

ROOT_DEFAULT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
RESULT_NAME = "tier1_keyword_columnar_steps_20261011"
INVENTORY = "ABCDEFGHIJKLMNOPQRSTUVWXYZ \u00c5\u00c4\u00d6"
UNKNOWN = "?"  # Not a member of the plaintext inventory.
KEY_PATH = "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
KEY_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
HELPER_PATH = "scripts/tier1_keyword_autokey.py"
HELPER_SHA = "67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817"
PRODUCER_PATH = "results/wheel_twohop_actual_v1/result.json"
PRODUCER_SHA = "f96f82487fc8f95568740ef17fb806a4ed837ef6b186300cf1dc3a1301fff001"
AUDIT_PATH = "results/wheel_twohop_actual_independent_v1/result.json"
AUDIT_SHA = "e1a12bedd794dbbbdb337c632dc599662d9b4464b023f83df2d9b669435c1b51"
READ_PATHS = ["AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md",
              "data/research-map.json", HELPER_PATH, KEY_PATH,
              "notes/HIDDEN_WHEEL_GRAPH_BOUNDS.md", PRODUCER_PATH, AUDIT_PATH]
SOURCE_SCOPE = (
    "One keyword supplies sigma=numeric_mixed83, P30=keyword-mixed Finnish30, "
    "and Q=first30 residues sorted by (ord(K[(q-1)%len(K)]),q). "
    "One positive cyclic rule only; no sign, primer, frame, or order menu. "
    "c0 is observed seed metadata, c1 starts plaintext event0; 15 header "
    "events are decoded and body is plaintext[15:] (ciphertext[16:])."
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def lf_bytes(data):
    return data.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")


def receipt(path):
    data = path.read_bytes()
    result = {"path": str(path.resolve()), "bytes": len(data), "sha256": sha(data)}
    try:
        result["utf8_LF_sha256"] = sha(lf_bytes(data))
    except UnicodeDecodeError:
        pass
    return result


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2) + "\n", encoding="utf-8", newline="\n")


def guarded_helper(root):
    path = root / HELPER_PATH
    data = path.read_bytes()
    assert sha(data) == HELPER_SHA or sha(lf_bytes(data)) == HELPER_SHA
    text = data.decode("utf-8-sig")
    tree = ast.parse(text)
    selected = [n for n in tree.body if isinstance(n, ast.FunctionDef)
                and n.name in {"normalize", "alphabet", "invert"}]
    assert len(selected) == 3
    namespace = {"unicodedata": unicodedata}
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), "exec"), namespace)
    source = "\n\n".join(ast.get_source_segment(text, n) for n in selected) + "\n"
    return namespace, source


def model(keyword, helper):
    assert keyword and helper["normalize"](keyword) == keyword
    sigma = helper["alphabet"](keyword, "numeric_mixed")
    rank = helper["invert"](sigma)
    front = "".join(dict.fromkeys(c for c in keyword if c in INVENTORY))
    order = front + "".join(c for c in INVENTORY if c not in front)
    palette = sorted(range(1, 83), key=lambda q: (ord(keyword[(q-1) % len(keyword)]), q))[:30]
    assert len(order) == len(set(order)) == len(palette) == len(set(palette)) == 30
    assert set(order) == set(INVENTORY) and all(0 < q < 83 for q in palette)
    return sigma, rank, order, palette


def width_certificate(palette):
    """Source-palette arithmetic, not a rerun of the frozen Eye experiment."""
    best = None
    for multiplier in range(1, 83):
        values = sorted(multiplier * q % 83 for q in palette)
        for i, end in enumerate(values):
            start = values[(i+1) % len(values)]
            gap = (start - end) % 83
            candidate = (84-gap, multiplier, start, end)
            if best is None or candidate < best:
                best = candidate
    width, multiplier, start, end = best
    transformed = sorted(multiplier*q % 83 for q in palette)
    assert all((q-start) % 83 < width for q in transformed)
    return {"width": width, "multiplier": multiplier, "start": start, "end": end,
            "transformed_palette": transformed,
            "tie_break": "minimum(width,multiplier,start,end)"}


def encrypt_offsets(offsets, sigma, seed_label):
    rank = [0]*83
    for i, c in enumerate(sigma):
        rank[c] = i
    state = rank[seed_label]
    wire = [seed_label]
    for q in offsets:
        state = (state+q) % 83
        wire.append(sigma[state])
    return wire


def circle_oracle(offsets, sigma, seed_label):
    """Materialized rotating circle, independently of rank-difference decoding."""
    at = sigma.index(seed_label)
    circle = sigma[at:] + sigma[:at]
    wire = [seed_label]
    for q in offsets:
        circle = circle[q:] + circle[:q]
        wire.append(circle[0])
    return wire


def decode_offsets(wire, rank):
    return [(rank[c]-rank[previous]) % 83 for previous, c in zip(wire, wire[1:])]


def encode_text(text, sigma, order, palette, seed_label):
    codes = dict(zip(order, palette))
    return encrypt_offsets([codes[c] for c in text], sigma, seed_label)


def display(offsets, order, palette):
    letters = dict(zip(palette, order))
    return "".join(letters.get(q, UNKNOWN) for q in offsets)


def synthetic_checks(keys, helper):
    counts = Counter()
    assert len(INVENTORY) == 30 and len(set(INVENTORY)) == 30 and UNKNOWN not in INVENTORY
    for entry in keys[:8]:
        sigma, rank, order, palette = model(entry["normalized"], helper)
        assert sorted(sigma) == list(range(83)) and all(rank[sigma[i]] == i for i in range(83))
        counts["permutation_palette_inverse_checks"] += 1
        for q in palette:
            outputs = encrypt_offsets([q]*83, sigma, sigma[0])
            assert set(outputs[1:]) == set(range(83)) and outputs[-1] == outputs[0]
            assert all(a != b for a, b in zip(outputs, outputs[1:]))
            counts["nonzero_no_adjacent_full83_reach_checks"] += 1
        for seed_index in (0, 7, 82):
            seed = sigma[seed_index]
            for text in ("", "NOITA SAMPO AND NOITA", "NOITA SAMPO JA V\u00c4IN\u00c4M\u00d6INEN", INVENTORY):
                wire = encode_text(text, sigma, order, palette, seed)
                offsets = decode_offsets(wire, rank)
                assert display(offsets, order, palette) == text
                assert encrypt_offsets(offsets, sigma, seed) == wire
                assert circle_oracle(offsets, sigma, seed) == wire
                assert wire == encode_text(text, sigma, order, palette, seed)
                assert all(a != b for a, b in zip(wire, wire[1:]))
                counts["known_key_literal_roundtrip_reset_circle_checks"] += 1
            text = "NOITA SAMPO ABCDKALEVALA JA V\u00c4IN\u00c4M\u00d6INEN"
            wire = encode_text(text, sigma, order, palette, seed)
            offsets = decode_offsets(wire, rank)
            assert display(offsets[15:], order, palette) == text[15:]
            assert encode_text(text[15:], sigma, order, palette, wire[15]) == wire[15:]
            assert encode_text(text[:19] + "A", sigma, order, palette, seed)[:20] == wire[:20]
            shifted_seed = sigma[(seed_index+11) % 83]
            shifted = encode_text(text, sigma, order, palette, shifted_seed)
            assert all((rank[b]-rank[a]) % 83 == 11 for a, b in zip(wire, shifted))
            assert all((wire[i] == wire[j]) == (shifted[i] == shifted[j])
                       for i in range(len(wire)) for j in range(len(wire)))
            counts["header_carry_literal_reencrypt_prefix_anyseed_isomorph_checks"] += 1
            absent = next(q for q in range(1, 83) if q not in palette)
            diagnostic = [0, absent, palette[0], palette[1], 0, palette[2]]
            raw = encrypt_offsets(diagnostic, sigma, seed)
            assert decode_offsets(raw, rank) == diagnostic
            assert display(diagnostic, order, palette) == UNKNOWN*2 + order[:2] + UNKNOWN + order[2]
            assert circle_oracle(diagnostic, sigma, seed) == raw
            counts["UNKNOWN_and_zero_unconditional_state_advance_checks"] += 1
    # Independent small-circle arithmetic and empty/singleton framing controls.
    for size in (3, 5, 7):
        circle = list(range(size))
        for seed in circle:
            for q in range(1, size):
                material = circle[seed:] + circle[:seed]
                for t in range(1, 2*size+1):
                    material = material[q:] + material[:q]
                    assert material[0] == (seed+t*q) % size
                    counts["small_circle_modular_oracle_checks"] += 1
    assert decode_offsets([], list(range(83))) == decode_offsets([0], list(range(83))) == []
    return {"status": "PASS", **dict(counts),
            "scope": "Known supplied-key sanity controls, not unknown-key recovery or blind validation."}


def preflight(keys, helper):
    records, models = [], {}
    first_exact_rule, first_action_rule = {}, {}
    for entry in keys:
        sigma, rank, order, palette = model(entry["normalized"], helper)
        pairs = [[q, 83-q] for q in sorted(palette) if q < 83-q and 83-q in palette]
        width = width_certificate(palette)
        reasons = []
        if not pairs:
            reasons.append("no_opposite_pair: published_ABA_requires_q_and_83-q")
        if width["width"] <= 39:
            reasons.append("scaled_cyclic_width_le39: existing_frozen_full_protocol_bound")
        exact = sha(json.dumps([sigma, order, palette], ensure_ascii=True, separators=(",", ":")).encode())
        letter_codes = dict(zip(order, palette))
        actions = bytes(sigma[(rank[c]+letter_codes[letter]) % 83]
                        for letter in INVENTORY for c in range(83))
        action = sha(actions)
        alias = first_action_rule.get(action)
        first_exact_rule.setdefault(exact, entry["id"])
        first_action_rule.setdefault(action, entry["id"])
        records.append({"key_id": entry["id"], "literal": entry["literal"],
                        "normalized": entry["normalized"], "literal_alias_count": len(entry["literal_aliases"]),
                        "exact_recipe_sha256": exact, "action_table_sha256": action,
                        "derived_rule_alias_of": alias, "sigma_sha256": sha(bytes(sigma)),
                        "plaintext_order": order, "palette": palette, "opposite_pairs": pairs,
                        "width_certificate": width, "skip_reasons": reasons,
                        "eligible": not reasons})
        models[entry["id"]] = (sigma, rank, order, palette)
    return records, models


def edge_applicability(obj, producer):
    messages = obj["messages"]
    assert len(messages) == 9
    names = {f"east{i}": f"E{i}" for i in range(1, 6)}
    names.update({f"west{i}": f"W{i}" for i in range(1, 5)})
    checked = 0
    frozen_total = 0
    for old in sorted({x[k]["body"] for x in producer["certificate"] for k in ("first_edge", "second_edge")}):
        current = old if old in messages else names[old]
        assert current in messages
        frozen_total += len(messages[current]["values"])-1
    assert frozen_total == 914, ("historical first-eight marker-omitted event count differs", frozen_total)
    for witness in producer["certificate"]:
        for kind in ("first_edge", "second_edge"):
            e = witness[kind]
            current = e["body"] if e["body"] in messages else names[e["body"]]
            values = messages[current]["values"]
            assert e["to_index"] == e["from_index"]+1
            j = e["from_index"]+1  # Frozen body b[j_old] == full c[j_old+1].
            assert values[j] == e["source"] and values[j+1] == e["target"], (
                "STOP: frozen edge is not contained at declared +1 correspondence", e, current, j)
            checked += 1
    assert checked == 156 and len({w["target"] for w in producer["certificate"]}) == 78
    for n, m in messages.items():
        values = m["values"]
        assert len(values) >= 16 and all(type(c) is int and 0 <= c < 83 for c in values)
    return {"status": "PASS", "frozen_positions_checked": checked, "frozen_targets": 78,
            "historical_first_eight_events": frozen_total,
            "mapping": "historical marker-omitted b[j] = canonical full c[j+1]",
            "no_new_edges_paths_or_width_experiment": True}


def write_counts(path, records):
    raw = b"".join((json.dumps(x, ensure_ascii=True, separators=(",", ":")) + "\n").encode() for x in records)
    path.write_bytes(gzip.compress(raw, mtime=0))


def manifest(out):
    names = ["KEY_PREFLIGHT.json", "CASE_COUNTS.jsonl.gz", "SELECTED_TRANSCRIPTS.json",
             "SELECTED_TRANSCRIPTS.txt", "EXECUTED_SCRIPT.py", "GUARDED_HELPERS.py",
             "MANUAL_INSPECTION.json"]
    return {"generated/"+n: receipt(out/"generated"/n) for n in names if (out/"generated"/n).exists()}


def write_rows(out, preflights, counts, assessments=None):
    per_key = {}
    for x in counts:
        per_key.setdefault(x["key_id"], []).append(x)
    assessments = assessments or {}
    lines = ["# One keyword-columnar30 cyclic GAK rule", "", SOURCE_SCOPE, "",
             "Each row is one independently supplied literal keyword. Preflight-only skips are zero new executed trials.",
             "`?` is UNKNOWN. Numeric residual replay is not valid-plaintext re-encryption.",
             "The width exclusion concerns the whole30-action protocol including decoded headers, not an altered nontext-header model.", "",
             "| ID | Literal keyword | Eligible / reason | Action alias | New rules / messages | Valid full / body | Inspected full / body | Status |",
             "| --- | --- | --- | --- | ---: | ---: | ---: | --- |"]
    for p in preflights:
        items = per_key.get(p["key_id"], [])
        valid_full = sum(x["full_unknown"] == 0 for x in items)
        valid_body = sum(x["body_unknown"] == 0 for x in items)
        inspected = [x for x in assessments.values() if x["key_id"] == p["key_id"]]
        if not p["eligible"]:
            status = "UNCLEAR: skipped, full-protocol precluded; no experimental evidence"
        elif inspected:
            status = "NOTHING: selected transcripts read; 0 coherent"
        elif not valid_full and not valid_body:
            status = "NOTHING: all9 full and body frames invalid; readability unexamined"
        else:
            status = "UNCLEAR: computed valid output not yet inspected"
        eligible = "YES" if p["eligible"] else "; ".join(p["skip_reasons"])
        literal = p["literal"].replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {p['key_id']} | {literal} | {eligible} | {p['derived_rule_alias_of'] or '-'} | "
                     f"{int(bool(items))} / {len(items)} | {valid_full} / {valid_body} | "
                     f"{len(inspected)} / {len(inspected)} | {status} |")
    (out/"KEY_TRIAL_ROWS.md").write_text("\n".join(lines)+"\n", encoding="utf-8", newline="\n")


def run(root, out):
    started = time.monotonic()
    assert not (out/"RESULT.json").exists(), "Refuse to overwrite a completed receipt; regenerate into a new --out directory."
    generated = out/"generated"
    generated.mkdir(parents=True, exist_ok=True)
    script = Path(__file__).resolve()
    (generated/"EXECUTED_SCRIPT.py").write_bytes(script.read_bytes())
    pins = {n: receipt(root/n) for n in READ_PATHS}
    assert pins[KEY_PATH]["sha256"] == KEY_SHA and pins[KEY_PATH]["bytes"] == 765762
    assert pins[PRODUCER_PATH]["sha256"] == PRODUCER_SHA
    assert pins[AUDIT_PATH]["sha256"] == AUDIT_SHA
    packet = json.loads((root/KEY_PATH).read_bytes())
    keys = packet["keys"]
    assert len(keys) == 1176 and len({k["normalized"] for k in keys}) == 1176
    helper, helper_source = guarded_helper(root)
    (generated/"GUARDED_HELPERS.py").write_text(helper_source, encoding="utf-8", newline="\n")
    producer = json.loads((root/PRODUCER_PATH).read_bytes())
    audit = json.loads((root/AUDIT_PATH).read_bytes())
    assert audit["producer_result_sha256"] == PRODUCER_SHA and producer["input_sha256"] == audit["input_sha256"]
    assert audit["support_audit"]["adjacent_positions_checked"] == 156
    checks = synthetic_checks(keys, helper)
    preflights, models = preflight(keys, helper)
    write(generated/"KEY_PREFLIGHT.json", preflights)
    summary = {"candidate_literal_keys": len(keys), "eligible_keys": sum(p["eligible"] for p in preflights),
               "preflight_only_skipped_keys": sum(not p["eligible"] for p in preflights),
               "no_opposite_pair_keys": sum(not p["opposite_pairs"] for p in preflights),
               "width_le39_keys": sum(p["width_certificate"]["width"] <= 39 for p in preflights),
               "both_skip_predicates_keys": sum(not p["opposite_pairs"] and p["width_certificate"]["width"] <= 39 for p in preflights),
               "unique_action_tables_all_candidates": len({p["action_table_sha256"] for p in preflights}),
               "derived_action_alias_keys": sum(p["derived_rule_alias_of"] is not None for p in preflights),
               "eligible_original_starters": [p["key_id"] for p in preflights[:8] if p["eligible"]]}
    inputs = {"schema": "keyword_columnar_steps_v1", "phase": "Controls and source capacity/compatibility before Eye access",
              "Eye_input_read": False, "rule": SOURCE_SCOPE, "menu": {"rules_per_key": 1, "directions": 1, "independent_keys": 1},
              "source_pins": pins, "read_allowlist": [str(root/n) for n in READ_PATHS]+[str(root/"data/derived/messages.json")],
              "owned_paths": [str(script), str(out)], "script": receipt(script), "synthetic_checks": checks,
              "pre_Eye_source_summary": summary,
              "duplicate_check": "Exact four named autokey/signed/printable/isotope recipes checked during authorized source-only preflight; new literal keyword-columnar nonconsecutive30 palette; not an unknown-key solver reopening.",
              "skip_scope": "Full30-action protocol, including15 decoded headers. Existing width<=39 bound allows arbitrary per-body starts. It does NOT exclude body-only protocols permitting nontext header opcodes: the saved body16-internal subset contains62 paths and certifies only width>=32.",
              "width_tie_break": "minimum(width,multiplier,start,end) over all source-palette multipliers1..82 and cyclic starts",
              "known_facts": "Published ABA and frozen two-hop endpoint certificate are reused; all9 historically exposed; no blind/holdout claim.",
              "inspection_selection": "Every all-valid full OR carried-state body output, plus all eligible original starter full outputs. No scores, models, p-values, tuning, or backfill.",
              "success": "Substantive coherent English/Finnish under one supplied key, with literal plaintext re-encryption. Numeric residual replay, validity alone and isolated words are insufficient.",
              "assumptions": ["Invented keyword expansion; not an authored Noita rule", "One static shared R and Q", "c0 observed seed is unsupported plaintext metadata", "No flat-output or mod101 explanation", "Identical plaintext gives translated label isomorphs for any input seed; observed isomorphs alone do not prove equal plaintext"],
              "regeneration": ["python scripts/tier1_keyword_columnar_steps.py run --repo-root . --out <new-output-directory>", "python scripts/tier1_keyword_columnar_steps.py finalize --out <new-output-directory> --manual <pinned-manual-inspection.json>"],
              "dependencies": "Python3.12 standard library; no RNG, corpora, downloads or transitive source imports", "generated_manifest": manifest(out)}
    write(out/"INPUTS.json", inputs)
    print(json.dumps({"phase": "PRE_EYE", "synthetic_checks": checks, "source_summary": summary}), flush=True)
    # This is the first actual-input access. Every declared source/control check above has completed.
    obj = json.loads((root/"data/derived/messages.json").read_bytes())
    applicability = edge_applicability(obj, producer)
    inputs.update(Eye_input_read=True, phase="Frozen156edge applicability passed before keyword decoding",
                  messages=receipt(root/"data/derived/messages.json"), edge_applicability=applicability)
    write(out/"INPUTS.json", inputs)
    counts, selected = [], []
    starter_ids = set(summary["eligible_original_starters"])
    for p in preflights:
        if not p["eligible"]:
            continue
        sigma, rank, order, palette = models[p["key_id"]]
        allowed = set(palette)
        for name, message in obj["messages"].items():
            wire = message["values"]
            offsets = decode_offsets(wire, rank)
            assert encrypt_offsets(offsets, sigma, wire[0]) == wire
            text = display(offsets, order, palette)
            body = text[15:]
            full_unknown = sum(q not in allowed for q in offsets)
            body_unknown = sum(q not in allowed for q in offsets[15:])
            full_valid = full_unknown == 0
            body_valid = body_unknown == 0
            if full_valid:
                assert encode_text(text, sigma, order, palette, wire[0]) == wire
            if body_valid:
                assert encode_text(body, sigma, order, palette, wire[15]) == wire[15:]
            case_id = p["key_id"]+"/"+name
            item = {"case_id": case_id, "key_id": p["key_id"], "message": name,
                    "cipher_symbols": len(wire), "decoded_slots": len(offsets), "header_slots": 15,
                    "body_slots": len(body), "full_unknown": full_unknown,
                    "header_unknown": full_unknown-body_unknown, "body_unknown": body_unknown,
                    "full_plaintext_reencrypt": full_valid, "body_plaintext_reencrypt": body_valid,
                    "numeric_residual_replay": True}
            counts.append(item)
            if full_valid or body_valid or p["key_id"] in starter_ids:
                selected.append({**item, "literal": p["literal"], "normalized": p["normalized"],
                                 "decoded_header": text[:15], "full_plaintext": text, "body_plaintext": body,
                                 "selection_reasons": (["all_valid_full"] if full_valid else []) +
                                 (["all_valid_body"] if body_valid else []) +
                                 (["eligible_original_starter"] if p["key_id"] in starter_ids else [])})
    write_counts(generated/"CASE_COUNTS.jsonl.gz", counts)
    write(generated/"SELECTED_TRANSCRIPTS.json", selected)
    lines = ["? = UNKNOWN, one retained slot. Full plaintext starts at c1; first15 slots are decoded header.",
             "Body is the full decode suffix15, carrying observed c15; c0 is seed metadata.", ""]
    for x in selected:
        lines += [f"=== {x['case_id']} | {x['normalized']} | {','.join(x['selection_reasons'])} ===",
                  f"UNKNOWN full/header/body: {x['full_unknown']}/{x['header_unknown']}/{x['body_unknown']}",
                  "HEADER: "+x["decoded_header"], "FULL: "+x["full_plaintext"],
                  "BODY: "+x["body_plaintext"], ""]
    (generated/"SELECTED_TRANSCRIPTS.txt").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    result = {"schema": "keyword_columnar_steps_result_v1", "status": "UNCLEAR_PENDING_MANUAL_INSPECTION",
              "rule": SOURCE_SCOPE, "source_summary": summary,
              "executed_new_family_literal_key_pairs": summary["eligible_keys"],
              "executed_fixed_rules": summary["eligible_keys"], "executed_message_frames": len(counts),
              "total_decoded_slots": sum(x["decoded_slots"] for x in counts),
              "total_body_slots": sum(x["body_slots"] for x in counts),
              "UNKNOWN_full": sum(x["full_unknown"] for x in counts),
              "UNKNOWN_header": sum(x["header_unknown"] for x in counts),
              "UNKNOWN_body": sum(x["body_unknown"] for x in counts),
              "all_valid_full_frames": sum(x["full_unknown"] == 0 for x in counts),
              "all_valid_body_frames": sum(x["body_unknown"] == 0 for x in counts),
              "all_nine_full_candidates": sum(all(x["full_unknown"] == 0 for x in counts if x["key_id"] == p["key_id"]) for p in preflights if p["eligible"]),
              "all_nine_body_candidates": sum(all(x["body_unknown"] == 0 for x in counts if x["key_id"] == p["key_id"]) for p in preflights if p["eligible"]),
              "numeric_residual_replays": len(counts),
              "valid_full_plaintext_reencryptions": sum(x["full_plaintext_reencrypt"] for x in counts),
              "valid_body_plaintext_reencryptions": sum(x["body_plaintext_reencrypt"] for x in counts),
              "selected_full_outputs": len(selected), "selected_body_outputs": len(selected),
              "selected_distinct_keys": len({x["key_id"] for x in selected}),
              "edge_applicability": applicability, "synthetic_checks": checks,
              "elapsed_seconds_before_manual": round(time.monotonic()-started, 4),
              "limits": inputs["assumptions"] + [inputs["skip_scope"], "Precluded candidates add no experimental evidence", "UNKNOWN headers are retained, not silently reinterpreted as opcodes", "Invalid streams have only numeric wire replay, not plaintext validation"],
              "regeneration": inputs["regeneration"], "generated_manifest": manifest(out)}
    write(out/"RESULT.json", result)
    write_rows(out, preflights, counts)
    print(json.dumps({k: result[k] for k in ["status", "executed_new_family_literal_key_pairs", "executed_message_frames", "all_valid_full_frames", "all_valid_body_frames", "selected_full_outputs", "UNKNOWN_full", "UNKNOWN_body"]}), flush=True)


def finalize(out, manual_path):
    result = json.loads((out/"RESULT.json").read_bytes())
    inputs = json.loads((out/"INPUTS.json").read_bytes())
    selected = json.loads((out/"generated/SELECTED_TRANSCRIPTS.json").read_bytes())
    manual = json.loads(manual_path.read_bytes())
    assert manual["selected_transcript_sha256"] == receipt(out/"generated/SELECTED_TRANSCRIPTS.json")["sha256"]
    assessed = {x["case_id"]: x for x in manual["assessments"]}
    assert len(assessed) == len(selected) and set(assessed) == {x["case_id"] for x in selected}
    assert all(assessed[x["case_id"]]["key_id"] == x["key_id"] and assessed[x["case_id"]]["full_read"]
               and assessed[x["case_id"]]["body_read"] for x in selected)
    coherent = sum(x["coherent_passage"] for x in assessed.values())
    preflights = json.loads((out/"generated/KEY_PREFLIGHT.json").read_bytes())
    counts = [json.loads(l) for l in gzip.decompress((out/"generated/CASE_COUNTS.jsonl.gz").read_bytes()).splitlines()]
    write_rows(out, preflights, counts, assessed)
    inspected_keys = {x["key_id"] for x in assessed.values()}
    result.update(status="SIGNAL" if coherent else "NOTHING_IN_DECLARED_LITERAL_RULE_AND_INSPECTION",
                  coherent_passages=coherent, manually_read_full_outputs=len(assessed),
                  manually_read_header_outputs=len(assessed), manually_read_body_outputs=len(assessed),
                  manually_inspected_distinct_keys=len(inspected_keys),
                  executed_keys_without_full_language_inspection=result["executed_new_family_literal_key_pairs"]-len(inspected_keys),
                  manual_inspection=receipt(manual_path), manual_summary=manual["summary"],
                  row_status_counts={"NOTHING_inspected": len(inspected_keys),
                                    "NOTHING_all_frames_invalid_readability_unexamined": sum(p["eligible"] and p["key_id"] not in inspected_keys and all(x["full_unknown"] and x["body_unknown"] for x in counts if x["key_id"] == p["key_id"]) for p in preflights),
                                    "UNCLEAR_preflight_only": result["source_summary"]["preflight_only_skipped_keys"]},
                  generated_manifest=manifest(out))
    write(out/"RESULT.json", result)
    inputs.update(phase="Completed one literal rule; exact inspection coverage and unknowns retained",
                  generated_manifest=manifest(out), final_script=receipt(Path(__file__).resolve()))
    write(out/"INPUTS.json", inputs)
    print(json.dumps({k: result[k] for k in ["status", "coherent_passages", "manually_read_full_outputs", "manually_inspected_distinct_keys", "executed_keys_without_full_language_inspection"]}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["run", "finalize"])
    parser.add_argument("--repo-root", type=Path, default=ROOT_DEFAULT)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1]/"results"/RESULT_NAME)
    parser.add_argument("--manual", type=Path)
    args = parser.parse_args()
    if args.mode == "run":
        run(args.repo_root.resolve(), args.out.resolve())
    else:
        assert args.manual is not None
        finalize(args.out.resolve(), args.manual.resolve())
