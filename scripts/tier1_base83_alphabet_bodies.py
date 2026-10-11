#!/usr/bin/env python3
"""Register one complete published Base83 order and read conditional CAK bodies.
No imported historical code, no recovered actual primer/header or full-key claim.
"""
import argparse
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import re
import sys

SCRIPT = "scripts/tier1_base83_alphabet_bodies.py"
OUTDIR = "results/tier1_base83_alphabet_bodies_20261011"
P = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz#$%*+,-.:;=?@[]^_{|}~"
URL = "https://github.com/woltapp/blurhash/blob/master/TypeScript/src/base83.ts"
REG = "results/plaintext_alphabets_20261011/ALPHABETS.json"
SOC = "results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json"
KOC = "results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json"
EYE = "data/derived/messages.json"
PINS = {REG: "1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0",
        SOC: "ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298",
        KOC: "2f71b698ca92f38da6f5b78d8241a3a7b5331dce160fd9ee6fd23a994a70ab34",
        EYE: "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"}
INPUTS = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "notes/PLAINTEXT_ALPHABETS.md",
          "notes/CRIB_ATTACK_PLAN.md", "data/research-map.json", REG, SOC, KOC,
          "scripts/tier1_ciphertext_autokey_bodies.py",
          "results/tier1_ciphertext_autokey_bodies_20261011/RESULT.json")
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
ALIASES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
FRAME = {"direction": "canonical forward", "coordinates": "identity labels0..82", "c0": "ignored metadata",
         "c1": "text event0", "header": "c1..c15=text events0..14; unknown plaintext",
         "body": "c16..end=text events15..end; carry observed preceding ciphertext without reset",
         "lag": "L1..10 only", "message_reset": "same hypothetical complete primer reset, never derived in actual bodies",
         "ending": "ordinary one-for-one substitution; no padding, dropping, invalid positions or singleton patch"}
LIMITS = ["P83-030 is the complete source-specified BlurHash encoding digit alphabet; no claim Noita used it or of pre2020 publication.",
          "Source URL/order/read-date transcribed from root's verified primary reading; no new network/source fetch or code execution.",
          "SPACE and ÅÄÖåäö are absent; no separator insertion, accent folding, URL encoding or crib repairs.",
          "Globally fixed additional catalog candidate; original29 registry and historical counts immutable.",
          "Same identity ciphertext-autokey family as prior bodies: p[t]=(y[t]-y[t-L]) mod83 for t>=15, y=c[1:].",
          "All body values are ordinary; unknown primer/header means no complete actual key, fulltext or ordinary full-message re-encryption.",
          "Contextual body re-encryption starts from the actual observed precedingL header ciphertexts, then uses generated ciphertext and decoded literal body text.",
          "No universal no-repeat,isomorph,flatness or mod101 explanation; coherent uncribbed text is required for SIGNAL.",
          "10 fixed conditional interpretations,90 body displays; not90 recovered messages or independent hypotheses.",
          "Allnine historically exposed; controls before this run establish implementation checks, not blinding.",
          "No old-code import/execution, private fixture, broad search, run_all, fitted solver, null, scorer, pvalue, reviewer, freeze, map entry or new supplied words."]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def pin(path):
    b = path.read_bytes()
    return {"bytes": len(b), "sha256": sha(b)}


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def full_encode(plain, primer):
    L = len(primer)
    y = []
    for t, p in enumerate(plain):
        y.append((p + (primer[t] if t < L else y[t - L])) % 83)
    return y


def fifo_encode(plain, primer):
    q = deque(primer)
    y = []
    for p in plain:
        c = (p + q.popleft()) % 83
        y.append(c)
        q.append(c)
    return y


def full_decode(y, primer):
    L = len(primer)
    return [(c - (primer[t] if t < L else y[t - L])) % 83 for t, c in enumerate(y)]


def body_decode(c, L):
    y = c[1:]
    return [(y[t] - y[t - L]) % 83 for t in range(15, len(y))]


