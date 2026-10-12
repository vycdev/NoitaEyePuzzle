#!/usr/bin/env python3
"""Screen04: one fixed letter-dependent power bank on an83-card deck."""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path
import time

MOD = 83
ALPHABETS = {
    "EN27": "ABCDEFGHIJKLMNOPQRSTUVWXYZ ",
    "FI30": "ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ",
    "EN31": "ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?",
    "FI34": "ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?",
}
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3",
         "east4", "west4", "east5")
GROUPS = {"G24": ("east1", "west1", "east2"),
          "G20": ("east4", "west4", "east5")}
LENGTHS = dict(zip(NAMES, (99, 103, 118, 102, 137, 124, 119, 120, 114)))
CONTEXT = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md",
           "notes/SMALL_ALPHABET_DECK_PLAN_20261012.md",
           "notes/LETTER_POWER_DECK_PLAN_20261012.md", "data/research-map.json",
           "results/tier1_keyword_xgak_20261010/RESULT.json",
           "results/tier1_keyword_shared_swap_deck_20261011/RESULT.json")
AUTHORITY = ("AGENTS.md", "notes/SOLVE_GOAL.md")
RAW_PIN = (834847, "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08")
PACKET_PINS = {
    "COMPACT_PREFIXES.json": (289672, "4625a7eb31d2e3cfd492265eca6a5f81995c79846317ba60b57c703d9c86a61f"),
    "ALPHABETS.json": (3855, "a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08"),
    "RESULT.json": (9460, "e46f305da3af686d29b114ce4e8a3bf806f5d53265b94dda9d608ffe96cf24c3"),
    "INPUTS.json": (3227, "d9f19b03cace03c6cc51c842bf885e0009e12cf0b9715e110a44f22e5f22d3fb"),
    "MANIFEST.json": (2103, "676592272a956dc95fd1ebc4b0dbbd770b2cf45355eef8915e97a40f5c9c328f"),
}
PULL = [tuple(pow(3, p+1, MOD)*i % MOD for i in range(MOD)) for p in range(MOD)]
ASSUMPTIONS = {
    "initial_deck": "D0(i)=i+rho mod83; rho in0..82",
    "letter": "p is exact small-inventory rank; j=s*p+u mod83",
    "key": "rho,s,u inF83; s nonzero; j nonzero for every valid inventory rank",
    "step": "emit D[j]; swap positions0/j; newD[i]=work[3^(p+1)*i mod83]",
    "fixed_bank": "base3 and exponentp+1 fixed; theme association is only a hypothesis",
    "crib_derivation": "enumerate83rho; knownp gives each observed selectedj; first two distinctp identify s,u",
    "rank_gap": "constant-letter crib is UNIDENTIFIED; no parameter completion",
    "inverse": "j=currentD inverse(card); p=(j-u)/s mod83; same update",
    "invalid_extension": "p outsideN is INVALID; retain numeric0..82 and SAME power formula for diagnostic continuation",
    "frame": "c0 opaque metadata; c1 event0; common reset; header15 text carries; no body reset",
    "no_repeat": "all valid selectedj nonzero and all pulls fix0; applies between text emissions",
    "evidence": "shared-group check is compatibility; no independent plaintext confirmation",
    "credit": "numeric replay is not ordinary text re-encryption; c0 earns0 plaintext credit",
    "scope": "narrow finite XGAK-style power bank; no general deck exclusion, authorship, flatness or mod101 claim",
    "context_guard": "source/settings/packet/AGENTS/SOLVE held; mutable progress notes only provenance",
    "actual_cap_seconds": 3600,
}
def sha(data):
    return hashlib.sha256(data).hexdigest()
def pin(path):
    raw = Path(path).read_bytes()
    return {"bytes": len(raw), "sha256": sha(raw)}
