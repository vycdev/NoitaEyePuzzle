#!/usr/bin/env python3
"""Screen10: two fixed letter banks, arbitrary initial decks, no filling."""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path
import time

Q=83
ALPHABETS={"EN27":"ABCDEFGHIJKLMNOPQRSTUVWXYZ ","FI30":"ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ",
           "EN31":"ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?","FI34":"ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?"}
ACTION_ORDERS={"CANONICAL":dict(ALPHABETS),"LUMIKKI":{aid:"".join(dict.fromkeys("LUMIKKI"+p)) for aid,p in ALPHABETS.items()}}
COPIED_SOURCE={"path":"scripts/tier1_arbitrary_initial_deck_cribs.py","bytes":31386,"sha256":"85703c90cbbcf78066e888e183f2e1b2af0e38e87687335b7475da963c215d8f","reuse":"source text and strict schema only; no old execution/import; fixtures replaced"}
NAMES=("east1","west1","east2","west2","east3","west3","east4","west4","east5")
GROUPS={"G24":("east1","west1","east2"),"G20":("east4","west4","east5")}
CAP={"G24":24,"G20":20}
LENGTHS=dict(zip(NAMES,(99,103,118,102,137,124,119,120,114)))
CONTEXT=("AGENTS.md","notes/SOLVE_GOAL.md","notes/IDEAS.md","notes/ARBITRARY_INITIAL_XGAK_PLAN_20261013.md",
 "notes/ARBITRARY_INITIAL_DECK_PLAN_20261012.md","notes/LETTER_POWER_DECK_PLAN_20261012.md",
 "notes/LUMIKKI_ACTION_DECK_PLAN_20261012.md","data/research-map.json",
 "results/tier1_small_letter_power_deck_cribs_20261012/RESULT.json",
 "results/tier1_lumikki_letter_power_deck_20261012/RESULT.json",
 "results/tier1_arbitrary_initial_deck_cribs_20261012/RESULT.json")
AUTHORITY=("AGENTS.md","notes/SOLVE_GOAL.md","notes/ARBITRARY_INITIAL_XGAK_PLAN_20261013.md")
RAW_PIN=(834847,"b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08")
PACKET_PINS={
 "COMPACT_PREFIXES.json":(400837,"192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3"),
 "ALPHABETS.json":(3855,"a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08"),
 "RESULT.json":(6146,"50a571e7a8e1b816398a7fef9f6deeb291e5b93df09c29a40dd30c023b16074e"),
 "INPUTS.json":(4745,"731485d2e436efc8cb771fef48676af5d8b218d30c2862caa315278387c841d2"),
 "MANIFEST.json":(2987,"7258a9c096718579ab1bc8e70fab3ac1a27b9a4f532f9532ce76c34b712212a2"),
}
SETTINGS={
 "deck":"arbitrary bijective D0 on83 cards; never complete its missing assignments",
 "step":"q is action-order rank; j=q+v; emitD[j];swap0/j;pull3^(q+1)",
 "gauge":"v=u/s;D0_normalized(k)=D0_original(s*k); all82 nonzero scales exactly equivalent",
 "allowed_v":"v0..82 excluding -p for every valid p; s=1 is a gauge, not a recovered full key",
 "pattern":"x_i=x_j iff c_i=c_j; derive partialD0 x->c plus inverse",
 "joint":"same action order/inventory/v; merge every compatible G24/G20 pair with both-direction injectivity",
 "frame":"c0 opaque; c1 event0/commonreset;header15carry;no bodyreset",
 "continuation":"mappedcard gives x then j=phase^-1*C^-1(x),q=j-v; update phase*=3^(q+1); unmappedcard STOP_UNKNOWN_D0 BEFOREupdate",
 "invalid":"cut0 or outside inventory STOP_INVALID beforeupdate; no reduction moduloN, filling or branching",
 "credit":"partial/joint maps are UNDERIDENTIFIED, not complete keys; imposed crib compatibility is not confirmation",
 "replay":"identified-prefix re-encryption separate from full/header/body ordinary checks",
 "reading":"deduplicate exact uncribbed strings, preserve all map/source/message origins; no language score",
 "context":"source/settings/packet/AGENTS/SOLVE/selected plan hold; mutable progress is provenance",
 "action_orders":"CANONICAL inventory and stableunique(LUMIKKI+inventory), exact uppercase literal",
 "actual_cap_seconds":3600,"mechanism_novelty":False,
}
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(path):
 b=Path(path).read_bytes();return {"bytes":len(b),"sha256":sha(b)}
def dump(path,obj,compact=False):
 Path(path).parent.mkdir(parents=True,exist_ok=True)
 opts={"ensure_ascii":True,"sort_keys":True};opts.update({"separators":(",",":")} if compact else {"indent":2})
 Path(path).write_bytes((json.dumps(obj,**opts)+"\n").encode("ascii"))
