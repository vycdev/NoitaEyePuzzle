#!/usr/bin/env python3
"""Exact supplied-book, five-residue Gromark83 crib screen; stdlib only.

This is an explicitly adapted 83-symbol model, not a published cipher claim.
prepare runs only synthetic controls and snapshots exact allowlisted inputs.
run checks that preparation/source is unchanged before accessing canonical values.
"""
import argparse
from collections import Counter, defaultdict, deque
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import unicodedata

RESULT_DIR = "results/tier1_crib_gromark83_20261011"
SCRIPT = "scripts/tier1_crib_gromark83.py"
WORDS = ("LUMIKKI", "KOLMISILMÄ", "NOITA", "SAMPO", "KALEVALA",
         "VÄINÄMÖINEN", "ILMARINEN", "LOUHI")
GROUPS = {"G24": {"capacity": 24, "members": ["E1", "W1", "E2"]},
          "G20": {"capacity": 20, "members": ["E4", "W4", "E5"]}}
MESSAGE_NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
MESSAGE_IDS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
MESSAGE_LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
REGISTRY = "results/plaintext_alphabets_20261011/ALPHABETS.json"
SOC = "results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json"
KOC = "results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json"
CANONICAL = "data/derived/messages.json"
EXPECTED_PINS = {
    REGISTRY: "1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0",
    SOC: "ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298",
    KOC: "2f71b698ca92f38da6f5b78d8241a3a7b5331dce160fd9ee6fd23a994a70ab34",
    CANONICAL: "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08",
}
CONTEXT_INPUTS = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "notes/CRIB_ATTACK_PLAN.md",
                  "data/research-map.json", REGISTRY, SOC, KOC,
                  "scripts/tier1_gromark_gap.py",
                  "results/tier1_gromark_gap_20261011/KEY_TRIAL_ROWS.md",
                  "results/tier1_gromark_gap_20261011/RESULT.json")
