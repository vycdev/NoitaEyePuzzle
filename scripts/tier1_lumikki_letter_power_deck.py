#!/usr/bin/env python3
"""Tier1 selected05: one LUMIKKI letter-order / pull3 power bank."""
import argparse
import ast
import gzip
import hashlib
import json
import time
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

N = 83
WORD = "LUMIKKI"
SOURCE = "scripts/tier1_lumikki_letter_power_deck.py"
OUT = "results/tier1_lumikki_letter_power_deck_20261012"
PACKET = "results/grimm_small_cribs_20261012"
DEADLINE = datetime(2026,10,14,18,45,18,tzinfo=timezone.utc)
EYE_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
IDS = ["east1","west1","east2","west2","east3","west3","east4","west4","east5"]
LENGTHS = [99,103,118,102,137,124,119,120,114]
GROUPS = {"G24":(24,["east1","west1","east2"]),
          "G20":(20,["east4","west4","east5"])}
ALPHABETS = {"EN27":"ABCDEFGHIJKLMNOPQRSTUVWXYZ ",
             "FI30":"ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ",
             "EN31":"ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?",
             "FI34":"ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?"}
CONTEXT = ["AGENTS.md","notes/SOLVE_GOAL.md","notes/IDEAS.md",
           "notes/LUMIKKI_ACTION_DECK_PLAN_20261012.md",
           "notes/SMALL_ALPHABET_DECK_PLAN_20261012.md",
           "notes/LETTER_POWER_DECK_PLAN_20261012.md","data/research-map.json",
           "results/tier1_keyword_xgak_20261010/RESULT.json",
           "results/tier1_keyword_shared_swap_deck_20261011/RESULT.json"]
INPUTS = CONTEXT + [PACKET+"/"+p+".json" for p in
                   ["COMPACT_PREFIXES","ALPHABETS","RESULT","INPUTS","MANIFEST"]]
HELD = {"AGENTS.md","notes/SOLVE_GOAL.md"} | set(INPUTS[len(CONTEXT):])


def order(alphabet):
    assert set(WORD) <= set(alphabet), "Unsupported keyword; never repair it"
    return "".join(dict.fromkeys(WORD+alphabet))


ORDERS = {a:order(p) for a,p in ALPHABETS.items()}
MULT = [pow(3,q+1,N) for q in range(N)]


def initial(rho):
    return [(i+rho)%N for i in range(N)]


def update(deck,j,q):
    work=deck.copy()
    work[0],work[j]=work[j],work[0]
    m=MULT[q]
    return [work[(m*i)%N] for i in range(N)]


def oracle_update(deck,j,q):
    work=list(deck)
    old0=work[0]
    work[0]=work[j]
    work[j]=old0
    # Independent scatter, multiplication derived literally, not gather.
    answer=[None]*N
    m=1
    for _ in range(q+1):
        m=(m*3)%N
    inv=pow(m,-1,N)
    for oldpos,value in enumerate(work):
        answer[(inv*oldpos)%N]=value
    assert all(v is not None for v in answer)
    return answer


def admissible(aid,s,u):
    return s!=0 and all((s*q+u)%N!=0 for q in range(len(ORDERS[aid])))


def encode_ranks(ranks,key,deck=None,oracle=False):
    rho,s,u=key
    state=initial(rho) if deck is None else list(deck)
    wire=[]
    for q in ranks:
        assert type(q) is int and 0<=q<N
        j=(s*q+u)%N
        wire.append(state[j])
        state=(oracle_update if oracle else update)(state,j,q)
    return wire,state


def encrypt(text,aid,key,deck=None,oracle=False):
    assert all(ch in ORDERS[aid] for ch in text)
    return encode_ranks([ORDERS[aid].index(ch) for ch in text],key,deck,oracle)


def forced(wire,ranks,rho):
    state=initial(rho)
    positions=[]
    for y,q in zip(wire,ranks):
        j=state.index(y)
        positions.append(j)
        state=update(state,j,q)
    return positions,state


def basis(ranks):
    for i in range(len(ranks)):
        for j in range(i+1,len(ranks)):
            if ranks[i]!=ranks[j]:
                return i,j
    return None