def load(path):return json.loads(Path(path).read_bytes().decode("utf-8-sig"))
def integer(x):return type(x) is int
def require_pin(path,expected):
 got=pin(path)
 if (got["bytes"],got["sha256"])!=tuple(expected):raise ValueError("pin mismatch: "+str(path))
 return got
def allowed(v,n):return all((p+v)%83!=0 for p in range(n))
def valid_vs(n):return [v for v in range(83) if allowed(v,n)]
def compile_positions(ranks,v):
 C=list(range(83));phase=1;positions=[]
 for p in ranks:
  k=phase*((p+v)%83)%83
  positions.append(C[k]);C[0],C[k]=C[k],C[0];phase=pow(3,p+1,83)*phase%83
 return positions,C,phase
def pattern_map(positions,cards):
 if len(positions)!=len(cards):return None,{'kind':'LENGTH_CONFLICT'}
 forward={};inverse={}
 for t,(x,c) in enumerate(zip(positions,cards)):
  if x in forward and forward[x]!=c:
   return None,{"kind":"SLOT_CONFLICT","event":t,"x":x,"earlier_card":forward[x],"card":c}
  if c in inverse and inverse[c]!=x:
   return None,{"kind":"LABEL_CONFLICT","event":t,"card":c,"earlier_x":inverse[c],"x":x}
  forward[x]=c;inverse[c]=x
 return forward,None
def merge_maps(first,second):
 forward=dict(first);inverse={c:x for x,c in first.items()}
 for x,c in sorted(second.items()):
  if x in forward and forward[x]!=c:
   return None,{"kind":"SLOT_CONFLICT","x":x,"first_card":forward[x],"second_card":c}
  if c in inverse and inverse[c]!=x:
   return None,{"kind":"LABEL_CONFLICT","card":c,"first_x":inverse[c],"second_x":x}
  forward[x]=c;inverse[c]=x
 return forward,None
def encode_prefix(ranks,v,partial):
 positions,_,_=compile_positions(ranks,v)
 if any(x not in partial for x in positions):raise ValueError("unassigned encoding slot")
 return [partial[x] for x in positions]
def decode_partial(cards,v,n,partial):
 inverse={c:x for x,c in partial.items()}
 C=list(range(83));Cinv=list(range(83));phase=1;ranks=[]
 for t,c in enumerate(cards):
  if c not in inverse:
   return {"ranks":ranks,"stop":"STOP_UNKNOWN_D0","stop_event":t,"stop_card":c,
           "C":C,"phase":phase,"state_updated_at_stop":False}
  x=inverse[c];j=Cinv[x]*pow(phase,-1,83)%83;p=(j-v)%83
  if j==0 or p>=n:
   return {"ranks":ranks,"stop":"STOP_INVALID","stop_event":t,"stop_card":c,"cut":j,"invalid_rank":p,
           "C":C,"phase":phase,"state_updated_at_stop":False}
  k=phase*j%83;a,b=C[0],C[k]
  C[0],C[k]=b,a;Cinv[a],Cinv[b]=k,0;phase=pow(3,p+1,83)*phase%83;ranks.append(p)
 return {"ranks":ranks,"stop":"END","stop_event":len(cards),"C":C,"phase":phase,"state_updated_at_stop":False}
def literal(ranks,v,deck,s=1):
 # Independent scatter oracle: old slot r is sent to f^-1*r.
 D=list(deck);I=list(range(83));labels=[];positions=[];states=[]
 for q in ranks:
  j=s*(q+v)%83
  labels.append(D[j]);positions.append(I[j])
  D[0],D[j]=D[j],D[0];I[0],I[j]=I[j],I[0]
  f=1
  for _ in range(q+1):f=f*3%83
  inv=pow(f,-1,83);newD=[None]*83;newI=[None]*83
  for r in range(83):newD[inv*r%83]=D[r];newI[inv*r%83]=I[r]
  D,I=newD,newI;states.append(list(I))
 return labels,positions,states

