#!/usr/bin/env python3
"""Selected08: arbitrary letter cuts, rotate then literal pull3, ordered reset."""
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

MOD=83
SOURCE="scripts/tier1_rotate_cut_deck_cribs.py"
OUT="results/tier1_rotate_cut_deck_cribs_20261012"
PACKET="results/grimm_small_cribs_20261012"
DEADLINE=datetime(2026,10,14,18,45,18,tzinfo=timezone.utc)
EYE_SHA="b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
IDS=["east1","west1","east2","west2","east3","west3","east4","west4","east5"]
LENGTHS=[99,103,118,102,137,124,119,120,114]
GROUPS={"G24":(24,["east1","west1","east2"]),"G20":(20,["east4","west4","east5"])}
ALPHABETS={"EN27":"ABCDEFGHIJKLMNOPQRSTUVWXYZ ",
           "FI30":"ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ",
           "EN31":"ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?",
           "FI34":"ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?"}
CONTEXT=["AGENTS.md","notes/SOLVE_GOAL.md","notes/IDEAS.md",
         "notes/ROTATE_CUT_DECK_PLAN_20261012.md",
         "notes/ARBITRARY_CUT_DECK_PLAN_20261012.md",
         "notes/SMALL_ALPHABET_DECK_PLAN_20261012.md",
         "notes/ROTATION_SHUFFLE_ABA.md","notes/AFFINE_SHUFFLE_FOUR.md",
         "notes/MODULAR_SHUFFLE_EDGES.md","data/research-map.json",
         "scripts/rotation_shuffle_aba_probe.py"]
INPUTS=CONTEXT+[PACKET+"/"+stem+".json" for stem in
                ["COMPACT_PREFIXES","ALPHABETS","RESULT","INPUTS","MANIFEST"]]
HELD={"AGENTS.md","notes/SOLVE_GOAL.md"}|set(INPUTS[len(CONTEXT):])


def initial(rho):
    return [(i+rho)%MOD for i in range(MOD)]


def update(deck,j):
    rotated=deck[j:]+deck[:j]
    return [rotated[(3*i)%MOD] for i in range(MOD)]


def scatter(deck,j):
    answer=[None]*MOD
    # Independent card transport: rotation then inverse3 scatter.
    for oldpos,value in enumerate(deck):
        newpos=(28*(oldpos-j))%MOD
        answer[newpos]=value
    assert all(v is not None for v in answer)
    return answer


def valid_table(table):
    values=list(table.values())
    return all(type(v) is int and 0<v<MOD for v in values) and len(set(values))==len(values)


def encode(text,table,rho,deck=None,independent=False):
    assert valid_table(table)
    state=initial(rho) if deck is None else list(deck)
    wire=[]
    for ch in text:
        j=table[ch]
        wire.append(state[j])
        state=(scatter if independent else update)(state,j)
    return wire,state


def force(wire,rho):
    state=initial(rho)
    cuts=[]
    for t,y in enumerate(wire):
        observed=state.index(y)
        algebraic=((y-rho)%MOD if t==0 else
                   pow(3,-t,MOD)*(y-wire[t-1])%MOD)
        assert observed==algebraic
        cuts.append(observed)
        state=update(state,observed)
        assert state==[(pow(3,t+1,MOD)*i+y)%MOD for i in range(MOD)]
    return cuts,state


def bind(text,cuts):
    assert len(text)==len(cuts)
    table={}; inverse={}
    for t,(ch,j) in enumerate(zip(text,cuts)):
        if j==0:
            return None,{"kind":"ZERO_CUT","event":t}
        if ch in table and table[ch]!=j:
            return None,{"kind":"REPEATED_LETTER","event":t}
        if j in inverse and inverse[j]!=ch:
            return None,{"kind":"CUT_COLLISION","event":t}
        table[ch]=j; inverse[j]=ch
    return table,None


def render(chars,cuts):
    return "".join(ch if ch is not None else "<CUT:%d>"%j
                   for ch,j in zip(chars,cuts))


def decode_cuts(cuts,table):
    inverse={j:ch for ch,j in table.items()}
    return [inverse.get(j) for j in cuts]


