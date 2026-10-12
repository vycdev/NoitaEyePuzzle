#!/usr/bin/env python3
"""Fixed hold0/swap/pull3 with analytically derived small-alphabet actions."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import sys

M = 83
PULL = tuple(3 * i % M for i in range(M))
SOURCE = "scripts/tier1_small_fixedhold3_cribs.py"
DEFAULT_OUT = "results/tier1_small_fixedhold3_cribs_20261012"
PACKET = "results/small_plaintext_cribs_20261012/"
ALPHABETS = {"EN27": "ABCDEFGHIJKLMNOPQRSTUVWXYZ ",
             "FI30": "ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 "}
ALPHABETS.update(EN31=ALPHABETS["EN27"] + ".,!?", FI34=ALPHABETS["FI30"] + ".,!?")
IDS = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (99,103,118,102,137,124,119,120,114)
GROUPS = {"G24": (24, ["east1","west1","east2"]), "G20": (20,["east4","west4","east5"])}
EYE_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"


def initial(rho):
    return [(i + rho) % M for i in range(M)]


def update(D,j):
    work = D.copy()
    work[0], work[j] = work[j], work[0]
    return [work[i] for i in PULL]


def admissible(s,u,n):
    return 0 < s < M and 0 <= u < M and all((s*p+u)%M != 0 for p in range(n))


def encrypt(text,P,key,D=None):
    rho,s,u=key
    assert admissible(s,u,len(P))
    D=initial(rho) if D is None else D.copy()
    values=[]
    for ch in text:
        p=P.index(ch); j=(s*p+u)%M
        values.append(D[j]); D=update(D,j)
    return values,D


def rank_tape(values,rho,D=None):
    D=initial(rho) if D is None else D.copy()
    tape=[]
    for y in values:
        j=D.index(y); tape.append(j); D=update(D,j)
    return tape,D


def decode(values,P,key,D=None):
    rho,s,u=key
    assert admissible(s,u,len(P))
    tape,end=rank_tape(values,rho,D)
    inverse=pow(s,-1,M)
    ranks=[((j-u)*inverse)%M for j in tape]
    chars=[P[p] if p<len(P) and j!=0 else None for p,j in zip(ranks,tape)]
    return {"ranks":ranks,"characters":chars,"invalid_events":[t for t,ch in enumerate(chars) if ch is None],
            "valid_text":"".join(chars) if all(ch is not None for ch in chars) else None,
            "selected_positions":tape},end


def basis(ranks):
    return next(((i,j) for i in range(len(ranks)) for j in range(i+1,len(ranks)) if ranks[i]!=ranks[j]),None)


def derive(ranks,tape,n):
    pair=basis(ranks)
    if pair is None:
        return {"status":"UNIDENTIFIED_CONSTANT_CRIB","free_parameters":"s,u; one affine equation only"}
    i,j=pair
    s=(tape[j]-tape[i])*pow((ranks[j]-ranks[i])%M,-1,M)%M
    u=(tape[i]-s*ranks[i])%M
    if s==0:
        return {"status":"OUTSIDE_S_ZERO","s":s,"u":u,"basis":pair}
    bad=[p for p in range(n) if (s*p+u)%M==0]
    if bad:
        return {"status":"OUTSIDE_NONHOLD_RULE","s":s,"u":u,"basis":pair,"forbidden_plaintext_ranks":bad}
    failures=[t for t,(p,q) in enumerate(zip(ranks,tape)) if (s*p+u)%M!=q]
    return {"status":"CONTRADICTION" if failures else "CRIB_HIT","s":s,"u":u,"basis":pair,
            "constraints":len(ranks),"post_basis_constraints":max(0,len(ranks)-2),
            "first_failure":failures[0] if failures else None}


def recover(text,values,P):
    ranks=[P.index(ch) for ch in text]
    keys=[]
    for rho in range(M):
        tape,_=rank_tape(values[:len(text)],rho)
        r=derive(ranks,tape,len(P))
        if r["status"]=="CRIB_HIT": keys.append((rho,r["s"],r["u"]))
    return keys


def bytepin(raw):
    return {"bytes":len(raw),"raw_SHA256":hashlib.sha256(raw).hexdigest()}


def pin(path): return bytepin(Path(path).read_bytes())
def read(path): return json.loads(Path(path).read_text(encoding="utf-8"))
def write(path,obj):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    Path(path).write_text(json.dumps(obj,ensure_ascii=True,indent=2)+"\n",encoding="utf-8",newline="\n")


def controls():
    fixtures=[("EN27",(12,1,1),"WELCOME TRAVELLER TO THE FOREST AND READ THE WHOLE MESSAGE"),
              ("FI30",(37,2,1),"VAKA VANHA V\u00c4IN\u00c4M\u00d6INEN LAULOI SALAISEN VIESTIN METS\u00c4SS\u00c4"),
              ("EN31",(61,82,82),"GREETINGS, TRAVELLER! THIS KEY HAS THREE COMPLETE RESIDUES."),
              ("FI34",(82,81,82),"HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4, MATKAAJA! LUE KOKO VIESTI JA SEN LOPPU.")]
    records=[]; counts=Counter()
    for aid,key,text in fixtures:
        P=ALPHABETS[aid]; assert all(ch in P for ch in text)
        values,end=encrypt(text,P,key)
        keys=recover(text[:24],values[:24],P)
        assert keys==[key],(aid,key,keys)
        inverted,D=decode(values,P,key)
        assert inverted["valid_text"]==text and D==end and not inverted["invalid_events"]
        assert encrypt(inverted["valid_text"],P,key)[0]==values
        assert all(a!=b for a,b in zip(values,values[1:]))
        # Independent numerical operation: scatter each swapped card to its
        # destination 28*q mod83; 28 is inverse3. No update() call.
        literal=initial(key[0]); emitted=[]
        for ch in text:
            j=(key[1]*P.index(ch)+key[2])%M
            emitted.append(literal[j]); literal[0],literal[j]=literal[j],literal[0]
            moved=[None]*M
            for q,card in enumerate(literal): moved[28*q%M]=card
            literal=moved
        assert literal==end and emitted==values
        head,state=encrypt(text[:15],P,key)
        body,_=encrypt(text[15:],P,key,state)
        assert head+body==values and encrypt(text[15:],P,key)[0]!=body
        assert decode(values[15:],P,key,state)[0]["valid_text"]==text[15:]
        corrupted=values[:24].copy(); corrupted[11]=(corrupted[11]+1)%M
        assert key not in recover(text[:24],corrupted,P)
        records.append({"inventory":aid,"key":key,"text":text,"ciphertext":values,
                        "recovered_complete_keys":keys,"exact_fulltext":True,"ordinary_reencryption":"PASS"})
        counts["fresh_unique24_exact_key_fulltext"]+=1
        for j in range(M):
            v=[initial(key[0])[j]]
            got,_=decode(v,P,key)
            p=(j-key[2])*pow(key[1],-1,M)%M
            assert got["ranks"]==[p]
            assert (got["characters"][0] is None)==(j==0 or p>=len(P))
            assert got["selected_positions"]==[j]
            counts["independent_rank_inverse_valid_invalid"]+=1
        for n in (0,1,2,6,15,16,24,53):
            t=(text*2)[:n]; enc,_=encrypt(t,P,key)
            assert decode(enc,P,key)[0]["valid_text"]==t
            counts["boundary_lengths"]+=1
        for ch in P:
            seq=ch*5; enc,_=encrypt(seq,P,key)
            assert all(x!=y for x,y in zip(enc,enc[1:]))
            counts["all_letter_nonrepeat_sequences"]+=1
        for marker in (0,66,82):
            assert decode(([marker]+values)[1:],P,key)[0]["valid_text"]==text
            counts["metadata_reset"]+=1
    assert derive([0]*24,list(range(24)),27)["status"]=="UNIDENTIFIED_CONSTANT_CRIB"
    assert derive([0,1],[1,1],27)["status"]=="OUTSIDE_S_ZERO"
    assert derive([0,1],[0,1],27)["status"]=="OUTSIDE_NONHOLD_RULE"
    assert basis([2,2,4,2])==(0,2)
    assert [i for i in range(M) if PULL[i]==i]==[0]
    assert pow(3,41,M)==1 and all(pow(3,k,M)!=1 for k in range(1,41))
    return {"status":"PASS","canonical_access":False,"fixtures":records,"counts":dict(counts),
            "literal_inverse_scatter":28,"base_cycle_partition":[1,41,41],
            "selected_constant_s0_nonhold_lexbasis_corruption_carry":"PASS"}

CONTEXT = ["AGENTS.md","notes/SOLVE_GOAL.md","notes/IDEAS.md","notes/CRIB_ATTACK_PLAN.md",
           "notes/SMALL_ALPHABET_DECK_PLAN_20261012.md","data/research-map.json","notes/CYCLE82.md"]
OLD = ["results/tier1_keyword_shared_swap_deck_20261011/INPUTS.json",
       "results/tier1_keyword_shared_swap_deck_20261011/RESULT.json",
       "results/joint_deck_construction_v1/ORBIT_PROTOCOL.json",
       "results/joint_deck_construction_v1/ORBIT_RESULT.json"]
INPUT_PATHS = CONTEXT + OLD + [PACKET+x for x in ("COMPACT_PREFIXES.json","ALPHABETS.json","RESULT.json","INPUTS.json","MANIFEST.json")]
PACKET_SHA="4625a7eb31d2e3cfd492265eca6a5f81995c79846317ba60b57c703d9c86a61f"
ALPHA_SHA="a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08"
DEADLINE=datetime(2026,10,14,18,45,18,tzinfo=timezone.utc)


def validate_hypothesis(h):
    assert isinstance(h["text"],str) and h["group"] in GROUPS
    n,members=GROUPS[h["group"]]
    assert h["capacity"]==n and h["members"]==members and h["canonical_start"]==1
    assert type(h["length"]) is int and h["length"]==len(h["text"])<=n
    assert hashlib.sha256(h["text"].encode()).hexdigest()==h["UTF8_sha256"]
    assert h["provenance_class"] in ("SOURCED","GENERATED_GUESS") and h["origins"]
    eligible=[]
    for aid,P in ALPHABETS.items():
        bad=sorted(set(h["text"])-set(P))
        assert bad==h["unsupported_by_inventory"].get(aid,[])
        if not bad: eligible.append(aid)
    assert eligible==h["eligible_inventory_ids"]
    assert h["shorter_than_group_capacity"]==(len(h["text"])<n)


def load_packet(input_root):
    assert pin(input_root/PACKET/"COMPACT_PREFIXES.json")=={"bytes":289672,"raw_SHA256":PACKET_SHA}
    assert pin(input_root/PACKET/"ALPHABETS.json")=={"bytes":3855,"raw_SHA256":ALPHA_SHA}
    records=read(input_root/PACKET/"ALPHABETS.json")["inventories"]
    assert [r["id"] for r in records]==list(ALPHABETS)
    for r in records:
        P=ALPHABETS[r["id"]]
        assert r["characters"]==P and r["size"]==len(P)==len(set(P))
        assert r["codepoints"]==[f"U+{ord(ch):04X}" for ch in P]
        assert r["UTF8_sha256"]==hashlib.sha256(P.encode()).hexdigest()
    packet=read(input_root/PACKET/"COMPACT_PREFIXES.json")
    H=packet["hypotheses"]
    assert len(H)==219 and len({(h["group"],h["text"]) for h in H})==219
    assert len({h["id"] for h in H})==219
    counts=Counter()
    for h in H:
        validate_hypothesis(h)
        for aid in h["eligible_inventory_ids"]: counts[aid]+=1
    assert dict(counts)=={"EN27":99,"FI30":145,"EN31":130,"FI34":188}
    return packet


def regeneration():
    fresh=DEFAULT_OUT+"_fresh"; snapshots=DEFAULT_OUT+"/generated/inputs"
    return [f"python {SOURCE} --root . --input-root {snapshots} --out {fresh} --stage prepare",
            f"python {SOURCE} --root . --input-root {snapshots} --out {fresh} --stage run --approval ROOT_APPROVED"]


def manifest(out,extras=()):
    old=read(out/"MANIFEST.json")["entries"] if (out/"MANIFEST.json").exists() else []
    paths={e["path"] for e in old}|set(extras)
    write(out/"MANIFEST.json",{"schema":"raw_manifest_v1","entries":[{"path":p,**pin(out/p)} for p in sorted(paths)],
                               "dependencies":"Python3 standard library","seeds":[],"regeneration":regeneration()})


def prepare(input_root,out):
    assert not (out/"generated/ACTUAL_ACCESS.json").exists()
    control=controls()
    packet=load_packet(input_root)
    # Exact schema guards; no normalization/repair and sparse support retained.
    sample=packet["hypotheses"][0]
    for field,value in (("length",True),("canonical_start",0),("UTF8_sha256","0"*64),("capacity",23)):
        damaged=dict(sample,**{field:value})
        try: validate_hypothesis(damaged)
        except AssertionError: pass
        else: raise AssertionError("invalid source schema accepted")
    control["source_schema_guards"]=4
    raw=Path(__file__).read_bytes()
    assert b"\r" not in raw and all(b<128 for b in raw) and raw.endswith(b"\n")
    snapshots=[]; refs=[]
    for rel in INPUT_PATHS:
        data=(input_root/rel).read_bytes(); p=out/"generated/inputs"/rel
        p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(data)
        snapshot=str(p.relative_to(out)).replace("\\","/")
        snapshots.append(snapshot); refs.append({"path":rel,"snapshot":snapshot,**bytepin(data)})
    (out/"generated/EXECUTED_SOURCE.py").write_bytes(raw)
    eligible=sum(len(h["eligible_inventory_ids"]) for h in packet["hypotheses"])
    constants=sum(sum(basis([ALPHABETS[aid].index(ch) for ch in h["text"]]) is None for aid in h["eligible_inventory_ids"]) for h in packet["hypotheses"])
    info={"schema":"small_fixedhold3_inputs_v1","status":"CONTROLS_PASS_WAITING_ROOT_LAUNCH",
          "source":{"path":SOURCE,**bytepin(raw),"ASCII":True,"LF":True},"inputs":refs,
          "model":{"initial":"D0(i)=i+rho","read":"j=s*p+u mod83; emitD[j]","update":"swap0/j; newD[i]=work[3*i mod83]",
                   "key":"rho0..82; two distinct known letter ranks derive s,u; allletterj!=0,s!=0",
                   "frame":"c0metadata/c1event0/commonreset/header15carry/no bodyreset","cycle_partition":[1,41,41]},
          "counts":{"nominal_inventory_hypotheses":876,"eligible_inventory_hypotheses":eligible,
                    "unsupported_inventory_hypotheses":876-eligible,"source_constant_unidentified_pairs":constants,
                    "nominal_rho_branches":876*83,"ready_rho_branches":(eligible-constants)*83},
          "controls":{"path":"CONTROLS.json","fresh_exact_controls":4},"canonical_access":False,
          "budget_seconds":3600,"hard_deadline_UTC":DEADLINE.isoformat(),"regeneration":regeneration(),
          "scope_limits":["Old endpoint/one82cycle/atmost24 bounds do not close this two41cycle27..34 slice.",
                          "No old negative transfer, new multiplier/alphabet/frame menu, source repair or unknown-table filling.",
                          "Shared openings reuse constraints; no fresh or blind claim.","Ranks outside alphabet INVALID, never modulo alphabet size.",
                          "Numeric extended replay is distinct from ordinary valid plaintext reencryption."]}
    write(out/"CONTROLS.json",control); write(out/"INPUTS.json",info)
    write(out/"READING.json",{"schema":"reading_handoff_v1","read_ids":[],"coherent_ids":[],"reading_credit":0})
    manifest(out,snapshots+["generated/EXECUTED_SOURCE.py","CONTROLS.json","INPUTS.json","READING.json"])
    print(json.dumps({"stage":"prepare","status":"PASS_WAIT_ROOT","source":info["source"],"controls":control["counts"],"counts":info["counts"],"canonical_access":False}))


def run(input_root,out,approval):
    assert approval=="ROOT_APPROVED", "Root approval is required after final controls/packet validation"
    assert datetime.now(timezone.utc)<DEADLINE
    info=read(out/"INPUTS.json")
    assert info["status"]=="CONTROLS_PASS_WAITING_ROOT_LAUNCH"
    assert pin(Path(__file__))=={k:info["source"][k] for k in ("bytes","raw_SHA256")}
    assert not (out/"generated/ACTUAL_ACCESS.json").exists(), "One actual process already attempted"
    for ref in info["inputs"]:
        assert pin(input_root/ref["path"])=={k:ref[k] for k in ("bytes","raw_SHA256")},ref["path"]
    packet=load_packet(out/"generated/inputs")
    start=datetime.now(timezone.utc)
    write(out/"generated/ACTUAL_ACCESS.json",{"start_UTC":start.isoformat(),"root_launch_approved":True,"original_canonical_reads":1})
    raw=(input_root/"data/derived/messages.json").read_bytes()
    assert len(raw)==834847 and hashlib.sha256(raw).hexdigest()==EYE_SHA
    saved=out/"generated/inputs/data/derived/messages.json"
    saved.parent.mkdir(parents=True,exist_ok=True); saved.write_bytes(raw)
    data=json.loads(raw); assert isinstance(data["messages"],dict) and set(data["messages"])==set(IDS)
    messages={}
    for name,n in zip(IDS,LENGTHS):
        v=data["messages"][name]["values"]
        assert isinstance(v,list) and len(v)==n and all(type(y) is int and 0<=y<M for y in v)
        messages[name]=v
    # Each observed group/rho trajectory is reused; this is not independent
    # confirmation of an imposed plaintext opening.
    trajectories={}
    for group,(capacity,members) in GROUPS.items():
        assert messages[members[0]][1:1+capacity]==messages[members[1]][1:1+capacity]==messages[members[2]][1:1+capacity]
        trajectories[group]={rho:{name:rank_tape(messages[name][1:1+capacity],rho)[0] for name in members} for rho in range(M)}
    write(out/"generated/FORCED_TRAJECTORIES.json",trajectories)
    counts=Counter(); rows=[]; keys=[]; key_lookup={}
    for h in packet["hypotheses"]:
        for aid,P in ALPHABETS.items():
            supported=aid in h["eligible_inventory_ids"]
            ranks=[P.index(ch) for ch in h["text"]] if supported else []
            pair=basis(ranks) if supported else None
            for rho in range(M):
                row={"hypothesis":h["id"],"inventory":aid,"rho":rho,"group":h["group"],"length":h["length"],
                     "source_reference":PACKET+"COMPACT_PREFIXES.json#"+h["id"],"provenance_class":h["provenance_class"]}
                counts["nominal_rho_branches"]+=1
                if not supported:
                    row.update(status="INELIGIBLE_UNSUPPORTED",new_Eye_credit=0)
                elif pair is None:
                    row.update(status="UNIDENTIFIED_CONSTANT_CRIB",new_Eye_credit=0)
                elif (datetime.now(timezone.utc)-start).total_seconds()>3600:
                    row.update(status="UNKNOWN_CAP",new_Eye_credit=0)
                else:
                    all_tapes=[trajectories[h["group"]][rho][name][:len(ranks)] for name in h["members"]]
                    result=derive(ranks,all_tapes[0],len(P))
                    # Exactly the same complete key is checked on every member.
                    assert all(derive(ranks,tape,len(P))==result for tape in all_tapes)
                    row.update(result,new_Eye_credit=1,member_checks=3,reused_constraints=True)
                    counts["new_executed_rho_branches"]+=1
                    counts["basis_pairs_consumed"]+=2
                    if result["status"] in ("CONTRADICTION","CRIB_HIT"):
                        counts["whole_crib_constraints_unique"]+=len(ranks)
                        counts["whole_crib_constraints_reused_members"]+=2*len(ranks)
                        counts["post_basis_constraints_unique"]+=len(ranks)-2
                    if result["status"]=="CRIB_HIT":
                        key=(rho,result["s"],result["u"])
                        ident=(aid,key)
                        origin={"hypothesis":h["id"],"group":h["group"],"length":h["length"],"basis":pair,
                                "source_reference":row["source_reference"],"provenance_class":h["provenance_class"]}
                        if ident in key_lookup:
                            candidate=keys[key_lookup[ident]]; candidate["origins"].append(origin)
                            counts["duplicate_complete_key_origins"]+=1
                        else:
                            candidate={"id":f"FH3{len(keys)+1:04d}","inventory":aid,"key":key,"origins":[origin],
                                       "initial_deck":initial(rho),"all_letter_positions":[(key[1]*p+key[2])%M for p in range(len(P))]}
                            key_lookup[ident]=len(keys); keys.append(candidate)
                        row["candidate"]=candidate["id"]
                counts[row["status"]]+=1; rows.append(row)
    write(out/"generated/COMPLETE_KEYS.json",keys)
    compressed=gzip.compress("".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode(),mtime=0)
    (out/"generated/TRIALS.jsonl.gz").write_bytes(compressed)
    outputs=[]
    for candidate in keys:
        outputs.append(output_set(candidate,messages,counts))
    write(out/"generated/OUTPUTS.json",outputs)
    counts["unique_complete_keys"]=len(keys)
    counts["canonical_accesses"]=1
    for name in ("UNKNOWN_CAP","UNIDENTIFIED_CONSTANT_CRIB","CRIB_HIT","CONTRADICTION","OUTSIDE_S_ZERO","OUTSIDE_NONHOLD_RULE","prior_negative_reuses","ordinary_full_checks","ordinary_body_checks","numeric_extended_replays","all9_outputs","read_outputs"):
        counts.setdefault(name,0)
    assert counts["nominal_rho_branches"]==876*83
    assert counts["new_executed_rho_branches"]==sum(counts[x] for x in ("CRIB_HIT","CONTRADICTION","OUTSIDE_S_ZERO","OUTSIDE_NONHOLD_RULE"))
    assert counts["nominal_rho_branches"]==counts["new_executed_rho_branches"]+sum(counts[x] for x in ("INELIGIBLE_UNSUPPORTED","UNIDENTIFIED_CONSTANT_CRIB","UNKNOWN_CAP"))
    assert pin(Path(__file__))=={k:info["source"][k] for k in ("bytes","raw_SHA256")}
    result={"schema":"small_fixedhold3_result_v1","status":"UNCLEAR_READING_HANDOFF" if keys else "UNCLEAR" if counts["UNKNOWN_CAP"] or counts["UNIDENTIFIED_CONSTANT_CRIB"] else "NOTHING",
            "counts":dict(counts),"source":info["source"],"source_unchanged_after_final_controls_and_access":True,
            "canonical_pin":bytepin(raw),"reading":{"read_keys":0,"unread_keys":len(keys),"coherent_keys":0},
            "key_reference":"generated/COMPLETE_KEYS.json","outputs_reference":"generated/OUTPUTS.json",
            "limits":info["scope_limits"],"regeneration":regeneration()}
    write(out/"RESULT.json",result)
    write(out/"ACCOUNTING.json",{"nominal_inventory_hypotheses":876,"eligible_inventory_hypotheses":562,
                                 "rho_branch_partition":dict(counts),"source_aliases_zero_new_credit":341,
                                 "reading_credit":0,"no_language_score":True})
    manifest(out,["generated/ACTUAL_ACCESS.json","generated/inputs/data/derived/messages.json","generated/FORCED_TRAJECTORIES.json",
                  "generated/COMPLETE_KEYS.json","generated/TRIALS.jsonl.gz","generated/OUTPUTS.json","RESULT.json","ACCOUNTING.json"])
    print(json.dumps({"stage":"actual","status":result["status"],"counts":dict(counts),"source_unchanged":True,"reading_handoff":bool(keys)}))


def output_set(candidate,messages,counts):
    P=ALPHABETS[candidate["inventory"]]; key=candidate["key"]
    records=[]
    for name in IDS:
        observed=messages[name][1:]
        decoded,end=decode(observed,P,key)
        # This extended numeric replay retains invalid/out-of-alphabet ranks.
        D=initial(key[0]); replay=[]
        for p in decoded["ranks"]:
            j=(key[1]*p+key[2])%M; replay.append(D[j]); D=update(D,j)
        assert replay==observed and D==end
        counts["numeric_extended_replays"]+=1
        ordinary_full=False; ordinary_header=False; ordinary_body=False
        if decoded["valid_text"] is not None:
            assert encrypt(decoded["valid_text"],P,key)[0]==observed
            assert encrypt(decoded["valid_text"][:15],P,key)[0]==observed[:15]
            ordinary_full=ordinary_header=True
            counts["ordinary_full_checks"]+=1; counts["ordinary_header_checks"]+=1
        body=decoded["characters"][15:]
        body_text="".join(body) if all(ch is not None for ch in body) else None
        if body_text is not None:
            _,entry=rank_tape(observed[:15],key[0])
            assert encrypt(body_text,P,key,entry)[0]==observed[15:]
            ordinary_body=True; counts["ordinary_body_checks"]+=1
        render="".join(ch if ch is not None else f"<INVALID:{p}>" for ch,p in zip(decoded["characters"],decoded["ranks"]))
        records.append({"message":name,"metadata_c0":messages[name][0],"metadata_plaintext_credit":0,
                        "decoded":decoded,"header15_characters":decoded["characters"][:15],"body_characters":body,
                        "valid_body_text":body_text,"diagnostic_render":render,
                        "ordinary_full_check":ordinary_full,"ordinary_header_check":ordinary_header,
                        "ordinary_context_body_check":ordinary_body,"numeric_extended_replay":True,
                        "uncribbed_start_events":[o["length"] for o in candidate["origins"]]})
        counts["all9_outputs"]+=1
        counts["invalid_plaintext_slots"]+=len(decoded["invalid_events"])
    return {"id":candidate["id"],"inventory":candidate["inventory"],"key":key,"origins":candidate["origins"],"messages":records}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument("--input-root",type=Path)
    p.add_argument("--out",type=Path,default=Path(DEFAULT_OUT))
    p.add_argument("--stage",choices=("prepare","run"),required=True)
    p.add_argument("--approval",default="")
    args=p.parse_args(); root=args.root.resolve(); inputs=(args.input_root or root).resolve()
    out=args.out if args.out.is_absolute() else root/args.out
    if args.stage=="prepare": prepare(inputs,out)
    else: run(inputs,out,args.approval)


if __name__=="__main__": main()