def controls():
 rows=[];fixtures=[]
 def check(name,condition,**details):
  if not condition:raise AssertionError(name)
  rows.append({"name":name,"status":"PASS",**details})
 check("exact_small_memberships",[len(p) for p in ALPHABETS.values()]==[27,30,31,34] and all(len(p)==len(set(p)) for p in ALPHABETS.values()))
 check("exact_two_action_books",ACTION_ORDERS["CANONICAL"]==ALPHABETS and all(ACTION_ORDERS["LUMIKKI"][a]=="".join(dict.fromkeys("LUMIKKI"+p)) and set(ACTION_ORDERS["LUMIKKI"][a])==set(p) for a,p in ALPHABETS.items()))
 check("scaling_class_counts",[len(valid_vs(n)) for n in (27,30,31,34)]==[56,53,52,49])
 for oi,(order,books) in enumerate(ACTION_ORDERS.items()):
  for z,(aid,book) in enumerate(books.items()):
   tag=order+"_"+aid;n=len(book);v=12+4*(4*oi+z);shift=(0,6,18,30,42,54,66,78)[4*oi+z]
   D=[(pow(i,5,83)+shift)%83 for i in range(83)]
   check("fresh_nonaffine_truth_"+tag,len(set(D))==83 and (D[1]-D[0])%83!=(D[2]-D[1])%83 and allowed(v,n))
   options=[(q,(q+v)*pow(pow(3,q+1,83),-1,83)%83-v) for q in range(n)]
   first=next([q,r] for q,r in options if 0<=r<n)
   A=list(first);repeat=False
   for t in range(2,74):
    base=(11*t+9+3*z+7*oi)%n
    if not repeat:
     _,seen,_=literal(A,v,D)
     opts=[q for q in range(n) if literal(A+[q],v,D)[1][-1] in seen]
     if opts:base=opts[0];repeat=True
    A.append(base)
   B=first+[(9*t+4+5*z+3*oi)%n for t in range(62)]
   ca,xa,states=literal(A,v,D);cb,xb,_=literal(B,v,D)
   compiled,C,phase=compile_positions(A,v)
   check("literal_scatter_varying_frame_"+tag,compiled==xa and states[-1]==[C[phase*i%83] for i in range(83)])
   C=list(range(83));phase=1;whole=True
   for t,q in enumerate(A):
    k=phase*(q+v)%83;C[0],C[k]=C[k],C[0];phase=pow(3,q+1,83)*phase%83
    whole=whole and states[t]==[C[phase*i%83] for i in range(83)]
   check("every_intermediate_all83_positions_"+tag,whole)
   for scale in (2,7):
    original=[D[pow(scale,-1,83)*i%83] for i in range(83)]
    scaled,sx,ss=literal(A,v,original,scale)
    check("full_encoder_scale_gauge_"+tag+"_"+str(scale),scaled==ca and sx==[scale*x%83 for x in xa] and all(ss[t][i]==scale*states[t][pow(scale,-1,83)*i%83]%83 for t in range(len(A)) for i in range(83)))
   ma,err=pattern_map(xa[:24],ca[:24]);mb,errb=pattern_map(xb[:20],cb[:20]);merged,mergerr=merge_maps(ma,mb)
   check("exact_partial_and_joint_truth_"+tag,err is None and errb is None and mergerr is None and all(D[x]==c for x,c in merged.items()) and all(D[x]==c for x,c in ma.items()) and len(merged)<=44)
   prefix=A[:24]
   for _ in range(2):
    _,C,phase=compile_positions(prefix,v)
    opts=[q for q in range(n) if C[phase*(q+v)%83] in merged]
    if not opts:raise AssertionError("fixture known continuation unavailable")
    prefix.append(opts[0])
   _,C,phase=compile_positions(prefix,v)
   opts=[q for q in range(n) if C[phase*(q+v)%83] not in merged]
   if not opts:raise AssertionError("fixture unknown card unavailable")
   test=prefix+[opts[0]]+A[24:30];wire,_,_=literal(test,v,D);decoded=decode_partial(wire,v,n,merged)
   check("known_then_unknown_stop_before_update_"+tag,decoded["ranks"]==prefix and decoded["stop"]=="STOP_UNKNOWN_D0" and decoded["stop_event"]==len(prefix) and decoded["C"]==C and decoded["phase"]==phase and not decoded["state_updated_at_stop"] and encode_prefix(prefix,v,merged)==wire[:len(prefix)])
   check("no_unknown_bridge_"+tag,len(decoded["ranks"])<len(test) and decoded["stop_card"] not in merged.values())
   check("metadata_common_reset_header15_carry_"+tag,decoded["ranks"][15:]==prefix[15:] and decode_partial(([0]+wire)[1:],v,n,merged)["ranks"]==prefix and decode_partial(([82]+wire)[1:],v,n,merged)["ranks"]==prefix and decode_partial(wire,v,n,merged)==decoded and decode_partial(wire[15:],v,n,merged)["ranks"]!=prefix[15:])
   t=next(t for t in range(1,24) if xa[t] in xa[:t]);broken=list(ca[:24]);broken[t]=(broken[t]+1)%83
   check("repeated_position_corruption_"+tag,pattern_map(xa[:24],broken)[0] is None)
   conflict=dict(mb);conflict[0]=(merged[0]+1)%83
   check("joint_slot_conflict_"+tag,merge_maps(ma,conflict)[0] is None)
   bank_ok=True
   for q in range(n):
    labels,x,st=literal([q],v,D)
    bank_ok=bank_ok and (q+v)%83!=0 and len(set(st[0]))==83 and D[st[0][0]]==labels[0]
   check("all_valid_letters_permutation_hold_noadj_"+tag,bank_ok and all(ca[t]!=ca[t-1] for t in range(1,len(ca))))
   check("inverse_action_book_all_letters_"+tag,all(book[book.index(c)]==c for c in ALPHABETS[aid]))
   fixtures.append({"fixture_id":"XGAK10_%02d"%(len(fixtures)+1),"action_order":order,"inventory":aid,"v":v,"new_full_truth_D0":D,"cribA":A[:24],"cribB":B[:20],"cribA_text":"".join(book[q] for q in A[:24]),"cribB_text":"".join(book[q] for q in B[:20]),"partialA":sorted(ma.items()),"joint":sorted(merged.items()),"continuation_prefix":prefix,"stop_event":decoded["stop_event"],"missing_D0_entries":83-len(merged)})
 check("both_pattern_collision_directions",pattern_map([4,9,4],[11,27,12])[0] is None and pattern_map([4,9,6],[11,27,11])[0] is None)
 check("joint_label_injectivity_conflict",merge_maps({4:11},{9:11})[0] is None)
 first=fixtures[0];D=first["new_full_truth_D0"];v=first["v"];pair=first["cribA"][:2];wire,positions,_=literal(pair,v,D);m,_=pattern_map(positions,wire)
 check("original_slot0_card0_ordinary",positions[1]==0 and wire[1]==0 and decode_partial(wire,v,27,m)["ranks"]==pair)
 for cut in (0,(27+v)%83):
  invalid=decode_partial([D[cut]],v,27,{cut:D[cut]})
  check("invalid_before_any_update_"+str(cut),invalid["stop"]=="STOP_INVALID" and invalid["C"]==list(range(83)) and invalid["phase"]==1 and not invalid["ranks"])
 check("empty_singleton_unknown_boundaries",decode_partial([],v,27,{})["ranks"]==[] and decode_partial(wire[:1],v,27,m)["ranks"]==pair[:1] and decode_partial(wire,v,27,{})["stop_event"]==0)
 return {"status":"PASS","checks":rows,"check_count":len(rows),"fixtures":fixtures,"new_nonaffine_partial_fixture_passes":8,"fixtures_per_order":{"CANONICAL":4,"LUMIKKI":4},"screen09_fixture_reuse":False,"full_deck_recovery_claim":False,"blind_recovery_gate_completed":False,"canonical_reads":0,"preflight_gate_credit":0}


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
        if not integer(h.get("capacity")) or h["capacity"]!=CAP[group] or len(text)>CAP[group]:
            raise ValueError("source capacity")
        if h.get("UTF8_sha256")!=sha(text.encode("utf-8")) or (group,text) in seen:
            raise ValueError("source hash/dedup")
        seen.add((group,text))
        if not isinstance(h.get("origins"),list) or not h["origins"]:
            raise ValueError("source origins")
        if type(h.get("shorter_than_group_capacity")) is not bool or h["shorter_than_group_capacity"]!=(len(text)<CAP[group]):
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
 path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(gzip.compress(raw,mtime=0))
 return {"stored":pin(path),"uncompressed_bytes":len(raw),"uncompressed_sha256":sha(raw)}