def support_status(cuts,size):
    if 0 in cuts:
        return "ZERO_CUT"
    if len(cuts)>size:
        return "EXCESS_SUPPORT"
    return "PASS"


def bytepin(raw):
    return {"bytes":len(raw),"raw_SHA256":hashlib.sha256(raw).hexdigest()}


def pin(path):
    return bytepin(path.read_bytes())


def read(path):
    return json.loads(path.read_bytes())


def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=True,indent=2)+"\n",
                    encoding="ascii",newline="\n")


def sourcepin():
    raw=Path(__file__).read_bytes()
    assert raw.isascii() and b"\r" not in raw and raw.endswith(b"\n")
    dump=ast.dump(ast.parse(raw),include_attributes=False).encode("utf-8")
    return {"path":SOURCE,**bytepin(raw),"ASCII":True,"LF":True,
            "AST_SHA256":hashlib.sha256(dump).hexdigest()}


def controls():
    fixtures=[
        ("EN27",19,2,24,"HELLO HELLO THIS OPENING KEEPS STATE WHEN Z APPEARS"),
        ("FI30",36,5,20,"SALAINEN SALAINEN VIESTI JATKUU \u00c5\u00c4\u00d6 METS\u00c4SS\u00c4"),
        ("EN31",63,7,24,"READ READ THIS, FRIEND! Z? THE NEXT MESSAGE HAS A GAP."),
        ("FI34",81,11,20,"KATSO KATSO T\u00c4T\u00c4 POLKUA! \u00c5\u00d6? VIESTI JATKUU, MATKAAJA.")]
    rows=[]; counts=Counter()
    for aid,rho,scale,length,text in fixtures:
        alphabet=ALPHABETS[aid]
        full={ch:scale*pow(3,p,MOD)%MOD for p,ch in enumerate(alphabet)}
        assert valid_table(full)
        diffs=[(full[alphabet[p+1]]-full[alphabet[p]])%MOD for p in range(len(alphabet)-1)]
        assert len(set(diffs))>1, "Fresh full cut key must be nonaffine"
        wire,end=encode(text,full,rho)
        independent,otherend=encode(text,full,rho,independent=True)
        assert wire==independent and end==otherend
        cuts,state=force(wire,rho)
        assert cuts==[full[ch] for ch in text] and state==end
        table,error=bind(text[:length],cuts[:length])
        expected={ch:full[ch] for ch in text[:length]}
        assert error is None and table==expected
        assert len(table)<len(alphabet)
        compatible=[]
        for trial in range(MOD):
            trialcuts,_=force(wire[:length],trial)
            candidate,error=bind(text[:length],trialcuts)
            if candidate is not None:
                compatible.append(trial)
        assert compatible==[rho], (aid,compatible,rho)
        chars=decode_cuts(cuts,table)
        expectedchars=[ch if ch in table else None for ch in text]
        assert chars==expectedchars and any(ch is None for ch in chars[length:])
        # Every cut, character/gap and state is checked against full key.
        oracle=initial(rho)
        gap_seen=False; known_after_gap=False
        for t,(ch,j) in enumerate(zip(text,cuts)):
            assert oracle[j]==wire[t] and j==full[ch]
            if chars[t] is None:
                gap_seen=True
            elif gap_seen:
                known_after_gap=True
            oracle=scatter(oracle,j)
            assert oracle==[(pow(3,t+1,MOD)*i+wire[t])%MOD for i in range(MOD)]
            counts["partial_continuation_event_state_checks"]+=1
        assert known_after_gap
        assert encode(text[15:],full,rho,force(wire[:15],rho)[1])[0]==wire[15:]
        assert encode(text[15:],full,rho)[0]!=wire[15:]
        for meta in (0,39,82):
            assert force(([meta]+wire)[1:],rho)[0]==cuts
            counts["metadata_reset"]+=1
        assert encode(text,full,rho)[0]==wire
        assert all(a!=b for a,b in zip(wire,wire[1:]))
        for j in range(MOD):
            deck=initial(rho)
            assert update(deck,j)==scatter(deck,j)
            assert force([deck[j]],rho)[0]==[j]
            counts["independent_all83_cut_checks"]+=1
        # Complete-table controls are separate all-letter supplied cribs.
        alltext=alphabet+alphabet[::-1]
        allwire,_=encode(alltext,full,rho)
        allcuts,_=force(allwire,rho)
        recovered,error=bind(alltext,allcuts)
        assert error is None and recovered==full
        assert "".join(decode_cuts(allcuts,recovered))==alltext
        assert encode(alltext,recovered,rho)[0]==allwire
        counts["separate_allletter_fulltable_encoder_inverse"]+=1
        # Distinct first twelve letters give genuine first-cut/rho ambiguity.
        unique=alphabet[:12]; uniquewire,_=encode(unique,full,rho)
        ambiguous=[]
        for trial in range(MOD):
            tc,_=force(uniquewire,trial)
            candidate,error=bind(unique,tc)
            if candidate is not None:
                ambiguous.append(trial)
        assert rho in ambiguous and len(ambiguous)>1
        # Corrupt a nonfirst occurrence with an earlier nonfirst equal letter.
        pair=next((i,j) for i in range(1,length) for j in range(i+1,length)
                  if text[i]==text[j])
        broken=wire[:length].copy(); broken[pair[1]]=(broken[pair[1]]+1)%MOD
        for trial in range(MOD):
            bc,_=force(broken,trial)
            candidate,error=bind(text[:length],bc)
            assert candidate is None
        for boundary in (0,1,2,15,16,20,24,41,len(text)):
            bw,_=encode(text[:boundary],full,rho)
            assert force(bw,rho)[0]==[full[ch] for ch in text[:boundary]]
            counts["boundary_length_checks"]+=1
        assert pow(3,41,MOD)==1
        assert support_status(set(range(1,len(alphabet)+1)),len(alphabet))=="PASS"
        assert support_status(set(range(1,len(alphabet)+2)),len(alphabet))=="EXCESS_SUPPORT"
        assert support_status({0,1},len(alphabet))=="ZERO_CUT"
        rows.append({"inventory":aid,"rho":rho,"full_nonaffine_control_table":full,
                     "text":text,"crib_length":length,"ciphertext":wire,
                     "identified_table":table,"missing_letters":[ch for ch in alphabet if ch not in table],
                     "unique_rho":compatible,"partial_render":render(chars,cuts),
                     "exact_partial_letters_gaps_cuts_states":True,
                     "first_nonrepeat_compatible_rhos":ambiguous,
                     "short_crib_complete_key_credit":0})
        counts["fresh_nonaffine_partial_map_controls"]+=1
    assert bind("ABA",[1,2,3])[1]["kind"]=="REPEATED_LETTER"
    assert bind("AB",[1,1])[1]["kind"]=="CUT_COLLISION"
    assert bind("A",[0])[1]["kind"]=="ZERO_CUT"
    assert bind("",[])==({},None)
    assert not valid_table({"A":0}) and not valid_table({"A":1,"B":1})
    return {"status":"PASS","canonical_access":False,"source":sourcepin(),
            "counts":dict(counts),"fixtures":rows,"actual_short_crib_complete_key_credit":0,
            "support_repeat_injectivity_nonzero_corruption_gap_state_phase41_carry":"PASS"}


