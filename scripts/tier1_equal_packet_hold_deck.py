"""One K0002 equal-width packet hold-deck screen; no search or scoring."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import unicodedata

DATE = "2026-10-11"
RULE_ID = "hold_swap_equal_width_tail_packet_reverse_r_v1"
BOOK = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6.,:;!?'-\"()/= "
KEYWORD = "KOLMISILM\u00c4"
MESSAGE_IDS = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
HELPER_PATH = "scripts/tier1_keyword_autokey.py"
HELPER_SHA = "67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817"
PACKET_PATH = "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
PACKET_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
EYE_PATH = "data/derived/messages.json"
EYE_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
PRIOR_RESULT = "results/tier1_prefix_flip_hold_deck_20261011/RESULT.json"
PRIOR_RESULT_SHA = "45e238709ee76743587ece98a5923ba1991006ab9cc2e1c5737ad74273b4f10d"
PRIOR_SCRIPT = "scripts/tier1_prefix_flip_hold_deck.py"
PRIOR_SCRIPT_LF_SHA = "06ca0fa91fd59153526397a7308f885af42e6ef8e5dd1595b7a147188e3b6cfb"
DOC_PATHS = ["AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json"]
GENERATED_NAMES = ["EXECUTED_SOURCE.py", "KEYWORD_HELPER_DEFINITIONS.py", "CONFIG.json", "FIXTURES.json", "TRANSCRIPTS.json", "INSPECTION.json"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def lf(data):
    # Preserve any BOM; only normalize line endings.
    return data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def pin(path, relative=None):
    b = path.read_bytes()
    return {"path": relative or str(path), "bytes": len(b), "sha256": sha(b),
            "canonical_LF_bytes": len(lf(b)), "canonical_LF_sha256": sha(lf(b))}


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=True, indent=2) + "\n", encoding="utf-8", newline="\n")


def load(path):
    return json.loads(path.read_bytes())


def textfile(path, text):
    path.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")


def guarded_helpers(root):
    path = root / HELPER_PATH
    data = path.read_bytes()
    assert len(data) == 21034 and sha(data) == HELPER_SHA
    source = data.decode("utf-8-sig")
    tree = ast.parse(source)
    names = ["normalize", "alphabet", "invert"]
    nodes = [next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name) for name in names]
    assert all(not n.decorator_list for n in nodes)
    module = ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[]))
    ns = {"unicodedata": unicodedata}
    exec(compile(module, str(path) + "[selected-pure-AST]", "exec"), ns)
    fragment = "\n\n".join(ast.get_source_segment(source, n) for n in nodes) + "\n"
    return ns, fragment, sha(ast.dump(module, include_attributes=False).encode("utf-8"))


def packet_lengths(r):
    assert 1 <= r <= 82
    return [min(r, 82 - start) for start in range(0, 82, r)]


def update(deck, r):
    assert sorted(deck) == list(range(83)) and 1 <= r <= 82
    d = deck[:]
    emitted = d[r]
    d[0], d[r] = d[r], d[0]
    tail = d[1:]
    packets = [tail[start:start + r] for start in range(0, 82, r)]
    return emitted, [d[0]] + [card for packet in reversed(packets) for card in packet]


def inverse_update(deck, r):
    assert sorted(deck) == list(range(83)) and 1 <= r <= 82
    packets = []
    start = 1
    # Original short final packet is FIRST after packet-order reversal.
    for length in reversed(packet_lengths(r)):
        packets.append(deck[start:start + length])
        start += length
    assert start == 83
    d = [deck[0]] + [card for packet in reversed(packets) for card in packet]
    d[0], d[r] = d[r], d[0]
    return d


def position_oracle(deck, r):
    # Independent ordering of source positions, without packet construction.
    def swapped_card(position):
        return deck[r] if position == 0 else deck[0] if position == r else deck[position]
    positions = sorted(range(1, 83), key=lambda p: (-((p - 1) // r), (p - 1) % r))
    return [deck[r]] + [swapped_card(p) for p in positions]


def encode(plaintext, start):
    d = start[:]
    wire = []
    for ch in plaintext:
        assert ch in BOOK
        c, d = update(d, BOOK.index(ch) + 1)
        wire.append(c)
    return wire, d


def decode(wire, start):
    d = start[:]
    tokens, statuses, ranks = [], [], []
    boundary = d[:] if not wire else None
    halted, invalid = False, None
    for t, c in enumerate(wire):
        assert 0 <= c < 83
        if halted:
            tokens.append(None)
            statuses.append("STATE_UNKNOWN")
            ranks.append(None)
            continue
        r = d.index(c)
        ranks.append(r)
        if r == 0:
            tokens.append(None)
            statuses.append("INVALID_HALT")
            invalid, halted = t, True
            continue
        tokens.append(BOOK[r - 1])
        statuses.append("VALID")
        emitted, d = update(d, r)
        assert emitted == c
        if t == 15:
            boundary = d[:]
    return {"tokens": tokens, "statuses": statuses, "ranks": ranks,
            "first_invalid_zero_based": invalid, "after_header16": boundary,
            "final_deck": None if halted else d, "halted": halted}


def display(tokens, statuses):
    return "".join(ch if ch is not None else "[" + status + "]" for ch, status in zip(tokens, statuses))


def synthetic_controls(D):
    assert len(BOOK) == len(set(BOOK)) == 82 and BOOK[-1] == " "
    assert BOOK.index(" ") + 1 == 82 and sorted(D) == list(range(83))
    cases, short_ranks = 0, []
    for initial in [list(range(83)), D]:
        for r in range(1, 83):
            emitted, after = update(initial, r)
            assert after == position_oracle(initial, r)
            assert emitted == after[0] == initial[r]
            assert after[82] == initial[0]
            assert sorted(after) == list(range(83))
            assert inverse_update(after, r) == initial
            assert update(inverse_update(after, r), r)[1] == after
            assert emitted not in after[1:]
            cases += 1
            if initial == D and 82 % r:
                short_ranks.append(r)
    r = 3
    swapped = D[:]
    swapped[0], swapped[r] = swapped[r], swapped[0]
    _, after = update(D, r)
    wrong_packets = [after[1:][i:i + r] for i in range(0, 82, r)]
    wrong = [after[0]] + [c for p in reversed(wrong_packets) for c in p]
    assert wrong != swapped and inverse_update(after, r) == D
    space_returns = 0
    for first in range(1, 83):
        a, s = update(D, first)
        for second in range(1, 83):
            b, s2 = update(s, second)
            returned, s3 = update(s2, 82)
            assert a != b and returned == a and s3[0] == a
            space_returns += 1
    reachable = {update(D, r)[0] for r in range(1, 83)}
    reachable.add(update(update(D, 1)[1], 82)[0])
    assert reachable == set(range(83))
    substitution = [(37 * x + 11) % 83 for x in range(83)]
    for r in range(1, 83):
        c, s = update(D, r)
        cm, sm = update([substitution[x] for x in D], r)
        assert cm == substitution[c] and sm == [substitution[x] for x in s]
    header = BOOK[:16]
    texts = ["", "A", " ", "This is a known key.", "T\u00e4m\u00e4 on tunnettu avain.",
             "Suomi, \u00c5\u00c4\u00d6 ja \u00e5\u00e4\u00f6!", BOOK]
    for text in texts:
        wire, end = encode(text, D)
        got = decode(wire, D)
        assert not got["halted"] and "".join(got["tokens"]) == text and got["final_deck"] == end
        assert encode(text, D) == encode(text, D)
        full = header + text
        wire, end = encode(full, D)
        got = decode(wire, D)
        assert "".join(got["tokens"]) == full
        hw, carry = encode(header, D)
        assert hw == wire[:16] and carry == got["after_header16"]
        bw, bend = encode(text, carry)
        assert bw == wire[16:] and bend == end
        bg = decode(wire[16:], carry)
        assert "".join(bg["tokens"]) == text and bg["final_deck"] == end
        mapped_wire, _ = encode(full, [substitution[x] for x in D])
        assert mapped_wire == [substitution[x] for x in wire]
        assert all(a != b for a, b in zip(wire, wire[1:]))
    empty = decode([], D)
    assert empty["tokens"] == [] and not empty["halted"] and empty["final_deck"] == D
    assert decode(encode(" ", D)[0], D)["tokens"] == [" "]
    bad = decode([D[0], D[1], D[2]], D)
    assert bad["statuses"] == ["INVALID_HALT", "STATE_UNKNOWN", "STATE_UNKNOWN"]
    assert bad["ranks"] == [0, None, None] and bad["after_header16"] is None
    c, _ = update(D, 5)
    bad_after = decode([c, c, D[2]], D)
    assert bad_after["statuses"] == ["VALID", "INVALID_HALT", "STATE_UNKNOWN"]
    assert bad_after["first_invalid_zero_based"] == 1
    prefix_wire, _ = encode(header, D)
    one_wire, _ = encode(header + "Hello", D)
    two_wire, _ = encode(header + "Suomi", D)
    assert one_wire[:16] == two_wire[:16] == prefix_wire
    assert decode(one_wire, D)["after_header16"] == decode(two_wire, D)["after_header16"]
    return {"status": "PASS_BEFORE_EYE", "update_inverse_oracle_cases": cases,
            "short_final_packet_ranks": short_ranks, "rank82_single_packet": True,
            "wrong_second_forward_reversal_negative_rank": 3, "SPACE_ABA_return_cases": space_returns,
            "all83_labels_reachable_in_at_most2_actions": True, "arbitrary_label_substitution_cases": 82,
            "known_literal_full_roundtrips": len(texts), "known_header16_carried_body_roundtrips": len(texts),
            "empty_singleton_reset_shared_prefix_invalid_halt": True,
            "limits": "Known supplied-key controls, not recovery or fresh prediction; no flatness/mod101 claim"}


def recipe():
    return {"rule_id": RULE_ID, "key": "K0002 KOLMISILM\u00c4 only", "D": "Pinned numeric_mixed83 keyword alphabet",
            "rank_book": BOOK, "rank_book_count": 82, "SPACE_rank": 82,
            "update": "Emit r1..82, swap0/r; reverse order of equal-width-r tail packets, internal order/short final packet preserved, hold fixed",
            "inverse": "Split transformed tail by reversed ORIGINAL packet lengths, reverse packets, undo swap0/r",
            "invalid": "Rank0 INVALID_HALT, no update; all remaining slots STATE_UNKNOWN, no reset/drop",
            "frame": "Full forward, c0 decoded, shared initial deck reset per message; header16 decoded/updated; suffix16 body carries state",
            "adaptive_choice": "SPACE82 selected from known ABA; previous held card ends82, so A-B-A return is SPACE",
            "capacity": "LUMIKKI historical initial hold precludes strict-halt full protocol,0 executions; K0002 all9 initial valid",
            "success": "Sustained coherent FI/EN plus ordinary from-text reencryption; printable validity/chance fragments not SIGNAL",
            "scope": "One invented supplied-key rule, no Noita/historical authorship, family exclusion, scoring/null/p-value/fit or holdout"}


def prepare(root, out):
    assert not (out / "INPUTS.json").exists(), "Fresh owned output required"
    out.mkdir(parents=True, exist_ok=True)
    gen = out / "generated"
    gen.mkdir(exist_ok=True)
    source = Path(__file__).read_bytes()
    assert source.endswith(b"\n") and not source.endswith(b"\n\n") and b"\r" not in source
    ns, fragment, ast_sha = guarded_helpers(root)
    packet = (root / PACKET_PATH).read_bytes()
    assert len(packet) == 765762 and sha(packet) == PACKET_SHA
    first8 = json.loads(packet)["keys"][:8]
    assert [k["id"] for k in first8] == ["K%04d" % i for i in range(1, 9)]
    k = first8[1]
    assert k["id"] == "K0002" and ns["normalize"](k["literal"]) == k["normalized"] == KEYWORD
    D = ns["alphabet"](KEYWORD, "numeric_mixed")
    assert ns["invert"](D)[D[0]] == 0
    prior_bytes = (root / PRIOR_RESULT).read_bytes()
    assert sha(prior_bytes) == PRIOR_RESULT_SHA
    prior = json.loads(prior_bytes)
    assert prior["per_key"]["K0001"]["counts"]["UNKNOWN_full"] == 1
    assert prior["per_key"]["K0002"]["counts"]["UNKNOWN_full"] == 0
    prior_source = (root / PRIOR_SCRIPT).read_bytes()
    assert sha(lf(prior_source)) == PRIOR_SCRIPT_LF_SHA
    prior_tree = ast.parse(prior_source.decode("utf-8-sig"))
    comparison_names = ["state", "step", "decode"]
    comparison = [next(n for n in prior_tree.body if isinstance(n, ast.FunctionDef) and n.name == name) for name in comparison_names]
    comparison_ast_sha = sha(ast.dump(ast.Module(body=comparison, type_ignores=[]), include_attributes=False).encode("utf-8"))
    config = {"key_id": k["id"], "literal": k["literal"], "normalized": KEYWORD,
              "initial_D": D, "rank_book": BOOK, "rule": recipe(), "independent_supplied_keys": 1,
              "derived_tuple_sha256": sha(json.dumps([D, BOOK, RULE_ID], ensure_ascii=True, separators=(",", ":")).encode("utf-8")),
              "capacity_only_precluded": {"K0001": {"normalized": first8[0]["normalized"], "new_executions": 0,
                  "reason": "Known initial held-card event precludes strict-halt full protocol; no new text experiment"}}}
    fixtures = synthetic_controls(D)
    (gen / "EXECUTED_SOURCE.py").write_bytes(source)
    (gen / "KEYWORD_HELPER_DEFINITIONS.py").write_text(fragment, encoding="utf-8", newline="\n")
    dump(gen / "CONFIG.json", config)
    dump(gen / "FIXTURES.json", fixtures)
    inputs = {"schema": "tier1_equal_packet_hold_deck_inputs_v1", "date": DATE,
              "stage": "PREPARED_BEFORE_EYE", "root": str(root), "output": str(out),
              "owned_paths": ["scripts/tier1_equal_packet_hold_deck.py", "results/tier1_equal_packet_hold_deck_20261011/**"],
              "allowlist": DOC_PATHS + [PRIOR_RESULT, PRIOR_SCRIPT, HELPER_PATH, PACKET_PATH, EYE_PATH],
              "source_pins_before_Eye": [pin(root / p, p) for p in DOC_PATHS + [PRIOR_RESULT, PRIOR_SCRIPT, HELPER_PATH, PACKET_PATH]],
              "Eye_access": "NOT_ACCESSED_BY_PREPARE; only after synthetic controls/source snapshot",
              "selected_helper_definitions": ["normalize", "alphabet", "invert"], "helper_AST_sha256": ast_sha,
              "prior_source_comparison_only_definitions": comparison_names, "prior_comparison_AST_sha256": comparison_ast_sha,
              "execution_source_before_Eye": pin(Path(__file__), "scripts/tier1_equal_packet_hold_deck.py"),
              "recipe": recipe(), "duplicate_preflight": {
                  "exact_rule": "No completed exact equal-width-tail hold/swap trial in named ledger/map before this queued proposal",
                  "prior_prefix_flip": "Prior reverses prefix0..r; new swaps hold then equal-width tail packets. Same c0/header16 reset, different update and strict halt",
                  "map_recursive_packet_patterns": "Historical increasing p+1,p+2,... packets over full deck differ from equal widths r over tail after hold swap; no old solver rerun",
                  "map_prefix_right": "Historical prefix reversal plus right rotation differs"},
              "preaccess_choices": "Only K0002; LUMIKKI capacity-only0 execution; SPACE82 adaptive to known ABA, not independent prediction",
              "privacy": "No private fixture/raw/scratch/truth/broad search/oldCLI/game/native/downloaded-source or transitive inputs",
              "all9_prior_exposure": "All9 previously exposed; no blinding/fresh-message claim",
              "dependencies": "Python3 standard library; selected own-project pure AST only, no project imports"}
    dump(out / "INPUTS.json", inputs)
    print(json.dumps({"stage": "PREPARED_BEFORE_EYE", "source_pin": inputs["execution_source_before_Eye"],
                      "fixtures": fixtures, "independent_keys": 1, "derived_models": 1,
                      "K0001_capacity_new_executions": 0}, ensure_ascii=False))


def run(root, out):
    gen = out / "generated"
    assert not (gen / "TRANSCRIPTS.json").exists(), "No experimental rerun"
    inputs = load(out / "INPUTS.json")
    snapshot = (gen / "EXECUTED_SOURCE.py").read_bytes()
    assert Path(__file__).read_bytes() == snapshot
    assert sha(snapshot) == inputs["execution_source_before_Eye"]["sha256"]
    assert load(gen / "FIXTURES.json")["status"] == "PASS_BEFORE_EYE"
    config = load(gen / "CONFIG.json")
    ns, fragment, ast_sha = guarded_helpers(root)
    assert ast_sha == inputs["helper_AST_sha256"]
    assert fragment.encode("utf-8") == (gen / "KEYWORD_HELPER_DEFINITIONS.py").read_bytes()
    assert sha((root / PACKET_PATH).read_bytes()) == PACKET_SHA
    Eye = (root / EYE_PATH).read_bytes()
    assert len(Eye) == 834847 and sha(Eye) == EYE_SHA
    messages = json.loads(Eye)["messages"]
    assert list(messages) == MESSAGE_IDS
    D = config["initial_D"]
    assert all(messages[m]["values"][0] != D[0] for m in MESSAGE_IDS), "Initial eligibility mismatch: STOP"
    # Source-capacity initial-card check only; NEVER decode K0001 here.
    lum = ns["alphabet"]("LUMIKKI", "numeric_mixed")
    lum_initial_held = [{"message": m, "position_zero_based": 0, "label": messages[m]["values"][0], "initial_rank": 0}
                        for m in MESSAGE_IDS if messages[m]["values"][0] == lum[0]]
    assert lum_initial_held, "Historical capacity statement mismatch"
    frames = []
    for message in MESSAGE_IDS:
        wire = messages[message]["values"]
        assert all(isinstance(c, int) and 0 <= c < 83 for c in wire)
        assert all(a != b for a, b in zip(wire, wire[1:]))
        got = decode(wire, D)
        valid = not got["halted"]
        full_text = "".join(got["tokens"]) if valid else None
        prefix_len = next((i for i, status in enumerate(got["statuses"]) if status != "VALID"), len(wire))
        prefix_text = "".join(got["tokens"][:prefix_len])
        assert encode(prefix_text, D)[0] == wire[:prefix_len]
        ordinary_full = ordinary_body = wire_full = wire_body = inverse_full = False
        if valid:
            assert encode(full_text, D)[0] == wire
            ordinary_full = True
            header_wire, carried = encode(full_text[:16], D)
            assert header_wire == wire[:16] and carried == got["after_header16"]
            body_wire, body_end = encode(full_text[16:], carried)
            assert body_wire == wire[16:] and body_end == got["final_deck"]
            ordinary_body = True
            td, rank_wire = D[:], []
            for r in got["ranks"]:
                emitted, td = update(td, r)
                rank_wire.append(emitted)
            assert rank_wire == wire and td == got["final_deck"]
            wire_full = True
            td, rank_body_wire = carried[:], []
            for r in got["ranks"][16:]:
                emitted, td = update(td, r)
                rank_body_wire.append(emitted)
            assert rank_body_wire == wire[16:] and td == got["final_deck"]
            wire_body = True
            back = got["final_deck"][:]
            for r in reversed(got["ranks"]):
                back = inverse_update(back, r)
            assert back == D
            inverse_full = True
        frames.append({"message": message, "length": len(wire), "header_length": min(16, len(wire)),
            "body_length": max(0, len(wire) - 16), "full": display(got["tokens"], got["statuses"]),
            "header16": display(got["tokens"][:16], got["statuses"][:16]),
            "body": display(got["tokens"][16:], got["statuses"][16:]),
            "tokens": got["tokens"], "statuses": got["statuses"], "ranks": got["ranks"],
            "first_invalid_zero_based": got["first_invalid_zero_based"], "ordinary_valid_full": valid,
            "ordinary_from_text_full_reencrypt": ordinary_full, "ordinary_from_text_carried_body_reencrypt": ordinary_body,
            "numeric_rank_wire_full_replay": wire_full, "numeric_rank_wire_carried_body_replay": wire_body,
            "inverse_state_full_restores_initial_D": inverse_full, "valid_prefix_length": prefix_len,
            "ordinary_valid_prefix_only_reencrypt": True,
            "after_header16_sha256": sha(bytes(got["after_header16"])) if got["after_header16"] is not None else None,
            "final_deck_sha256": sha(bytes(got["final_deck"])) if got["final_deck"] is not None else None})
    totals = {"new_executed_family_literal_pairs": 1, "rules": 1, "messages": len(frames),
              "full_slots": sum(f["length"] for f in frames), "header_slots": sum(f["header_length"] for f in frames),
              "body_slots": sum(f["body_length"] for f in frames),
              "INVALID_HALT_slots": sum(f["statuses"].count("INVALID_HALT") for f in frames),
              "STATE_UNKNOWN_slots": sum(f["statuses"].count("STATE_UNKNOWN") for f in frames),
              "UNKNOWN_full": sum(s != "VALID" for f in frames for s in f["statuses"]),
              "UNKNOWN_header": sum(s != "VALID" for f in frames for s in f["statuses"][:16]),
              "UNKNOWN_body": sum(s != "VALID" for f in frames for s in f["statuses"][16:]),
              "ordinary_full_reencryptions": sum(f["ordinary_from_text_full_reencrypt"] for f in frames),
              "ordinary_carried_body_reencryptions": sum(f["ordinary_from_text_carried_body_reencrypt"] for f in frames),
              "numeric_rank_wire_full_replays": sum(f["numeric_rank_wire_full_replay"] for f in frames),
              "numeric_rank_wire_carried_body_replays": sum(f["numeric_rank_wire_carried_body_replay"] for f in frames),
              "inverse_state_full_restorations": sum(f["inverse_state_full_restores_initial_D"] for f in frames)}
    transcripts = {"schema": "equal_packet_hold_deck_transcripts_v1", "key_id": "K0002", "normalized": KEYWORD,
                   "rule_id": RULE_ID, "frames": frames, "counts": totals,
                   "capacity_only_unexecuted_K0001_initial_witness": lum_initial_held}
    dump(gen / "TRANSCRIPTS.json", transcripts)
    inputs["stage"] = "ONE_RUN_COMPLETED"
    inputs["Eye_access"] = "Only after PASS_BEFORE_EYE/source guard; K0002 only decoded; K0001 initial capacity check not a decoder execution"
    inputs["Eye_pin"] = pin(root / EYE_PATH, EYE_PATH)
    inputs["execution_source_unchanged_during_Eye"] = True
    dump(out / "INPUTS.json", inputs)
    dump(gen / "INSPECTION.json", {"schema": "equal_packet_hold_deck_inspection_v1", "key_id": "K0002",
          "read_ids": [], "coherent_ids": [], "assessment": "Computed, not yet manually read",
          "transcript_pin": pin(gen / "TRANSCRIPTS.json", "generated/TRANSCRIPTS.json")})
    dump(out / "RESULT.json", {"schema": "tier1_equal_packet_hold_deck_result_v1", "date": DATE,
                              "status": "UNCLEAR_COMPUTED_NOT_YET_READ", "counts": totals})
    print(json.dumps({"stage": "ONE_RUN_COMPLETED", "counts": totals,
                      "K0001_capacity_only": lum_initial_held}, ensure_ascii=False))


def read_outputs(out, ids):
    frames = {f["message"]: f for f in load(out / "generated/TRANSCRIPTS.json")["frames"]}
    assert set(ids) <= set(frames)
    for message in ids:
        f = frames[message]
        print("\nK0002 / " + message + " / FULL=" + str(f["length"]) + " / HEADER16=" + str(f["header_length"]) + " / BODY=" + str(f["body_length"]))
        print("FULL " + json.dumps(f["full"], ensure_ascii=False))
        print("HEADER16 " + json.dumps(f["header16"], ensure_ascii=False))
        print("BODY " + json.dumps(f["body"], ensure_ascii=False))
        print("INVALID_ZERO_BASED " + json.dumps(f["first_invalid_zero_based"]))


def mark_outputs(out, ids, assessment, coherent):
    path = out / "generated/INSPECTION.json"
    inspection = load(path)
    assert pin(out / "generated/TRANSCRIPTS.json", "generated/TRANSCRIPTS.json") == inspection["transcript_pin"]
    assert ids and set(ids) <= set(MESSAGE_IDS) and assessment
    inspection["read_ids"] = [m for m in MESSAGE_IDS if m in set(inspection["read_ids"]) | set(ids)]
    if coherent:
        inspection["coherent_ids"] = [m for m in MESSAGE_IDS if m in set(inspection["coherent_ids"]) | set(ids)]
    inspection["assessment"] = assessment
    inspection["manual_read_scope"] = "Marked FULL/header16/carried BODY strings reached context and were read verbatim; no score/word scan substitute"
    dump(path, inspection)
    print(json.dumps({"marked_read": inspection["read_ids"], "coherent": inspection["coherent_ids"]}))


def commands():
    prefix = "python scripts/tier1_equal_packet_hold_deck.py --root . --out results/tier1_equal_packet_hold_deck_20261011"
    return [prefix + " --stage prepare", prefix + " --stage run",
            prefix + " --stage read --ids " + " ".join(MESSAGE_IDS),
            prefix + ' --stage mark --ids ' + " ".join(MESSAGE_IDS) +
                ' --assessment "All9 full/header16/carried-body outputs read; no sustained coherent Finnish or English."',
            prefix + " --stage finalize"]


def finalize(out):
    gen = out / "generated"
    inputs = load(out / "INPUTS.json")
    assert Path(__file__).read_bytes() == (gen / "EXECUTED_SOURCE.py").read_bytes()
    assert sha(Path(__file__).read_bytes()) == inputs["execution_source_before_Eye"]["sha256"]
    transcript = load(gen / "TRANSCRIPTS.json")
    inspection = load(gen / "INSPECTION.json")
    assert inspection["transcript_pin"] == pin(gen / "TRANSCRIPTS.json", "generated/TRANSCRIPTS.json")
    assert inspection["read_ids"] == MESSAGE_IDS, "Capped unread outputs remain UNCLEAR"
    status = "SIGNAL_COHERENT_TEXT" if inspection["coherent_ids"] else "NOTHING"
    counts = transcript["counts"] | {"manually_read_full": 9, "manually_read_header16": 9,
        "manually_read_carried_body": 9, "coherent_passages": len(inspection["coherent_ids"]),
        "unread_original_messages": 0, "capacity_only_precluded_keys": 1,
        "capacity_only_new_executions": 0, "derived_aliases": 0}
    manifest = [pin(gen / n, "generated/" + n) for n in GENERATED_NAMES]
    line = ("1 new K0002 pair/1 rule;9 FULL/header16/BODY read;coherent=" + str(counts["coherent_passages"]) +
            ";UNKNOWN=" + str(counts["UNKNOWN_full"]) + ";ordinary full/body=" +
            str(counts["ordinary_full_reencryptions"]) + "/" + str(counts["ordinary_carried_body_reencryptions"]) +
            ";LUMIKKI precluded0 executions")
    result = {"schema": "tier1_equal_packet_hold_deck_result_v1", "date": DATE, "status": status,
              "numerical_line": line, "method": recipe(), "counts": counts, "controls": load(gen / "FIXTURES.json"),
              "inspection": inspection,
              "per_message_counts": [{k: f[k] for k in ["message", "length", "header_length", "body_length",
                  "first_invalid_zero_based", "ordinary_valid_full", "ordinary_from_text_full_reencrypt",
                  "ordinary_from_text_carried_body_reencrypt", "numeric_rank_wire_full_replay",
                  "numeric_rank_wire_carried_body_replay", "inverse_state_full_restores_initial_D"]}
                  for f in transcript["frames"]],
              "capacity_only": {"K0001_LUMIKKI": {"status": "PRECLUDED_INITIAL_HELD_CARD_STRICT_HALT_PROTOCOL",
                  "new_executions": 0, "historical_reference": PRIOR_RESULT,
                  "actual_initial_source_witness_after_controls": transcript["capacity_only_unexecuted_K0001_initial_witness"],
                  "limit": "No LUMIKKI full decoder/text inference; only this strict-halt full reset protocol"}},
              "duplicate_preflight": inputs["duplicate_preflight"],
              "source_pins": inputs["source_pins_before_Eye"] + [inputs["Eye_pin"]],
              "execution_source_before_Eye": inputs["execution_source_before_Eye"],
              "post_Eye_source_edits": [],
              "limits": ["SPACE82/K0002 adaptive to known ABA/initial-hold facts, no independent prediction",
                         "All9 exposed; one invented rule/key, no family exclusion/historical or Noita claim/flatness/mod101/recovery benchmark",
                         "No scorer/null/p-value/optimization/review/freeze/map/source fetch",
                         "All-valid82 and chance fragments not SIGNAL; ordinary text proofs separate from numerical rank replay",
                         "Strict halt keeps unsupported slot/unavailable remainder without transition guesses"],
              "generated_manifest": manifest, "regenerate": commands(), "dependencies": "Python3 standard library"}
    dump(out / "RESULT.json", result)
    row = ("| equal-width packet hold deck | K0002 | " + KEYWORD + " | 1 | 1 | 9/9 | " +
           str(counts["UNKNOWN_full"]) + " | " + status + " | All9 full/header16/body read; ordinary full/body " +
           str(counts["ordinary_full_reencryptions"]) + "/" + str(counts["ordinary_carried_body_reencryptions"]) + " |")
    precluded = "| equal-width packet hold deck | K0001 | LUMIKKI | 1 candidate only | 0 | 0 | initial hold | PRECLUDED_CAPACITY_ONLY | Strict-halt full protocol;0 execution/no text inference |"
    textfile(out / "KEY_TRIAL_ROWS.md",
        "# Equal-width packet hold-deck rows\n\nHypothesis: one literal keyword yields sustained readable Finnish/English under this rule. Test: ordinary reencryption and verbatim reading. Numerical line: " + line +
        "\n\n| Family | ID | Normalized key | Independent keys | New rules | Read messages | UNKNOWN | Status | Scope |\n|---|---|---|---:|---:|---:|---:|---|---|\n" +
        row + "\n" + precluded + "\n\nLUMIKKI contributes zero trials, not negative text evidence. SPACE82 is adaptive to known ABA. All9 previously exposed; no p-value/family exclusion.")
    textfile(out / "SCOPE_REGEN.md",
        "# Scope and portable regeneration\n\nOne K0002 " + KEYWORD + " rule, numeric_mixed83 initial deck. Fixed book is A-Z, a-z, 0-9, uppercase/lowercase Finnish extra letters, thirteen declared punctuation symbols, then SPACE.82 distinct characters. SPACE82 was deliberately selected from known ABA.\n\n"
        "Emit nonhold r, swap0/r, reverse ORDER of equal-width-r tail packets, preserving internal order and short last packet. Inverse splits the transformed tail by reversed ORIGINAL packet lengths, reverses packets, undoes swap. A second width-r forward reversal is not generally inverse. Emitted card becomes hold0, previous held ends82, so A-B-A return is SPACE.\n\n"
        "c0 decoded. Reset per original message;16 header events carry into suffix16 BODY. Rank0 INVALID_HALT, remainder STATE_UNKNOWN. LUMIKKI historical initial hold precludes this strict-halt full protocol;0 executions. K0002 all9 initial cards eligible. No alternate rule/key.\n\n"
        "Known supplied-key controls precede Eye access; INPUTS pins execution source/helper AST/snapshot. Source unchanged after Eye. Every FULL/header16/BODY string read verbatim. Ordinary from-text full/carried-body checks separate from numerical rank replay. Negative applies only to this exact key/rule, no historic/Noita attribution or statistics.\n\n"
        "Run from an integrated checkout, fresh output directory:\n\n" + "\n".join("    " + c for c in commands()) +
        "\n\nFor isolated regeneration use --root C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle and --out C:/Users/Vycto/.codex/worktrees/tier1-geometry-oct10/NoitaEyePuzzle/results/tier1_equal_packet_hold_deck_20261011. Manual mark only after actual reading. Python3 standard library, selected pure project AST only, no old CLI/main/transitive reads. Ignored generated artifacts size/SHA in RESULT.generated_manifest. LF pins preserve any BOM; this executed script has rawLF/ASCII and exactly one final LF.")
    print(json.dumps({"stage": "FINALIZED_EDITING_STOPPED", "status": status, "counts": counts,
        "compact_pins": [pin(out / p, p) for p in ["INPUTS.json", "RESULT.json", "KEY_TRIAL_ROWS.md", "SCOPE_REGEN.md"]],
        "source_pin": pin(Path(__file__), "scripts/tier1_equal_packet_hold_deck.py"),
        "generated_manifest": manifest}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--stage", choices=["prepare", "run", "read", "mark", "finalize"], required=True)
    parser.add_argument("--ids", nargs="+")
    parser.add_argument("--assessment", default="")
    parser.add_argument("--coherent", action="store_true")
    args = parser.parse_args()
    root, out = args.root.resolve(), args.out.resolve()
    if args.stage == "prepare":
        prepare(root, out)
    elif args.stage == "run":
        run(root, out)
    elif args.stage == "read":
        read_outputs(out, args.ids or MESSAGE_IDS)
    elif args.stage == "mark":
        mark_outputs(out, args.ids or [], args.assessment, args.coherent)
    else:
        finalize(out)


if __name__ == "__main__":
    main()
