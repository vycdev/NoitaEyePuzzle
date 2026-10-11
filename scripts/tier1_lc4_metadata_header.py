"""Eight literal LC4 keys with header16 treated as metadata, not LC4 text.

Only framing changes from the prior grid. No Eye input is read before the
source/duplicate/known-key preflight. Generated plaintexts stay ignored.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import unicodedata

MODEL = "scripts/tier1_keyword_lc4_rectangle.py"
MODEL_SHA = "2b8b7790073a4b3045ddda8ac93e1b101f71adb0ea2b90965e56c5795ec8e352"
HELPER_SHA = "67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817"
KEYS = "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
KEY_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
MESSAGES = "data/derived/messages.json"
EYE_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
OUT = "results/tier1_lc4_metadata_header_20261011"
REGEN = "python scripts/tier1_lc4_metadata_header.py --root . --run"
METHOD = {
    "hypothesis": "The first16 observed labels are framing/seed metadata, not encrypted LC4 plaintext.",
    "key_cost": "One unchanged normalized lore word; first8 named starters only.",
    "rule": "Original2x41 LC4 grid, marker(0,0), keyword83 outer order. Preserve c0..c15 verbatim. Start a fresh keyed grid before c16; c15 is the previous outer-channel label. Decode c16 onward, one event per body label, with no other reset.",
    "change": "Header interpretation only. No inventory, keyword, seed, grid, orientation or core update change; no discard of a decoded body position.",
    "selection": "ALL8x9=72 bodies; no language ranking/null/p-value.",
    "success": "Sustained coherent English/Finnish body text under a fixed supplied key plus ordinary body re-encryption. Numeric/printable validity and isolated words are insufficient.",
    "limit": "Literal unchanged headers are not decoded or validated plaintext. Same-action isomorphism requires the same inner grid entry state; this hypothesis does not explain every actual isomorph or mod101.",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha(raw),
            "canonical_LF_sha256": sha(raw.replace(b"\r\n", b"\n"))}


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=True, indent=2) + "\n", encoding="utf-8", newline="\n")


def guarded_model(root):
    path = root / MODEL
    raw = path.read_bytes()
    lf = raw.replace(b"\r\n", b"\n")
    assert sha(lf) == MODEL_SHA
    assert raw == lf or raw == lf.replace(b"\n", b"\r\n")
    names = {"digest", "pin", "guarded_helper", "config", "state", "clone", "core_step",
             "oracle_step", "encode_events", "decode_events", "full_encode", "full_decode", "render", "fixtures"}
    nodes = []
    for node in ast.parse(lf.decode("utf-8")).body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            assert not node.decorator_list
            if node.name not in {"pin", "guarded_helper"}:
                assert not any(isinstance(x, ast.Name) and x.id in {"open", "Path", "ROOT", "exec", "eval", "__import__"} for x in ast.walk(node))
            nodes.append(node)
        elif isinstance(node, ast.Assign):
            targets = {x.id for t in node.targets for x in ast.walk(t) if isinstance(x, ast.Name)}
            if targets in ({"BASE"}, {"OFFICIAL"}):
                nodes.append(node)
    assert {n.name for n in nodes if isinstance(n, ast.FunctionDef)} == names
    ns = {"ast": ast, "hashlib": hashlib, "json": json, "unicodedata": unicodedata,
          "itertools": itertools, "Counter": Counter, "ROOT": root, "HELPER_SHA": HELPER_SHA}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path) + ":selected-pure-model", "exec"), ns)
    helper, helper_pin = ns["guarded_helper"]()
    return ns, helper, {"model": pin(path), "helper": helper_pin,
                        "selected_AST_sha256": {n.name: sha(ast.dump(n, include_attributes=False).encode()) for n in nodes if isinstance(n, ast.FunctionDef)}}


def preflight(root):
    model, helper, guards = guarded_model(root)
    raw = (root / KEYS).read_bytes()
    assert sha(raw) == KEY_SHA
    entries = json.loads(raw)["keys"][:8]
    configs = [model["config"](entry, helper) for entry in entries]
    assert len({cfg["fingerprint"] for cfg in configs}) == 8
    checks = model["fixtures"]({entry["id"]: cfg for entry, cfg in zip(entries, configs)})
    assert checks["status"] == "PASS"
    framing_checks = 0
    for cfg in configs:
        for previous in (0, 17, 82):
            plain = [model["BASE"].index(ch) for ch in "THE EYE / SILMA."]
            wire = model["encode_events"](plain, model["state"](cfg["grid"], 2, 41), previous, cfg)
            back, _, _, unsupported = model["decode_events"](wire, model["state"](cfg["grid"], 2, 41), previous, cfg)
            assert back == plain and not unsupported
            assert all(a != b for a, b in zip([previous] + wire, wire))
            metadata = [previous] * 16
            assert (metadata + wire)[16:] == wire
            framing_checks += 1
    docs = {name: pin(root / name) for name in ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json")}
    searches = {}
    for name in ("notes/IDEAS.md", "data/research-map.json"):
        text = (root / name).read_text(encoding="utf-8")
        searches[name] = {term: term in text for term in ("lc4_metadata_header", "LC4 header-as-metadata", "fresh LC4 body grid")}
    own_receipt = root / OUT / "RESULT.json"
    if any(any(v.values()) for v in searches.values()):
        assert own_receipt.exists(), "Exact prior test requires manual duplicate disposition"
        historical = json.loads(own_receipt.read_bytes())
        assert historical["method"] == METHOD and historical["new_executed_pairs"] == 8
        assert historical["script"]["canonical_LF_sha256"] == pin(Path(__file__))["canonical_LF_sha256"]
    # Existing LC4 inputs use encrypted-header carry, explicitly a different rule.
    prior = json.loads((root / "results/tier1_keyword_lc4_rectangle_20261011/INPUTS.json").read_bytes())
    out = root / OUT
    save(out / "INPUTS.json", {
        "date": "2026-10-11", "tier": 1, "method": METHOD,
        "exact_read_allowlist": list(docs) + [MODEL, "scripts/tier1_keyword_autokey.py", KEYS,
            "results/tier1_keyword_lc4_rectangle_20261011/INPUTS.json", MESSAGES + ":after successful preflight"],
        "guards": guards, "key_packet": pin(root / KEYS), "key_ids": [k["id"] for k in entries],
        "duplicate_check": searches, "prior_inputs_pin": pin(root / "results/tier1_keyword_lc4_rectangle_20261011/INPUTS.json"),
        "prior_rule_retained": prior.get("method"), "context_pins": docs,
        "controls": checks, "metadata_boundary_roundtrips": framing_checks,
        "all_nine_previously_exposed": True, "unknown_key_fitting": False,
        "regenerate": REGEN, "dependencies": "Python3 standard library and exact pinned selected project functions",
        "script": pin(Path(__file__)), "actual_Eye_access_before_preflight": False,
        "pre_Eye_adapter_correction": "The first preflight passed a list to the existing fixtures helper, which expects an ID-keyed dictionary. It failed before Eye access. The adapter now supplies that dictionary and follows the known messages dictionary schema; the cipher rule is unchanged.",
        "duplicate_disposition": "Initial trial differs from the prior encrypted-header carry rule. A regeneration after this row is logged requires this same method and executed source in its own historical receipt; it is a replay, not another new pair."})
    return model, entries, configs


def rows(result, entries):
    lines = ["# LC4 header-as-metadata literal-key trial\n\n",
             "Status: completed direct Tier1 test; body-only framing hypothesis.\n\n",
             "One key/one rule per row. Headers stay verbatim metadata, not decoded text.\n\n",
             "| key | body frames | UNKNOWN | ordinary body checks | inspection |\n| --- | ---: | ---: | ---: | --- |\n"]
    read = bool(result.get("manual_inspection"))
    for entry, row in zip(entries, result["key_counts"]):
        status = "NOTHING: all9 bodies read" if read else "UNCLEAR: awaiting all9 body readings"
        lines.append(f"| {entry['id']} `{entry['literal']}` | 9 | {row['UNKNOWN']} | {row['ordinary_body_checks']} | {status} |\n")
    return "".join(lines)


def run(root):
    model, entries, configs = preflight(root)
    raw = (root / MESSAGES).read_bytes()
    assert sha(raw) == EYE_SHA
    packet = json.loads(raw)
    frames = packet["messages"]
    assert list(frames) == ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
    out = root / OUT
    inputs = json.loads((out / "INPUTS.json").read_bytes())
    inputs["Eye_input_after_preflight"] = pin(root / MESSAGES)
    save(out / "INPUTS.json", inputs)
    transcripts, counts = [], []
    for entry, cfg in zip(entries, configs):
        count = {"key_id": entry["id"], "UNKNOWN": 0, "body_slots": 0, "ordinary_body_checks": 0}
        for name, frame in frames.items():
            cipher = frame["values"]
            assert all(isinstance(c, int) and 0 <= c < 83 for c in cipher)
            body = cipher[16:]
            plain, _, _, unsupported = model["decode_events"](body, model["state"](cfg["grid"], 2, 41), cipher[15], cfg)
            unknown = sum(p is None for p in plain)
            assert not unsupported and not unknown
            replay = model["encode_events"](plain, model["state"](cfg["grid"], 2, 41), cipher[15], cfg)
            assert replay == body and cipher[:16] + replay == cipher
            count["UNKNOWN"] += unknown
            count["body_slots"] += len(body)
            count["ordinary_body_checks"] += 1
            transcripts.append({"key_id": entry["id"], "message": name,
                "header16_metadata": cipher[:16], "previous_outer_label": cipher[15],
                "body": model["render"](plain), "body_slots": len(body), "UNKNOWN": unknown})
        counts.append(count)
    assert len(transcripts) == 72 and sum(r["body_slots"] for r in counts) == 7136
    save(out / "generated/TRANSCRIPTS.json", {"method": METHOD, "transcripts": transcripts})
    snapshot = out / "generated/EXECUTED_SOURCE.py"
    snapshot.write_bytes(Path(__file__).read_bytes())
    result = {"date": "2026-10-11", "tier": 1, "status": "UNCLEAR: awaiting72 body inspections",
        "method": METHOD, "new_executed_pairs": 8, "settings_per_key": 1,
        "body_frames": 72, "body_slots": 7136, "UNKNOWN": 0,
        "ordinary_body_checks": 72, "full_plaintext_checks": 0,
        "verbatim_header_plus_reencoded_body_framing_checks": 72,
        "key_counts": counts, "generated_manifest": [pin(out / "generated/TRANSCRIPTS.json"), pin(snapshot)],
        "script": pin(Path(__file__)), "nulls": 0, "p_value": None, "regenerate": REGEN}
    save(out / "RESULT.json", result)
    (out / "KEY_TRIAL_ROWS.md").write_text(rows(result, entries), encoding="utf-8", newline="\n")
    print(json.dumps({k: result[k] for k in ("status", "new_executed_pairs", "body_frames", "body_slots", "UNKNOWN")}))


def finalize(root):
    out = root / OUT
    result = json.loads((out / "RESULT.json").read_bytes())
    proof = json.loads((out / "generated/INSPECTION.json").read_bytes())
    transcript = out / "generated/TRANSCRIPTS.json"
    assert proof["transcript_sha256"] == pin(transcript)["sha256"]
    assert proof["bodies_read"] == 72 and proof["coherent_passages"] == 0
    result["manual_inspection"] = proof
    result["status"] = "NOTHING: all72 bodies inspected; no coherent English/Finnish"
    result["generated_manifest"].append(pin(out / "generated/INSPECTION.json"))
    save(out / "RESULT.json", result)
    entries = json.loads((root / KEYS).read_bytes())["keys"][:8]
    (out / "KEY_TRIAL_ROWS.md").write_text(rows(result, entries), encoding="utf-8", newline="\n")
    print(result["status"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--run", action="store_true")
    modes.add_argument("--finalize-inspection", action="store_true")
    args = parser.parse_args()
    (run if args.run else finalize)(args.root.resolve())