def derive(positions,ranks):
    pair=basis(ranks)
    if pair is None:
        return None
    i,j=pair
    s=(positions[j]-positions[i])*pow((ranks[j]-ranks[i])%N,-1,N)%N
    u=(positions[i]-s*ranks[i])%N
    return s,u


def recover(wire,text,aid):
    ranks=[ORDERS[aid].index(ch) for ch in text]
    if basis(ranks) is None:
        return None
    answer=[]
    for rho in range(N):
        positions,_=forced(wire,ranks,rho)
        s,u=derive(positions,ranks)
        if admissible(aid,s,u) and all(j==(s*q+u)%N for j,q in zip(positions,ranks)):
            answer.append((rho,s,u))
    return answer


def decode(wire,aid,key):
    rho,s,u=key
    assert s!=0
    state=initial(rho)
    ranks=[]; chars=[]; invalid=[]; positions=[]
    headerstate=None
    for t,y in enumerate(wire):
        j=state.index(y)
        q=(j-u)*pow(s,-1,N)%N
        ranks.append(q); positions.append(j)
        valid=(j!=0 and q<len(ORDERS[aid]))
        chars.append(ORDERS[aid][q] if valid else None)
        if not valid:
            invalid.append({"event":t,"canonical_index":t+1,"rank":q,
                            "held_position":j==0})
        state=update(state,j,q)
        if t==14:
            headerstate=state.copy()
    return {"ranks":ranks,"characters":chars,"invalid":invalid,
            "selected_positions":positions,"header_state":headerstate}


def bytepin(data):
    return {"bytes":len(data),"raw_SHA256":hashlib.sha256(data).hexdigest()}


def pin(path):
    return bytepin(path.read_bytes())


def read(path):
    return json.loads(path.read_bytes())


def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=True,indent=2)+"\n",
                    encoding="ascii",newline="\n")


def source_pin():
    raw=Path(__file__).read_bytes()
    assert raw.isascii() and b"\r" not in raw and raw.endswith(b"\n")
    dump=ast.dump(ast.parse(raw),include_attributes=False).encode("utf-8")
    return {"path":SOURCE,**bytepin(raw),"ASCII":True,"LF":True,
            "AST_SHA256":hashlib.sha256(dump).hexdigest()}