def body_oracle(c, L):
    return [(c[j] + 83 - c[j - L]) % 83 for j in range(16, len(c))]


def context_encode(body, header, L):
    assert len(header) == 15
    y = list(header)
    for i, p in enumerate(body):
        y.append((p + y[15 + i - L]) % 83)
    return y[15:]


def context_fifo(body, header, L):
    return fifo_encode(body, header[-L:])


def controls():
    rows = []
    boundary_count = 0
    for number, L in enumerate((1, 3, 7, 10), 1):
        text = "KnownPrefix%d:" % number + "".join(P[(37 * i + 7 * number) % 83] for i in range(83)) + "End%d." % number
        primer = [(17 * number + 23 * j) % 83 for j in range(L)]
        plain = [P.index(ch) for ch in text]
        y = full_encode(plain, primer)
        assert y == fifo_encode(plain, primer) and full_decode(y, primer) == plain
        c = [47] + y
        got = body_decode(c, L)
        assert got == body_oracle(c, L) == plain[15:]
        actual_text = "".join(P[p] for p in got)
        assert actual_text == text[15:]
        parsed = [P.index(ch) for ch in actual_text]
        assert context_encode(parsed, y[:15], L) == context_fifo(parsed, y[:15], L) == y[15:]
        assert full_encode(parsed, primer) != y[15:]  # Reset would change the rule.
        alternative = [(p + 1) % 83 for p in primer]
        assert full_decode(y, alternative)[:L] != plain[:L]
        assert full_decode(y, alternative)[15:] == got
        assert body_decode([0] + y, L) == body_decode([82] + y, L) == got
        for n in (0, 1, 2, 10, 14, 15, 16, 17, 23, 24, 83, len(text)):
            cut = plain[:n]
            encoded = full_encode(cut, primer)
            assert encoded == fifo_encode(cut, primer) and full_decode(encoded, primer) == cut
            assert body_decode([0] + encoded, L) == body_oracle([0] + encoded, L) == cut[15:]
            if n >= 15:
                assert context_encode(cut[15:], encoded[:15], L) == encoded[15:]
            boundary_count += 1
        for rank in range(83):
            body = [rank]
            assert context_encode(body, y[:15], L) == context_fifo(body, y[:15], L)
            observed = [12] + y[:15] + context_encode(body, y[:15], L)
            assert body_decode(observed, L) == body
        assert context_encode([], y[:15], L) == []
        assert [body_decode(c, L) for _ in range(9)] == [got] * 9
        rows.append({"id": "FRESH-%02d" % number, "L": L, "synthetic_primer": primer,
                     "known_fulltext": text, "full_ciphertext_y": y, "known_body": actual_text,
                     "exact_known_fulltext_inverse": True, "exact_body_inverse": True,
                     "ordinary_context_from_literal_body_reencoding": True,
                     "independent_cumulative_FIFO_and_index_oracles": True,
                     "all83_ranks": True, "wrong_primer_changes_header_only": True,
                     "body_reset_rejected": True})
    return {"status": "PASS_BEFORE_CANONICAL", "fresh_known_prefix_fulltext_controls": 4,
            "lags": [1, 3, 7, 10], "controls": rows, "all83_context_rank_cases": 332,
            "boundary_cases": boundary_count, "actual_key_recovery_controls": "Not applicable: actual body decoder needs no primer",
            "seeds": "No PRNG; fixed deterministic formulas and explicit known prefix", "canonical_access": False}


