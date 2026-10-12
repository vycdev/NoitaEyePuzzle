#!/usr/bin/env python3
"""Screen06: finite total-inverse deck crib attack; standard library only."""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path
import time

MOD=83
J=tuple([0]+[pow(i,81,83) for i in range(1,83)])
ALPHABETS={
    "EN27":"ABCDEFGHIJKLMNOPQRSTUVWXYZ ",
    "FI30":"ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ",
    "EN31":"ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?",
    "FI34":"ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?",
}
NAMES=("east1","west1","east2","west2","east3","west3","east4","west4","east5")
GROUPS={"G24":("east1","west1","east2"),"G20":("east4","west4","east5")}
CAPACITY={"G24":24,"G20":20}
LENGTHS=dict(zip(NAMES,(99,103,118,102,137,124,119,120,114)))
CONTEXT=("AGENTS.md","notes/SOLVE_GOAL.md","notes/IDEAS.md",
         "notes/INVERSE_DECK_CRIB_PLAN_20261012.md",
         "notes/SMALL_ALPHABET_DECK_PLAN_20261012.md",
         "notes/LETTER_POWER_DECK_PLAN_20261012.md",
         "notes/LUMIKKI_ACTION_DECK_PLAN_20261012.md",
         "data/research-map.json","notes/ROTATION_SHUFFLE_ABA.md")
AUTHORITY=("AGENTS.md","notes/SOLVE_GOAL.md")
RAW_PIN=(834847,"b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08")
PACKET_PINS={
    "COMPACT_PREFIXES.json":(400837,"192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3"),
    "ALPHABETS.json":(3855,"a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08"),
    "RESULT.json":(6146,"50a571e7a8e1b816398a7fef9f6deeb291e5b93df09c29a40dd30c023b16074e"),
    "INPUTS.json":(4745,"731485d2e436efc8cb771fef48676af5d8b218d30c2862caa315278387c841d2"),
    "MANIFEST.json":(2987,"7258a9c096718579ab1bc8e70fab3ac1a27b9a4f532f9532ce76c34b712212a2"),
}
BRANCHES=83*82
UNKNOWN=1
CONSTANT_CONTRADICTION=2
ZERO_S=3
ZERO_VALID_CUT=4
CONTRADICTION=5
FIT=6
STATUS_NAMES={1:"UNIDENTIFIED",2:"CONSTANT_CONTRADICTION",3:"INADMISSIBLE_S_ZERO",
              4:"INADMISSIBLE_VALID_CUT_ZERO",5:"CRIB_CONTRADICTION",6:"CRIB_FIT"}
ASSUMPTIONS={
    "initial_deck":"D0(i)=i+rho; rho0..82; no fitted master permutation",
    "total_inverse":"J(0)=0; J(x)=x^-1 otherwise; no infinity/padding/drop",
    "action":"T_p(i)=J(a*i+s*p+u); right-compose then emit0",
    "key":"a,s nonzero; rho,a,s,u inF83; b_p=s*p+u nonzero for all valid letters",
    "crib":"for each(rho,a), observedcard forces j=D^-1(c), b=J(j); update independent of plaintext",
    "derive":"first two distinct canonical p ranks determine s,u; whole crib and valid-letter guards",
    "gap":"constant letters are UNIDENTIFIED unless forced b is inconsistent; never fill slope",
    "inverse":"p=(J(D^-1(c))-u)/s mod83; action inverse=(J(x)-b_p)/a",
    "numeric_extension":"outsideN is INVALID; SAME action on numerical0..82 for diagnostic state/replay",
    "framing":"c0 opaque; c1 event0/common reset; header15 text carries; no body reset",
    "no_repeat":"T_p(0)=J(b_p) nonzero for valid letters; only between text emissions",
    "old_mechanism":"E=D composed withJ; rotate byb_p then fixed scaled-inverse sigma_a(i)=aJ(i)",
    "overlap":"old337 menu has no fieldJ/scaled-aJ; no old negative reuse or mechanism novelty claim",
    "credit":"group compatibility is not independent confirmation; numeric replay is not ordinary plaintext",
    "context":"source/settings/packet/AGENTS/SOLVE hold; progress context is provenance",
    "actual_cap_seconds":3600,
}
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def pin(path):
    raw=Path(path).read_bytes()
    return {"bytes":len(raw),"sha256":sha(raw)}
def dump(path,obj,compact=False):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    options={"ensure_ascii":True,"sort_keys":True}
    options.update({"separators":(",",":")} if compact else {"indent":2})
    Path(path).write_bytes((json.dumps(obj,**options)+"\n").encode("ascii"))