def dump(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes((json.dumps(obj, ensure_ascii=True, sort_keys=True, indent=2)+"\n").encode("ascii"))
def load(path):
    return json.loads(Path(path).read_bytes().decode("utf-8-sig"))
def integer(value):
    return type(value) is int
def reciprocal(x):
    if x % MOD == 0:
        raise ValueError("zero inverse")
    return pow(x, 81, MOD)
def require_pin(path, expected):
    got = pin(path)
    if (got["bytes"], got["sha256"]) != tuple(expected):
        raise ValueError("pin mismatch: " + str(path))
    return got
def initial(rho):
    return [(i+rho) % MOD for i in range(MOD)]
def update(deck, j, p):
    work = list(deck)
    work[0], work[j] = work[j], work[0]
    return [work[i] for i in PULL[p]]
def admissible(key, n):
    rho, s, u = key
    return (all(integer(x) and 0 <= x < MOD for x in key) and s != 0
            and all((s*p+u) % MOD != 0 for p in range(n)))
def encrypt_ranks(ranks, key):
    rho, s, u = key
    deck = initial(rho)
    result = []
    for p in ranks:
        j = (s*p+u) % MOD
        result.append(deck[j])
        deck = update(deck, j, p)
    return result
def decode(labels, key):
    rho, s, u = key
    deck = initial(rho)
    ranks = []
    rs = reciprocal(s)
    for value in labels:
        j = deck.index(value)
        p = (j-u)*rs % MOD
        ranks.append(p)
        deck = update(deck, j, p)
    return ranks
def observed_cuts(labels, ranks, rho):
    deck = initial(rho)
    cuts = []
    for value, p in zip(labels, ranks):
        j = deck.index(value)
        cuts.append(j)
        deck = update(deck, j, p)
    return cuts
def first_distinct(ranks):
    for i in range(len(ranks)):
        for j in range(i+1, len(ranks)):
            if ranks[i] != ranks[j]:
                return i, j
    return None
def derive(labels, ranks, rho, n):
    basis = first_distinct(ranks)
    if basis is None:
        return {"status": "UNIDENTIFIED", "rho": rho, "basis": None}
    cuts = observed_cuts(labels, ranks, rho)
    i, j = basis
    s = (cuts[i]-cuts[j])*reciprocal(ranks[i]-ranks[j]) % MOD
    u = (cuts[i]-s*ranks[i]) % MOD
    key = (rho, s, u)
    record = {"rho": rho, "basis": basis, "key": key, "selected_cuts": cuts}
    if not admissible(key, n):
        record.update(status="INADMISSIBLE_KEY", s_zero=s == 0,
                      zero_cuts=[p for p in range(n) if (s*p+u) % MOD == 0])
        return record
    expected = [(s*p+u) % MOD for p in ranks]
    mismatch = next((t for t, (x,y) in enumerate(zip(expected,cuts)) if x != y), None)
    if mismatch is not None:
        record.update(status="CONTRADICTION", witness={"event": mismatch,
                      "expected_cut": expected[mismatch], "observed_cut": cuts[mismatch],
                      "observed_card": labels[mismatch]})
    else:
        record["status"] = "CRIB_FIT"
    return record
def recover(labels, ranks, n):
    return [tuple(record["key"]) for rho in range(MOD)
            if (record := derive(labels,ranks,rho,n))["status"] == "CRIB_FIT"]


def literal_oracle(ranks, key):
    """Independent explicit swap, multiplication, and reverse-state check."""
    rho, s, u = key
    deck = [(rho+i) % 83 for i in range(83)]
    labels, reverse_ok = [], True
    for p in ranks:
        before = list(deck)
        cut = (s*p+u) % 83
        labels.append(before[cut])
        work = list(before)
        work[cut] = before[0]
        work[0] = before[cut]
        multiplier = pow(3,p+1,83)
        deck = [work[multiplier*i % 83] for i in range(83)]
        undo = [deck[pow(multiplier,81,83)*i % 83] for i in range(83)]
        undo[0], undo[cut] = undo[cut], undo[0]
        reverse_ok = reverse_ok and undo == before and len(set(deck)) == 83
    return labels, reverse_ok
def controls():
    rows, planted = [], []
    def check(name, condition, **details):
        if not condition:
            raise AssertionError(name)
        rows.append({"name":name,"status":"PASS",**details})
    check("exact_literal_orders", [len(p) for p in ALPHABETS.values()] == [27,30,31,34]
          and all(len(p)==len(set(p)) for p in ALPHABETS.values()))
    for index, (aid, alphabet) in enumerate(ALPHABETS.items()):
        key = ((6,3,22),(18,5,19),(44,7,24),(65,11,36))[index]
        n = len(alphabet)
        ranks = [1,5,1,2,5,7,1,8,5,9,2,6,1,3,3,4,5,5,7,2,1,0,8,9] + list(range(n)) + [n-1,0,1,0,2,n-2]
        labels, reverse_ok = literal_oracle(ranks,key)
        recovered = recover(labels[:24],ranks[:24],n)
        check("fresh_exact_three_parameter_key_and_fulltext_"+aid,
              admissible(key,n) and recovered == [key] and decode(labels,key)==ranks,
              key=list(key),unique_complete_keys=len(recovered),crib_events=24,events=len(ranks))
        check("independent_literal_step_and_inverse_"+aid,
              reverse_ok and encrypt_ranks(ranks,key)==labels)
        rho,s,u = key
        cuts = observed_cuts(labels,ranks,rho)
        check("all_letter_cuts_and_repeated_letter_consistency_"+aid,
              len({(s*p+u)%83 for p in range(n)})==n and
              all((s*p+u)%83 != 0 for p in range(n)) and
              cuts == [(s*p+u)%83 for p in ranks] and
              all(cuts[t]==cuts[0] for t,p in enumerate(ranks) if p==ranks[0]))
        check("valid_text_no_adjacent_repeat_"+aid,
              all(x!=y for x,y in zip(labels,labels[1:])))
        wrong=(rho+1)%83
        check("wrong_rho_not_a_whole_crib_key_"+aid,
              derive(labels[:24],ranks[:24],wrong,n)["status"] != "CRIB_FIT"
              and decode(labels,(wrong,s,u)) != ranks)
        corrupt=labels[:24]
        corrupt[20]=(corrupt[20]+1)%83
        check("later_known_card_corruption_"+aid, not recover(corrupt,ranks[:24],n))
        check("metadata_common_reset_"+aid,
              decode(([0]+labels)[1:],key)==ranks and decode(([82]+labels)[1:],key)==ranks
              and encrypt_ranks(ranks,key)==encrypt_ranks(ranks,key))
        check("header15_state_carry_"+aid,
              decode(labels,key)[15:]==ranks[15:] and decode(labels[15:],key)!=ranks[15:])
        planted.append({"alphabet_id":aid,"key":list(key),"ranks":ranks,"labels":labels,
                        "fulltext":"".join(alphabet[p] for p in ranks),
                        "fulltext_utf8_sha256":sha("".join(alphabet[p] for p in ranks).encode("utf-8"))})
    key=(18,5,19)
    check("empty_singleton_two_three_events",
          all(decode(encrypt_ranks([1,5,1][:length],key),key)==[1,5,1][:length]
              for length in (0,1,2,3)))
    short=[1,5]
    check("short_crib_compatibility_not_unique_confirmation",
          key in recover(encrypt_ranks(short,key),short,30)
          and len(recover(encrypt_ranks(short,key),short,30))>1)
    constant=[2]*8
    check("constant_letter_rank_gap",
          all(derive(encrypt_ranks(constant,key),constant,rho,30)["status"]=="UNIDENTIFIED"
              for rho in range(83)))
    check("earliest_distinct_letter_basis",first_distinct([4,4,7,9])==(0,2))
    check("reject_zero_s_or_any_valid_zero_cut",
          not admissible((0,0,1),27) and not admissible((0,1,0),27)
          and not admissible((0,1,57),27) and admissible(key,30))
    # The declared numeric extension includes identity powers and zero-cut events.
    numeric=[1,29,30,40,46,82,1]
    numeric_labels=encrypt_ranks(numeric,key)
    check("invalid_numeric_extension_roundtrip_without_plaintext_credit",
          decode(numeric_labels,key)==numeric and literal_oracle(numeric,key)[0]==numeric_labels
          and [t for t,p in enumerate(numeric) if p>=30]==[2,3,4,5])
    check("numeric_zero_cut_may_repeat_but_valid_letters_cannot",
          (key[1]*46+key[2])%83==0 and numeric_labels[4]==numeric_labels[3])
    check("fixed_power_bank_order_and_valid_letter_distinction",
          pow(3,41,83)==1 and len({pow(3,p+1,83) for p in range(34)})==34
          and all(PULL[p][0]==0 for p in range(83)))
    return {"status":"PASS","check_count":len(rows),"checks":rows,"planted":planted,
            "exact_complete_key_recoveries":4,"exact_fulltext_recoveries":4,
            "fresh_control_keys_distinct_from_screen01":True,
            "freshness":"four new known-key controls; not blind unknown-deck recovery",
            "canonical_reads":0}


def validate_source(compact, inventory_packet):
    rows=inventory_packet.get("inventories") if isinstance(inventory_packet,dict) else None
    if not isinstance(rows,list) or [r.get("id") for r in rows] != list(ALPHABETS):
        raise ValueError("inventory schema/order")
    for row in rows:
        chars=ALPHABETS[row["id"]]
        if row.get("characters") != chars or not integer(row.get("size")) or row["size"] != len(chars):
            raise ValueError("literal inventory")
        if row.get("codepoints") != ["U+%04X"%ord(c) for c in chars] or row.get("UTF8_sha256") != sha(chars.encode("utf-8")):
            raise ValueError("inventory metadata")
    if not isinstance(compact,dict) or compact.get("inventories") != rows or not isinstance(compact.get("hypotheses"),list):
        raise ValueError("source schema/repeated inventories")
    hypotheses=compact["hypotheses"]
    seen=set()
    eligible={aid:0 for aid in ALPHABETS}
    ids=set()
    for h in hypotheses:
        if not isinstance(h,dict) or not isinstance(h.get("id"),str) or h["id"] in ids:
            raise ValueError("source ID")
        ids.add(h["id"])
        group=h.get("group")
        if group not in GROUPS or h.get("members") != list(GROUPS[group]):
            raise ValueError("source group")
        if not integer(h.get("canonical_start")) or h["canonical_start"] != 1:
            raise ValueError("source frame")
        capacity=24 if group=="G24" else 20
        text=h.get("text")
        if not isinstance(text,str) or not text or not integer(h.get("length")) or h["length"] != len(text):
            raise ValueError("integer character count")
        if not integer(h.get("capacity")) or h["capacity"] != capacity or len(text)>capacity:
            raise ValueError("source capacity")
        if h.get("UTF8_sha256") != sha(text.encode("utf-8")) or (group,text) in seen:
            raise ValueError("source hash/dedup")
        seen.add((group,text))
        if not isinstance(h.get("origins"),list) or not h["origins"]:
            raise ValueError("source origins")
        if type(h.get("shorter_than_group_capacity")) is not bool or h["shorter_than_group_capacity"] != (len(text)<capacity):
            raise ValueError("short source preservation")
        expected=[aid for aid,chars in ALPHABETS.items() if set(text)<=set(chars)]
        if h.get("eligible_inventory_ids") != expected:
            raise ValueError("source eligibility")
        missing=h.get("unsupported_by_inventory")
        if not isinstance(missing,dict) or not set(missing)<=set(ALPHABETS):
            raise ValueError("unsupported inventory IDs")
        for aid,chars in ALPHABETS.items():
            if not isinstance(missing.get(aid,[]),list) or set(missing.get(aid,[])) != set(text)-set(chars):
                raise ValueError("unsupported set, including missing nonempty entry")
        for aid in expected:
            eligible[aid]+=1
    return hypotheses,eligible
def packet(root):
    directory=root/"results/small_plaintext_cribs_20261012"
    for name,expected in PACKET_PINS.items():
        require_pin(directory/name,expected)
    hypotheses,eligible=validate_source(load(directory/"COMPACT_PREFIXES.json"),load(directory/"ALPHABETS.json"))
    if len(hypotheses)!=219 or eligible!={"EN27":99,"FI30":145,"EN31":130,"FI34":188}:
        raise ValueError("selected source counts")
    return hypotheses,eligible
def parser_controls():
    inventories=[{"id":aid,"characters":p,"size":len(p),"codepoints":["U+%04X"%ord(c) for c in p],
                  "UTF8_sha256":sha(p.encode("utf-8"))} for aid,p in ALPHABETS.items()]
    text="\u00c4BBA"
    h={"id":"CONTROL","group":"G24","members":list(GROUPS["G24"]),"canonical_start":1,
       "capacity":24,"text":text,"length":4,"UTF8_sha256":sha(text.encode("utf-8")),
       "origins":[{"id":"control"}],"shorter_than_group_capacity":True,
       "eligible_inventory_ids":["FI30","FI34"],"unsupported_by_inventory":{"EN27":["\u00c4"],"EN31":["\u00c4"]}}
    compact={"inventories":inventories,"hypotheses":[h]}
    validate_source(compact,{"inventories":inventories})
    rows=[{"name":"exact_integer_count_and_sparse_source_contract","status":"PASS"}]
    for field,value in (("length",True),("length",5),("canonical_start",16),
                        ("unsupported_by_inventory",{"EN27":["\u00c4"]})):
        wrong=json.loads(json.dumps(compact))
        wrong["hypotheses"][0][field]=value
        try:
            validate_source(wrong,{"inventories":inventories})
        except ValueError:
            rows.append({"name":"reject_parser_"+field+"_"+repr(value),"status":"PASS"})
        else:
            raise AssertionError("bad source contract accepted")
    return rows
def write_generated(path,obj):
    raw=(json.dumps(obj,ensure_ascii=True,separators=(",",":"))+"\n").encode("ascii")
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(gzip.compress(raw,mtime=0))
    return {"stored":pin(path),"uncompressed_bytes":len(raw),"uncompressed_sha256":sha(raw)}
def run_controls(out):
    result=controls()
    extra=parser_controls()
    result["checks"].extend(extra)
    result["check_count"]+=len(extra)
    source=Path(__file__).read_bytes()
    result["source_pin"]={"bytes":len(source),"sha256":sha(source),"ASCII":source.isascii(),
                          "CR_bytes":source.count(b"\r"),"BOM":source.startswith(b"\xef\xbb\xbf")}
    dump(out/"CONTROLS.json",result)
    (out/"generated").mkdir(parents=True,exist_ok=True)
    (out/"generated/SOURCE_SNAPSHOT.py").write_bytes(source)
    print(json.dumps({"status":"PASS","checks":result["check_count"],"exact_complete_keys":4,
                      "exact_fulltexts":4,"canonical_reads":0,"source_pin":result["source_pin"]}))
def run_prepare(root,out):
    control=load(out/"CONTROLS.json")
    source_pin=pin(Path(__file__))
    if control["status"]!="PASS" or control["source_pin"]["sha256"]!=source_pin["sha256"]:
        raise ValueError("final controlled source not held")
    hypotheses,eligible=packet(root)
    snapshots={}
    context_pins={}
    for relative in CONTEXT:
        raw=(root/relative).read_bytes()
        context_pins[relative]={"bytes":len(raw),"sha256":sha(raw)}
        snapshots[relative]={"raw_base64":base64.b64encode(raw).decode("ascii"),"pin":context_pins[relative]}
    snapshot_pin=write_generated(out/"generated/CONTEXT_SNAPSHOTS.json.gz",snapshots)
    inputs={"source_pin":source_pin,"context_pins":context_pins,
            "strict_current_authority_files":list(AUTHORITY),
            "mutable_context_policy":"IDEAS/progress plans/map/old receipt bytes are saved provenance, not actual-launch equality guards",
            "packet_pins":{name:pin(root/"results/small_plaintext_cribs_20261012"/name) for name in PACKET_PINS},
            "settings":ASSUMPTIONS,"alphabet_orders":ALPHABETS,
            "context_snapshot_pin":snapshot_pin,"canonical_expected_pin":{"bytes":RAW_PIN[0],"sha256":RAW_PIN[1]},

            "canonical_reads":0,"dependencies":"Python standard library only; no random seed",
            "all_nine_previously_exposed":True}
    dump(out/"INPUTS.json",inputs)
    gaps=sum(first_distinct([ALPHABETS[aid].index(c) for c in h["text"]]) is None
             for h in hypotheses for aid in h["eligible_inventory_ids"])
    prepared={"status":"READY_WAIT_ROOT_LAUNCH","hypotheses":219,"eligible":eligible,
              "supported_pairs":sum(eligible.values()),"nominal_pairs":876,
              "rho_branches":83,"source_rank_gap_pairs":gaps,"canonical_reads":0,
              "source_pin":source_pin}
    dump(out/"PREPARE.json",prepared)
    print(json.dumps(prepared))
def held(root,out):
    inputs=load(out/"INPUTS.json")
    expected=inputs["source_pin"]
    require_pin(Path(__file__),(expected["bytes"],expected["sha256"]))
    for relative in AUTHORITY:
        expected=inputs["context_pins"][relative]
        require_pin(root/relative,(expected["bytes"],expected["sha256"]))
    if inputs["settings"]!=ASSUMPTIONS or inputs["alphabet_orders"]!=ALPHABETS:
        raise ValueError("scientific settings changed")
    for name,expected in inputs["packet_pins"].items():
        require_pin(root/"results/small_plaintext_cribs_20261012"/name,(expected["bytes"],expected["sha256"]))
    control=load(out/"CONTROLS.json")
    if control["status"]!="PASS" or control["exact_complete_key_recoveries"]!=4 or control["source_pin"]["sha256"]!=inputs["source_pin"]["sha256"]:
        raise ValueError("four exact controlled keys not held")
    return inputs



def run_actual(root,out):
    started=time.time()
    if time.gmtime()[:6] >= (2026,10,14,18,45,18):
        raise TimeoutError("hard goal deadline reached; no canonical launch")
    inputs=held(root,out)
    prepared=load(out/"PREPARE.json")
    if prepared["canonical_reads"]!=0:
        raise ValueError("preparation already accessed canonical input")
    hypotheses,_=packet(root)
    with (out/"ACTUAL_STARTED.json").open("xb") as handle:
        handle.write((json.dumps({"attempt":1,"UTC_start":time.strftime("%Y-%m-%d %H:%M:%S UTC",time.gmtime()),
                                  "source_pin":inputs["source_pin"]})+"\n").encode("ascii"))
    # Exactly one canonical read begins after the source, authority and packet gate.
    raw=(root/"data/derived/messages.json").read_bytes()
    if (len(raw),sha(raw))!=RAW_PIN:
        raise ValueError("canonical raw pin")
    data=json.loads(raw.decode("utf-8-sig"))
    if not isinstance(data,dict) or not isinstance(data.get("messages"),dict) or set(data["messages"])!=set(NAMES):
        raise ValueError("canonical nine-message schema")
    messages={}
    for name in NAMES:
        record=data["messages"][name]
        values=record.get("values") if isinstance(record,dict) else None
        if not isinstance(values,list) or len(values)!=LENGTHS[name] or not all(integer(v) and 0<=v<83 for v in values):
            raise ValueError("canonical integer labels/length")
        messages[name]=values
    counts={"nominal_rho_branches":0,"unsupported_branches":0,"source_rank_gap_branches":0,
            "new_actual_complete_branches":0,"inadmissible_keys":0,"contradictions":0,
            "crib_fit_branches":0,"group_known_events_verified":0,"prior_negative_reuses":0,
            "numeric_full_roundtrips":0,"ordinary_full_checks":0,
            "ordinary_header_checks":0,"ordinary_body_checks":0}
    rows,pairs,candidates,outputs=[],[],{},[]
    by_alphabet={}
    for aid,alphabet in ALPHABETS.items():
        n=len(alphabet)
        per={"supported_pairs":0,"unsupported_pairs":0,"rank_gap_pairs":0,
             "actual_branches":0,"inadmissible":0,"contradictions":0,"fits":0}
        for h in hypotheses:
            counts["nominal_rho_branches"]+=83
            pair={"hypothesis_id":h["id"],"group":h["group"],"alphabet_id":aid,"length":len(h["text"]),
                  "source_ref":"COMPACT_PREFIXES.json#"+h["id"]}
            missing=sorted(set(h["text"])-set(alphabet))
            if missing:
                pair.update(status="UNSUPPORTED",missing_codepoints=[ord(c) for c in missing])
                counts["unsupported_branches"]+=83
                per["unsupported_pairs"]+=1
                pairs.append(pair)
                continue
            per["supported_pairs"]+=1
            ranks=[alphabet.index(c) for c in h["text"]]
            pair["basis"]=first_distinct(ranks)
            if pair["basis"] is None:
                pair["status"]="UNIDENTIFIED"
                pair["known_ranks"]=sorted(set(ranks))
                counts["source_rank_gap_branches"]+=83
                per["rank_gap_pairs"]+=1
                pairs.append(pair)
                continue
            pair["status"]="CHECKED_83_COMPLETE_RHO_BRANCHES"
            pairs.append(pair)
            members=GROUPS[h["group"]]
            labels=messages[members[0]][1:1+len(ranks)]
            for rho in range(83):
                if time.time()-started>=3600 or time.gmtime()[:6]>=(2026,10,14,18,45,18):
                    raise TimeoutError("cap/deadline; unfinished scope remains UNKNOWN")
                row=derive(labels,ranks,rho,n)
                row.update(hypothesis_id=h["id"],group=h["group"],alphabet_id=aid)
                rows.append(row)
                counts["new_actual_complete_branches"]+=1
                per["actual_branches"]+=1
                if row["status"]=="INADMISSIBLE_KEY":
                    counts["inadmissible_keys"]+=1
                    per["inadmissible"]+=1
                elif row["status"]=="CONTRADICTION":
                    counts["contradictions"]+=1
                    per["contradictions"]+=1
                elif row["status"]=="CRIB_FIT":
                    counts["crib_fit_branches"]+=1
                    per["fits"]+=1
                    key=tuple(row["key"])
                    known_labels,reverse_ok=literal_oracle(ranks,key)
                    if not reverse_ok:
                        raise AssertionError("literal known-crib inverse")
                    for member in members:
                        if known_labels!=messages[member][1:1+len(ranks)]:
                            raise AssertionError("whole known crib/group mismatch")
                    counts["group_known_events_verified"]+=len(ranks)*len(members)
                    candidates.setdefault((aid,key),[]).append({"hypothesis_id":h["id"],"group":h["group"],
                                                               "length":len(ranks)})
                else:
                    raise AssertionError("complete branch became unidentified")
        by_alphabet[aid]=per
    keys=[]
    for index,((aid,key),hits) in enumerate(sorted(candidates.items()),1):
        kid="LPD%04d"%index
        alphabet=ALPHABETS[aid]
        keys.append({"id":kid,"alphabet_id":aid,"key":list(key),"hits":hits})
        for name in NAMES:
            observed=messages[name][1:]
            ranks=decode(observed,key)
            if encrypt_ranks(ranks,key)!=observed:
                raise AssertionError("extended numeric replay")
            counts["numeric_full_roundtrips"]+=1
            invalid=[{"event":t,"rank":p} for t,p in enumerate(ranks) if p>=len(alphabet)]
            text="".join(alphabet[p] if p<len(alphabet) else "[INVALID:%02d]"%p for p in ranks)
            ordinary=not invalid
            if ordinary:
                rebuilt=[alphabet.index(c) for c in text]
                reencrypted,reverse_ok=literal_oracle(rebuilt,key)
                if not reverse_ok or reencrypted!=observed or reencrypted[:15]!=observed[:15] or reencrypted[15:]!=observed[15:]:
                    raise AssertionError("ordinary text full/header/body reencryption")
                for field in ("ordinary_full_checks","ordinary_header_checks","ordinary_body_checks"):
                    counts[field]+=1
            outputs.append({"id":kid+"/"+name,"key_id":kid,"message":name,"alphabet_id":aid,
                            "ranks":ranks,"text":text,"text_utf8_sha256":sha(text.encode("utf-8")),
                            "invalid":invalid,"numeric_roundtrip":True,"ordinary_full_header_body":ordinary,
                            "header_events":15,"body_state":"carried","c0_metadata":messages[name][0],
                            "c0_plaintext_credit":0})
    assert counts["nominal_rho_branches"]==(counts["unsupported_branches"]+counts["source_rank_gap_branches"]
                                           +counts["new_actual_complete_branches"])

    assert counts["new_actual_complete_branches"]==(counts["inadmissible_keys"]+counts["contradictions"]
                                                    +counts["crib_fit_branches"])
    generated={
        "TRIAL_ROWS.json.gz":write_generated(out/"generated/TRIAL_ROWS.json.gz",rows),
        "PAIR_DISPOSITIONS.json.gz":write_generated(out/"generated/PAIR_DISPOSITIONS.json.gz",pairs),
        "OUTPUTS.json.gz":write_generated(out/"generated/OUTPUTS.json.gz",outputs),
    }
    dump(out/"KEYS.json",keys)
    dump(out/"READING_HANDOFF.json",{"status":"STOP_FOR_READING" if outputs else "NO_OUTPUTS",
          "generated_texts":len(outputs),"displayed_texts":0,"read_texts":0,"automatic_language_claim":False,
          "output_file":"generated/OUTPUTS.json.gz","output_pin":generated["OUTPUTS.json.gz"],
          "outputs":[{"id":r["id"],"text_utf8_sha256":r["text_utf8_sha256"],"events":len(r["ranks"]),
                      "invalid_count":len(r["invalid"]),"ordinary_full_header_body":r["ordinary_full_header_body"]}
                     for r in outputs]})
    result={"status":"CRIB_HIT_READING_PENDING" if keys else "NOTHING",
            "counts":counts,"by_alphabet":by_alphabet,"assumptions":ASSUMPTIONS,
            "alphabet_orders":ALPHABETS,"source_pin":inputs["source_pin"],"canonical_pin":{"bytes":len(raw),"sha256":sha(raw)},
            "unique_complete_keys":len(keys),"generated_outputs":len(outputs),"displayed_outputs":0,"read_outputs":0,
            "actual_attempts":1,"canonical_reads":1,"caps":0,"elapsed_seconds":time.time()-started,
            "generated_pins":generated,"context_snapshot_pin":inputs["context_snapshot_pin"],
            "limitations":"only the exact fixed power bank/initial rotations/inventories/source hypotheses/frame; no whole deck exclusion"}
    dump(out/"RESULT.json",result)
    print(json.dumps({"status":result["status"],"counts":counts,"keys":len(keys),"outputs":len(outputs),
                      "elapsed_seconds":result["elapsed_seconds"]}))
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--mode",choices=("controls","prepare","actual"),required=True)
    parser.add_argument("--root",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    if args.mode=="controls":
        run_controls(args.out)
    else:
        if args.root is None:
            parser.error("--root required")
        try:
            (run_prepare if args.mode=="prepare" else run_actual)(args.root,args.out)
        except TimeoutError as error:
            dump(args.out/"CAPPED_UNKNOWN.json",{"status":"UNKNOWN","reason":str(error),
                 "no_scope_exclusion":True,"attempt_not_retried":True})
            raise