def membership(raw):
    hypotheses = []
    for family, name in (("SOC", SOC), ("KOC", KOC)):
        records = json.loads(raw[name])["cribs"]
        assert len(records) == (38 if family == "SOC" else 288)
        for r in records:
            assert len(r["text"]) == r["length_codepoints"]
            groups = [r["group"]] if family == "KOC" else ["G24", "G20"]
            for group in groups:
                hypotheses.append({"id": r["id"], "family": family, "group": group, "text": r["text"],
                    "source_instance_ids": r.get("source_instance_ids", []), "case_aliases": r.get("case_aliases", [])})
    table = raw["notes/CRIB_ATTACK_PLAN.md"].decode("utf-8")
    matches = re.findall(r"^\| (G0[1-8]) \| [^|]* \| (.*?) \| (\d+) \| GENERATED GUESS \|\s*$", table, re.M)
    assert len(matches) == 8
    for cid, text, length in matches:
        assert len(text) == int(length)
        for group in ("G24", "G20"):
            hypotheses.append({"id": cid, "family": "GEN", "group": group, "text": text,
                               "source_instance_ids": [], "case_aliases": [], "origin": "Existing unchanged generated guess"})
    assert len(hypotheses) == 380
    totals = Counter()
    family = {f: Counter() for f in ("SOC", "GEN", "KOC")}
    for row in hypotheses:
        row["length_codepoints"] = len(row["text"])
        row["capacity"] = 24 if row["group"] == "G24" else 20
        row["missing_positions"] = [{"index": i, "character": ch, "codepoint": "U+%04X" % ord(ch)}
                                    for i, ch in enumerate(row["text"]) if ch not in P]
        row["membership_supported"] = not row["missing_positions"]
        row["capacity_supported"] = len(row["text"]) <= row["capacity"]
        row["eligible"] = row["membership_supported"] and row["capacity_supported"]
        for counts in (totals, family[row["family"]]):
            counts["hypotheses"] += 1
            counts["membership_supported"] += int(row["membership_supported"])
            counts["membership_unsupported"] += int(not row["membership_supported"])
            counts["capacity_unsupported"] += int(not row["capacity_supported"])
            counts["eligible"] += int(row["eligible"])
    return {"schema": "unchanged_crib_membership_only_v1", "cipher_calculations": 0,
            "repairs": 0, "counts": dict(totals), "family_counts": {f: dict(c) for f, c in family.items()}, "rows": hypotheses}


def manifest(out):
    files = [{"path": p.relative_to(out).as_posix(), **pin(p)}
             for p in sorted((out / "generated").rglob("*")) if p.is_file()]
    save(out / "MANIFEST.json", {"schema": "raw_sha256_size_manifest_v1", "artifacts": files,
                                "dependencies": "Python3.11+ standard library", "seeds": "None"})