OPTIONAL_ABSENT = "results/tier1_gromark_gap_20261011/CONTROLS.json"
FRAME = "c0_metadata_c1_event0_header15_body_clock15_common_reset"
ASSUMPTIONS = {
    "model": "Explicit direct83 Gromark-style adaptation; not an authored/published83 rule.",
    "books": "W stableunique exact NFC uppercase word; T=W+unused P in P order. Row-major width len(W); columns sorted by P.index(W[j]); top-down skip absent cells. No supplied primer or fitted permutation.",
    "encoder": "c[t]=index_P(C83[(index_P(p[t])+k[t]) mod83])",
    "inverse": "p[t]=P[(index_C83(P[c[t]])-k[t]) mod83]",
    "key_derivation": "k[t]=(index_C83(P[c[t]])-index_P(crib[t])) mod83. First5 identify the entire primer; no filling missing residues.",
    "recurrence": "k[t]=(k[t-5]+k[t-4]) mod83 for t>=5. All post-primer positions are checked, including after an earlier contradiction.",
    "framing": FRAME,
    "header_body": "Header comprises text events0..14/c1..c15. Body c16 begins text clock15; carry the same expanded mask. Empty/singleton/all endings are ordinary invertible substitution. Reset same complete key before each message.",
    "cribs": "All38 SOC and8 GEN in both groups;288 KOC already group-specific. Exact text retained, no trimming or punctuation repair. G03/G04 G20 overcapacity unsupported. No additional crib, word, alphabet or phase menu.",
    "classification_priority": "CAPACITY_SKIP, WORD_UNSUPPORTED, CRIB_UNSUPPORTED, UNIDENTIFIED (<5), NOTHING (any recurrence contradiction), CRIB_HIT. Orthogonal missing-word/crib flags remain recorded.",
    "checks": "Evaluate seed-predicted masks and the local residual recurrence at every post-primer position for every group member; common shared prefixes duplicate constraints, not independent evidence. Either contradiction rejects.",
    "alias_scope": "Complete decoder identity includes exact ordered P, canonical index mapping, complete ordered C83, exact first5 and frame. Same identity reuses deterministic mask computation (zero additional decoder-key execution); each different crib constraint is still checked. Exact P/C/group/text rule aliases reuse the whole check (zero execution credit). No finite-prefix or cross-P equivalence claim.",
    "success": "CRIB_HIT is compatibility only. SIGNAL requires actual coherent uncribbed Finnish/English, preserved full text and exact ordinary re-encryption. No statistical/null/scorer/fitted-key recovery or universal no-repeat/isomorph/mod101 claim.",
    "original26_baseline": "ACA ENIGMA/23452 vector from permitted historical compact source. Published26 running mask is decimal mod10 and substitutions mod26, deliberately distinct from this actual mod83 mask; no new fetch or screenshot claim.",
    "overlap": "Historical tier1_gromark_gap used P82, ord-sorted columns, rank-derived decimal primer, mod10 mask and nonzero-gap83 carrier. This model instead uses fixed P83/P-order columns, crib-derived5 F83 residues and direct canonical labels. No exact prior recipe tuple credited again; same eight original words add0 new supplied words.",
    "exposure": "All nine canonical messages are already exposed historically. This is deterministic exploratory Tier1 with controls before this new run, not blinded or held-out validation.",
    "privacy": "Only explicitly named inputs; canonical access uses messages[name]['values'] only. No network, private fixture, broad search, old-code execution/import, Git or root writes.",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pin(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": digest(data)}


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def unique(text):
    return "".join(dict.fromkeys(text))


def column_book(P, word):
    assert len(set(P)) == len(P)
    assert word and unicodedata.normalize("NFC", word) == word and word.upper() == word
    missing = sorted(set(word) - set(P))
    if missing:
        return {"supported": False, "missing": missing, "word": word}
    W = unique(word)
    T = W + "".join(ch for ch in P if ch not in W)
    order = sorted(range(len(W)), key=lambda j: P.index(W[j]))
    C = "".join(T[i] for j in order for i in range(j, len(P), len(W)))
    assert len(C) == len(P) and set(C) == set(P)
    return {"supported": True, "word": word, "W": W, "T": T, "width": len(W),
            "column_order": order, "column_sort_coordinates": [P.index(W[j]) for j in order], "C": C}


def column_oracle(P, word):
    W = []
    for ch in word:
        if ch not in W:
            W.append(ch)
    T = W + [ch for ch in P if ch not in W]
    rows = [T[i:i + len(W)] for i in range(0, len(T), len(W))]
    return "".join(row[j] for j in sorted(range(len(W)), key=lambda j: P.index(W[j]))
                   for row in rows if j < len(row))


def undo_columns(P, word, C):
    W = unique(word)
    width = len(W)
    restored = [None] * len(P)
    i = 0
    for col in sorted(range(width), key=lambda j: P.index(W[j])):
        for cell in range(col, len(P), width):
            restored[cell] = C[i]
            i += 1
    assert i == len(P)
    return "".join(restored)


def mask(primer, n, modulus=83):
    assert len(primer) == 5 and all(type(k) is int and 0 <= k < modulus for k in primer)
    keys = list(primer[:n])
    while len(keys) < n:
        t = len(keys)
        keys.append((keys[t - 5] + keys[t - 4]) % modulus)
    return keys


def mask_oracle(primer, n, modulus=83):
    queue = deque(primer)
    result = list(primer[:n])
    while len(result) < n:
        following = (queue[0] + queue[1]) % modulus
        queue.popleft()
        queue.append(following)
        result.append(following)
    return result


def encrypt(P, C, primer, text, offset=0):
    keys = mask(primer, offset + len(text))[offset:]
    positions = {ch: i for i, ch in enumerate(P)}
    return [positions[C[(positions[ch] + key) % len(P)]] for ch, key in zip(text, keys)]


def decrypt(P, C, primer, values, offset=0):
    keys = mask(primer, offset + len(values))[offset:]
    positions = {ch: i for i, ch in enumerate(C)}
    return "".join(P[(positions[P[value]] - key) % len(P)] for value, key in zip(values, keys))


def derive(P, C, text, values):
    Ppos, Cpos = {ch: i for i, ch in enumerate(P)}, {ch: i for i, ch in enumerate(C)}
    return [(Cpos[P[c]] - Ppos[ch]) % 83 for ch, c in zip(text, values)]


def check_residuals(residuals, expanded=None):
    if len(residuals) < 5:
        return {"class": "UNIDENTIFIED", "primer": residuals, "missing_positions": list(range(len(residuals), 5)),
                "available_checks": 0, "evaluated_checks": 0, "first_witness": None}
    expanded = mask(residuals[:5], len(residuals)) if expanded is None else expanded
    count = 0
    witness = None
    failures = []
    for t in range(5, len(residuals)):
        local = (residuals[t - 5] + residuals[t - 4]) % 83
        seed_expected = expanded[t]
        count += 1
        if residuals[t] != local or residuals[t] != seed_expected:
            item = {"t": t, "c_index": t + 1, "observed": residuals[t],
                    "local_expected": local, "seed_expected": seed_expected}
            failures.append(item)
            if witness is None:
                witness = item
    return {"class": "NOTHING" if witness else "CRIB_HIT", "primer": residuals[:5],
            "missing_positions": [], "available_checks": max(0, len(residuals) - 5),
            "evaluated_checks": count, "failure_count": len(failures), "first_witness": witness,
            "all_failures": failures}


def controls(alphabets, historical):
    ACA = {"P": "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "word": "ENIGMA", "primer": [2, 3, 4, 5, 2],
           "C": "AJRXEBKSYGFPVIDOUMHQWNCLTZ", "plain": "THEREAREUPTOTENSUBSTITUTESPERLETTER",
           "cipher": "NFYCKBTIJCNWZYCACJNAYNLQPWWSTWPJQFL", "mask": "23452579772664982037023072537978066",
           "url": "https://www.cryptogram.org/downloads/aca.info/ciphers/Gromark.pdf"}
    # Baseline checks use only explicitly copied public vector, not old code.
    historical_text = json.dumps(historical, ensure_ascii=False)
    assert ACA["cipher"] in historical_text and ACA["C"] in historical_text
    B = column_book(ACA["P"], ACA["word"])
    assert B["C"] == ACA["C"] == column_oracle(ACA["P"], ACA["word"])
    assert undo_columns(ACA["P"], ACA["word"], ACA["C"]) == B["T"]
    decimal = mask(ACA["primer"], len(ACA["plain"]), 10)
    assert decimal == mask_oracle(ACA["primer"], len(ACA["plain"]), 10)
    assert "".join(map(str, decimal)) == ACA["mask"]
    source_cipher = "".join(ACA["C"][(ACA["P"].index(ch) + k) % 26] for ch, k in zip(ACA["plain"], decimal))
    assert source_cipher == ACA["cipher"]
    assert "".join(ACA["P"][(ACA["C"].index(ch) - k) % 26] for ch, k in zip(source_cipher, decimal)) == ACA["plain"]
    byid = {a["id"]: a["characters"] for a in alphabets}
    specs = (("P83-003", "LUMIKKI", [0, 82, 11, 39, 7], 117),
             ("P83-015", "KOLMISILMÄ", [81, 2, 0, 73, 29], 120),
             ("P83-025", "SAMPO", [5, 41, 82, 0, 16], 123),
             ("P83-028", "ILMARINEN", [62, 1, 27, 80, 4], 126))
    rows = []
    for number, (aid, word, primer, length) in enumerate(specs, 1):
        P = byid[aid]
        B = column_book(P, word)
        assert B["supported"], (aid, word)
        C = B["C"]
        assert C == column_oracle(P, word) and undo_columns(P, word, C) == B["T"]
        plain = "".join(P[(i * 37 + number * 9) % 83] for i in range(length))
        keys = mask(primer, length)
        assert keys == mask_oracle(primer, length)
        values = encrypt(P, C, primer, plain)
        independent = [P.index(C[(P.index(ch) + k) % 83]) for ch, k in zip(plain, mask_oracle(primer, length))]
        assert values == independent
        recovered = derive(P, C, plain[:24], values[:24])
        checked = check_residuals(recovered)
        assert checked["class"] == "CRIB_HIT" and recovered[:5] == primer
        assert decrypt(P, C, recovered[:5], values) == plain
        assert encrypt(P, C, recovered[:5], decrypt(P, C, primer, values)) == values
        assert decrypt(P, C, primer, values[:15]) + decrypt(P, C, primer, values[15:], 15) == plain
        assert encrypt(P, C, primer, plain[15:], 15) == values[15:]
        assert encrypt(P, C, primer, plain[:15]) + encrypt(P, C, primer, plain[15:], 15) == values
        for n in (0, 1, 4, 5, 6, 14, 15, 16, 21, 22, 23, 24, length):
            assert decrypt(P, C, primer, encrypt(P, C, primer, plain[:n])) == plain[:n]
            assert mask(primer, n) == mask_oracle(primer, n)
        for offset in (0, 1, 4, 5, 15, 82):
            assert decrypt(P, C, primer, encrypt(P, C, primer, P, offset), offset) == P
        broken = recovered[:]
        broken[6] = (broken[6] + 1) % 83
        rejected = check_residuals(broken)
        assert rejected["class"] == "NOTHING" and rejected["evaluated_checks"] == 19
        assert check_residuals(recovered[:4])["class"] == "UNIDENTIFIED"
        assert check_residuals(recovered[:5])["class"] == "CRIB_HIT"
        zero = [0] * 5
        assert mask(zero, 100) == [0] * 100
        assert decrypt(P, C, zero, encrypt(P, C, zero, P)) == P
        # Different seeds can agree for a finite shorter window; never alias these.
        alternate = primer[:]
        alternate[4] = (alternate[4] + 1) % 83
        assert mask(primer, 4) == mask(alternate, 4) and primer != alternate
        rows.append({"id": "FRESH83-%02d" % number, "alphabet_id": aid, "word": word,
                     "P": P, "C83": C, "primer": primer, "plaintext": plain,
                     "ciphertext": values, "mask": keys, "crib_length": 24,
                     "exact_primer_recovered": True, "exact_fulltext_recovered": True,
                     "checks": checked, "mutated_post_primer": rejected,
                     "fulltext_sha256": digest(plain.encode("utf-8")), "all83_ranks_covered": True})
    return {"status": "PASS_BEFORE_EYE", "original26": ACA,
            "original26_actual_decimal_mask": decimal, "original26_pass": True,
            "fresh_complete_keys": 4, "fresh_exact_primers": 4, "fresh_exact_fulltexts": 4,
            "fresh_controls": rows, "all83_rank_roundtrips": 4 * 6 * 83,
            "boundary_roundtrips": 4 * 13, "header_body_carried_controls": 4,
            "short_unidentified_controls": 4, "zero_mask_controls": 4,
            "corruption_controls": 4, "finite_prefix_nonalias_controls": 4,
            "seeds": "No PRNG; explicit primers and deterministic P[(37*i+9*control_number)%83].",
            "old_source_execution": False, "actual_input_access": False}


def load_preparation_inputs(input_root):
    raw = {}
    for name in CONTEXT_INPUTS:
        data = (input_root / name).read_bytes()
        if name in EXPECTED_PINS:
            assert digest(data) == EXPECTED_PINS[name], (name, digest(data))
        raw[name] = data
    optional = input_root / OPTIONAL_ABSENT
    if optional.is_file():
        raw[OPTIONAL_ABSENT] = optional.read_bytes()
    registry = json.loads(raw[REGISTRY])
    alphabets = registry["alphabets"]
    assert len(alphabets) == 29 and len({a["id"] for a in alphabets}) == 29
    for a in alphabets:
        P = a["characters"]
        assert len(P) == len(set(P)) == 83 and a["size"] == 83
        assert a["codepoints"] == ["U+%04X" % ord(ch) for ch in P]
        assert a["UTF8_sha256"] == digest(P.encode("utf-8"))
    soc, koc = json.loads(raw[SOC]), json.loads(raw[KOC])
    assert len(soc["cribs"]) == 38 and len(koc["cribs"]) == 288
    cribs = []
    for family, packet in (("SOC", soc), ("KOC", koc)):
        for original in packet["cribs"]:
            text = original["text"]
            assert original["length_codepoints"] == len(text)
            assert original["UTF8_sha256"] == digest(text.encode("utf-8"))
            groups = [original["group"]] if family == "KOC" else list(GROUPS)
            for group in groups:
                assert group in GROUPS
                cribs.append({"id": original["id"], "group": group, "family": family,
                              "text": text, "length_codepoints": len(text), "original": original})
    table = raw["notes/CRIB_ATTACK_PLAN.md"].decode("utf-8")
    matches = re.findall(r"^\| (G0[1-8]) \| [^|]* \| (.*?) \| (\d+) \| GENERATED GUESS \|\s*$", table, re.M)
    assert len(matches) == 8 and [m[0] for m in matches] == ["G%02d" % i for i in range(1, 9)]
    for cid, text, length in matches:
        assert len(text) == int(length) and unicodedata.normalize("NFC", text) == text
        for group in GROUPS:
            cribs.append({"id": cid, "group": group, "family": "GEN", "text": text,
                          "length_codepoints": len(text), "original": {"id": cid, "text": text,
                          "length_codepoints": len(text), "status": "Existing generated guess; no authenticated source"}})
    assert len(cribs) == 380
    books = []
    for a in alphabets:
        for word in WORDS:
            book = column_book(a["characters"], word)
            if book["supported"]:
                assert book["C"] == column_oracle(a["characters"], word)
                assert undo_columns(a["characters"], word, book["C"]) == book["T"]
            books.append({"alphabet_id": a["id"], "P": a["characters"], **book})
    return raw, alphabets, cribs, books


def build_manifest(out):
    records = []
    for path in sorted((out / "generated").rglob("*")):
        if path.is_file():
            records.append({"path": path.relative_to(out).as_posix(), **pin(path)})
    write_json(out / "MANIFEST.json", {"schema": "raw_sha256_size_manifest_v1", "artifacts": records,
                                      "dependencies": "Python3.11+ standard library only", "seeds": "None; controls deterministic"})


def prepare(args, workspace, out):
    input_root = Path(args.input_root).resolve()
    raw, alphabets, cribs, books = load_preparation_inputs(input_root)
    historical = json.loads(raw["results/tier1_gromark_gap_20261011/RESULT.json"])
    checked = controls(alphabets, historical)
    generated = out / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    source = (workspace / SCRIPT).read_bytes()
    (generated / "EXECUTED_SOURCE.py").write_bytes(source)
    input_pins = []
    for name, data in raw.items():
        target = generated / "inputs" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        input_pins.append({"path": name, "snapshot": target.relative_to(out).as_posix(), "bytes": len(data), "sha256": digest(data)})
    write_json(generated / "ASSUMPTIONS.json", ASSUMPTIONS)
    write_json(generated / "CRIBS.json", cribs)
    write_json(generated / "BOOKS.json", books)
    write_json(out / "CONTROLS.json", checked)
    inputs = {"schema": "gromark83_preparation_v1", "status": "PREPARED_NO_EYE",
              "source": {"path": SCRIPT, "bytes": len(source), "sha256": digest(source)},
              "input_root_at_preparation": str(input_root), "inputs": input_pins,
              "optional_reference": {"path": OPTIONAL_ABSENT, "present": OPTIONAL_ABSENT in raw},
              "canonical_expected": {"path": CANONICAL, "sha256": EXPECTED_PINS[CANONICAL],
                                     "schema": "dict.messages[name]['values']", "names": MESSAGE_NAMES,
                                     "aliases": MESSAGE_IDS, "lengths": MESSAGE_LENGTHS,
                                     "accessed": False},
              "controls": pin(out / "CONTROLS.json"), "words": WORDS,
              "counts": {"alphabets": 29, "literal_words": 8, "SOC": 38, "GEN": 8, "KOC_group_specific": 288,
                         "group_specific_hypotheses": 380, "nominal_rows": 29 * 8 * 380},
              "assumptions": ASSUMPTIONS, "preparation_schema_incidents":
                  [read_json(generated / "PREPARATION_INCIDENT.json")] if (generated / "PREPARATION_INCIDENT.json").exists() else [],
              "source_fetch": False, "old_code_import_or_execution": False}
    write_json(out / "INPUTS.json", inputs)
    write_json(out / "RESULT.json", {"status": "READY_NO_EYE", "actual_runs": 0,
               "controls_status": checked["status"], "source": inputs["source"], "counts": inputs["counts"]})
    (out / ".gitignore").write_text("generated/\n", encoding="utf-8", newline="\n")
    (out / "FRESH_REGEN.md").write_text(
        "Run from a fresh checkout containing this script. Python3.11+; standard library only; no PRNG.\n\n"
        "```powershell\npython scripts/tier1_crib_gromark83.py prepare --input-root <EXACT_INPUT_REPOSITORY>\n"
        "python scripts/tier1_crib_gromark83.py run --input-root <EXACT_INPUT_REPOSITORY>\n```\n\n"
        "Prepare verifies pinned registry/crib bytes, snapshots only named inputs, runs the original26 vector and four fresh83 controls, and pins the source. "
        "Notify controls/source readiness before run. Run asserts source/control/context byte identity, then accesses only canonical message values once. "
        "It does not execute or import the historical script. New output lives in ignored generated/. Complete plaintext outputs, if any, start unread; an actual reading receipt is separate. "
        "Historical all-nine exposure means no blindness claim. The original26 decimal mask is a control only; the actual model uses F83 masks.\n",
        encoding="utf-8", newline="\n")
    build_manifest(out)
    print(json.dumps({"milestone": "CONTROLS_SOURCE_READY_BEFORE_EYE", "source": inputs["source"],
                      "controls": checked["status"], "fresh_complete_keys": 4, "nominal_rows": 88160,
                      "optional_reference_present": OPTIONAL_ABSENT in raw}, ensure_ascii=False))


def gzip_rows(path):
    binary = path.open("wb")
    archive = gzip.GzipFile(filename="", mode="wb", fileobj=binary, mtime=0)
    text = io.TextIOWrapper(archive, encoding="utf-8", newline="\n")
    return binary, text


def run(args, workspace, out):
    input_root = Path(args.input_root).resolve()
    inputs = read_json(out / "INPUTS.json")
    assert inputs["status"] == "PREPARED_NO_EYE"
    assert read_json(out / "RESULT.json")["actual_runs"] == 0
    assert pin(workspace / SCRIPT) == {k: inputs["source"][k] for k in ("bytes", "sha256")}
    assert (workspace / SCRIPT).read_bytes() == (out / "generated/EXECUTED_SOURCE.py").read_bytes()
    assert pin(out / "CONTROLS.json") == inputs["controls"]
    assert read_json(out / "CONTROLS.json")["status"] == "PASS_BEFORE_EYE"
    for p in inputs["inputs"]:
        assert pin(input_root / p["path"]) == {k: p[k] for k in ("bytes", "sha256")}, p["path"]
    alphabets = read_json(out / (next(p["snapshot"] for p in inputs["inputs"] if p["path"] == REGISTRY)))["alphabets"]
    cribs = read_json(out / "generated/CRIBS.json")
    books = read_json(out / "generated/BOOKS.json")
    # First canonical access occurs here, after source/control/input pin guards.
    canonical_bytes = (input_root / CANONICAL).read_bytes()
    assert digest(canonical_bytes) == EXPECTED_PINS[CANONICAL]
    canonical = json.loads(canonical_bytes)
    assert type(canonical) is dict and type(canonical["messages"]) is dict
    assert list(canonical["messages"]) == list(MESSAGE_NAMES)
    messages = {}
    for name, alias, length in zip(MESSAGE_NAMES, MESSAGE_IDS, MESSAGE_LENGTHS):
        record = canonical["messages"][name]
        values = record["values"]
        assert type(values) is list and len(values) == length
        assert all(type(c) is int and 0 <= c < 83 for c in values)
        messages[alias] = values
    (out / "generated/inputs" / CANONICAL).parent.mkdir(parents=True, exist_ok=True)
    (out / "generated/inputs" / CANONICAL).write_bytes(canonical_bytes)
    for group in GROUPS.values():
        cap = group["capacity"]
        prefixes = [messages[mid][1:1 + cap] for mid in group["members"]]
        assert all(p == prefixes[0] for p in prefixes)
    counts = Counter()
    by_summary = defaultdict(Counter)
    exact_checks = {}
    masks = {}
    decoder_ids = {}
    successful = {}
    binary, stream = gzip_rows(out / "generated/TRIAL_ROWS.jsonl.gz")
    try:
        for book in books:
            P, aid, word = book["P"], book["alphabet_id"], book["word"]
            for crib in cribs:
                group, text = crib["group"], crib["text"]
                family = crib["family"]
                summary = by_summary[(aid, word, family)]
                row = {"alphabet_id": aid, "word": word, "family": family, "crib_id": crib["id"],
                       "group": group, "length": len(text), "capacity": GROUPS[group]["capacity"],
                       "source": crib["original"], "missing_word_characters": book.get("missing", []),
                       "missing_crib_positions": [[t, ch] for t, ch in enumerate(text) if ch not in P],
                       "available_post_primer_common_checks": max(0, len(text) - 5),
                       "evaluated_post_primer_common_checks": 0, "evaluated_post_primer_member_checks": 0,
                       "new_decoder_key_execution_credit": 0, "exact_rule_crib_execution_credit": 0}
                counts["nominal_rows"] += 1
                summary["nominal_rows"] += 1
                counts["word_unsupported_flag"] += int(not book["supported"])
                counts["crib_unsupported_flag"] += int(bool(row["missing_crib_positions"]))
                if len(text) > GROUPS[group]["capacity"]:
                    row["class"] = "CAPACITY_SKIP"
                elif not book["supported"]:
                    row["class"] = "WORD_UNSUPPORTED"
                elif row["missing_crib_positions"]:
                    row["class"] = "CRIB_UNSUPPORTED"
                else:
                    C = book["C"]
                    exact_identity = (P, C, group, text, FRAME)
                    if exact_identity in exact_checks:
                        previous = exact_checks[exact_identity]
                        row.update(previous)
                        row["exact_rule_crib_alias"] = True
                        row["exact_rule_crib_execution_credit"] = 0
                        row["new_decoder_key_execution_credit"] = 0
                        row["evaluated_post_primer_common_checks"] = 0
                        row["evaluated_post_primer_member_checks"] = 0
                        counts["exact_rule_crib_aliases_zero_execution"] += 1
                    else:
                        residuals = derive(P, C, text, messages[GROUPS[group]["members"][0]][1:len(text) + 1])
                        row["exact_rule_crib_execution_credit"] = 1
                        row["residuals"] = residuals
                        if len(residuals) >= 5:
                            seed = tuple(residuals[:5])
                            key_identity = (P, C, seed, FRAME)
                            if key_identity not in masks:
                                masks[key_identity] = mask(seed, max(len(m) - 1 for m in messages.values()))
                                decoder_ids[key_identity] = "G83KEY-%06d" % (len(decoder_ids) + 1)
                                row["new_decoder_key_execution_credit"] = 1
                                counts["new_complete_decoder_key_identities"] += 1
                            else:
                                counts["complete_decoder_key_alias_derivations_zero_new_key_execution"] += 1
                            row["complete_key_id"] = decoder_ids[key_identity]
                            checked = check_residuals(residuals, masks[key_identity])
                        else:
                            key_identity = None
                            checked = check_residuals(residuals)
                        row.update(checked)
                        row["evaluated_post_primer_common_checks"] = checked["evaluated_checks"]
                        member_checks = []
                        for mid in GROUPS[group]["members"]:
                            member_residuals = derive(P, C, text, messages[mid][1:len(text) + 1])
                            assert member_residuals == residuals
                            verify = check_residuals(member_residuals, masks[key_identity] if key_identity else None)
                            assert verify == checked
                            member_checks.append({"message": mid, "class": verify["class"],
                                                  "evaluated_checks": verify["evaluated_checks"], "first_witness": verify["first_witness"]})
                        row["member_checks"] = member_checks
                        row["evaluated_post_primer_member_checks"] = sum(r["evaluated_checks"] for r in member_checks)
                        counts["available_post_primer_common_checks"] += checked["available_checks"]
                        counts["evaluated_post_primer_common_checks"] += checked["evaluated_checks"]
                        counts["evaluated_post_primer_member_checks"] += row["evaluated_post_primer_member_checks"]
                        summary["evaluated_common_checks"] += checked["evaluated_checks"]
                        summary["evaluated_member_checks"] += row["evaluated_post_primer_member_checks"]
                        counts["exact_rule_crib_executions"] += 1
                        exact_checks[exact_identity] = {k: v for k, v in row.items() if k in
                            ("class", "primer", "missing_positions", "residuals", "complete_key_id", "available_checks",
                             "evaluated_checks", "failure_count", "first_witness", "all_failures", "member_checks")}
                    if row["class"] == "CRIB_HIT":
                        seed = tuple(row["primer"])
                        identity = (P, C, seed, FRAME)
                        if identity not in successful:
                            successful[identity] = {"complete_key_id": decoder_ids[identity], "alphabet_id": aid,
                                "P": P, "C83": C, "primer": list(seed), "frame": FRAME, "aliases": []}
                        successful[identity]["aliases"].append({"word": word, "family": family, "crib_id": crib["id"],
                            "group": group, "source": crib["original"]})
                counts[row["class"]] += 1
                summary[row["class"]] += 1
                stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
            print(json.dumps({"progress": aid, "word": word, "rows_so_far": counts["nominal_rows"],
                              "crib_hits_so_far": counts["CRIB_HIT"]}, ensure_ascii=False))
    finally:
        stream.close()
        binary.close()
    assert counts["nominal_rows"] == 88160
    assert sum(counts[k] for k in ("CAPACITY_SKIP", "WORD_UNSUPPORTED", "CRIB_UNSUPPORTED", "UNIDENTIFIED", "NOTHING", "CRIB_HIT")) == 88160
    assert counts["evaluated_post_primer_common_checks"] == counts["available_post_primer_common_checks"]
    full_outputs = []
    reencodings = 0
    for key in successful.values():
        P, C, primer = key["P"], key["C83"], key["primer"]
        texts = []
        for mid in MESSAGE_IDS:
            values = messages[mid]
            full = decrypt(P, C, primer, values[1:])
            header = decrypt(P, C, primer, values[1:16])
            body = decrypt(P, C, primer, values[16:], 15)
            assert header + body == full
            assert encrypt(P, C, primer, full) == values[1:]
            assert encrypt(P, C, primer, header) == values[1:16]
            assert encrypt(P, C, primer, body, 15) == values[16:]
            reencodings += 3
            texts.append({"message_id": mid, "metadata_c0": values[0], "full": full, "header15": header, "body": body,
                          "ordinary_from_text_full_reencoding": True, "ordinary_from_text_header_reencoding": True,
                          "ordinary_from_text_carried_body_reencoding": True, "computed_unread": True})
        full_outputs.append({"key": key, "messages": texts})
    write_json(out / "generated/COMPLETE_KEYS.json", list(successful.values()))
    write_json(out / "generated/PLAINTEXT_PACKET.json", {"status": "COMPUTED_UNREAD", "keys": full_outputs,
                "original_computed_outputs_read": False, "output_count_full_header_body": 27 * len(full_outputs)})
    reading = {"status": "NO_OUTPUTS_TO_READ" if not full_outputs else "AWAITING_ACTUAL_UTF8_READING",
               "complete_keys": len(full_outputs), "read_outputs": 0, "coherent_outputs": 0,
               "computed_unread_flags_preserved": True, "no_readable_negative_for_unread_outputs": True}
    write_json(out / "READING.json", reading)
    summary_rows = [{"alphabet_id": a, "word": w, "family": f, **dict(c)} for (a, w, f), c in sorted(by_summary.items())]
    write_json(out / "SUMMARY.json", summary_rows)
    family_totals = {family: dict(sum((c for (a, w, f), c in by_summary.items() if f == family), Counter()))
                     for family in ("SOC", "GEN", "KOC")}
    result = {"schema": "gromark83_crib_result_v1", "status": "NOTHING" if not full_outputs else "UNCLEAR_UNREAD_CRIB_HITS",
              "actual_runs": 1, "source": inputs["source"], "source_unchanged_since_controls_and_before_eye": True,
              "canonical_access": {"path": CANONICAL, "bytes": len(canonical_bytes), "sha256": digest(canonical_bytes),
                                   "schema": "messages[name]['values']", "schema_incidents": [], "all_nine_historically_exposed": True},
              "controls_status": "PASS_BEFORE_EYE", "counts": dict(counts), "family_totals": family_totals,
              "unique_complete_compatible_keys": len(successful), "full_header_body_outputs": 27 * len(successful),
              "ordinary_from_text_reencodings": reencodings, "reading": reading,
              "new_literal_words": 0, "independent_supplied_word_count_per_book": 1,
              "crib_identified_primer_residues_per_complete_key": 5,
              "assumptions": ASSUMPTIONS, "classification_not_independent_trials": True,
              "constraints_shared_prefix_reused_not_independent": True, "Tier1_only": True,
              "old_code_execution_import": False, "fitted_missing_entries": 0, "source_fetch": False,
              "artifact_layout": {"trial_rows": "generated/TRIAL_ROWS.jsonl.gz", "full_books": "generated/BOOKS.json",
                                   "keys": "generated/COMPLETE_KEYS.json", "plaintexts": "generated/PLAINTEXT_PACKET.json",
                                   "source": "generated/EXECUTED_SOURCE.py", "inputs": "generated/inputs/"}}
    write_json(out / "RESULT.json", result)
    table = ["# Direct83 Gromark supplied-book / crib-primer screen", "",
             "One fixed recipe; all rows are deterministic crib compatibility checks, not independent evidence.", "",
             "| Alphabet | Word | Family | Nominal | Capacity | Word unsupported | Crib unsupported | Unidentified | Nothing | Crib hit | Common checks | Member checks |",
             "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for s in summary_rows:
        table.append("| %s | %s | %s | %d | %d | %d | %d | %d | %d | %d | %d | %d |" %
            (s["alphabet_id"], s["word"], s["family"], s.get("nominal_rows", 0), s.get("CAPACITY_SKIP", 0),
             s.get("WORD_UNSUPPORTED", 0), s.get("CRIB_UNSUPPORTED", 0), s.get("UNIDENTIFIED", 0),
             s.get("NOTHING", 0), s.get("CRIB_HIT", 0), s.get("evaluated_common_checks", 0), s.get("evaluated_member_checks", 0)))
    table += ["", "Exact tuple rows, complete books/primers, first/all contradiction witnesses and all origin/case aliases are in ignored generated artifacts pinned by MANIFEST.json.",
              "Compatible openings, if any, are CRIB_HIT only; computed unread flags are preserved and actual reading is a separate READING.json receipt.",
              "The older P82/decimal/gap83 literal-primer run is a different complete recipe. This batch adds zero new supplied words and makes no universal family exclusion."]
    (out / "KEY_TRIAL_ROWS.md").write_text("\n".join(table) + "\n", encoding="utf-8", newline="\n")
    build_manifest(out)
    print(json.dumps({"milestone": "COMPUTATION_COMPLETE", "status": result["status"], "counts": dict(counts),
                      "unique_complete_compatible_keys": len(successful), "outputs": 27 * len(successful),
                      "family_totals": family_totals}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "run"))
    parser.add_argument("--input-root", required=True)
    args = parser.parse_args()
    workspace = Path(__file__).resolve().parent.parent
    out = workspace / RESULT_DIR
    if args.mode == "prepare":
        assert not (out / "RESULT.json").exists(), "Do not overwrite an existing prepared/executed receipt"
        prepare(args, workspace, out)
    else:
        run(args, workspace, out)


if __name__ == "__main__":
    main()