def validate(h):
    assert isinstance(h,dict) and isinstance(h["id"],str) and h["id"]
    capacity,members=GROUPS[h["group"]]
    assert h["capacity"]==capacity and h["members"]==members and h["canonical_start"]==1
    text=h["text"]
    assert isinstance(text,str) and 0<len(text)<=capacity
    assert type(h["length"]) is int and len(text)==h["length"]
    assert text==unicodedata.normalize("NFC",text)
    assert hashlib.sha256(text.encode("utf-8")).hexdigest()==h["UTF8_sha256"]
    assert h["shorter_than_group_capacity"]==(len(text)<capacity)
    assert h["provenance_class"] in ("SOURCED","GENERATED_GUESS")
    assert isinstance(h["origins"],list) and h["origins"]
    eligible=[a for a,p in ALPHABETS.items() if set(text)<=set(p)]
    assert h["eligible_inventory_ids"]==eligible
    unsupported=h["unsupported_by_inventory"]
    assert isinstance(unsupported,dict) and set(unsupported)<=set(ALPHABETS)
    for aid,p in ALPHABETS.items():
        supplied=unsupported.get(aid,[])
        assert isinstance(supplied,list) and len(supplied)==len(set(supplied))
        assert set(supplied)==set(text)-set(p)


def packet(root):
    inventories=read(root/PACKET/"ALPHABETS.json")["inventories"]
    assert [r["id"] for r in inventories]==list(ALPHABETS)
    for r in inventories:
        p=ALPHABETS[r["id"]]
        assert r["characters"]==p and r["size"]==len(p)
        assert r["codepoints"]==["U+%04X"%ord(ch) for ch in p]
        assert r["UTF8_sha256"]==hashlib.sha256(p.encode("utf-8")).hexdigest()
    hypotheses=read(root/PACKET/"COMPACT_PREFIXES.json")["hypotheses"]
    assert len(hypotheses)==312 and len({h["id"] for h in hypotheses})==312
    assert len({(h["group"],h["text"]) for h in hypotheses})==312
    for h in hypotheses:
        validate(h)
    counts=Counter(a for h in hypotheses for a in h["eligible_inventory_ids"])
    assert [counts[a] for a in ALPHABETS]==[126,215,166,272]
    return hypotheses