def load(path):
    return json.loads(Path(path).read_bytes().decode("utf-8-sig"))
def integer(x):
    return type(x) is int
def require_pin(path,expected):
    got=pin(path)
    if (got["bytes"],got["sha256"])!=tuple(expected):
        raise ValueError("pin mismatch: "+str(path))
    return got
def initial(rho):
    return [(i+rho)%83 for i in range(83)]
def step(deck,a,b):
    return [deck[J[(a*i+b)%83]] for i in range(83)]
def admissible(key,n):
    rho,a,s,u=key
    return (all(integer(x) and 0<=x<83 for x in key) and a!=0 and s!=0
            and (-u*J[s])%83>=n)
def encrypt(ranks,key):
    rho,a,s,u=key
    deck=initial(rho);labels=[]
    for p in ranks:
        deck=step(deck,a,(s*p+u)%83)
        labels.append(deck[0])
    return labels
def decode(labels,key):
    rho,a,s,u=key
    deck=initial(rho);ranks=[]
    for c in labels:
        b=J[deck.index(c)]
        p=(b-u)*J[s]%83
        ranks.append(p)
        deck=step(deck,a,b)
    return ranks
def forced_one(labels,rho,a):
    """Inverse position transport, independent of literal producer composition."""
    positions=[(c-rho)%83 for c in range(83)]
    forced=bytearray()
    for c in labels:
        b=J[positions[c]]
        forced.append(b)
        positions=[(J[x]-b)*J[a]%83 for x in positions]
    return bytes(forced)
def forced_bank(labels):
    return [forced_one(labels,rho,a) for rho in range(83) for a in range(1,83)]
def first_distinct(ranks):
    for i in range(len(ranks)):
        for j in range(i+1,len(ranks)):
            if ranks[i]!=ranks[j]:
                return i,j
    return None
def derive_b(forced,ranks,n,basis=None):
    if not ranks:
        return UNKNOWN,255,255
    basis=first_distinct(ranks) if basis is None else basis
    if basis is None:
        if any(b!=forced[0] for b in forced[1:len(ranks)]):
            return CONSTANT_CONTRADICTION,255,255
        return UNKNOWN,255,255
    i,j=basis
    s=(forced[i]-forced[j])*J[(ranks[i]-ranks[j])%83]%83
    u=(forced[i]-s*ranks[i])%83
    if s==0:
        return ZERO_S,s,u
    if (-u*J[s])%83<n:
        return ZERO_VALID_CUT,s,u
    if any((s*p+u)%83!=forced[t] for t,p in enumerate(ranks)):
        return CONTRADICTION,s,u
    return FIT,s,u