def controls():
    fixtures=[
        ("EN27",(7,3,1),"THE SECRET LETTERS FOLLOW THIS KNOWN OPENING AND CONTINUE INTO THE FOREST"),
        ("FI30",(28,4,2),"VANHA TIET\u00c4J\u00c4 KERTOO SALAISUUDEN JA KOKO TARINA JATKUU METS\u00c4SS\u00c4"),
        ("EN31",(54,82,80),"READ THIS, TRAVELLER! THE REMAINING WORDS ARE A FRESH CONTROL."),
        ("FI34",(75,81,81),"KOLME SILM\u00c4\u00c4 N\u00c4KEE POLUN! JATKA LUKEMISTA, MATKAAJA.")]
    rows=[]; inverse_count=0; lengths=0; repeats=0; fulltable_count=0
    for aid,key,text in fixtures:
        canonical=ALPHABETS[aid]
        independent=[]
        for ch in WORD+canonical:
            if ch not in independent:
                independent.append(ch)
        assert "".join(independent)==ORDERS[aid]
        assert set(ORDERS[aid])==set(canonical) and len(ORDERS[aid])==len(canonical)
        assert admissible(aid,key[1],key[2])
        wire,end=encrypt(text,aid,key)
        owire,oend=encrypt(text,aid,key,oracle=True)
        assert wire==owire and end==oend
        found=recover(wire[:24],text[:24],aid)
        assert found==[key], (aid,found,key)
        dec=decode(wire,aid,key)
        assert "".join(dec["characters"])==text and not dec["invalid"]
        assert encode_ranks(dec["ranks"],key)[0]==wire
        assert encrypt(text[15:],aid,key,dec["header_state"])[0]==wire[15:]
        assert encrypt(text[15:],aid,key)[0]!=wire[15:]
        assert recover([wire[0]],text[:1],aid) is None
        assert recover([], "",aid) is None
        assert recover(encrypt("L"*8,aid,key)[0],"L"*8,aid) is None
        broken=wire[:24].copy(); broken[10]=(broken[10]+1)%N
        assert key not in (recover(broken,text[:24],aid) or [])
        for length in [0,1,2,15,16,20,24,len(text)]:
            cw,_=encrypt(text[:length],aid,key)
            cd=decode(cw,aid,key)
            assert "".join(cd["characters"])==text[:length]
            lengths+=1
        for q in range(N):
            state=initial(key[0])
            j=(key[1]*q+key[2])%N
            assert update(state,j,q)==oracle_update(state,j,q)
            cd=decode([state[j]],aid,key)
            assert cd["ranks"]==[q]
            assert bool(cd["invalid"])==(q>=len(canonical) or j==0)
            assert encode_ranks(cd["ranks"],key)[0]==[state[j]]
            inverse_count+=1
        different=0
        for ch in canonical:
            q=ORDERS[aid].index(ch); p=canonical.index(ch)
            # Full83 action tables for keyed05 versus canonical04 equations.
            left=update(list(range(N)),(key[1]*q+key[2])%N,q)
            right=update(list(range(N)),(key[1]*p+key[2])%N,p)
            different+=left!=right
            fulltable_count+=1
            repeatwire,_=encrypt(ch*12+text,aid,key)
            assert all(a!=b for a,b in zip(repeatwire,repeatwire[1:]))
            repeats+=1
        assert different>0
        assert not admissible(aid,0,1)
        assert not admissible(aid,1,0)
        assert not admissible(aid,1,(-len(canonical)+1)%N)
        # c0 is metadata: 0,42,82 all leave the c1 decoder identical.
        for metadata in (0,42,82):
            framed=[metadata]+wire
            assert decode(framed[1:],aid,key)["characters"]==dec["characters"]
        assert encrypt(text,aid,key)[0]==wire  # common per-message reset
        rows.append({"inventory":aid,"key":list(key),"text":text,"ciphertext":wire,
                     "unique_first24_complete_keys":[list(k) for k in found],
                     "exact_fulltext":True,"ordinary_full_header_carried_body":"PASS"})
    qmap={ch:ORDERS["EN27"].index(ch) for ch in "ABCL"}
    assert qmap=={"A":5,"B":6,"C":7,"L":0}
    assert qmap["L"]!=(11+5)%N
    assert basis([2,2,3,4])==(0,2) and basis([3,3,3]) is None
    assert MULT[0]==3 and len(set(MULT[:34]))==34 and all(m!=1 for m in MULT[:34])
    return {"status":"PASS","canonical_access":False,"source":source_pin(),
            "fixtures":rows,"counts":{"fresh_unique24_exact_key_fulltext":4,
            "independent_all83_rank_valid_invalid":inverse_count,
            "boundary_lengths":lengths,"allletter_nonrepeat":repeats,
            "keyed_vs_canonical04_full83_action_tables":fulltable_count},
            "keyword_order_nonaffine_constant_corruption_allletter_metadata_reset_carry":"PASS"}


def validate_hypothesis(h):
    assert isinstance(h,dict) and isinstance(h["id"],str) and h["id"]
    group=h["group"]; capacity,members=GROUPS[group]
    assert h["capacity"]==capacity and h["members"]==members and h["canonical_start"]==1
    text=h["text"]
    assert isinstance(text,str) and 0<len(text)<=capacity
    assert type(h["length"]) is int and h["length"]==len(text)
    assert unicodedata.normalize("NFC",text)==text
    assert hashlib.sha256(text.encode("utf-8")).hexdigest()==h["UTF8_sha256"]
    assert h["shorter_than_group_capacity"]==(len(text)<capacity)
    assert h["provenance_class"] in ("SOURCED","GENERATED_GUESS")
    assert isinstance(h["origins"],list) and h["origins"]
    support=[a for a,p in ALPHABETS.items() if set(text)<=set(p)]
    assert h["eligible_inventory_ids"]==support
    unsupported=h["unsupported_by_inventory"]
    assert isinstance(unsupported,dict) and set(unsupported)<=set(ALPHABETS)
    for aid,p in ALPHABETS.items():
        actual=set(text)-set(p)
        supplied=unsupported.get(aid,[])
        assert isinstance(supplied,list) and len(supplied)==len(set(supplied))
        assert set(supplied)==actual
    return h