def commands():
    snapshot=OUT+"/generated/inputs"; fresh=OUT+"_fresh"
    return [f"python {SOURCE} --root . --input-root {snapshot} --out {fresh} --stage prepare",
            f"python {SOURCE} --root . --input-root {snapshot} --out {fresh} --stage run --approval ROOT_APPROVED"]


def manifest(out,extra=(),decoded=None):
    old=read(out/"MANIFEST.json") if (out/"MANIFEST.json").exists() else {}
    paths={e["path"] for e in old.get("entries",[])}|set(extra)
    write(out/"MANIFEST.json",{"schema":"raw_manifest_v1",
          "entries":[{"path":p,**pin(out/p)} for p in sorted(paths)],
          "decoded_entries":decoded or old.get("decoded_entries",[]),
          "dependencies":"Python3 standard library","seeds":[],"regeneration":commands()})


def prepare(root,out):
    assert not (out/"generated/ACTUAL_ACCESS.json").exists()
    control=controls()
    hypotheses=packet(root)
    sample=hypotheses[0]
    for field,value in (("length",True),("canonical_start",0),
                        ("capacity",23),("UTF8_sha256","0"*64)):
        damaged=dict(sample,**{field:value})
        try:
            validate(damaged)
        except AssertionError:
            pass
        else:
            raise AssertionError("Invalid source field accepted")
    sparse=next(h for h in hypotheses if h["unsupported_by_inventory"])
    damaged=dict(sparse,unsupported_by_inventory=dict(sparse["unsupported_by_inventory"]))
    del damaged["unsupported_by_inventory"][next(iter(damaged["unsupported_by_inventory"]))]
    try:
        validate(damaged)
    except AssertionError:
        pass
    else:
        raise AssertionError("Missing nonempty sparse unsupported entry accepted")
    control["source_schema_guards"]=5
    refs=[]; extra=[]
    for rel in INPUTS:
        raw=(root/rel).read_bytes(); snapshot="generated/inputs/"+rel
        target=out/snapshot; target.parent.mkdir(parents=True,exist_ok=True); target.write_bytes(raw)
        refs.append({"path":rel,"snapshot":snapshot,"held_at_run":rel in HELD,**bytepin(raw)})
        extra.append(snapshot)
    snap=out/"generated/EXECUTED_SOURCE.py"
    snap.parent.mkdir(parents=True,exist_ok=True); snap.write_bytes(Path(__file__).read_bytes())
    info={"schema":"rotate_cut_inputs_v1","status":"PASS_WAIT_ROOT","source":sourcepin(),
          "inputs":refs,"model":{"initial":"D0(i)=i+rho; rho0..82",
             "selection":"arbitrary fixed injective letter cuts in1..82; no rank formula",
             "read_update":"emitD[j]; rotate full deck leftj; pull3",
             "closed_inverse":"j0=y0-rho; jt=3^(-t)*(yt-y_(t-1)) t>=1",
             "frame":"c0metadata/c1event0/commonreset/header15carry/no bodyreset"},
          "counts":{"hypotheses":312,"nominal_inventory_hypotheses":1248,
             "eligible_inventory_hypotheses":779,"unsupported_inventory_hypotheses":469,
             "nominal_crib_rho_branches":103584,"eligible_crib_rho_branches":64657,
             "model_rho_inventory_support_branches":332},
          "controls":{"fresh_partial_map_fixtures":4,"short_crib_fullkey_credit":0,
                      "separate_allletter_encoder_inverse":4,"source_schema_guards":5},
          "budget_seconds":3600,"hard_deadline_UTC":DEADLINE.isoformat(),
          "canonical_access":False,"regeneration":commands(),
          "scope_limits":["Old fixed ASCII cut-book exclusions are not transferred.",
             "No free initial deck, fitted shuffle/table completion or language score.",
             "A24/20 crib cannot identify27..34 cuts; compatible keys are PARTIAL/UNKNOWN.",
             "Unmapped cuts remain stable gaps; ciphertext maintains exact state.",
             "Numeric forced-cut replay is distinct from ordinary identified-text checks.",
             "Necessary support preclusions are separate from actual crib checks.",
             "All9 historically exposed; no fresh/blind or general-GAK claim."]}
    write(out/"CONTROLS.json",control); write(out/"INPUTS.json",info)
    write(out/"READING.json",{"schema":"partial_reading_handoff_v1",
          "read_ids":[],"coherent_ids":[],"reading_credit":0})
    manifest(out,extra+["CONTROLS.json","INPUTS.json","READING.json","generated/EXECUTED_SOURCE.py"])
    print(json.dumps({"stage":"prepare","status":"PASS_WAIT_ROOT","source":info["source"],
          "controls":control["counts"],"schema_guards":5,"counts":info["counts"],"canonical_access":False}))


