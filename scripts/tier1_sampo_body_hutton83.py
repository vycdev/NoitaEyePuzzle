#!/usr/bin/env python3
"""One fixed body-reset Hutton83 screen; no scoring or parameter menu.

The body starts at canonical c16. c0..c15 remain opaque metadata.
P is one unchanged registry order. B=stableunique(indices_P(LUMIKKI),0..82),
D=rotate_left(B,rho). At event t, s=(2+k[t%7]+D[0])%83; x=pos_D(p),
y=(x+s)%83; emit D[y], then swap x,y. The first known event identifies rho.
Stages separate offline controls, approved source preparation, and ONE actual run.
"""
import argparse
import gzip
import hashlib
import json
import platform
import time
from collections import Counter
from pathlib import Path

N = 83
WORD = "LUMIKKI"
SCRIPT = "scripts/tier1_sampo_body_hutton83.py"
RESULT_DIR = "results/tier1_sampo_body_hutton83_20261012"
SELECTED = "results/sampo_description_cribs_20261012/generated/SELECTED_FIELDS.json.gz"
SOURCE_META = ["results/sampo_description_cribs_20261012/" + name
               for name in ("MANIFEST.json", "INPUTS.json", "RESULT.json")]
REGISTRIES = [
    ("results/plaintext_alphabets_20261011/ALPHABETS.json", 78202,
     "1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0"),
    ("results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json", 3352,
     "ba593168eba45ac01b1f237abdf127a46142bd63d3d393ffa1416f83c382f027")]
CONTEXT = ["AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md",
           "data/research-map.json", "notes/CRIB_ATTACK_PLAN.md",
           "notes/DECRYPTION_ASSUMPTIONS.md", "notes/PLAINTEXT_ALPHABETS.md",
           "notes/HUTTON_BODY_PREFLIGHT_20261012.md"]
CANONICAL = "data/derived/messages.json"
CANON_PIN = (834847, "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08")
IDS = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
LENGTHS = [99, 103, 118, 102, 137, 124, 119, 120, 114]
GROUPS = {"BODY9": {"ids": ["east1", "west1", "east2"], "cap": 9},
          "BODY5": {"ids": ["east4", "west4", "east5"], "cap": 5}}