def load_packet(root):
    inventory=read(root/PACKET/"ALPHABETS.json")["inventories"]
    assert [r["id"] for r in inventory]==list(ALPHABETS)
    for r in inventory:
        p=ALPHABETS[r["id"]]
        assert r["characters"]==p and r["size"]==len(p)
        assert r["codepoints"]==["U+%04X"%ord(ch) for ch in p]
        assert r["UTF8_sha256"]==hashlib.sha256(p.encode("utf-8")).hexdigest()
    packet=read(root/PACKET/"COMPACT_PREFIXES.json")
    hypotheses=packet["hypotheses"]
    assert len(hypotheses)==312
    assert len({h["id"] for h in hypotheses})==312
    assert len({(h["group"],h["text"]) for h in hypotheses})==312
    for h in hypotheses:
        validate_hypothesis(h)
    eligible=Counter(a for h in hypotheses for a in h["eligible_inventory_ids"])
    assert [eligible[a] for a in ALPHABETS]==[126,215,166,272],dict(eligible)
    return hypotheses


def commands():
    base=OUT+"/generated/inputs"; fresh=OUT+"_fresh"
    return [f"python {SOURCE} --root . --out {fresh} --stage core",
            f"python {SOURCE} --root . --input-root {base} --out {fresh} --stage prepare",
            f"python {SOURCE} --root . --input-root {base} --out {fresh} --stage run --approval ROOT_APPROVED"]


def manifest(out,extra=()):
    old=read(out/"MANIFEST.json")["entries"] if (out/"MANIFEST.json").exists() else []
    paths={e["path"] for e in old}|set(extra)
    write(out/"MANIFEST.json",{"schema":"raw_manifest_v1",
          "entries":[{"path":p,**pin(out/p)} for p in sorted(paths)],
          "dependencies":"Python3 standard library","seeds":[],"regeneration":commands()})


def core(out):
    result=controls()
    write(out/"CONTROLS.json",result)
    snap=out/"generated/EXECUTED_SOURCE.py"
    snap.parent.mkdir(parents=True,exist_ok=True); snap.write_bytes(Path(__file__).read_bytes())
    manifest(out,["CONTROLS.json","generated/EXECUTED_SOURCE.py"])
    print(json.dumps({"stage":"core","source":result["source"],"status":"PASS",
                      "counts":result["counts"],"canonical_access":False}))


def prepare(root,out):
    assert not (out/"generated/ACTUAL_ACCESS.json").exists()
    control=read(out/"CONTROLS.json")
    assert control["status"]=="PASS" and control["source"]==source_pin()
    hypotheses=load_packet(root)
    # Sparse source support: absent entries are accepted iff unsupported set empty.
    sample=hypotheses[0]
    for field,value in (("length",True),("canonical_start",0),
                        ("UTF8_sha256","0"*64),("capacity",23)):
        broken=dict(sample,**{field:value})
        try:
            validate_hypothesis(broken)
        except AssertionError:
            pass
        else:
            raise AssertionError("Invalid source field accepted")
    refs=[]; extras=[]
    for rel in INPUTS:
        data=(root/rel).read_bytes(); snapshot="generated/inputs/"+rel
        target=out/snapshot; target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data); extras.append(snapshot)
        refs.append({"path":rel,"snapshot":snapshot,"held_at_run":rel in HELD,**bytepin(data)})
    eligible=sum(len(h["eligible_inventory_ids"]) for h in hypotheses)
    constant=sum(basis([ORDERS[a].index(ch) for ch in h["text"]]) is None
                 for h in hypotheses for a in h["eligible_inventory_ids"])
    info={"schema":"lumikki_action_inputs_v1","status":"PASS_WAIT_ROOT",
          "source":source_pin(),"inputs":refs,"literal_key":WORD,
          "keyed_orders":{a:{"characters":p,"codepoints":["U+%04X"%ord(ch) for ch in p],
                           "UTF8_sha256":hashlib.sha256(p.encode("utf-8")).hexdigest()}
                          for a,p in ORDERS.items()},
          "model":{"initial":"D0(i)=i+rho","selection":"j=s*q+u mod83; q=index_PK(ch)",
                   "read_update":"emitD[j]; swap0/j; newD[i]=work[3^(q+1)*i mod83]",
                   "key":"one literal LUMIKKI; rho0..82; distinct-q pair derives s,u; allletterj!=0,s!=0",
                   "frame":"c0metadata/c1event0/commonreset/header15carry/no bodyreset"},
          "counts":{"hypotheses":312,"nominal_inventory_hypotheses":1248,
                    "eligible_inventory_hypotheses":eligible,
                    "unsupported_inventory_hypotheses":1248-eligible,
                    "constant_source_pairs":constant,"nominal_rho_branches":1248*N,
                    "eligible_rho_branches":eligible*N},
          "final_controls":{"fresh_exact_key_fulltext":4,"source_schema_guards":4,
                            "same_four_controls_not_additional_credit":True},
          "canonical_access":False,"budget_seconds":3600,
          "hard_deadline_UTC":DEADLINE.isoformat(),"regeneration":commands(),
          "scope_limits":["No old negative transfer or general-GAK/new-mechanism claim.",
             "Unsupported characters retained; no keyword/source/membership repairs.",
             "Shared group checks repeat imposed constraints, not independent confirmation.",
             "Outside-small-alphabet ranks INVALID, never modulo plaintext size.",
             "Same numerical rank power extension is diagnostic, not ordinary text."]}
    write(out/"INPUTS.json",info)
    write(out/"READING.json",{"schema":"reading_handoff_v1","read_ids":[],
          "coherent_ids":[],"reading_credit":0})
    manifest(out,extras+["INPUTS.json","READING.json"])
    print(json.dumps({"stage":"prepare","status":"PASS_WAIT_ROOT","source":info["source"],
                      "controls":info["final_controls"],"counts":info["counts"],
                      "canonical_access":False}))