def prepare(root, work, out):
    assert not (out / "INPUTS.json").exists()
    assert len(P) == len(set(P)) == 83 and all(33 <= ord(ch) <= 126 for ch in P)
    assert P.count("|") == 1 and "\\u007c" not in P
    raw = {name: (root / name).read_bytes() for name in INPUTS}
    for name in (REG, SOC, KOC):
        assert sha(raw[name]) == PINS[name]
    registry = json.loads(raw[REG])
    assert len(registry["alphabets"]) == 29
    exact = [a["id"] for a in registry["alphabets"] if a["characters"] == P]
    same_set = [a["id"] for a in registry["alphabets"] if set(a["characters"]) == set(P)]
    assert not exact, "Exact old order alias: stop without a new body run"
    checked = controls()
    covered = membership(raw)
    alphabet = {"id": "P83-030", "characters": P, "codepoints": ["U+%04X" % ord(ch) for ch in P],
                "size": 83, "membership_id": "M_BASE83_BLURHASH_COMPLETE", "ordering": "published_digitCharacters_order",
                "definition": "Complete Wolt BlurHash TypeScript Base83 digitCharacters, without padding/truncation/reordering",
                "family": "independently_published_encoding_alphabet", "UTF8_sha256": sha(P.encode("utf-8")),
                "space_present": False, "source_url": URL, "primary_read_date": "2026-10-11",
                "source_access": "Root verified primary source and supplied complete literal order; this script does not fetch/import/execute source",
                "metadata": {"Noita_use": "UNKNOWN", "cipher_author_use": "UNKNOWN", "pre2020_publication": "NOT_CLAIMED"},
                "caveats": LIMITS[:4], "absent_characters": " ÅÄÖåäö"}
    out.mkdir(parents=True, exist_ok=True)
    gen = out / "generated"
    gen.mkdir(exist_ok=True)
    source = (work / SCRIPT).read_bytes()
    (gen / "EXECUTED_SOURCE.py").write_bytes(source)
    pins = []
    for name, data in raw.items():
        p = gen / "inputs" / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        pins.append({"path": name, "snapshot": p.relative_to(out).as_posix(), "bytes": len(data), "sha256": sha(data)})
    save(out / "ALPHABETS.json", {"schema": "plaintext_alphabet_registry_addition_v1", "status": "COMPLETE_SOURCE_REGISTRATION",
                                  "date": "2026-10-11", "ordered_alphabet_count": 1, "alphabets": [alphabet],
                                  "original_registry_immutable": True, "exact_order_aliases": exact, "same_set_aliases": same_set})
    save(out / "MEMBERSHIP.json", covered)
    save(out / "CONTROLS.json", checked)
    save(out / "INPUTS.json", {"schema": "base83_body_preparation_v1", "source": {"path": SCRIPT, "bytes": len(source), "sha256": sha(source)},
            "named_inputs": pins, "canonical_expected": {"path": EYE, "sha256": PINS[EYE], "schema": "dict.messages[name]['values']",
            "names": NAMES, "aliases": ALIASES, "lengths": LENGTHS, "accessed_at_preparation": False},
            "controls": pin(out / "CONTROLS.json"), "alphabet": pin(out / "ALPHABETS.json"), "membership": pin(out / "MEMBERSHIP.json"),
            "frame": FRAME, "limits": LIMITS, "equation": "p[t]=P[(y[t]-y[t-L])%83],t>=15,L1..10,y=c[1:]",
            "source_schema_incidents": [], "input_root_at_preparation": str(root)})
    save(out / "RESULT.json", {"status": "READY_BEFORE_CANONICAL", "actual_runs": 0,
                               "source_registration": "COMPLETE", "author_use": "UNKNOWN", "cipher_SIGNAL": False})
    save(out / "READING.json", {"status": "NOT_COMPUTED", "read_output_ids": [], "read_bodies": 0, "unread_bodies": 0, "confirmations": []})
    (out / ".gitignore").write_text("generated/\n", encoding="utf-8", newline="\n")
    (out / "FRESH_REGEN.md").write_text(
        "Python3.11+ standard library, no PRNG, no source fetch or historical-code execution.\n\n"
        "```powershell\npython -X utf8 scripts/tier1_base83_alphabet_bodies.py prepare --input-root <EXACT_INPUT_REPOSITORY>\n"
        "python -X utf8 scripts/tier1_base83_alphabet_bodies.py run --input-root <EXACT_INPUT_REPOSITORY>\n"
        "python -X utf8 scripts/tier1_base83_alphabet_bodies.py show --start 1 --stop 4\n"
        "python -X utf8 scripts/tier1_base83_alphabet_bodies.py show --start 4 --stop 7\n"
        "python -X utf8 scripts/tier1_base83_alphabet_bodies.py show --start 7 --stop 11\n```\n\n"
        "Each shown lag emits all9 complete literal UTF8 bodies. After actually reading an untruncated batch, use mark with the same range and a literal --confirmation. "
        "Only then finalize. Computed unread flags in the original BODIES packet remain unchanged. Metadata/header/complete primer are never recovered. "
        "Registration and exact whole-crib membership checks precede canonical access; original29 registry is never edited.\n", encoding="utf-8", newline="\n")
    manifest(out)
    print(json.dumps({"milestone": "REGISTERED_CONTROLS_PASS_BEFORE_CANONICAL", "source": pin(work / SCRIPT),
                      "alphabet": pin(out / "ALPHABETS.json"), "exact_order_aliases": exact, "same_set_aliases": same_set,
                      "membership_counts": covered["counts"], "family_membership_counts": covered["family_counts"],
                      "controls": checked["status"]}, ensure_ascii=False))


