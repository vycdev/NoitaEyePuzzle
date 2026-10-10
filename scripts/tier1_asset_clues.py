"""A36 Tier1 bounded comments/identifier source preflight; no cipher run.

Only15 exact named October WAK members and root ledger/map/lore/A09 receipt.
Reads inert text. No Lua/game execution, dependencies followed or Eye inputs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import time
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
WAK_REL = Path("results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak")
WAK_SHA = "4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f"
MEMBERS = (["data/scripts/biomes/orbrooms/orb_plan.txt"] +
    [f"data/scripts/biomes/orbrooms/orbroom_{n}.lua" for n in ("02", "05", "07", "09", "10", "shared")] +
    [f"data/particles/image_emitters/orbrooms/{n}.xml" for n in ("07_01", "07_03", "05_02", "09_02", "10_01", "10_02")] +
    ["data/entities/animals/boss_centipede/sampo_init.lua", "data/entities/animals/boss_centipede/body.xml"])


def dump(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def receipt(path: Path) -> dict:
    sha, size = hashlib.sha256(), 0
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            sha.update(b)
            size += len(b)
    return {"path": str(path.resolve()), "bytes": size, "sha256": sha.hexdigest()}


def exact_members(path: Path) -> tuple[dict, dict]:
    wanted, found = set(MEMBERS), {}
    file_size = path.stat().st_size
    with path.open("rb") as f:
        version, count, first, padding = struct.unpack("<4I", f.read(16))
        assert version == padding == 0 and count == 12144 and 16 <= first <= file_size
        # Archive index metadata is required to locate ONLY the named members.
        # No unlisted member payload is extracted or inspected.
        for _ in range(count):
            offset, size, name_bytes = struct.unpack("<3I", f.read(12))
            name = f.read(name_bytes).decode("utf-8")
            assert f.tell() <= first and first <= offset <= offset + size <= file_size
            if name in wanted:
                assert name not in found
                found[name] = (offset, size)
        assert f.tell() == first and set(found) == wanted
        payloads, manifest = {}, []
        for name in MEMBERS:
            offset, size = found[name]
            f.seek(offset)
            data = f.read(size)
            assert len(data) == size
            payloads[name] = data.decode("utf-8-sig")
            manifest.append({"member": name, "offset": offset, "bytes": size,
                             "sha256": hashlib.sha256(data).hexdigest(), "lines": len(payloads[name].splitlines())})
    return payloads, {"archive_members_in_index": count, "exact_payloads_inspected": manifest}


def lua_items(text: str) -> dict:
    # These exact files have no long-bracket literals/comments; check rather
    # than interpreting an incomplete lexical screen as a semantic parser.
    assert not re.search(r"--\[=*\[|\[=+\[", text)
    pattern = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|--[^\n]*')
    comments, strings = [], []
    code = list(text)
    for m in pattern.finditer(text):
        line = text.count("\n", 0, m.start()) + 1
        token = m[0]
        if token.startswith("--"):
            comments.append({"line": line, "text": token,
                             "separator_only": not bool(re.search(r"[A-Za-z0-9]", token[2:]))})
        else:
            strings.append({"line": line, "literal": token[1:-1]})
        for i in range(m.start(), m.end()):
            if code[i] != "\n":
                code[i] = " "
    keywords = set("and break do else elseif end false for function if in local nil not or repeat return then true until while".split())
    identifiers = sorted(set(re.findall(r"\b[A-Za-z_][A-Za-z_0-9]*\b", "".join(code))) - keywords)
    return {"type": "Lua", "comments": comments, "quoted_literals": strings,
            "code_identifiers": identifiers, "code_executed": False}


def xml_items(text: str) -> dict:
    parsed = ET.fromstring(text)
    comments = [{"line": text.count("\n", 0, m.start()) + 1, "text": m[1]}
                for m in re.finditer(r"<!--(.*?)-->", text, re.S)]
    items = []
    for m in re.finditer(r'([A-Za-z_][\w:.-]*)\s*=\s*(["\'])(.*?)\2', text, re.S):
        if re.search(r"[A-Za-z_]", m[3]):
            items.append({"line": text.count("\n", 0, m.start()) + 1,
                          "attribute": m[1], "literal_identifier": m[3]})
    return {"type": "XML", "comments": comments, "tag_identifiers": sorted({node.tag for node in parsed.iter()}),
            "literal_identifier_attributes": items,
            "numeric_attributes": "Not used as clues, keys, offsets, codebooks or statistics.",
            "references_followed": False}


def plan_items(text: str) -> dict:
    annotations = []
    for line, value in enumerate(text.splitlines(), 1):
        stripped = value.strip()
        if re.match(r"Orb(?:room)?\b|//|/|\[|\*\)|\*\*\)|Teksti\?|_A Brief", stripped):
            annotations.append({"line": line, "literal_plan_annotation": stripped})
    return {"type": "authored plain-text design plan", "plan_annotations": annotations,
            "already_documented_quotations_sources_order_and_coordinate_pair": "Inspected context only; no repeated cipher test or new finding claimed.",
            "external_links_followed": False}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root-inputs", type=Path, default=DEFAULT_ROOT)
    args = parser.parse_args()
    started = time.monotonic()
    out = ROOT / "results/tier1_asset_clues_20261010"
    paths = {"archive": args.root_inputs / WAK_REL, "idea_ledger": args.root_inputs / "notes/IDEAS.md",
             "research_map": args.root_inputs / "data/research-map.json", "lore": args.root_inputs / "notes/LORE_CLUES.md",
             "A09_receipt": args.root_inputs / "results/tier1_material_glyph_sources_20261010/RESULT.json"}
    input_receipts = {n: receipt(p) for n, p in paths.items()}
    assert input_receipts["archive"]["sha256"] == WAK_SHA and input_receipts["archive"]["bytes"] == 34614072
    old = json.loads(paths["A09_receipt"].read_text(encoding="utf-8"))
    assert old["status"] == "UNCLEAR" and old["Eye_transformations"] == old["null_trials"] == 0
    pattern = re.compile(r"A36|A09|asset.comments|material.*glyph|orb_plan|sampo", re.I)
    duplicate_check = {n: [line.strip() for line in paths[n].read_text(encoding="utf-8").splitlines() if pattern.search(line)]
                       for n in ("idea_ledger", "research_map", "lore")}
    texts, manifest = exact_members(paths["archive"])
    by_name = {row["member"]: row for row in manifest["exact_payloads_inspected"]}
    for row in old["exact_members"]:
        assert by_name[row["path"]]["sha256"] == row["sha256"] and by_name[row["path"]]["bytes"] == row["size_bytes"]
    assert by_name[MEMBERS[0]]["sha256"] == "bfc5c909e541600b186baee1347c7c5b22dc9574ba17d71449e067d8a8def5a7"
    items = {name: (lua_items(text) if name.endswith(".lua") else xml_items(text) if name.endswith(".xml") else plan_items(text))
             for name, text in texts.items()}
    lua = [row for row in items.values() if row["type"] == "Lua"]
    xml = [row for row in items.values() if row["type"] == "XML"]
    comments = sum(len(row["comments"]) for row in lua)
    substantive = sum(not c["separator_only"] for row in lua for c in row["comments"])
    lua_strings = sum(len(row["quoted_literals"]) for row in lua)
    distinct_strings = len({c["literal"] for row in lua for c in row["quoted_literals"]})
    xml_comments = sum(len(row["comments"]) for row in xml)
    xml_id_attrs = sum(len(row["literal_identifier_attributes"]) for row in xml)
    # Assert literal excerpts used in the interpretation against the pinned data.
    orb07 = "data/scripts/biomes/orbrooms/orbroom_07.lua"
    sampo = "data/entities/animals/boss_centipede/sampo_init.lua"
    body = "data/entities/animals/boss_centipede/body.xml"
    assert texts[orb07].splitlines()[7] == "-- the one after the lavalake"
    assert texts[sampo].splitlines()[0] == "-- todo - change the color of the sampo"
    animations = [c["literal_identifier"] for c in items[body]["literal_identifier_attributes"] if c["attribute"] == "name"]
    assert animations == ["stand", "open", "close", "opened", "aggro"]
    for name in MEMBERS[7:13]:
        assert items[name]["comments"] == []
        assert [c["attribute"] for c in items[name]["literal_identifier_attributes"]] == ["file", "image_animation_file"]
    generated = out / "generated"
    dump(generated / "SOURCE_ITEMS.json", items)
    dump(generated / "MEMBER_MANIFEST.json", manifest)
    numerical_line = (f"A36 UNCLEAR:15 exact members ({len(lua)} Lua/{len(xml)} XML/1 plan), "
                      f"{comments} Lua comments ({substantive} substantive), {lua_strings} quoted literal occurrences/"
                      f"{distinct_strings} distinct, {xml_id_attrs} XML identifier attributes;0 source-derived Eye rules,0 transforms,0 nulls.")
    result = {"idea": "A36", "tier": 1, "status": "UNCLEAR", "date": "2026-10-10",
        "hypothesis": "Nearby authored comments/literal identifiers specify an Eye key, order or decoding instruction.",
        "source_preflight": "No viable source-defined rule in the exact permitted comments/literals; no actual-input statistic justified.",
        "duplicate_check": duplicate_check,
        "new_scope_vs_A09": "Comments/literal identifiers in the existing six orb Lua files plus named design plan, six emitter XMLs and two boss assets. Does not repeat A09 active material links, known orb order, authored quotations or the documented coordinate pair.",
        "exact_source_manifest": manifest, "counts": {"members": 15, "payload_bytes_inspected": sum(row["bytes"] for row in by_name.values()),
            "Lua_members": len(lua), "XML_members": len(xml), "plan_members": 1, "Lua_comment_occurrences": comments,
            "Lua_substantive_comment_occurrences": substantive, "Lua_quoted_literal_occurrences": lua_strings,
            "Lua_distinct_quoted_literals": distinct_strings, "XML_comment_occurrences": xml_comments,
            "XML_literal_identifier_attributes": xml_id_attrs},
        "findings": [
            {"member": orb07, "line": 8, "quote": "-- the one after the lavalake", "interpretation": "Location/design comment; no stated Eye traversal, label permutation or key order."},
            {"member": sampo, "line": 1, "quote": "-- todo - change the color of the sampo", "interpretation": "Asset appearance TODO; no decoding parameter or Eye instruction."},
            {"member": "data/scripts/biomes/orbrooms/orbroom_shared.lua", "literal_identifiers": ["emitter_x", "emitter_y", "emitter", "successs!", "NULL"],
             "interpretation": "Runtime storage/logging labels. Material/emitter callbacks already documented in A09; no additional ordering rule."},
            {"members": MEMBERS[7:13], "interpretation": "No XML comments; each emitter has only a base-file reference and a same-named image-animation reference. Referenced PNG/base assets are not followed in this bounded screen."},
            {"member": body, "animation_names": animations, "next_animation_identifiers": ["opened", "stand"],
             "interpretation": "Sprite animation names/transitions, with no authored assignment to Eye orientations. Their number is not evidence for a codebook."},
            {"member": MEMBERS[0], "author_annotation_lines": [27, 37, 106, 107, 116, 174],
             "interpretation": "Draft/alternative/WIP lore notes and quotations. Existing sources/order already recorded; no explicit Eye readout/key rule or unexamined prediction."}],
        "source_defined_predictions": [], "Eye_transformations": 0, "null_trials": 0, "p_value": None,
        "reason_no_null": "No source-derived candidate statistic exists. Choosing mappings from animation names, runtime labels, alchemical quotations or material pairs would manufacture the rule, so no shuffled null is invented.",
        "numerical_line": numerical_line,
        "implementation_checks": {"archive_pin": "SHA256/size match historical October WAK", "exact_member_allowlist": "15/15 located; only their payload bytes decoded",
            "A09_six_Lua_pins": "6/6 byte sizes/hashes match A09 receipt", "orb_plan_pin": "Matches named lore source hash",
            "literal_evidence": "Quoted comment lines and sprite names verified exactly", "Lua_lexer_scope": "No long-bracket forms in these exact Lua sources; quoted strings shield comment markers",
            "scope": "Local static-source sanity checks; no Lua/game or Eye decoder execution."},
        "limitations": ["UNCLEAR source preflight, not NOTHING from a statistical cipher screen or a family exclusion.",
            "Only the15 exact text members are inspected. Referenced sprites/scripts/localization, binary content and other archive members remain outside this allowlist.",
            "No new source clue is obtained by recounting already documented material links, orb ordering, quotations, the coordinate pair or boss eye/socket counts.",
            "Manual interpretation of permitted comments/literals supplies no concrete encoding rule. Absence of a readable key comment does not imply absence of an in-game clue."],
        "game_or_Lua_executed": False, "Eye_input_packet_read": False, "outside_named_member_payloads_inspected": False,
        "elapsed_seconds": time.monotonic() - started}
    dump(out / "RESULT.json", result)
    dump(out / "INPUTS.json", {"idea": "A36", "inputs": input_receipts, "owned_paths": [str(Path(__file__).resolve()), str(out)],
        "script": receipt(Path(__file__).resolve()), "generated": {p.name: receipt(p) for p in (generated / "SOURCE_ITEMS.json", generated / "MEMBER_MANIFEST.json")},
        "exact_archive_member_allowlist": MEMBERS, "dependencies": "Python3 standard library only; index metadata parsed to locate exact inert text members; no source execution or seed",
        "regeneration_command_powershell": f"python '{Path(__file__).resolve()}' --root-inputs '{args.root_inputs.resolve()}'"})
    print(numerical_line)
    print(f"elapsed_seconds={result['elapsed_seconds']:.3f}")


if __name__ == "__main__":
    main()