def render(chars,ranks):
    return "".join(ch if ch is not None else "<INVALID:%d>"%q
                   for ch,q in zip(chars,ranks))


def outputs(messages,complete):
    answers=[]; counts=Counter()
    for entry in complete:
        aid=entry["inventory"]; key=tuple(entry["key"]); message_rows=[]
        for name in IDS:
            wire=messages[name][1:]; dec=decode(wire,aid,key)
            replay,_=encode_ranks(dec["ranks"],key)
            assert replay==wire; counts["numeric_extended_replays"]+=1
            chars=dec["characters"]; text="".join(chars) if not dec["invalid"] else None
            header="".join(chars[:15]) if all(ch is not None for ch in chars[:15]) else None
            body="".join(chars[15:]) if all(ch is not None for ch in chars[15:]) else None
            checks={"numeric_extended_rank_replay":"PASS",
                    "ordinary_full":None,"ordinary_header15":None,"ordinary_carried_body":None}
            if text is not None:
                assert encrypt(text,aid,key)[0]==wire
                checks["ordinary_full"]="PASS"; counts["ordinary_full_checks"]+=1
            if header is not None:
                assert encrypt(header,aid,key)[0]==wire[:15]
                checks["ordinary_header15"]="PASS"; counts["ordinary_header_checks"]+=1
            if body is not None:
                assert encrypt(body,aid,key,dec["header_state"])[0]==wire[15:]
                checks["ordinary_carried_body"]="PASS"; counts["ordinary_body_checks"]+=1
            diagnostic=render(chars,dec["ranks"])
            message_rows.append({"message":name,"c0_metadata":messages[name][0],
                "c0_plaintext_credit":0,"characters":chars,"numeric_ranks":dec["ranks"],
                "invalid_events":dec["invalid"],"full_text":text,"header15_text":header,
                "body_text":body,"diagnostic_render":diagnostic,
                "diagnostic_UTF8_sha256":hashlib.sha256(diagnostic.encode("utf-8")).hexdigest(),
                "checks":checks,"uncribbed_event_start_by_origin":[
                    {"hypothesis":r["hypothesis"],"event_start":r["length"]}
                    for r in entry["origins"] if name in GROUPS[r["group"]][1]]})
            counts["all9_outputs"]+=1
        answers.append({"id":entry["id"],"inventory":aid,"key":entry["key"],
                        "origins":entry["origins"],"messages":message_rows})
    return answers,counts