def generated_json(path,obj):
 return write_gzip(path,(json.dumps(obj,ensure_ascii=True,separators=(",",":"))+"\n").encode("ascii"))
def run_controls(out):
 result=controls();extra=parser_controls();result["checks"].extend(extra);result["check_count"]+=len(extra)
 b=Path(__file__).read_bytes();result["source_pin"]={"bytes":len(b),"sha256":sha(b),"ASCII":b.isascii(),"CR_bytes":b.count(b"\r"),"BOM":b.startswith(b"\xef\xbb\xbf")}
 dump(out/"CONTROLS.json",result);(out/"generated").mkdir(parents=True,exist_ok=True)
 (out/"generated/SOURCE_SNAPSHOT.py").write_bytes(b)
 print(json.dumps({"controls":"PASS","checks":result["check_count"],"new_partial_fixture_passes":8,
                   "full_deck_recovery_claim":False,"canonical_reads":0,"source_pin":result["source_pin"]}))
def run_prepare(root,out):
 control=load(out/"CONTROLS.json");sp=pin(Path(__file__))
 if control["status"]!="PASS" or control["source_pin"]["sha256"]!=sp["sha256"]:raise ValueError("controlled source changed")
 hs,elig=packet(root);snapshots={};cp={}
 for rel in CONTEXT:
  raw=(root/rel).read_bytes();cp[rel]={"bytes":len(raw),"sha256":sha(raw)}
  snapshots[rel]={"raw_base64":base64.b64encode(raw).decode("ascii"),"pin":cp[rel]}
 snapshot_pin=generated_json(out/"generated/CONTEXT_SNAPSHOTS.json.gz",snapshots)
 inputs={"source_pin":sp,"context_pins":cp,"strict_authority":list(AUTHORITY),"settings":SETTINGS,"alphabet_orders":ALPHABETS,"action_orders":ACTION_ORDERS,"copied_source_text":COPIED_SOURCE,
         "packet_pins":{name:pin(root/"results/grimm_small_cribs_20261012"/name) for name in PACKET_PINS},
         "packet_ref":"results/grimm_small_cribs_20261012/","context_snapshot_pin":snapshot_pin,
         "mutable_progress_policy":"provenance only","canonical_expected_pin":{"bytes":RAW_PIN[0],"sha256":RAW_PIN[1]},
         "canonical_reads":0,"all_nine_previously_exposed":True,"dependencies":"Python standard library; no seed"}
 dump(out/"INPUTS.json",inputs)
 by={};classes=0;joins=0
 for aid,p in ALPHABETS.items():
  ga=sum(h["group"]=="G24" and aid in h["eligible_inventory_ids"] for h in hs)

  gb=sum(h["group"]=="G20" and aid in h["eligible_inventory_ids"] for h in hs)
  by[aid]={"supported":elig[aid],"allowed_v":len(valid_vs(len(p))),"G24":ga,"G20":gb,
           "individual_classes":elig[aid]*len(valid_vs(len(p))),"nominal_join_classes":ga*gb*len(valid_vs(len(p)))}
  classes+=by[aid]["individual_classes"];joins+=by[aid]["nominal_join_classes"]
 prepared={"status":"READY","by_inventory_per_order":by,"orders":list(ACTION_ORDERS),
           "supported_pairs_per_order":sum(elig.values()),"supported_individual_classes_per_order":classes,
           "represented_s_u_tuples_per_order":classes*82,"supported_nominal_join_classes_per_order":joins,
           "total_supported_individual_classes":2*classes,"total_supported_nominal_join_classes":2*joins,
           "canonical_reads":0,"source_pin":sp}
 assert classes==40411 and joins==2093035
 dump(out/"PREPARE.json",prepared);print(json.dumps(prepared))