ASSUMPTIONS = {
    "family": "Hutton2-style83 numeric adaptation with source-derived LUMIKKI book",
    "equation": "s=(2+key[t%7]+D[0])%83;x=D.index(p);y=(x+s)%83;emit D[y];swap D[x],D[y]",
    "initial_book": "stableunique(indices_P(LUMIKKI),range(83));rotate_left(B,rho)",
    "key_derivation": "h=(B.index(c16)-B.index(p0)-index_P(L)-2)%83;rho=B.index(h)",
    "unknowns": "one rotation rho; nonempty eligible first symbol identifies all of it",
    "cipher_labels": "unchanged canonical integers0..82; all83 P characters retained",
    "frame": "c0..c15 opaque metadata;c16 event0;fresh common deck and keywordclock0 per body",
    "cribs": "all matched Sampo0..13 descriptions; existing NFC original and uppercase whole-field variants; source-start prefixes min(length,9)/min(length,5)",
    "normalization": "none by this script; consume separately supplied variants verbatim",
    "shared_evidence": "identical group openings reuse imposed constraints, not independent key confirmation",
    "scope": "no fitted deck; no source outcome choice; no no-repeat/flat/mod101 guarantee or author-use claim",
    "historical_overlap": "old Hutton2 c0metadata/c1event0/header15carry differs from c16 deck+clock0 reset; no old negatives transferred",
    "source_provenance": "current/unverified-October wording; not authenticated puzzle-era text",
    "success": "complete crib key separately from coherent uncribbed all-nine BODY text; header remains unresolved",
    "caps": "missing/capped work UNKNOWN; Tier1 about-hour limit; no solver/statistical calibration"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def raw_pin(path):
    data = Path(path).read_bytes()
    return {"bytes": len(data), "sha256": sha(data)}


def read_pinned(path, size, digest):
    data = Path(path).read_bytes()
    if len(data) != size or sha(data) != digest:
        raise ValueError("raw input pin mismatch: " + str(path))
    return data


def write_json(path, obj):
    data = (json.dumps(obj, ensure_ascii=True, indent=2, sort_keys=True) + "\n").encode("utf-8")
    Path(path).write_bytes(data)


def read_json(path):
    return json.loads(Path(path).read_bytes().decode("utf-8"))


def write_gz(path, obj):
    data = (json.dumps(obj, ensure_ascii=True, separators=(",", ":")) + "\n").encode("utf-8")
    Path(path).write_bytes(gzip.compress(data, mtime=0))
    return {"raw_bytes": len(data), "raw_sha256": sha(data), **raw_pin(path)}


def read_gz(path):
    return json.loads(gzip.decompress(Path(path).read_bytes()).decode("utf-8"))


def load_alphabets(root):
    rows = []
    for rel, size, digest in REGISTRIES:
        rows.extend(json.loads(read_pinned(root / rel, size, digest))["alphabets"])
    assert [a["id"] for a in rows] == [f"P83-{i:03}" for i in range(1, 31)]
    for a in rows:
        p = a["characters"]
        assert len(p) == len(set(p)) == N and all(ch in p for ch in WORD)
        assert sha(p.encode("utf-8")) == a["UTF8_sha256"]
        assert [f"U+{ord(ch):04X}" for ch in p] == a["codepoints"]
    return rows


def context_pins(root):
    return {rel: raw_pin(root / rel) for rel in CONTEXT}


def book(p):
    key = [p.index(ch) for ch in WORD]
    base = list(dict.fromkeys(key + list(range(N))))
    assert len(base) == N
    return key, base


def crypt(p, values, rho, inverse=False, clock=0, initial=None):
    if not 0 <= rho < N or any(type(v) is not int or not 0 <= v < N for v in values):
        raise ValueError("rank/label/rotation outside0..82")
    key, base = book(p)
    deck = list(initial) if initial is not None else base[rho:] + base[:rho]
    assert sorted(deck) == list(range(N))
    out = []
    for t, value in enumerate(values):
        shift = (2 + key[(clock + t) % len(key)] + deck[0]) % N
        found = deck.index(value)
        if inverse:
            y, x = found, (found - shift) % N
            out.append(deck[x])
        else:
            x, y = found, (found + shift) % N
            out.append(deck[y])
        deck[x], deck[y] = deck[y], deck[x]
    return out, deck


def encrypt_text(p, text, rho):
    return crypt(p, [p.index(ch) for ch in text], rho)[0]


def decrypt_text(p, labels, rho):
    return "".join(p[r] for r in crypt(p, labels, rho, inverse=True)[0])


def identify_rho(p, plain_rank, first_label):
    if not 0 <= plain_rank < N or not 0 <= first_label < N:
        raise ValueError("first symbol out of range")
    key, base = book(p)
    tile0 = (base.index(first_label) - base.index(plain_rank) - key[0] - 2) % N
    return base.index(tile0)


def char_oracle(p, text, rho):
    # Independent construction in characters, explicit scans and simultaneous slices.
    chars = []
    for ch in WORD + p:
        if ch not in chars:
            chars.append(ch)
    chars = chars[rho:] + chars[:rho]
    output = []
    for event, ch in enumerate(text):
        offset = (2 + p.find(WORD[event % 7]) + p.find(chars[0])) % 83
        x = next(i for i, item in enumerate(chars) if item == ch)
        y = (x + offset) % 83
        output.append(p.find(chars[y]))
        old = chars[:]
        chars = [old[y] if i == x else old[x] if i == y else old[i] for i in range(83)]
    return output, "".join(chars)

SOURCE_PINS = {
    SELECTED: (1866, "3be24f11c7e3314d421ff300a1d44113b1c091d763cfcb043502d26092e64165"),
    SOURCE_META[0]: (7818, "f2a2e1f7b1835b7bbfa2fd9c9f67cc394646e4bc0a94947b5327c59085d7b6ea"),
    SOURCE_META[1]: (11979, "1f2b9f81428c547e02211e07534e95fc07bbed0b47cadf1f946f69abf8296124"),
    SOURCE_META[2]: (6698, "4c6caed76989d22699e6dd36ba8fae27be82db2d5c3696a0ef588d5042b52b6e"),
    "results/sampo_description_cribs_20261012/IMPORT_RECEIPT.json":
        (1855, "4d7428cbeacbb4062e62b7e91641cd696d9382767a22f90c2d97e48842e23c9d")}


def check_crib(p, text, labels):
    unsupported = sorted(set(text) - set(p))
    if unsupported:
        return {"status": "INELIGIBLE", "unsupported": unsupported, "rho": None}
    if not text:
        return {"status": "UNIDENTIFIED", "rho": None, "free_rotations": 83}
    if len(text) > len(labels):
        return {"status": "INELIGIBLE", "reason": "crib longer than available shared body", "rho": None}
    rho = identify_rho(p, p.index(text[0]), labels[0])
    predicted = encrypt_text(p, text, rho)
    witness = next((i for i, (x, y) in enumerate(zip(predicted, labels)) if x != y), None)
    return {"status": "CRIB_HIT" if witness is None else "CONTRADICTION",
            "rho": rho, "known_events": len(text), "post_identification_events": len(text) - 1,
            "witness": None if witness is None else
                {"body_event": witness, "canonical_index": 16 + witness,
                 "expected": predicted[witness], "observed": labels[witness]}}


def decode_wire(p, wire, rho):
    metadata = list(wire[:16])
    text = decrypt_text(p, wire[16:], rho)
    body = encrypt_text(p, text, rho)
    assert body == wire[16:]
    assert metadata + body == wire
    return text


def controls(root, out):
    if (out / "CONTROLS.json").exists():
        raise ValueError("controls receipt already exists; use fresh --out")
    alphs = load_alphabets(root)
    checks = []
    def require(name, condition, cases=1, detail=None):
        if not condition:
            raise AssertionError(name)
        checks.append({"name": name, "status": "PASS", "cases": cases, "detail": detail})
    fresh = []
    for ident, chosen in [("P83-004", 0), ("P83-018", 82), ("P83-026", 37), ("P83-030", "zero")]:
        p = next(a["characters"] for a in alphs if a["id"] == ident)
        key, base = book(p)
        rho = base.index((-2 - key[0]) % N) if chosen == "zero" else chosen
        ranks = [(19*t*t + 11*t + 7) % N for t in range(137)] + [0,82,82,0,0,82]
        text = "".join(p[r] for r in ranks)
        expected, char_deck = char_oracle(p, text, rho)
        detected = identify_rho(p, ranks[0], expected[0])
        observed, deck = crypt(p, ranks, detected)
        recovered = decrypt_text(p, expected, detected)
        require("fresh_exact_rho_fulltext_" + ident,
                detected == rho and recovered == text and expected == observed and
                char_deck == "".join(p[r] for r in deck))
        fresh.append({"P": ident, "rho": rho, "text": text, "ranks": ranks,
                      "labels": expected, "recovered_text": recovered,
                      "exact_key": True, "exact_fulltext": True})
    total = 0
    for a in alphs:
        p = a["characters"]
        key, base = book(p)
        for rank in range(N):
            outputs = []
            for rho in range(N):
                chars = list(dict.fromkeys(WORD + p))
                chars = chars[rho:] + chars[:rho]
                offset = (2 + p.find(WORD[0]) + p.find(chars[0])) % N
                label = p.find(chars[(chars.index(p[rank]) + offset) % N])
                assert identify_rho(p, rank, label) == rho
                outputs.append(label)
                total += 1
            assert len(set(outputs)) == N
    require("all30_all83_first_symbols_all83_rotations_bijective", total == 206670, total)
    seq_cases = 0
    for a in alphs:
        p = a["characters"]
        key, base = book(p)
        for rho in range(N):
            ranks = [0,82,rho,(rho+1)%N,0,0,82,82] + [(t*17+rho)%N for t in range(15)]
            text = "".join(p[r] for r in ranks)
            expected, cd = char_oracle(p, text, rho)
            actual, nd = crypt(p, ranks, rho)
            assert actual == expected and cd == "".join(p[r] for r in nd)
            assert crypt(p, actual, rho, inverse=True)[0] == ranks
            seq_cases += 1
    require("independent_character_book_inverse_parity_reset_edges", seq_cases == 2490, seq_cases)
    for a in alphs:
        p = a["characters"]
        key, base = book(p)
        zr = base.index((-2-key[0]) % N)
        assert all(crypt(p, [r], zr)[0] == [r] for r in range(N))
        assert all(crypt(p, [r], zr)[1] == base[zr:]+base[:zr] for r in range(N))
    require("zero_shift_all30_all83_identity_no_swap", True, 2490)
    length_cases = 0
    for a in alphs:
        p = a["characters"]
        for length in [0,1,2,3,6,7,8,14,15,16,83,121]:
            ranks = [(17*t+3)%N for t in range(length)]
            labels = crypt(p, ranks, 23)[0]
            assert crypt(p, labels, 23, inverse=True)[0] == ranks
            assert encrypt_text(p, "".join(p[r] for r in ranks), 23) == labels
            length_cases += 1
    require("empty_singleton_keyword_wrap_bounds_reset", True, length_cases)
    p = alphs[3]["characters"]
    plain = "".join(p[(t*29+9)%N] for t in range(113))
    labels = encrypt_text(p, plain, 41)
    wire_a = list(range(16)) + labels
    wire_b = [(82-t)%N for t in range(16)] + labels
    require("opaque_metadata_invariance", decode_wire(p, wire_a,41) == decode_wire(p,wire_b,41) == plain)
    _, carried_deck = crypt(p, [(t*7+5)%N for t in range(15)],41)
    reset = decrypt_text(p, labels,41)
    clock15 = "".join(p[r] for r in crypt(p,labels,41,inverse=True,clock=15)[0])
    carried = "".join(p[r] for r in crypt(p,labels,41,inverse=True,clock=15,initial=carried_deck)[0])
    require("body_reset_distinct_from_clock15_and_evolved_deck", reset != clock15 and reset != carried)
    require("differing_uncribbed_suffix_witness", reset[9:] != carried[9:], detail={
        "P": alphs[3]["id"], "rho":41, "labels":labels, "reset_clock0":reset,
        "fresh_clock15":clock15, "evolved_deck_clock15":carried})
    short = plain[:9]
    honest = check_crib(p,short,labels)
    broken = labels[:]
    broken[8] = (broken[8]+1)%N
    changed = check_crib(p,short,broken)
    require("post_identification_corruption", honest["status"] == "CRIB_HIT" and
            changed["status"] == "CONTRADICTION" and changed["rho"] == honest["rho"] and
            changed["witness"]["body_event"] == 8)
    require("empty_unidentified", check_crib(p,"",[]) == {"status":"UNIDENTIFIED","rho":None,"free_rotations":83})
    require("singleton_complete_key", check_crib(p,short[:1],labels)["rho"] == 41)
    require("unsupported_preserved", check_crib(p,"\u2603",labels)["unsupported"] == ["\u2603"])
    require("overlength_precluded", check_crib(p,short,labels[:5])["status"] == "INELIGIBLE")
    for ranks,rho in [([-1],0),([83],0),([0],-1),([0],83),([True],0)]:
        try:
            crypt(p,ranks,rho)
        except ValueError:
            continue
        raise AssertionError("invalid input accepted")
    require("invalid_rank_label_rotation_type_bounds", True,5)
    synthetic = " A\n$literal \\t \u00e4"
    variant = {"text":synthetic,"codepoints":len(synthetic),
               "UTF8_sha256":sha(synthetic.encode("utf-8"))}
    records = [{"id":"CONTROL", "key":"itemdesc_mcguffin_0","record_zero_based":2,
                "matching_declaration_number":1,"case_variants":{
                    "NFC_ORIGINAL":variant,"NFC_UPPERCASE_NFC":variant}}]
    prefix, summary = prefix_rows(records+records)
    require("prefix_dedup_literal_whitespace_placeholder_escapes_and_all_origins",
            len(prefix)==2 and all(len(row["origins"])==4 for row in prefix) and
            all(row["text"]==synthetic[:row["cap"]] for row in prefix) and
            len(summary["missing_keys"])==13 and summary["prefix_origins"]==8)
    for wrong_count in [True, len(synthetic)-1, len(synthetic)+1, str(len(synthetic))]:
        wrong = {**variant,"codepoints":wrong_count}
        wrong_record = {**records[0],"case_variants":{
            "NFC_ORIGINAL":wrong,"NFC_UPPERCASE_NFC":wrong}}
        try:
            prefix_rows([wrong_record])
        except ValueError:
            continue
        raise AssertionError("bad/noninteger source character count accepted")
    require("source_nonboolean_integer_count_and_mismatch_rejection",True,4)
    blank = {"text":"","codepoints":0,"UTF8_sha256":sha(b"")}
    records[0]["case_variants"]={"NFC_ORIGINAL":blank,"NFC_UPPERCASE_NFC":blank}
    blank_rows,blank_summary=prefix_rows(records)
    require("missing_and_empty_fields_remain_explicit",
            len(blank_rows)==2 and all(row["text"]=="" for row in blank_rows) and
            len(blank_summary["empty_variants"])==2 and len(blank_summary["missing_keys"])==13)
    inputs = {"source": raw_pin(Path(__file__)), "context": context_pins(root),
              "registries": {r: {"bytes":s,"sha256":h} for r,s,h in REGISTRIES},
              "historical_scope_refs": ["scripts/tier1_sourced_crib_hutton2.py",
                  "results/tier1_sourced_crib_hutton2_20261011/RESULT.json",
                  "results/tier1_sourced_crib_hutton2_20261011/INPUTS.json",
                  "results/tier1_sourced_crib_hutton2_20261011/CONTROLS.json"],
              "source_packet_refs_pending_read": {r:{"bytes":s,"sha256":h} for r,(s,h) in SOURCE_PINS.items()},
              "canonical_pending_read": {CANONICAL:{"bytes":CANON_PIN[0],"sha256":CANON_PIN[1]}},
              "runtime": platform.python_version(), "assumptions":ASSUMPTIONS}
    snapshot = out / "generated" / "SOURCE_SNAPSHOT.py"
    snapshot.write_bytes(Path(__file__).read_bytes())
    fp = write_gz(out / "generated" / "FRESH_CONTROLS.json.gz", fresh)
    write_json(out / "INPUTS.json",inputs)
    receipt = {"status":"PASS", "checks":checks, "check_rows":len(checks),
               "fresh_exact_keys":4,"fresh_exact_fulltexts":4,"fresh_vectors":fp,
               "selected_fields_reads":0,"canonical_reads":0,"source":inputs["source"]}
    write_json(out / "CONTROLS.json",receipt)
    print(json.dumps({k:v for k,v in receipt.items() if k not in ["checks"]},ensure_ascii=True))


def gate(root, out):
    control = read_json(out / "CONTROLS.json")
    inputs = read_json(out / "INPUTS.json")
    if control["status"] != "PASS" or control["fresh_exact_keys"] != 4 or control["fresh_exact_fulltexts"] != 4:
        raise ValueError("fresh offline controls prerequisite")
    if raw_pin(Path(__file__)) != control["source"] or Path(__file__).read_bytes() != (out / "generated" / "SOURCE_SNAPSHOT.py").read_bytes():
        raise ValueError("source changed after successful controls")
    if context_pins(root) != inputs["context"]:
        raise ValueError("pinned instructions/ledger changed after controls")
    return inputs


def prefix_rows(records):
    if not isinstance(records,list):
        raise ValueError("selected-fields root must be declaration array")
    rows, missing, empty = {}, [], []
    expected = {"itemdesc_mcguffin_"+str(i) for i in range(14)}
    found = set()
    declarations = []
    for record in records:
        key = record["key"]
        if key not in expected:
            raise ValueError("undeclared source key")
        found.add(key)
        origin = {field:record[field] for field in
                  ["id","key","record_zero_based","matching_declaration_number"]}
        declarations.append(origin)
        for variant in ["NFC_ORIGINAL","NFC_UPPERCASE_NFC"]:
            val = record["case_variants"][variant]
            text = val["text"]
            if not isinstance(text,str) or sha(text.encode("utf-8")) != val["UTF8_sha256"]:
                raise ValueError("source variant text pin invalid")
            cps = [f"U+{ord(ch):04X}" for ch in text]
            if type(val["codepoints"]) is not int or val["codepoints"] != len(text):
                raise ValueError("source variant codepoints invalid")
            full_origin = {**origin,"variant":variant,"whole_field_length":len(text),
                           "whole_field_UTF8_sha256":val["UTF8_sha256"]}
            if not text:
                empty.append(full_origin)
            for group,spec in GROUPS.items():
                prefix = text[:spec["cap"]]
                rid = (group,prefix)
                if rid not in rows:
                    rows[rid] = {"group":group,"text":prefix,"length":len(prefix),
                        "source_start":0,"cap":spec["cap"],"canonical_start":16,"origins":[]}
                rows[rid]["origins"].append(full_origin)
    missing = sorted(expected-found)
    unique = sorted(rows.values(),key=lambda r:(r["group"],r["text"]))
    for i,row in enumerate(unique):
        row["id"] = f"SAMPO-BODY-{i+1:03}"
    return unique,{"declarations":declarations,"missing_keys":missing,"empty_variants":empty,
                  "matched_declarations":len(records),"whole_variant_origins":2*len(records),
                  "prefix_origins":4*len(records),"distinct_group_texts":len(unique),
                  "old_G24_G20_source_credit":0,
                  "dedup_rule":"exact(group,text); preserve every declaration/case origin"}


def prepare(root,out):
    inputs = gate(root,out)
    if (out / "PREPARED.json").exists():
        raise ValueError("already prepared; use fresh --out")
    packet = None
    verified = {}
    for rel,(size,digest) in SOURCE_PINS.items():
        data = read_pinned(root/rel,size,digest)
        verified[rel] = {"bytes":len(data),"sha256":sha(data)}
        if rel == SELECTED:
            packet = json.loads(gzip.decompress(data).decode("utf-8"))
        else:
            json.loads(data.decode("utf-8"))
    cribs,summary = prefix_rows(packet)
    alphs = load_alphabets(root)
    eligibility = Counter()
    for row in cribs:
        for a in alphs:
            unsupported = sorted(set(row["text"])-set(a["characters"]))
            eligibility["ineligible" if unsupported else "empty" if not row["text"] else "eligible"] += 1
    cp = write_gz(out/"generated"/"CRIB_ROWS.json.gz",cribs)
    receipt = {"status":"PREPARED_BEFORE_CANONICAL", "source":inputs["source"],
               "source_inputs":verified,"source_packet_summary":summary,"crib_rows":cp,
               "nominal":len(cribs)*len(alphs),"eligibility":dict(eligibility),
               "selected_fields_reads":1,"canonical_reads":0,"assumptions":ASSUMPTIONS}
    write_json(out/"PREPARED.json",receipt)
    print(json.dumps({"stage":"prepare","nominal":receipt["nominal"],
                      "eligibility":dict(eligibility),"prefix_rows":len(cribs),
                      "missing":summary["missing_keys"],"empty":len(summary["empty_variants"]),
                      "canonical_reads":0}))


def actual(root,out):
    start=time.monotonic()
    inputs=gate(root,out)
    prepared=read_json(out/"PREPARED.json")
    if (out/"ACTUAL_STARTED.json").exists() or (out/"RESULT.json").exists():
        raise ValueError("ONE actual run already started; do not rerun")
    if raw_pin(out/"generated"/"CRIB_ROWS.json.gz") != {
        k:prepared["crib_rows"][k] for k in ["bytes","sha256"]}:
        raise ValueError("prepared prefix rows changed")
    write_json(out/"ACTUAL_STARTED.json",{"status":"ACTUAL_STARTED_ONCE","source":inputs["source"]})
    data=read_pinned(root/CANONICAL,*CANON_PIN)
    messages=json.loads(data)["messages"]
    assert set(messages)==set(IDS)
    wires={ident:messages[ident]["values"] for ident in IDS}
    assert [len(wires[i]) for i in IDS]==LENGTHS
    assert all(type(c) is int and 0<=c<N for wire in wires.values() for c in wire)
    for spec in GROUPS.values():
        prefixes=[wires[i][16:16+spec["cap"]] for i in spec["ids"]]
        assert all(row==prefixes[0] for row in prefixes)
        nexts=[wires[i][16+spec["cap"]] for i in spec["ids"]]
        assert len(set(nexts))>1
    cribs=read_gz(out/"generated"/"CRIB_ROWS.json.gz")
    alphs=load_alphabets(root)
    trials=[]
    keys={}
    counts=Counter()
    events=0
    after_first=0
    for a in alphs:
        p=a["characters"]
        for row in cribs:
            group=GROUPS[row["group"]]
            labels=wires[group["ids"][0]][16:16+row["length"]]
            if time.monotonic()-start>3600:
                result={"status":"UNKNOWN_CAP","rho":None}
            else:
                result=check_crib(p,row["text"],labels)
            counts[result["status"]]+=1
            events+=result.get("known_events",0)
            after_first+=result.get("post_identification_events",0)
            trial={"id":f"{a['id']}:{row['id']}","P":a["id"],"P_UTF8_sha256":a["UTF8_sha256"],
                   "P_characters":p,"crib":row,"frame":ASSUMPTIONS["frame"],**result}
            if result["status"]=="CRIB_HIT":
                predicted=encrypt_text(p,row["text"],result["rho"])
                assert all(predicted==wires[i][16:16+row["length"]] for i in group["ids"])
                kid=(a["id"],result["rho"])
                keys.setdefault(kid,[]).append(trial["id"])
            trials.append(trial)
    outputs=[]
    for (ident,rho),hits in sorted(keys.items()):
        p=next(a["characters"] for a in alphs if a["id"]==ident)
        for message_id in IDS:
            text=decode_wire(p,wires[message_id],rho)
            outputs.append({"id":f"{ident}:rho{rho}:{message_id}","P":ident,"rho":rho,
                "message":message_id,"text":text,"UTF8_sha256":sha(text.encode("utf-8")),
                "length":len(text),"crib_trial_ids":hits,"metadata_opaque":wires[message_id][:16],
                "body_ordinary_reencryption":True,"wire_metadata_passthrough":True,
                "header_plaintext_credit":0,"full_message_plaintext_credit":0})
    assert len(trials)==len(cribs)*30==sum(counts.values())
    tp=write_gz(out/"generated"/"TRIAL_ROWS.json.gz",trials)
    op=write_gz(out/"generated"/"BODY_OUTPUTS.json.gz",outputs)
    accounting={"nominal":len(trials),"disjoint":dict(counts),"new_checked_tuples":
                counts["CONTRADICTION"]+counts["CRIB_HIT"],"new_known_event_constraints":events,
                "new_post_identification_constraints":after_first,"historical_preclusions":0,
                "source_only_preclusions":0,"current_key_alias_origins":sum(max(0,len(v)-1) for v in keys.values()),
                "complete_keys":len(keys),"complete_crib_hits":counts["CRIB_HIT"],
                "unknown":counts["UNIDENTIFIED"]+counts["UNKNOWN_CAP"]}
    write_json(out/"ACCOUNTING.json",accounting)
    result={"status":"CRIB_HITS_NEED_READING" if keys else "UNCLEAR" if accounting["unknown"] else "NOTHING",
            "accounting":accounting,"controls":"PASS4/4 exact keys/fulltexts",
            "canonical_reads":1,"source_unchanged":True,"seconds":time.monotonic()-start,
            "canonical":{CANONICAL:{"bytes":len(data),"sha256":sha(data)}},
            "trial_rows":tp,"body_outputs":op,"generated_bodies":len(outputs),
            "generated_body_characters":sum(o["length"] for o in outputs),
            "body_reencrypted":len(outputs),"displayed_bodies":0,"actually_read_bodies":0,
            "unread_bodies":len(outputs),"coherent_uncribbed":None if outputs else 0,
            "header_plaintext_credit":0,"full_message_plaintext_credit":0,"assumptions":ASSUMPTIONS}
    write_json(out/"RESULT.json",result)
    reading={"status":"PENDING_ACTUAL_READING" if outputs else "NO_COMPLETE_KEYS_NO_OUTPUTS",
             "generated_bodies":len(outputs),"ordinary_body_reencrypted":len(outputs),
             "displayed_ids":[],"actually_read_ids":[],"coherent_ids":[],
             "unread_ids":[o["id"] for o in outputs],"header_plaintext_credit":0,
             "full_message_plaintext_credit":0,"isolated_word_credit":0}
    write_json(out/"READING.json",reading)
    lines=["# Exact Hutton body-reset trial summary", "", "Each row closes only its P/source-prefix/group/c16-reset tuple.",
           "The complete ordered P, all origins, rho, and mismatch witnesses are in manifest-pinned generated/TRIAL_ROWS.json.gz.", "",
           "| P | Eligible new checks | Contradictions | Crib hits | Unsupported | Unidentified/capped |", "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for a in alphs:
        c=Counter(t["status"] for t in trials if t["P"]==a["id"])
        lines.append(f"| {a['id']} | {c['CONTRADICTION']+c['CRIB_HIT']} | {c['CONTRADICTION']} | {c['CRIB_HIT']} | {c['INELIGIBLE']} | {c['UNIDENTIFIED']+c['UNKNOWN_CAP']} |")
    (out/"KEY_TRIAL_ROWS.md").write_bytes(("\n".join(lines)+"\n").encode("utf-8"))
    fresh_command(root,out)
    manifest(out)
    print(json.dumps({"stage":"actual","accounting":accounting,"generated_bodies":len(outputs),
                      "reading_status":reading["status"],"source":inputs["source"]}))

COMPACT = ["INPUTS.json","CONTROLS.json","PREPARED.json","ACTUAL_STARTED.json",
           "ACCOUNTING.json","RESULT.json","READING.json","KEY_TRIAL_ROWS.md","FRESH_REGEN.md"]
BULK = ["SOURCE_SNAPSHOT.py","FRESH_CONTROLS.json.gz","CRIB_ROWS.json.gz",
        "TRIAL_ROWS.json.gz","BODY_OUTPUTS.json.gz"]


def fresh_command(root,out):
    text = """# Fresh reproduction only

Never rerun the pinned actual directory. Use an absent fresh output directory,
with the exact held source, Python standard library, original registry/source
pins and unchanged instruction pins. No historical code import or execution.

```powershell
python -X utf8 scripts/tier1_sampo_body_hutton83.py --stage controls --root '{root}' --out '{fresh}'
python -X utf8 scripts/tier1_sampo_body_hutton83.py --stage prepare --root '{root}' --out '{fresh}'
python -X utf8 scripts/tier1_sampo_body_hutton83.py --stage actual --root '{root}' --out '{fresh}'
python -X utf8 scripts/tier1_sampo_body_hutton83.py --stage verify --root '{root}' --out '{fresh}'
```

Controls use deterministic explicit rank vectors, no random seed or packages.
Source preparation consumes only the pinned selected-field array and its four
metadata receipts; no raw CSV/WAK. Actual reads canonical messages.json once.
The canonical and all source packets were previously exposed; no blinding claim.
Bodies are decoded only for complete crib keys. If any exist, verify and display
UTF-8 body output, actually read each ID, then append a separate reading receipt;
wire metadata passthrough gives no header/full-message plaintext recovery credit.
Manifest lists exact raw stored pins plus uncompressed hashes for gzip outputs.
Manifest itself is excluded from its own hashes and included in compact counts.
""".format(root=str(root).replace("\\","/"),fresh=str(out).replace("\\","/")+"_FRESH")
    (out/"FRESH_REGEN.md").write_bytes(text.encode("utf-8"))


def manifest(out):
    compact = {name:raw_pin(out/name) for name in COMPACT}
    generated = {}
    for name in BULK:
        data=(out/"generated"/name).read_bytes()
        pin={"bytes":len(data),"sha256":sha(data)}
        if name.endswith(".gz"):
            plain=gzip.decompress(data)
            pin.update({"raw_bytes":len(plain),"raw_sha256":sha(plain)})
        generated["generated/"+name]=pin
    write_json(out/"MANIFEST.json",{"schema":"raw_manifest_v1","compact":compact,
        "generated":generated,"source":raw_pin(Path(__file__)),
        "compact_count_including_manifest":len(COMPACT)+1,
        "manifest_self_pin":"excluded; root import receipt may pin it without editing",
        "bulk_ignored":"results/**/generated/","fresh_commands":"FRESH_REGEN.md"})


def verify(out):
    m=read_json(out/"MANIFEST.json")
    assert m["source"]==raw_pin(Path(__file__))
    assert Path(__file__).read_bytes()==(out/"generated"/"SOURCE_SNAPSHOT.py").read_bytes()
    for name,pin in {**m["compact"],**m["generated"]}.items():
        data=(out/name).read_bytes()
        assert {"bytes":len(data),"sha256":sha(data)}=={k:pin[k] for k in ["bytes","sha256"]}
        if "raw_sha256" in pin:
            raw=gzip.decompress(data)
            assert len(raw)==pin["raw_bytes"] and sha(raw)==pin["raw_sha256"]
    assert set(m["compact"])==set(COMPACT) and set(m["generated"])=={"generated/"+n for n in BULK}
    report={"status":"MANIFEST_VERIFIED_WITHOUT_RERUN","source":m["source"],
        "source_LF":b"\r" not in Path(__file__).read_bytes(),
        "compact_count_including_manifest":len(COMPACT)+1,
        "compact_bytes_including_manifest":sum(p["bytes"] for p in m["compact"].values())+(out/"MANIFEST.json").stat().st_size,
        "generated_count":len(BULK),"generated_stored_bytes":sum(p["bytes"] for p in m["generated"].values()),
        "manifest":raw_pin(out/"MANIFEST.json"),"scientific_reruns":0}
    print(json.dumps(report,ensure_ascii=True))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--stage",choices=["controls","prepare","actual","verify"],required=True)
    parser.add_argument("--root",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    if args.stage=="controls":
        if args.out.exists():
            raise ValueError("controls requires absent fresh --out")
        args.out.mkdir(parents=True)
        (args.out/"generated").mkdir()
        controls(args.root,args.out)
    elif args.stage=="prepare":
        prepare(args.root,args.out)
    elif args.stage=="actual":
        actual(args.root,args.out)
    else:
        verify(args.out)


if __name__=="__main__":
    main()