def run(root,out,approval):
    assert approval=="ROOT_APPROVED"
    assert datetime.now(timezone.utc)<DEADLINE
    info=read(out/"INPUTS.json")
    assert info["status"]=="PASS_WAIT_ROOT" and info["source"]==source_pin()
    assert not (out/"generated/ACTUAL_ACCESS.json").exists(),"One actual process already attempted"
    for r in info["inputs"]:
        if r["held_at_run"]:
            assert pin(root/r["path"])=={k:r[k] for k in ("bytes","raw_SHA256")},r["path"]
    hypotheses=load_packet(out/"generated/inputs")
    started=datetime.now(timezone.utc); tick=time.monotonic()
    write(out/"generated/ACTUAL_ACCESS.json",{"start_UTC":started.isoformat(),
          "root_launch_approved":True,"original_canonical_reads":1})
    raw=(root/"data/derived/messages.json").read_bytes()
    assert len(raw)==834847 and hashlib.sha256(raw).hexdigest()==EYE_SHA
    canonical=out/"generated/inputs/data/derived/messages.json"
    canonical.parent.mkdir(parents=True,exist_ok=True); canonical.write_bytes(raw)
    obj=json.loads(raw)
    assert isinstance(obj["messages"],dict) and set(obj["messages"])==set(IDS)
    messages={}
    for name,length in zip(IDS,LENGTHS):
        values=obj["messages"][name]["values"]
        assert isinstance(values,list) and len(values)==length
        assert all(type(y) is int and 0<=y<N for y in values)
        messages[name]=values
    counts=Counter(); eligible_by_inventory=Counter(); branches_by_inventory={}
    complete=[]; keymap={}
    trials=out/"generated/TRIALS.jsonl.gz"
    with trials.open("wb") as file:
        with gzip.GzipFile(fileobj=file,mode="wb",mtime=0) as stream:
            for h in hypotheses:
                length=h["length"]; members=h["members"]
                for aid in ALPHABETS:
                    if aid in h["eligible_inventory_ids"]:
                        eligible_by_inventory[aid]+=1
                        ranks=[ORDERS[aid].index(ch) for ch in h["text"]]
                        pair=basis(ranks)
                    else:
                        ranks=None; pair=None
                    for rho in range(N):
                        counts["nominal_rho_branches"]+=1
                        s=u=bad=None
                        if ranks is None:
                            status="INELIGIBLE_UNSUPPORTED"
                        elif pair is None:
                            status="UNIDENTIFIED_CONSTANT_SOURCE"
                        elif time.monotonic()-tick>=3600 or datetime.now(timezone.utc)>=DEADLINE:
                            status="UNKNOWN_CAP"
                        else:
                            counts["new_executed_rho_branches"]+=1
                            counts["basis_known_entries_consumed"]+=2
                            positions,_=forced(messages[members[0]][1:1+length],ranks,rho)
                            s,u=derive(positions,ranks)
                            if s==0:
                                status="OUTSIDE_S_ZERO"
                            elif not admissible(aid,s,u):
                                status="OUTSIDE_NONHOLD_RULE"
                            else:
                                # All known positions checked; group starts share reset.
                                predicted,_=encode_ranks(ranks,(rho,s,u))
                                mismatches=[(name,t) for name in members for t in range(length)
                                            if predicted[t]!=messages[name][t+1]]
                                counts["whole_crib_constraints_unique"]+=length
                                counts["whole_crib_constraints_reused_members"]+=2*length
                                counts["post_basis_constraints_unique"]+=length-2
                                if mismatches:
                                    status="CONTRADICTION"
                                    bad={"message":mismatches[0][0],"event":mismatches[0][1]}
                                else:
                                    status="CRIB_HIT"
                                    signature=(aid,rho,s,u)
                                    origin={"hypothesis":h["id"],"group":h["group"],
                                            "length":length,"source_reference":PACKET+"/COMPACT_PREFIXES.json#"+h["id"],
                                            "provenance_class":h["provenance_class"]}
                                    if signature not in keymap:
                                        entry={"id":"LAP%04d"%(len(complete)+1),"inventory":aid,
                                               "key":[rho,s,u],"literal_key":WORD,"origins":[]}
                                        keymap[signature]=entry; complete.append(entry)
                                    keymap[signature]["origins"].append(origin)
                        counts[status]+=1
                        row=[h["id"],aid,rho,status,s,u,bad]
                        stream.write((json.dumps(row,ensure_ascii=True,separators=(",",":"))+"\n").encode("ascii"))
    counts["canonical_accesses"]=1
    counts["unique_complete_keys"]=len(complete)
    for name in ("UNKNOWN_CAP","UNIDENTIFIED_CONSTANT_SOURCE","CRIB_HIT","CONTRADICTION",
                 "OUTSIDE_NONHOLD_RULE","OUTSIDE_S_ZERO","INELIGIBLE_UNSUPPORTED"):
        counts[name]+=0
    assert sum(counts[k] for k in ("INELIGIBLE_UNSUPPORTED","UNIDENTIFIED_CONSTANT_SOURCE",
               "UNKNOWN_CAP","OUTSIDE_S_ZERO","OUTSIDE_NONHOLD_RULE","CONTRADICTION","CRIB_HIT"))==counts["nominal_rho_branches"]
    assert sum(counts[k] for k in ("OUTSIDE_S_ZERO","OUTSIDE_NONHOLD_RULE","CONTRADICTION","CRIB_HIT"))==counts["new_executed_rho_branches"]
    decoded,outcounts=outputs(messages,complete)
    counts.update(outcounts)
    for name in ("ordinary_full_checks","ordinary_header_checks","ordinary_body_checks",
                 "numeric_extended_replays","all9_outputs"):
        counts[name]+=0
    counts["read_outputs"]=0; counts["prior_negative_reuses"]=0
    assert info["source"]==source_pin()
    write(out/"generated/COMPLETE_KEYS.json",complete)
    write(out/"generated/OUTPUTS.json",decoded)
    status=("UNCLEAR_READING_HANDOFF" if complete else
            "UNCLEAR" if counts["UNKNOWN_CAP"] or counts["UNIDENTIFIED_CONSTANT_SOURCE"] else "NOTHING")
    result={"schema":"lumikki_action_result_v1","status":status,"source":info["source"],
            "source_unchanged_after_controls_access":True,"counts":dict(counts),
            "canonical_pin":bytepin(raw),"reading":{"read_keys":0,"unread_keys":len(complete),"coherent_keys":0},
            "key_reference":"generated/COMPLETE_KEYS.json","output_reference":"generated/OUTPUTS.json",
            "scope_limits":info["scope_limits"],"regeneration":commands(),
            "elapsed_seconds":time.monotonic()-tick}
    accounting={"nominal_inventory_hypotheses":1248,"eligible_inventory_hypotheses":sum(eligible_by_inventory.values()),
                "eligibility_by_inventory":dict(eligible_by_inventory),"rho_branch_partition":dict(counts),
                "trial_columns":["hypothesis","inventory","rho","status","s","u","first_bad_slot"],
                "reading_credit":0,"no_language_score":True}
    write(out/"RESULT.json",result); write(out/"ACCOUNTING.json",accounting)
    manifest(out,["generated/ACTUAL_ACCESS.json","generated/inputs/data/derived/messages.json",
                 "generated/TRIALS.jsonl.gz","generated/COMPLETE_KEYS.json","generated/OUTPUTS.json",
                 "RESULT.json","ACCOUNTING.json"])
    print(json.dumps({"stage":"actual","status":status,"counts":dict(counts),
          "elapsed_seconds":result["elapsed_seconds"],"source_unchanged":True,
          "reading_handoff":bool(complete)}))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path("."))
    parser.add_argument("--input-root",type=Path)
    parser.add_argument("--out",type=Path,default=Path(OUT))
    parser.add_argument("--stage",choices=["core","prepare","run"],required=True)
    parser.add_argument("--approval",default="")
    args=parser.parse_args()
    root=args.root.resolve()
    out=(root/args.out).resolve() if not args.out.is_absolute() else args.out.resolve()
    assert out==root/OUT or out.name.startswith(Path(OUT).name+"_"),"Fresh owned output path required"
    inputs=(args.input_root or root).resolve()
    if args.stage=="core":
        core(out)
    elif args.stage=="prepare":
        prepare(inputs,out)
    else:
        run(inputs,out,args.approval)


if __name__=="__main__":
    main()