def guard(work, out):
    i = load(out / "INPUTS.json")
    assert pin(work / SCRIPT) == {k: i["source"][k] for k in ("bytes", "sha256")}
    assert (work / SCRIPT).read_bytes() == (out / "generated/EXECUTED_SOURCE.py").read_bytes()
    return i


def run(root, work, out):
    i = guard(work, out)
    assert load(out / "RESULT.json")["actual_runs"] == 0
    for name in ("CONTROLS", "ALPHABETS", "MEMBERSHIP"):
        key = {"CONTROLS": "controls", "ALPHABETS": "alphabet", "MEMBERSHIP": "membership"}[name]
        assert pin(out / (name + ".json")) == i[key]
    assert load(out / "CONTROLS.json")["status"] == "PASS_BEFORE_CANONICAL"
    # Canonical values only; known wrapper and lengths specified before access.
    data = (root / EYE).read_bytes()
    assert sha(data) == PINS[EYE]
    records = json.loads(data)["messages"]
    assert list(records) == list(NAMES)
    messages = {}
    for name, mid, length in zip(NAMES, ALIASES, LENGTHS):
        c = records[name]["values"]
        assert type(c) is list and len(c) == length and all(type(x) is int and 0 <= x < 83 for x in c)
        messages[mid] = c
    (out / "generated/inputs" / EYE).parent.mkdir(parents=True, exist_ok=True)
    (out / "generated/inputs" / EYE).write_bytes(data)
    bodies = []
    chars = 0
    for L in range(1, 11):
        for mid in ALIASES:
            c = messages[mid]
            residues = body_decode(c, L)
            assert residues == body_oracle(c, L)
            text = "".join(P[p] for p in residues)
            parsed = [P.index(ch) for ch in text]
            assert context_encode(parsed, c[1:16], L) == context_fifo(parsed, c[1:16], L) == c[16:]
            chars += len(text)
            bodies.append({"id": "P83-030-L%02d-%s" % (L, mid), "alphabet_id": "P83-030", "L": L,
                           "message_id": mid, "body_text": text, "body_length_codepoints": len(text),
                           "preceding_ciphertext_context": c[16-L:16], "metadata_c0": c[0],
                           "body_start_cipher_index": 16, "body_start_text_clock": 15,
                           "ordinary_literal_body_context_reencoding": True, "computed_unread": True,
                           "actual_primer": "UNKNOWN", "plaintext_header": "UNKNOWN"})
    assert len(bodies) == 90 and chars == 8920
    save(out / "generated/BODIES.json", {"schema": "base83_conditional_body_packet_v1", "P": P, "frame": FRAME,
                                        "limits": LIMITS, "computed_unread_flags_preserved": True, "bodies": bodies})
    save(out / "READING.json", {"status": "COMPUTED_UNREAD", "read_output_ids": [], "read_bodies": 0,
                               "read_characters": 0, "unread_bodies": 90, "confirmations": [], "coherent_passages": 0})
    save(out / "RESULT.json", {"schema": "base83_body_result_v1", "status": "UNCLEAR_COMPUTED_UNREAD", "actual_runs": 1,
            "source": i["source"], "source_changes_after_canonical": "none",
            "source_registration": "COMPLETE", "author_use": "UNKNOWN", "source_url": URL,
            "primary_read_date": "2026-10-11", "alphabet_id": "P83-030", "alphabet": i["alphabet"],
            "old_registry_exact_order_aliases": [], "old_registry_same_set_aliases": [],
            "frame": FRAME, "limits": LIMITS, "canonical": {"path": EYE, "bytes": len(data), "sha256": sha(data),
                    "schema": "messages[name]['values']", "schema_incidents": []},
            "counts": {"conditional_interpretations": 10, "computed_bodies": 90, "computed_characters": chars,
                       "ordinary_context_body_reencodings": 90, "checked_context_body_ciphertext_slots": chars,
                       "complete_actual_primers": 0, "full_message_decryptions": 0, "ordinary_full_message_reencodings": 0,
                       "new_cipher_families": 0, "new_supplied_words": 0, "computed_unknown_body_slots": 0},
            "membership_counts": load(out / "MEMBERSHIP.json")["counts"], "reading": load(out / "READING.json"),
            "cipher_SIGNAL": False, "controls": "PASS_BEFORE_CANONICAL", "Tier1_only": True,
            "no_fitted_solver_scorer_null_or_review": True, "all_nine_historically_exposed": True})
    manifest(out)
    print(json.dumps({"milestone": "BODY_PACKET_COMPUTED_UNREAD", "bodies": 90, "characters": chars,
                      "context_body_reencodings": 90, "packet": pin(out / "generated/BODIES.json")}, ensure_ascii=False))