def dumpgzip(path,objects):
    path.parent.mkdir(parents=True,exist_ok=True)
    digest=hashlib.sha256(); size=0; rows=0
    with path.open("wb") as file:
        with gzip.GzipFile(fileobj=file,mode="wb",mtime=0) as stream:
            for obj in objects:
                raw=(json.dumps(obj,ensure_ascii=True,separators=(",",":"))+"\n").encode("ascii")
                digest.update(raw); size+=len(raw); rows+=1; stream.write(raw)
    return {"path":str(path.name),"decoded_bytes":size,"decoded_SHA256":digest.hexdigest(),"rows":rows}


def state_at(wire,rho,t):
    return initial(rho) if t==0 else [(pow(3,t,MOD)*i+wire[t-1])%MOD for i in range(MOD)]


def partial_outputs(messages,traces,entries):
    answer=[]; counts=Counter()
    for entry in entries:
        rho=entry["rho"]; table=entry["identified_table"]; message_rows=[]
        for name in IDS:
            wire=messages[name][1:]; cuts=traces[rho][name]
            chars=decode_cuts(cuts,table)
            gaps=[{"event":t,"canonical_index":t+1,"cut":j} for t,(j,ch) in enumerate(zip(cuts,chars)) if ch is None]
            runchecks=[]
            t=0
            while t<len(chars):
                if chars[t] is None:
                    t+=1; continue
                start=t
                while t<len(chars) and chars[t] is not None:
                    t+=1
                text="".join(chars[start:t])
                assert encode(text,table,rho,state_at(wire,rho,start))[0]==wire[start:t]
                runchecks.append({"event_start":start,"length":t-start,"ordinary_carried_run":"PASS"})
                counts["ordinary_identified_run_checks"]+=1
            full="".join(chars) if not gaps else None
            header="".join(chars[:15]) if all(ch is not None for ch in chars[:15]) else None
            body="".join(chars[15:]) if all(ch is not None for ch in chars[15:]) else None
            checks={"ordinary_full":None,"ordinary_header15":None,"ordinary_carried_body":None}
            if full is not None:
                assert encode(full,table,rho)[0]==wire
                checks["ordinary_full"]="PASS"; counts["ordinary_full_checks"]+=1
            if header is not None:
                assert encode(header,table,rho)[0]==wire[:15]
                checks["ordinary_header15"]="PASS"; counts["ordinary_header_checks"]+=1
            if body is not None:
                assert encode(body,table,rho,state_at(wire,rho,15))[0]==wire[15:]
                checks["ordinary_carried_body"]="PASS"; counts["ordinary_body_checks"]+=1
            diagnostic=render(chars,cuts)
            message_rows.append({"message":name,"c0_metadata":messages[name][0],"c0_plaintext_credit":0,
                "characters":chars,"symbolic_cuts":cuts,"gaps":gaps,"partial_render":diagnostic,
                "partial_render_UTF8_sha256":hashlib.sha256(diagnostic.encode("utf-8")).hexdigest(),
                "full_identified_text":full,"header15_identified_text":header,"body_identified_text":body,
                "ordinary_checks":checks,"identified_run_checks":runchecks,
                "uncribbed_event_start_by_origin":[{"hypothesis":o["hypothesis"],"event_start":o["length"]}
                    for o in entry["origins"] if name in GROUPS[o["group"]][1]]})
            counts["partial_message_outputs"]+=1
            counts["identified_output_slots"]+=len(chars)-len(gaps)
            counts["gap_output_slots"]+=len(gaps)
        answer.append({"id":entry["id"],"inventory":entry["inventory"],"rho":rho,
                       "identified_table":table,"missing_letters":entry["missing_letters"],
                       "status":"PARTIAL_UNKNOWN","origins":entry["origins"],"messages":message_rows})
    return answer,counts