def held(root,out):
 inputs=load(out/"INPUTS.json");e=inputs["source_pin"];require_pin(Path(__file__),(e["bytes"],e["sha256"]))
 for rel in AUTHORITY:
  e=inputs["context_pins"][rel];require_pin(root/rel,(e["bytes"],e["sha256"]))
 for name,e in inputs["packet_pins"].items():
  require_pin(root/"results/grimm_small_cribs_20261012"/name,(e["bytes"],e["sha256"]))
 if inputs["settings"]!=SETTINGS or inputs["alphabet_orders"]!=ALPHABETS or inputs["action_orders"]!=ACTION_ORDERS:raise ValueError("settings changed")
 c=load(out/"CONTROLS.json")
 if c["status"]!="PASS" or c["new_nonaffine_partial_fixture_passes"]!=8 or c["source_pin"]["sha256"]!=inputs["source_pin"]["sha256"]:
  raise ValueError("partial fixture gate not held")
 return inputs



def run_actual(root,out):
 start=time.time()
 if time.gmtime()[:6]>=(2026,10,14,18,45,18):raise TimeoutError("hard deadline; no launch")
 inputs=held(root,out);hs,_=packet(root)
 with (out/"ACTUAL_STARTED.json").open("xb") as f:
  f.write((json.dumps({"attempt":1,"UTC_start":time.strftime("%Y-%m-%d %H:%M:%S UTC",time.gmtime()),"source_pin":inputs["source_pin"]})+"\n").encode("ascii"))
 raw=(root/"data/derived/messages.json").read_bytes()
 if (len(raw),sha(raw))!=RAW_PIN:raise ValueError("canonical pin")
 data=json.loads(raw.decode("utf-8-sig"))
 if not isinstance(data,dict) or not isinstance(data.get("messages"),dict) or set(data["messages"])!=set(NAMES):raise ValueError("canonical schema")
 messages={}
 for name in NAMES:
  row=data["messages"][name];c=row.get("values") if isinstance(row,dict) else None
  if not isinstance(c,list) or len(c)!=LENGTHS[name] or not all(integer(x) and 0<=x<83 for x in c):raise ValueError("canonical labels/lengths")
  messages[name]=c
 for group,members in GROUPS.items():
  if any(messages[m][1:1+CAP[group]]!=messages[members[0]][1:1+CAP[group]] for m in members):raise ValueError("shared prefix")
 counts={"nominal_individual_classes":0,"unsupported_classes":0,"executed_individual_pattern_classes":0,
         "individual_pattern_rejections":0,"single_class_compatibilities":0,"shared_member_checks":0,
         "supported_nominal_join_classes":0,"individual_pattern_precluded_joins":0,"executed_join_merges":0,
         "join_conflicts":0,"joint_compatibilities":0,"unique_partial_maps":0,"complete_keys":0,
         "generated_prefix_records":0,"identified_prefix_reencrypt_checks":0,"ordinary_header_checks":0,
         "ordinary_full_checks":0,"ordinary_body_checks":0,"STOP_UNKNOWN_D0":0,"STOP_INVALID":0,"END":0,
         "maps_with_known_contradiction":0,"maps_underidentified":0,"prior_negative_reuses":0}
 classrows=[];singles=[];joinrows=[];keydict={};keys=[];by={};source_by_id={h["id"]:h for h in hs}
 def register(order,aid,v,partial,origin):
  identity=(order,aid,v,tuple(sorted(partial.items())))
  if identity not in keydict:
   kid="D%05d"%(len(keys)+1);keydict[identity]=len(keys)
   keys.append({"id":kid,"action_order":order,"inventory":aid,"v":v,"assignments":sorted(partial.items()),
                "missing_D0_entries":83-len(partial),"complete_key":False,"origins":[]})
  idx=keydict[identity];keys[idx]["origins"].append(origin)
  return keys[idx]["id"]
 def check_cap():
  if time.time()-start>=3600 or time.gmtime()[:6]>=(2026,10,14,18,45,18):raise TimeoutError("UNKNOWN cap; no scope exclusion")
 by_order={}
 for order,books in ACTION_ORDERS.items():
  by[order]={};before=dict(counts)
  for aid,alphabet in books.items():
   n=len(alphabet);vs=valid_vs(n)
   per={"individual_classes":0,"rejections":0,"singles":0,"nominal_joins":0,"precluded_joins":0,"merges":0,"conflicts":0,"joints":0}
   for v in vs:
    check_cap();buckets={"G24":[],"G20":[]};supported={"G24":0,"G20":0}
    for h in hs:
     counts["nominal_individual_classes"]+=1
     if aid not in h["eligible_inventory_ids"]:
      counts["unsupported_classes"]+=1;continue
     group=h["group"];supported[group]+=1;per["individual_classes"]+=1
     counts["executed_individual_pattern_classes"]+=1
     ranks=[alphabet.index(c) for c in h["text"]]
     x,_,_=compile_positions(ranks,v);cards=messages[GROUPS[group][0]][1:1+len(ranks)]
     partial,witness=pattern_map(x,cards)
     r={"hypothesis_id":h["id"],"action_order":order,"inventory":aid,"v":v,"group":group}
     if partial is None:
      counts["individual_pattern_rejections"]+=1;per["rejections"]+=1
      r.update(status="PATTERN_CONTRADICTION",witness=witness)
     else:
      for member in GROUPS[group]:
       other,err=pattern_map(x,messages[member][1:1+len(ranks)])
       if err is not None or other!=partial:raise AssertionError("whole shared member")
      counts["shared_member_checks"]+=len(GROUPS[group])
      sid="S%05d"%(len(singles)+1)
      single={"id":sid,"hypothesis_id":h["id"],"action_order":order,"inventory":aid,"v":v,"group":group,"length":len(ranks),
              "original_positions":x,"assignments":sorted(partial.items()),"missing_D0_entries":83-len(partial)}
      single["partial_map_id"]=register(order,aid,v,partial,["S",sid])
      singles.append(single);buckets[group].append(single)
      counts["single_class_compatibilities"]+=1;per["singles"]+=1
      r.update(status="COMPATIBLE_PARTIAL",single_id=sid)
     classrows.append(r)
    nominal=supported["G24"]*supported["G20"];merges=len(buckets["G24"])*len(buckets["G20"])
    counts["supported_nominal_join_classes"]+=nominal;per["nominal_joins"]+=nominal
    counts["individual_pattern_precluded_joins"]+=nominal-merges;per["precluded_joins"]+=nominal-merges
    for left in buckets["G24"]:
     for right in buckets["G20"]:
      check_cap();counts["executed_join_merges"]+=1;per["merges"]+=1
      merged,witness=merge_maps(dict(left["assignments"]),dict(right["assignments"]))
      if merged is None:
       counts["join_conflicts"]+=1;per["conflicts"]+=1
       joinrows.append({"action_order":order,"inventory":aid,"v":v,"left":left["id"],"right":right["id"],"status":"CONFLICT","witness":witness})
      else:
       kid=register(order,aid,v,merged,["J",left["id"],right["id"]])
       counts["joint_compatibilities"]+=1;per["joints"]+=1
       joinrows.append({"action_order":order,"inventory":aid,"v":v,"left":left["id"],"right":right["id"],"status":"COMPATIBLE_PARTIAL","partial_map_id":kid})
   by[order][aid]=per
  by_order[order]={key:counts[key]-before[key] for key in counts}
 assert counts["nominal_individual_classes"]==131040
 assert counts["executed_individual_pattern_classes"]==80822
 assert counts["supported_nominal_join_classes"]==4186070
 assert counts["executed_individual_pattern_classes"]==counts["individual_pattern_rejections"]+counts["single_class_compatibilities"]
 assert counts["supported_nominal_join_classes"]==counts["individual_pattern_precluded_joins"]+counts["executed_join_merges"]
 assert counts["executed_join_merges"]==counts["join_conflicts"]+counts["joint_compatibilities"]
 single_by_id={s["id"]:s for s in singles}
 outputs=[];reading=[];reading_ids={};source_refs={}
 for key in keys:
  check_cap();order=key["action_order"];aid=key["inventory"];alphabet=ACTION_ORDERS[order][aid];partial=dict(key["assignments"]);invalid_key=False
  for name in NAMES:
   d=decode_partial(messages[name][1:],key["v"],len(alphabet),partial)
   ranks=d["ranks"];text="".join(alphabet[p] for p in ranks)
   if encode_prefix([alphabet.index(c) for c in text],key["v"],partial)!=messages[name][1:1+len(ranks)]:raise AssertionError("ordinary identified prefix")
   counts["identified_prefix_reencrypt_checks"]+=1;counts[d["stop"]]+=1
   by_order[order]["identified_prefix_reencrypt_checks"]+=1;by_order[order][d["stop"]]+=1
   if d["stop"]=="STOP_INVALID":invalid_key=True
   if len(ranks)>=15:
    counts["ordinary_header_checks"]+=1;by_order[order]["ordinary_header_checks"]+=1
   if d["stop"]=="END":
    counts["ordinary_full_checks"]+=1;counts["ordinary_body_checks"]+=1
    by_order[order]["ordinary_full_checks"]+=1;by_order[order]["ordinary_body_checks"]+=1
   outputid=key["id"]+"/"+name
   refs=[]
   for origin_index,origin in enumerate(key["origins"]):
    origin_singles=[single_by_id[origin[1]]] if origin[0]=="S" else [single_by_id[origin[1]],single_by_id[origin[2]]]
    known=0
    for s in origin_singles:
     h=source_by_id[s["hypothesis_id"]]
     source_refs[h["id"]]={"source_ref":"COMPACT_PREFIXES.json#"+h["id"],"text_UTF8_sha256":h["UTF8_sha256"],

                           "group":h["group"],"length":h["length"],"origins":h["origins"]}
     if name in GROUPS[s["group"]]:
      known=s["length"]
      if text[:known]!=h["text"]:raise AssertionError("retained imposed crib")
    uncribbed=text[known:]
    if uncribbed not in reading_ids:
     rid="P%05d"%(len(reading)+1);reading_ids[uncribbed]=rid
     reading.append({"id":rid,"text":uncribbed,"UTF8_sha256":sha(uncribbed.encode("utf-8")),
                     "characters":len(uncribbed),"requires_reading":bool(uncribbed),"origins":[]})
    rid=reading_ids[uncribbed]
    entry=reading[int(rid[1:])-1]
    entry["origins"].append({"output_id":outputid,"partial_map_id":key["id"],"map_origin_index":origin_index,
                            "map_origin":origin,"action_order":order,"inventory":aid,"v":key["v"],"known_events":known,"source_ids":[s["hypothesis_id"] for s in origin_singles],
                            "message":name,"stop":d["stop"]})
    refs.append({"map_origin_index":origin_index,"known_events":known,"reading_id":rid})
   state_bytes=json.dumps({"C":d["C"],"phase":d["phase"]},separators=(",",":")).encode("ascii")
   outputs.append({"id":outputid,"partial_map_id":key["id"],"action_order":order,"inventory":aid,"v":key["v"],"message":name,"prefix_text":text,
                   "prefix_UTF8_sha256":sha(text.encode("utf-8")),"ranks":ranks,"stop":d["stop"],
                   "stop_event":d["stop_event"],"stop_card":d.get("stop_card"),"invalid_rank":d.get("invalid_rank"),
                   "state_at_stop_sha256":sha(state_bytes),"state_updated_at_stop":False,
                   "identified_prefix_reencrypted":True,"full_text":d["stop"]=="END","header_events":15,
                   "c0_metadata":messages[name][0],"c0_plaintext_credit":0,"reading_refs":refs})
  key["identified_allnine_contradiction"]=invalid_key
  counts["maps_with_known_contradiction" if invalid_key else "maps_underidentified"]+=1
  by_order[order]["maps_with_known_contradiction" if invalid_key else "maps_underidentified"]+=1
  by_order[order]["unique_partial_maps"]+=1;by_order[order]["generated_prefix_records"]+=len(NAMES)
 counts["unique_partial_maps"]=len(keys);counts["generated_prefix_records"]=len(outputs)
 gen={
  "CLASS_ROWS.json.gz":generated_json(out/"generated/CLASS_ROWS.json.gz",classrows),
  "SINGLE_CRIB_MAPS.json.gz":generated_json(out/"generated/SINGLE_CRIB_MAPS.json.gz",singles),
  "JOIN_ROWS.json.gz":generated_json(out/"generated/JOIN_ROWS.json.gz",joinrows),
  "PARTIAL_MAPS.json.gz":generated_json(out/"generated/PARTIAL_MAPS.json.gz",keys),
  "PREFIX_OUTPUTS.json.gz":generated_json(out/"generated/PREFIX_OUTPUTS.json.gz",outputs),
  "READING_PREFIXES.json.gz":generated_json(out/"generated/READING_PREFIXES.json.gz",reading),
  "SOURCE_ORIGIN_REFERENCES.json.gz":generated_json(out/"generated/SOURCE_ORIGIN_REFERENCES.json.gz",source_refs),
 }
 nonempty=[r for r in reading if r["requires_reading"]]
 dump(out/"READING_HANDOFF.json",{"status":"STOP_FOR_PREFIX_READING" if nonempty else "NO_NONEMPTY_PREFIXES",
      "generated_prefix_records":len(outputs),"unique_uncribbed_strings_including_empty":len(reading),
      "distinct_nonempty_prefixes":len(nonempty),"distinct_prefix_characters":sum(r["characters"] for r in nonempty),
      "displayed_prefixes":0,"read_prefixes":0,"automatic_language_claim":False,
      "file":"generated/READING_PREFIXES.json.gz","source_refs":"generated/SOURCE_ORIGIN_REFERENCES.json.gz",
      "items":[{"id":r["id"],"UTF8_sha256":r["UTF8_sha256"],"characters":r["characters"],"origins":len(r["origins"])} for r in nonempty]})
 status="UNDERIDENTIFIED_PREFIX_READING_PENDING" if keys else "NOTHING"
 result={"status":status,"counts":counts,"by_action_order_inventory":by,"counts_by_action_order":by_order,"settings":SETTINGS,"alphabet_orders":ALPHABETS,"action_orders":ACTION_ORDERS,"copied_source_text":COPIED_SOURCE,
         "source_pin":inputs["source_pin"],"canonical_pin":{"bytes":len(raw),"sha256":sha(raw)},
         "generated_pins":gen,"context_snapshot_pin":inputs["context_snapshot_pin"],"actual_attempts":1,"canonical_reads":1,
         "caps":0,"elapsed_seconds":time.time()-start,"distinct_nonempty_prefixes":len(nonempty),
         "distinct_uncribbed_prefix_characters":sum(r["characters"] for r in nonempty),"displayed_prefixes":0,"read_prefixes":0,
         "complete_key_recovery_claim":False,"full_allnine_compatibility_claim":False,
         "scope":"all initial decks for two declared action orders and affine-cut/pull3^(q+1)/crib/inventory/frame classes; passing maps remain underidentified"}
 dump(out/"RESULT.json",result)
 print(json.dumps({"status":status,"counts":counts,"distinct_nonempty_prefixes":len(nonempty),
                   "distinct_prefix_characters":result["distinct_uncribbed_prefix_characters"],"elapsed_seconds":result["elapsed_seconds"]}))
if __name__=="__main__":
 parser=argparse.ArgumentParser();parser.add_argument("--mode",choices=("controls","prepare","actual"),required=True)
 parser.add_argument("--root",type=Path);parser.add_argument("--out",type=Path,required=True)
 args=parser.parse_args();args.out.mkdir(parents=True,exist_ok=True)
 if args.mode=="controls":run_controls(args.out)
 else:
  if args.root is None:parser.error("--root required")
  try:(run_prepare if args.mode=="prepare" else run_actual)(args.root,args.out)
  except TimeoutError as error:
   dump(args.out/"CAPPED_UNKNOWN.json",{"status":"UNKNOWN","reason":str(error),"no_scope_exclusion":True,"attempt_not_retried":True});raise