def show(work, out, start, stop):
    guard(work, out)
    assert 1 <= start < stop <= 11
    packet = load(out / "generated/BODIES.json")
    count = 0
    characters = 0
    for b in packet["bodies"]:
        if start <= b["L"] < stop:
            print(b["id"] + " BODY " + json.dumps(b["body_text"], ensure_ascii=False) + " LENGTH " + str(b["body_length_codepoints"]))
            count += 1
            characters += len(b["body_text"])
    assert count == (stop-start)*9
    print("END_COMPLETE_UTF8_RANGE L%d..%d; BODIES%d; CHARACTERS%d" % (start, stop-1, count, characters))


def mark(work, out, start, stop, confirmation):
    guard(work, out)
    assert confirmation and 1 <= start < stop <= 11
    packet = load(out / "generated/BODIES.json")
    rows = [b for b in packet["bodies"] if start <= b["L"] < stop]
    reading = load(out / "READING.json")
    ids = [b["id"] for b in rows]
    assert not (set(ids) & set(reading["read_output_ids"]))
    reading["read_output_ids"] += ids
    reading["read_bodies"] += len(rows)
    reading["read_characters"] += sum(len(b["body_text"]) for b in rows)
    reading["unread_bodies"] = 90 - reading["read_bodies"]
    reading["status"] = "ALL90_READ" if reading["unread_bodies"] == 0 else "PARTLY_READ"
    reading["confirmations"].append({"start_L_inclusive": start, "stop_L_exclusive": stop,
                                    "text": confirmation, "packet": pin(out / "generated/BODIES.json")})
    save(out / "READING.json", reading)


def finalize(work, out):
    guard(work, out)
    r = load(out / "RESULT.json")
    reading = load(out / "READING.json")
    assert reading["status"] == "ALL90_READ" and reading["read_bodies"] == 90 and reading["read_characters"] == 8920
    r["reading"] = reading
    r["status"] = "NOTHING_READ_BODY_CONTINUATION"
    r["cipher_SIGNAL"] = False
    save(out / "RESULT.json", r)
    manifest(out)
    print(json.dumps({"milestone": "FINALIZED", "status": r["status"], "reading": reading}, ensure_ascii=False))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "run", "show", "mark", "finalize"))
    parser.add_argument("--input-root")
    parser.add_argument("--start", type=int)
    parser.add_argument("--stop", type=int)
    parser.add_argument("--confirmation")
    args = parser.parse_args()
    work = Path(__file__).resolve().parent.parent
    out = work / OUTDIR
    if args.mode in ("prepare", "run"):
        assert args.input_root
        if args.mode == "prepare":
            prepare(Path(args.input_root).resolve(), work, out)
        else:
            run(Path(args.input_root).resolve(), work, out)
    elif args.mode == "show":
        show(work, out, args.start, args.stop)
    elif args.mode == "mark":
        mark(work, out, args.start, args.stop, args.confirmation)
    else:
        finalize(work, out)


if __name__ == "__main__":
    main()