def run(root,out,approval):
    assert approval=="ROOT_APPROVED" and datetime.now(timezone.utc)<DEADLINE
    info=read(out/"INPUTS.json")
    assert info["status"]=="PASS_WAIT_ROOT" and info["source"]==sourcepin()
    assert not (out/"generated/ACTUAL_ACCESS.json").exists(),"One actual attempt already consumed"
    for r in info["inputs"]:
        if r["held_at_run"]:
            assert pin(root/r["path"])=={k:r[k] for k in ("bytes","raw_SHA256")},r["path"]
    hypotheses=packet(out/"generated/inputs")
    start=datetime.now(timezone.utc); tick=time.monotonic()
    write(out/"generated/ACTUAL_ACCESS.json",{"start_UTC":start.isoformat(),
          "root_launch_approved":True,"original_canonical_reads":1})
    raw=(root/"data/derived/messages.json").read_bytes()
    assert len(raw)==834847 and hashlib.sha256(raw).hexdigest()==EYE_SHA
    target=out/"generated/inputs/data/derived/messages.json"
    target.parent.mkdir(parents=True,exist_ok=True); target.write_bytes(raw)
    data=json.loads(raw); assert isinstance(data["messages"],dict) and set(data["messages"])==set(IDS)
    messages={}
    for name,length in zip(IDS,LENGTHS):
        values=data["messages"][name]["values"]
        assert isinstance(values,list) and len(values)==length
        assert all(type(y) is int and 0<=y<MOD for y in values)
        messages[name]=values
    traces={}; support=[]; counts=Counter(); statuses={}
    witnesses={}; interior=set()
    for rho in range(MOD):
        if time.monotonic()-tick>=3600 or datetime.now(timezone.utc)>=DEADLINE:
            for aid in ALPHABETS:
                statuses[rho,aid]="UNKNOWN_CAP"
                support.append({"rho":rho,"inventory":aid,"status":"UNKNOWN_CAP"})
            continue
        permessage={}
        allcuts=set()
        rho_witnesses={}
        for name in IDS:
            wire=messages[name][1:]; cuts,_=force(wire,rho); permessage[name]=cuts
            counts["literal_closedform_event_checks"]+=len(cuts)
            counts["forced_message_trajectories"]+=1
            for t,j in enumerate(cuts):
                allcuts.add(j)
                if j not in rho_witnesses:
                    rho_witnesses[j]={"message":name,"event":t,"canonical_index":t+1,
                         "cut":j,"rho":rho,"ciphercard":wire[t],
                         "previous_ciphercard":None if t==0 else wire[t-1]}
                if rho==0 and t>=1:
                    interior.add(j)
                    witnesses.setdefault(j,rho_witnesses[j] if rho_witnesses[j]["event"]>=1 else
                        {"message":name,"event":t,"canonical_index":t+1,"cut":j,"rho":0,
                         "ciphercard":wire[t],"previous_ciphercard":wire[t-1]})
            if rho and 0 in traces:
                assert cuts[1:]==traces[0][name][1:]
        traces[rho]=permessage
        for aid,alphabet in ALPHABETS.items():
            status=support_status(allcuts,len(alphabet))
            statuses[rho,aid]=status
            counts["model_rho_inventory_support_checks"]+=1
            counts["model_support_"+status]+=1
            row={"rho":rho,"inventory":aid,"inventory_size":len(alphabet),"status":status,
                 "union_cuts":sorted(allcuts),"nonzero_union_size":len(allcuts-{0}),
                 "union_size":len(allcuts)}
            if status=="ZERO_CUT":
                row["zero_witness"]=rho_witnesses[0]
            elif status=="EXCESS_SUPPORT":
                row["excess_cut_witnesses"]=[rho_witnesses[j] for j in sorted(allcuts-{0})[:len(alphabet)+1]]
            support.append(row)
    tracepath=out/"generated/TRACES.jsonl.gz"
    tracepin=dumpgzip(tracepath,({"rho":rho,"cuts":traces[rho]} for rho in sorted(traces)))
    supportobj={"schema":"rotate_cut_support_v1","rho_inventory_rows":support,
         "interior_union_independent_of_rho":sorted(interior),
         "interior_union_size":len(interior),"interior_cut_witnesses":[witnesses[j] for j in sorted(witnesses)],
         "literal_closedform_event_checks":counts["literal_closedform_event_checks"],
         "forced_message_trajectories":counts["forced_message_trajectories"],
         "min_nonzero_support_by_inventory":{a:min([r["nonzero_union_size"] for r in support
                       if r["inventory"]==a and "nonzero_union_size" in r],default=None) for a in ALPHABETS}}
    write(out/"generated/SUPPORT.json",supportobj)
    entries=[]; signatures={}
    def trialrows():
        for h in hypotheses:
            for aid,alphabet in ALPHABETS.items():
                for rho in range(MOD):
                    counts["nominal_crib_rho_branches"]+=1
                    error=None
                    if aid not in h["eligible_inventory_ids"]:
                        status="INELIGIBLE_UNSUPPORTED"
                    elif statuses[rho,aid]=="UNKNOWN_CAP":
                        status="UNKNOWN_CAP"
                    elif statuses[rho,aid]!="PASS":
                        status="SUPPORT_PRECLUDED"
                    elif time.monotonic()-tick>=3600 or datetime.now(timezone.utc)>=DEADLINE:
                        status="UNKNOWN_CAP"
                    else:
                        counts["actual_crib_checks"]+=1
                        table=None
                        for name in h["members"]:
                            known=traces[rho][name][:h["length"]]
                            candidate,error=bind(h["text"],known)
                            if candidate is None:
                                break
                            if table is not None and candidate!=table:
                                error={"kind":"GROUP_MISMATCH","message":name}
                                break
                            table=candidate
                        if error or table is None:
                            status="CRIB_CONTRADICTION"
                        else:
                            status="PARTIAL_COMPATIBLE"
                            missing=[ch for ch in alphabet if ch not in table]
                            assert missing, "Short supplied crib cannot identify all inventory letters"
                            signature=(aid,rho,tuple((ch,table[ch]) for ch in alphabet if ch in table))
                            if signature not in signatures:
                                entry={"id":"RCP%04d"%(len(entries)+1),"status":"PARTIAL_UNKNOWN",
                                       "inventory":aid,"rho":rho,"identified_table":table,
                                       "missing_letters":missing,"origins":[]}
                                signatures[signature]=entry; entries.append(entry)
                            signatures[signature]["origins"].append({"hypothesis":h["id"],"group":h["group"],
                                  "length":h["length"],"source_reference":PACKET+"/COMPACT_PREFIXES.json#"+h["id"],
                                  "provenance_class":h["provenance_class"]})
                    counts[status]+=1
                    yield [h["id"],aid,rho,status,error]
    trialpath=out/"generated/TRIALS.jsonl.gz"
    trialpin=dumpgzip(trialpath,trialrows())
    partition=["INELIGIBLE_UNSUPPORTED","UNKNOWN_CAP","SUPPORT_PRECLUDED",
               "CRIB_CONTRADICTION","PARTIAL_COMPATIBLE"]
    for name in partition+["actual_crib_checks","model_support_ZERO_CUT","model_support_EXCESS_SUPPORT",
              "model_support_PASS"]:
        counts[name]+=0
    assert sum(counts[name] for name in partition)==103584
    assert counts["actual_crib_checks"]==counts["CRIB_CONTRADICTION"]+counts["PARTIAL_COMPATIBLE"]
    decoded,outcounts=partial_outputs(messages,traces,entries)
    counts.update(outcounts)
    for name in ["ordinary_full_checks","ordinary_header_checks","ordinary_body_checks",
                 "ordinary_identified_run_checks","partial_message_outputs",
                 "identified_output_slots","gap_output_slots"]:
        counts[name]+=0
    counts["unique_compatible_partial_maps"]=len(entries)
    counts["complete_keys"]=0; counts["reading_credit"]=0
    counts["canonical_accesses"]=1; counts["prior_negative_reuses"]=0
    counts["candidate_numeric_replays"]=0
    assert info["source"]==sourcepin()
    write(out/"generated/PARTIAL_MAPS.json",entries)
    write(out/"generated/OUTPUTS.json",decoded)
    status=("UNCLEAR_PARTIAL_READING_HANDOFF" if entries else "UNCLEAR" if counts["UNKNOWN_CAP"] else "NOTHING")
    result={"schema":"rotate_cut_result_v1","status":status,"source":info["source"],
            "source_unchanged_after_final_controls_access":True,"canonical_pin":bytepin(raw),
            "counts":dict(counts),"interior_union_size":len(interior),
            "partial_map_reference":"generated/PARTIAL_MAPS.json","output_reference":"generated/OUTPUTS.json",
            "support_reference":"generated/SUPPORT.json","scope_limits":info["scope_limits"],
            "reading":{"read_partial_maps":0,"unread_partial_maps":len(entries),"coherent_maps":0},
            "elapsed_seconds":time.monotonic()-tick,"regeneration":commands()}
    write(out/"RESULT.json",result)
    write(out/"ACCOUNTING.json",{"hypotheses":312,"nominal_inventory_hypotheses":1248,
         "eligible_inventory_hypotheses":779,"unsupported_inventory_hypotheses":469,
         "model_support_checks_are_distinct_from_crib_checks":True,
         "counts":dict(counts),"trial_columns":["hypothesis","inventory","rho","status","conflict"],
         "reading_credit":0,"short_crib_complete_key_credit":0,"no_language_score":True})
    tracepin["path"]="generated/TRACES.jsonl.gz"; trialpin["path"]="generated/TRIALS.jsonl.gz"
    manifest(out,["generated/ACTUAL_ACCESS.json","generated/inputs/data/derived/messages.json",
         "generated/TRACES.jsonl.gz","generated/SUPPORT.json","generated/TRIALS.jsonl.gz",
         "generated/PARTIAL_MAPS.json","generated/OUTPUTS.json","RESULT.json","ACCOUNTING.json"],
         [tracepin,trialpin])
    print(json.dumps({"stage":"actual","status":status,"counts":dict(counts),
          "interior_union_size":len(interior),"source_unchanged":True,
          "elapsed_seconds":result["elapsed_seconds"],"reading_handoff":bool(entries)}))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path("."))
    parser.add_argument("--input-root",type=Path)
    parser.add_argument("--out",type=Path,default=Path(OUT))
    parser.add_argument("--stage",choices=["prepare","run"],required=True)
    parser.add_argument("--approval",default="")
    args=parser.parse_args(); root=args.root.resolve()
    out=(root/args.out).resolve() if not args.out.is_absolute() else args.out.resolve()
    assert out==root/OUT or out.name.startswith(Path(OUT).name+"_")
    inputs=(args.input_root or root).resolve()
    if args.stage=="prepare":
        prepare(inputs,out)
    else:
        run(inputs,out,args.approval)


if __name__=="__main__":
    main()