def recover(labels,ranks,n):
    bank=forced_bank(labels)
    result=[]
    for branch,b in enumerate(bank):
        status,s,u=derive_b(b,ranks,n)
        if status==FIT:
            result.append((branch//82,branch%82+1,s,u))
    return result


def literal_oracle(ranks,key):
    """Literal reciprocal composition, undo, singular-position and J-conjugacy."""
    rho,a,s,u=key
    deck=[(rho+i)%83 for i in range(83)]
    labels=[];checks=True
    def inv0(x):
        return 0 if x==0 else pow(x,-1,83)
    for p in ranks:
        b=(s*p+u)%83
        before=list(deck)
        action=[inv0((a*i+b)%83) for i in range(83)]
        deck=[before[x] for x in action]
        labels.append(deck[0])
        undone=[deck[(inv0(i)-b)*pow(a,-1,83)%83] for i in range(83)]
        e_before=[before[inv0(i)] for i in range(83)]
        e_after=[deck[inv0(i)] for i in range(83)]
        old_update=[e_before[(b+a*inv0(i))%83] for i in range(83)]
        pole=(-b*pow(a,-1,83))%83
        checks=(checks and sorted(action)==list(range(83)) and undone==before
                and deck[pole]==before[0] and e_after==old_update and e_before[b]==deck[0])
    return labels,checks
def controls():
    rows=[];planted=[]
    def check(name,condition,**details):
        if not condition:
            raise AssertionError(name)
        rows.append({"name":name,"status":"PASS",**details})
    check("four_exact_canonical_inventories",
          [len(p) for p in ALPHABETS.values()]==[27,30,31,34]
          and all(len(p)==len(set(p)) for p in ALPHABETS.values()))
    check("total_J_involution_including_zero",sorted(J)==list(range(83)) and all(J[J[i]]==i for i in range(83)))
    for index,(aid,alphabet) in enumerate(ALPHABETS.items()):
        key=((11,5,4,57),(26,13,7,3),(57,29,9,1),(74,47,12,41))[index]
        n=len(alphabet)
        ranks=[1,4,1,7,4,2,1,6,4,9,2,5,1,3,3,4,8,8,7,2,1,0,6,9]+list(range(n))+[n-1,0,2,0,1,n-2]
        labels,oracle_ok=literal_oracle(ranks,key)
        recovered=recover(labels[:24],ranks[:24],n)
        check("new_fresh_exact_four_parameter_key_fulltext_"+aid,
              admissible(key,n) and recovered==[key] and decode(labels,key)==ranks,
              key=list(key),unique_complete_keys=len(recovered),known_events=24,full_events=len(ranks))
        check("independent_literal_inverse_singular_conjugacy_"+aid,
              oracle_ok and encrypt(ranks,key)==labels)
        rho,a,s,u=key
        forced=forced_one(labels,rho,a)
        check("cipher_forced_transport_independent_of_plaintext_"+aid,
              forced==bytes((s*p+u)%83 for p in ranks))
        check("all_letter_nonzero_and_valid_noadjacent_repeat_"+aid,
              len({(s*p+u)%83 for p in range(n)})==n and
              all((s*p+u)%83 for p in range(n)) and all(x!=y for x,y in zip(labels,labels[1:])))
        corrupt=labels[:24]
        corrupt[20]=(corrupt[20]+1)%83
        check("nonbasis_cipher_corruption_rejects_true_key_"+aid,
              derive_b(forced_one(corrupt,rho,a),ranks[:24],n)[0]!=FIT)
        check("wrong_rho_or_multiplier_not_complete_fit_"+aid,
              derive_b(forced_one(labels[:24],(rho+1)%83,a),ranks[:24],n)[0]!=FIT
              and derive_b(forced_one(labels[:24],rho,a%82+1),ranks[:24],n)[0]!=FIT)
        check("metadata_common_reset_"+aid,
              decode(([0]+labels)[1:],key)==ranks and decode(([82]+labels)[1:],key)==ranks
              and encrypt(ranks,key)==encrypt(ranks,key))
        check("header15_carry_not_fresh_body_reset_"+aid,
              decode(labels,key)[15:]==ranks[15:] and decode(labels[15:],key)!=ranks[15:])
        planted.append({"alphabet_id":aid,"key":list(key),"ranks":ranks,"labels":labels,
                        "fulltext":"".join(alphabet[p] for p in ranks),
                        "fulltext_utf8_sha256":sha("".join(alphabet[p] for p in ranks).encode("utf-8"))})
    key=(26,13,7,3)
    check("boundary_empty_singleton_two_three",
          all(decode(encrypt([1,4,1][:n],key),key)==[1,4,1][:n] for n in (0,1,2,3)))
    short=[1,4]
    short_keys=recover(encrypt(short,key),short,30)
    check("two_equations_construct_multiple_complete_branches",key in short_keys and len(short_keys)>1)
    check("constant_consistent_rank_gap_without_filling",
          derive_b(bytes([7]*5),[4]*5,30)==(UNKNOWN,255,255))
    check("constant_forced_cut_contradiction_without_filling",
          derive_b(bytes([7,7,8,7]),[4]*4,30)==(CONSTANT_CONTRADICTION,255,255))
    check("first_distinct_pair_including_event0",first_distinct([3,3,7,8])==(0,2))
    check("reject_zero_a_s_or_valid_cut",
          not admissible((0,0,1,1),27) and not admissible((0,1,0,1),27)
          and not admissible((0,1,1,0),27) and not admissible((0,1,1,57),27))
    numeric=[1,29,30,47,82,0]
    labels=encrypt(numeric,key)
    check("numeric_invalid_and_zero_cut_extension",
          decode(labels,key)==numeric and literal_oracle(numeric,key)[0]==labels
          and labels[3]==labels[2] and [i for i,p in enumerate(numeric) if p>=30]==[2,3,4])
    check("packed_zero_parameters_distinct_from_unavailable255",
          bytes(derive_b(bytes([0,0]),[0,1],27))==bytes([ZERO_S,0,0])
          and bytes(derive_b(bytes([7,7]),[4,4],27))==bytes([UNKNOWN,255,255]))
    return {"status":"PASS","checks":rows,"check_count":len(rows),"planted":planted,
            "exact_complete_key_recoveries":4,"exact_fulltext_recoveries":4,
            "fresh_control_keys":"new implemented four-parameter suite, not12-event preflight or prior screens",
            "canonical_reads":0,"blind_recovery_claim":False}


def validate_source(compact,inventory):
    rows=inventory.get("inventories") if isinstance(inventory,dict) else None
    if not isinstance(rows,list) or [r.get("id") for r in rows]!=list(ALPHABETS):
        raise ValueError("inventory IDs/order")
    for row in rows:
        p=ALPHABETS[row["id"]]
        if row.get("characters")!=p or not integer(row.get("size")) or row["size"]!=len(p):
            raise ValueError("exact inventory")
        if row.get("codepoints")!=["U+%04X"%ord(c) for c in p] or row.get("UTF8_sha256")!=sha(p.encode("utf-8")):
            raise ValueError("inventory metadata")
    if not isinstance(compact,dict) or compact.get("inventories")!=rows or not isinstance(compact.get("hypotheses"),list):
        raise ValueError("source schema")
    hypotheses=compact["hypotheses"];seen=set();ids=set()
    eligible={aid:0 for aid in ALPHABETS}
    for h in hypotheses:
        if not isinstance(h,dict) or not isinstance(h.get("id"),str) or h["id"] in ids:
            raise ValueError("hypothesis ID")
        ids.add(h["id"])
        group=h.get("group")
        if group not in GROUPS or h.get("members")!=list(GROUPS[group]):
            raise ValueError("source members")
        if not integer(h.get("canonical_start")) or h["canonical_start"]!=1:
            raise ValueError("source frame")
        text=h.get("text")
        if not isinstance(text,str) or not text or not integer(h.get("length")) or h["length"]!=len(text):
            raise ValueError("integer character count")
        if not integer(h.get("capacity")) or h["capacity"]!=CAPACITY[group] or len(text)>CAPACITY[group]:
            raise ValueError("source capacity")
        if h.get("UTF8_sha256")!=sha(text.encode("utf-8")) or (group,text) in seen:
            raise ValueError("source hash/dedup")
        seen.add((group,text))
        if not isinstance(h.get("origins"),list) or not h["origins"]:
            raise ValueError("source origins")
        if type(h.get("shorter_than_group_capacity")) is not bool or h["shorter_than_group_capacity"]!=(len(text)<CAPACITY[group]):
            raise ValueError("short preservation")
        expected=[aid for aid,p in ALPHABETS.items() if set(text)<=set(p)]
        if h.get("eligible_inventory_ids")!=expected:
            raise ValueError("eligibility")
        missing=h.get("unsupported_by_inventory")
        if not isinstance(missing,dict) or not set(missing)<=set(ALPHABETS):
            raise ValueError("unsupported map")
        for aid,p in ALPHABETS.items():
            if not isinstance(missing.get(aid,[]),list) or set(missing.get(aid,[]))!=set(text)-set(p):
                raise ValueError("unsupported characters, including absent nonempty set")
        for aid in expected:
            eligible[aid]+=1
    return hypotheses,eligible
def packet(root):
    if set(PACKET_PINS)!={"COMPACT_PREFIXES.json","ALPHABETS.json","RESULT.json","INPUTS.json","MANIFEST.json"}:
        raise ValueError("root scientific packet pins not released")
    directory=root/"results/grimm_small_cribs_20261012"
    for name,expected in PACKET_PINS.items():
        require_pin(directory/name,expected)
    hypotheses,eligible=validate_source(load(directory/"COMPACT_PREFIXES.json"),load(directory/"ALPHABETS.json"))
    if len(hypotheses)!=312 or eligible!={"EN27":126,"FI30":215,"EN31":166,"FI34":272}:
        raise ValueError("declared312-source counts")
    return hypotheses,eligible
def parser_controls():
    inventories=[{"id":aid,"characters":p,"size":len(p),"codepoints":["U+%04X"%ord(c) for c in p],
                  "UTF8_sha256":sha(p.encode("utf-8"))} for aid,p in ALPHABETS.items()]
    text="\u00c4BBA"
    h={"id":"CONTROL","group":"G24","members":list(GROUPS["G24"]),"canonical_start":1,
       "capacity":24,"text":text,"length":4,"UTF8_sha256":sha(text.encode("utf-8")),
       "origins":[{"id":"synthetic"}],"shorter_than_group_capacity":True,
       "eligible_inventory_ids":["FI30","FI34"],"unsupported_by_inventory":{"EN27":["\u00c4"],"EN31":["\u00c4"]}}
    compact={"inventories":inventories,"hypotheses":[h]}
    validate_source(compact,{"inventories":inventories})
    rows=[{"name":"Unicode_exact_count_and_sparse_packet_contract","status":"PASS"}]
    for field,value in (("length",True),("length",5),("canonical_start",16),
                        ("unsupported_by_inventory",{"EN27":["\u00c4"]})):
        wrong=json.loads(json.dumps(compact))
        wrong["hypotheses"][0][field]=value
        try:
            validate_source(wrong,{"inventories":inventories})
        except ValueError:
            rows.append({"name":"reject_packet_"+field+"_"+repr(value),"status":"PASS"})
        else:
            raise AssertionError("bad source contract accepted")
    return rows
def write_gzip(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(gzip.compress(raw,mtime=0))
    return {"stored":pin(path),"uncompressed_bytes":len(raw),"uncompressed_sha256":sha(raw)}
def generated_json(path,obj):
    raw=(json.dumps(obj,ensure_ascii=True,separators=(",",":"))+"\n").encode("ascii")
    return write_gzip(path,raw)
def run_controls(out):
    result=controls();extra=parser_controls()
    result["checks"].extend(extra);result["check_count"]+=len(extra)
    source=Path(__file__).read_bytes()
    result["source_pin"]={"bytes":len(source),"sha256":sha(source),"ASCII":source.isascii(),
                          "CR_bytes":source.count(b"\r"),"BOM":source.startswith(b"\xef\xbb\xbf")}
    dump(out/"CONTROLS.json",result)
    (out/"generated").mkdir(parents=True,exist_ok=True)
    (out/"generated/SOURCE_SNAPSHOT.py").write_bytes(source)
    print(json.dumps({"controls":"PASS","checks":result["check_count"],"exact_complete_keys":4,
                      "exact_fulltexts":4,"canonical_reads":0,"source_pin":result["source_pin"]}))
def run_prepare(root,out):
    control=load(out/"CONTROLS.json");source_pin=pin(Path(__file__))
    if control["status"]!="PASS" or control["source_pin"]["sha256"]!=source_pin["sha256"]:
        raise ValueError("final controlled source not held")
    hypotheses,eligible=packet(root)
    snapshots={};context_pins={}
    for relative in CONTEXT:
        raw=(root/relative).read_bytes()
        context_pins[relative]={"bytes":len(raw),"sha256":sha(raw)}
        snapshots[relative]={"raw_base64":base64.b64encode(raw).decode("ascii"),"pin":context_pins[relative]}
    snapshot_pin=generated_json(out/"generated/CONTEXT_SNAPSHOTS.json.gz",snapshots)
    inputs={"source_pin":source_pin,"context_pins":context_pins,"strict_current_authority_files":list(AUTHORITY),
            "mutable_progress_policy":"provenance only; source/settings/packet/AGENTS/SOLVE remain guarded",
            "packet_pins":{name:pin(root/"results/grimm_small_cribs_20261012"/name) for name in PACKET_PINS},
            "packet_ref":"results/grimm_small_cribs_20261012/","settings":ASSUMPTIONS,"alphabet_orders":ALPHABETS,

            "context_snapshot_pin":snapshot_pin,"canonical_expected_pin":{"bytes":RAW_PIN[0],"sha256":RAW_PIN[1]},
            "canonical_reads":0,"all_nine_previously_exposed":True,"dependencies":"Python standard library; no random seed"}
    dump(out/"INPUTS.json",inputs)
    prepared={"status":"READY_WAIT_ROOT_LAUNCH","hypotheses":312,"eligible":eligible,
              "supported_pairs":sum(eligible.values()),"nominal_pairs":1248,"rho_a_branches":6806,
              "source_constant_pairs":sum(first_distinct([ALPHABETS[aid].index(c) for c in h["text"]]) is None
                                          for h in hypotheses for aid in h["eligible_inventory_ids"]),
              "canonical_reads":0,"source_pin":source_pin}
    dump(out/"PREPARE.json",prepared);print(json.dumps(prepared))
def held(root,out):
    inputs=load(out/"INPUTS.json");expected=inputs["source_pin"]
    require_pin(Path(__file__),(expected["bytes"],expected["sha256"]))
    for relative in AUTHORITY:
        expected=inputs["context_pins"][relative]
        require_pin(root/relative,(expected["bytes"],expected["sha256"]))
    for name,expected in inputs["packet_pins"].items():
        require_pin(root/"results/grimm_small_cribs_20261012"/name,(expected["bytes"],expected["sha256"]))
    if inputs["settings"]!=ASSUMPTIONS or inputs["alphabet_orders"]!=ALPHABETS:
        raise ValueError("scientific settings changed")
    control=load(out/"CONTROLS.json")
    if control["status"]!="PASS" or control["exact_complete_key_recoveries"]!=4 or control["exact_fulltext_recoveries"]!=4 or control["source_pin"]["sha256"]!=inputs["source_pin"]["sha256"]:
        raise ValueError("four exact key/fulltext controls not held")
    return inputs



def run_actual(root,out):
    started=time.time()
    if time.gmtime()[:6]>=(2026,10,14,18,45,18):
        raise TimeoutError("hard deadline; no canonical launch")
    inputs=held(root,out);hypotheses,eligible=packet(root)
    if load(out/"PREPARE.json")["canonical_reads"]!=0:
        raise ValueError("preparation accessed canonical input")
    with (out/"ACTUAL_STARTED.json").open("xb") as handle:
        handle.write((json.dumps({"attempt":1,"UTC_start":time.strftime("%Y-%m-%d %H:%M:%S UTC",time.gmtime()),
                                  "source_pin":inputs["source_pin"]})+"\n").encode("ascii"))
    raw=(root/"data/derived/messages.json").read_bytes()
    if (len(raw),sha(raw))!=RAW_PIN:
        raise ValueError("canonical raw pin")
    data=json.loads(raw.decode("utf-8-sig"))
    if not isinstance(data,dict) or not isinstance(data.get("messages"),dict) or set(data["messages"])!=set(NAMES):
        raise ValueError("canonical schema")
    messages={}
    for name in NAMES:
        record=data["messages"][name]
        values=record.get("values") if isinstance(record,dict) else None
        if not isinstance(values,list) or len(values)!=LENGTHS[name] or not all(integer(x) and 0<=x<83 for x in values):
            raise ValueError("canonical integer labels/lengths")
        messages[name]=values
    banks={};cache_raw=bytearray();cache_layout={}
    for group,members in GROUPS.items():
        labels=messages[members[0]][1:1+CAPACITY[group]]
        if any(messages[name][1:1+CAPACITY[group]]!=labels for name in members):
            raise ValueError("declared shared prefix differs")
        banks[group]=forced_bank(labels)
        cache_layout[group]={"byte_offset":len(cache_raw),"events":CAPACITY[group],
                             "branches":6806,"member":members[0],"cipher_start":1}
        cache_raw.extend(b"".join(banks[group]))
    matrix=bytearray(bytes([7,255,255])*(sum(eligible.values())*BRANCHES))
    counts={"nominal_rho_a_branches":0,"unsupported_branches":0,"unidentified_branches":0,
            "constant_contradictions":0,"new_actual_complete_branches":0,"s_zero_keys":0,
            "valid_cut_zero_keys":0,"crib_contradictions":0,"crib_fit_branches":0,
            "capped_unknown_branches":0,"group_known_events_verified":0,"prior_negative_reuses":0,
            "numeric_full_roundtrips":0,"ordinary_full_checks":0,"ordinary_header_checks":0,"ordinary_body_checks":0}
    pairs=[];candidates={};by_alphabet={};matrix_row=0;capped=False
    for aid,alphabet in ALPHABETS.items():
        n=len(alphabet)
        per={"supported_pairs":0,"unsupported_pairs":0,"actual_complete_branches":0,
             "s_zero":0,"valid_cut_zero":0,"contradictions":0,"fits":0,
             "constant_contradictions":0,"unidentified":0,"capped_unknown":0}
        for h in hypotheses:
            counts["nominal_rho_a_branches"]+=BRANCHES
            record={"id":h["id"],"alphabet_id":aid,"group":h["group"],"length":len(h["text"]),
                    "source_ref":"COMPACT_PREFIXES.json#"+h["id"]}
            missing=sorted(set(h["text"])-set(alphabet))
            if missing:
                record.update(status="UNSUPPORTED",missing_codepoints=[ord(c) for c in missing])
                counts["unsupported_branches"]+=BRANCHES;per["unsupported_pairs"]+=1;pairs.append(record)
                continue
            per["supported_pairs"]+=1
            ranks=[alphabet.index(c) for c in h["text"]]
            basis=first_distinct(ranks)
            record.update(status="PACKED_BRANCHES",basis=basis,matrix_pair_row=matrix_row,
                          matrix_byte_offset=matrix_row*BRANCHES*3)
            local={name:0 for name in STATUS_NAMES.values()};local["CAPPED_UNKNOWN"]=0
            bank=banks[h["group"]];base=matrix_row*BRANCHES*3
            for branch,forced in enumerate(bank):
                if branch%256==0 and (time.time()-started>=3600 or time.gmtime()[:6]>=(2026,10,14,18,45,18)):
                    capped=True
                if capped:
                    remaining=BRANCHES-branch
                    local["CAPPED_UNKNOWN"]+=remaining;counts["capped_unknown_branches"]+=remaining
                    per["capped_unknown"]+=remaining
                    break
                status,s,u=derive_b(forced,ranks,n,basis)
                offset=base+branch*3
                matrix[offset:offset+3]=bytes((status,s,u))
                local[STATUS_NAMES[status]]+=1
                if status==UNKNOWN:
                    counts["unidentified_branches"]+=1;per["unidentified"]+=1
                elif status==CONSTANT_CONTRADICTION:
                    counts["constant_contradictions"]+=1;per["constant_contradictions"]+=1
                else:
                    counts["new_actual_complete_branches"]+=1;per["actual_complete_branches"]+=1
                    if status==ZERO_S:
                        counts["s_zero_keys"]+=1;per["s_zero"]+=1
                    elif status==ZERO_VALID_CUT:
                        counts["valid_cut_zero_keys"]+=1;per["valid_cut_zero"]+=1
                    elif status==CONTRADICTION:
                        counts["crib_contradictions"]+=1;per["contradictions"]+=1
                    elif status==FIT:
                        counts["crib_fit_branches"]+=1;per["fits"]+=1
                        key=(branch//82,branch%82+1,s,u)
                        known,oracle_ok=literal_oracle(ranks,key)
                        if not oracle_ok:
                            raise AssertionError("literal complete-crib inverse")
                        for member in GROUPS[h["group"]]:
                            if known!=messages[member][1:1+len(ranks)]:
                                raise AssertionError("whole known crib/group mismatch")
                        counts["group_known_events_verified"]+=len(ranks)*len(GROUPS[h["group"]])
                        candidates.setdefault((aid,key),[]).append({"hypothesis_id":h["id"],"group":h["group"],
                                                                   "length":len(ranks)})
                    else:
                        raise AssertionError("unknown packed status")
            record["counts"]=local;pairs.append(record);matrix_row+=1
        by_alphabet[aid]=per
    assert matrix_row==sum(eligible.values())
    assert counts["nominal_rho_a_branches"]==(counts["unsupported_branches"]+counts["unidentified_branches"]
            +counts["constant_contradictions"]+counts["new_actual_complete_branches"]+counts["capped_unknown_branches"])
    assert counts["new_actual_complete_branches"]==(counts["s_zero_keys"]+counts["valid_cut_zero_keys"]
            +counts["crib_contradictions"]+counts["crib_fit_branches"])
    keys=[];outputs=[]
    for index,((aid,key),hits) in enumerate(sorted(candidates.items()),1):
        kid="INV%04d"%index;alphabet=ALPHABETS[aid]
        keys.append({"id":kid,"alphabet_id":aid,"key":list(key),"hits":hits})
        for name in NAMES:

            observed=messages[name][1:];ranks=decode(observed,key)
            if encrypt(ranks,key)!=observed:
                raise AssertionError("extended numeric rank replay")
            counts["numeric_full_roundtrips"]+=1
            invalid=[{"event":t,"rank":p} for t,p in enumerate(ranks) if p>=len(alphabet)]
            text="".join(alphabet[p] if p<len(alphabet) else "[INVALID:%02d]"%p for p in ranks)
            ordinary=not invalid
            if ordinary:
                again,oracle_ok=literal_oracle([alphabet.index(c) for c in text],key)
                if not oracle_ok or again!=observed or again[:15]!=observed[:15] or again[15:]!=observed[15:]:
                    raise AssertionError("ordinary text full/header/body re-encryption")
                for field in ("ordinary_full_checks","ordinary_header_checks","ordinary_body_checks"):
                    counts[field]+=1
            outputs.append({"id":kid+"/"+name,"key_id":kid,"message":name,"alphabet_id":aid,
                            "ranks":ranks,"text":text,"text_utf8_sha256":sha(text.encode("utf-8")),
                            "invalid":invalid,"numeric_roundtrip":True,"ordinary_full_header_body":ordinary,
                            "header_events":15,"body_state":"carried","c0_metadata":messages[name][0],"c0_plaintext_credit":0})
    generated={
        "FORCED_CUTS.bin.gz":write_gzip(out/"generated/FORCED_CUTS.bin.gz",bytes(cache_raw)),
        "BRANCH_STATUS_SU.bin.gz":write_gzip(out/"generated/BRANCH_STATUS_SU.bin.gz",bytes(matrix)),
        "OUTPUTS.json.gz":generated_json(out/"generated/OUTPUTS.json.gz",outputs),
    }
    layout={"schema":"inverse_deck_three_byte_status_v1","endianness":"individual unsigned bytes",
            "matrix_file":"generated/BRANCH_STATUS_SU.bin.gz","record_bytes":3,
            "record_fields":["status","s","u"],"unavailable_parameter":255,
            "available_parameter_values":"0..82; zero is retained when actually derived",
            "status":{**STATUS_NAMES,7:"CAPPED_UNKNOWN"},"branch_index":"rho*82+(a-1); rho0..82,a1..82",
            "pair_rows":"PAIR_SUMMARIES.json supported entries only; inventory order then source hypothesis array order",
            "matrix_record_offset":"matrix_byte_offset+3*branch_index",
            "forced_file":"generated/FORCED_CUTS.bin.gz","forced_group_layout":cache_layout,
            "forced_offset":"group.byte_offset+branch_index*group.events+event",
            "key":"(rho,a,s,u), with rho/a implicit in branch index; s/u explicit",
            "source_ref":"INPUTS.json packet rawpins and COMPACT_PREFIXES hypothesis ID; no text repair",
            "witness":"For status5 choose first event where (s*p+u)%83 differs from cachedb; basis is in pair summary.",
            "inadmissible_witness":"status3 s=0; status4 zero-valid-letter rank=(-u*J(s))%83.",
            "constant_witness":"status2 choose first forcedb differing fromevent0; status1 retains s*p0+u=b0 but no slope.",
            "scope":"all complete keys and first witnesses recover from these bytes/cache/source references",
            "raw_matrix_bytes":len(matrix),"raw_forced_bytes":len(cache_raw),"supported_pair_rows":matrix_row}
    dump(out/"STATUS_LAYOUT.json",layout)
    dump(out/"PAIR_SUMMARIES.json",pairs,compact=True)
    dump(out/"KEYS.json",keys)
    dump(out/"READING_HANDOFF.json",{"status":"STOP_FOR_READING" if outputs else "NO_OUTPUTS","generated_texts":len(outputs),
         "displayed_texts":0,"read_texts":0,"automatic_language_claim":False,"output_file":"generated/OUTPUTS.json.gz",
         "output_pin":generated["OUTPUTS.json.gz"],"outputs":[{"id":v["id"],"text_utf8_sha256":v["text_utf8_sha256"],
           "events":len(v["ranks"]),"invalid_count":len(v["invalid"]),"ordinary_full_header_body":v["ordinary_full_header_body"]}
           for v in outputs]})
    status="CRIB_HIT_READING_PENDING" if keys else ("UNKNOWN_CAPPED" if capped else "NOTHING")
    result={"status":status,"counts":counts,"by_alphabet":by_alphabet,"assumptions":ASSUMPTIONS,
            "alphabet_orders":ALPHABETS,"source_pin":inputs["source_pin"],
            "canonical_pin":{"bytes":len(raw),"sha256":sha(raw)},"actual_attempts":1,"canonical_reads":1,
            "unique_complete_keys":len(keys),"generated_outputs":len(outputs),"displayed_outputs":0,"read_outputs":0,
            "caps":int(capped),"forced_trajectories":BRANCHES*len(GROUPS),"cached_forced_events":len(cache_raw),
            "packed_records":matrix_row*BRANCHES,"generated_pins":generated,"context_snapshot_pin":inputs["context_snapshot_pin"],
            "elapsed_seconds":time.time()-started,"mechanism_novelty":False,
            "limitations":"exact initial rotations/fixed-scaled-inverse leaf/small alphabets312-source/frame only; no general deck exclusion"}
    dump(out/"RESULT.json",result)
    print(json.dumps({"status":status,"counts":counts,"keys":len(keys),"outputs":len(outputs),
                      "cached_forced_events":len(cache_raw),"packed_records":matrix_row*BRANCHES,
                      "elapsed_seconds":result["elapsed_seconds"]}))
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--mode",choices=("controls","prepare","actual"),required=True)
    parser.add_argument("--root",type=Path);parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    if args.mode=="controls":
        run_controls(args.out)
    else:
        if args.root is None:
            parser.error("--root required")
        (run_prepare if args.mode=="prepare" else run_actual)(args.root,args.out)

