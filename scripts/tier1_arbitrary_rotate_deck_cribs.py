#!/usr/bin/env python3
"""Screen11: arbitrary-D0 rotate/pull3 crib constraints and exact gap traces.
Parser/preparation scaffolding is copied as text from screen09 with provenance;
no old program is imported or executed. Core rotate equations were derived
before implementation. This screen never fills an unknown initial card.
"""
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
NAMES=("east1","west1","east2","west2","east3","west3","east4","west4","east5")
GROUPS={"G24":("east1","west1","east2"),"G20":("east4","west4","east5")}
CAP={"G24":24,"G20":20}
LENGTHS=dict(zip(NAMES,(99,103,118,102,137,124,119,120,114)))
SOURCE="scripts/tier1_arbitrary_rotate_deck_cribs.py"
OUT="results/tier1_arbitrary_rotate_deck_cribs_20261013"
PLAN="notes/ARBITRARY_ROTATE_DECK_PLAN_20261013.md"
CONTEXT=("AGENTS.md","notes/SOLVE_GOAL.md","notes/IDEAS.md",PLAN,
 "notes/ROTATE_CUT_DECK_PLAN_20261012.md","notes/ARBITRARY_INITIAL_DECK_PLAN_20261012.md",
 "notes/MODULAR_SHUFFLE_EDGES.md","notes/AFFINE_SHUFFLE_FOUR.md","data/research-map.json",
 "results/tier1_rotate_cut_deck_cribs_20261012/RESULT.json",
 "results/tier1_arbitrary_initial_deck_cribs_20261012/RESULT.json",
 "scripts/tier1_rotate_cut_deck_cribs.py","scripts/tier1_arbitrary_initial_deck_cribs.py")
AUTHORITY=("AGENTS.md","notes/SOLVE_GOAL.md",PLAN)
RAW_PIN=(834847,"b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08")
PACKET_PINS={
 "COMPACT_PREFIXES.json":(400837,"192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3"),
 "ALPHABETS.json":(3855,"a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08"),
 "RESULT.json":(6146,"50a571e7a8e1b816398a7fef9f6deeb291e5b93df09c29a40dd30c023b16074e"),
 "INPUTS.json":(4745,"731485d2e436efc8cb771fef48676af5d8b218d30c2862caa315278387c841d2"),
 "MANIFEST.json":(2987,"7258a9c096718579ab1bc8e70fab3ac1a27b9a4f532f9532ce76c34b712212a2")}
SETTINGS={
 "deck":"ANY bijective D0 on83 cards; missing assignments never filled",
 "step":"canonical p; j=p+v; emitD[j]; rotateleftj; pull3",
 "gauge":"v=u/s;D0_norm(k)=D0_original(s*k); all82 nonzero scales equivalent",
 "allowed_v":"all valid inventory cuts nonzero; no adjustment of membership/order",
 "coordinates":"a0=0;x_t=a_t+3^t*(p_t+v);a_next=x_t",
 "pattern":"x_i=x_j iff c_i=c_j; injective partialD0 and sameinventory/v joint",
 "frame":"c0 metadata;c1 event0/commonreset;header15carry;no bodyreset",
 "continuation":"unknown coordinates symbolic; mapped currentcard sets nextoffset; later mappededges decode",
 "invalid":"fully mapped edge outsideinventory/cut0 contradicts map, even after gap; no moduloN",
 "replay":"only identified runs with explicit known entryoffset/globalphase; gaps no fulltext credit",
 "reading":"all valid conditional fragments and gap displays handed to root; no automatic language claim",
 "credit":"partial maps/conditional text not completekeys; repeated imposed openings compatibility only",
 "context":"source/settings/packet/AGENTS/SOLVE/selectedplan hold; progress provenance only",
 "actual_cap_seconds":3600,"hard_deadline_UTC":"2026-10-14 18:45:18 UTC",
 "mechanism_novelty":False,"fitted_solver":False,
 "scaffolding_provenance":"TEXT-copy parser/preparation from scripts/tier1_arbitrary_initial_deck_cribs.py; no import/run"}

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
 b=Path(__file__).read_bytes();epoch=1
 while (out/"generated"/("CONTROL_SOURCE_EPOCH%02d.py"%epoch)).exists():epoch+=1
 (out/"generated").mkdir(parents=True,exist_ok=True)
 (out/"generated"/("CONTROL_SOURCE_EPOCH%02d.py"%epoch)).write_bytes(b)
 try:
  result=controls();extra=parser_controls();result["checks"].extend(extra);result["check_count"]+=len(extra)
 except Exception as error:
  dump(out/"generated"/("CONTROL_FAILURE_EPOCH%02d.json"%epoch),
    {"status":"FAIL","error":repr(error),"source_pin":{"bytes":len(b),"sha256":sha(b)},
     "canonical_reads":0,"no_recovery_gate_credit":True});raise
 result["source_pin"]={"bytes":len(b),"sha256":sha(b),"ASCII":b.isascii(),"CR_bytes":b.count(b"\r"),"BOM":b.startswith(b"\xef\xbb\xbf")}
 result["control_epoch"]=epoch
 dump(out/"CONTROLS.json",result);(out/"generated/SOURCE_SNAPSHOT.py").write_bytes(b)
 print(json.dumps({"controls":"PASS","checks":result["check_count"],"new_partial_fixture_passes":4,
                   "full_deck_recovery_claim":False,"canonical_reads":0,"source_pin":result["source_pin"]}))

def run_prepare(root,out):
 control=load(out/"CONTROLS.json");sp=pin(Path(__file__))
 if control["status"]!="PASS" or control["source_pin"]["sha256"]!=sp["sha256"]:raise ValueError("controlled source changed")
 hs,elig=packet(root);snapshots={};cp={}
 for rel in CONTEXT:
  raw=(root/rel).read_bytes();cp[rel]={"bytes":len(raw),"sha256":sha(raw)}
  snapshots[rel]={"raw_base64":base64.b64encode(raw).decode("ascii"),"pin":cp[rel]}
 snapshot_pin=generated_json(out/"generated/CONTEXT_SNAPSHOTS.json.gz",snapshots)
 inputs={"source_pin":sp,"context_pins":cp,"strict_authority":list(AUTHORITY),"settings":SETTINGS,"alphabet_orders":ALPHABETS,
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
 prepared={"status":"READY_WAIT_ROOT_LAUNCH","hypotheses":312,"supported_pairs":779,"nominal_pairs":1248,
           "by_inventory":by,"normalized_individual_classes":classes,"represented_s_u_tuples":classes*82,
           "supported_nominal_join_classes":joins,"canonical_reads":0,"source_pin":sp}
 assert classes==40411 and joins==2093035
 dump(out/"PREPARE.json",prepared);print(json.dumps(prepared))
def held(root,out):
 inputs=load(out/"INPUTS.json");e=inputs["source_pin"];require_pin(Path(__file__),(e["bytes"],e["sha256"]))
 for rel in AUTHORITY:
  e=inputs["context_pins"][rel];require_pin(root/rel,(e["bytes"],e["sha256"]))
 for name,e in inputs["packet_pins"].items():
  require_pin(root/"results/grimm_small_cribs_20261012"/name,(e["bytes"],e["sha256"]))
 if inputs["settings"]!=SETTINGS or inputs["alphabet_orders"]!=ALPHABETS:raise ValueError("settings changed")
 c=load(out/"CONTROLS.json")
 if c["status"]!="PASS" or c["new_nonaffine_partial_fixture_passes"]!=4 or c["source_pin"]["sha256"]!=inputs["source_pin"]["sha256"]:
  raise ValueError("partial fixture gate not held")
 return inputs




def compile_positions(ranks,v):
 a=0;phase=1;positions=[]
 for p in ranks:
  a=(a+phase*(p+v))%83;positions.append(a);phase=3*phase%83
 return positions,a,phase

def literal(ranks,v,deck,s=1,scatter=False):
 D=list(deck);I=list(range(83));labels=[];positions=[];states=[];label_states=[]
 for p in ranks:
  j=s*(p+v)%83
  if j==0:raise ValueError("forbidden cut0")
  labels.append(D[j]);positions.append(I[j])
  if scatter:
   nextD=[None]*83;nextI=[None]*83
   for oldpos in range(83):
    newpos=28*(oldpos-j)%83;nextD[newpos]=D[oldpos];nextI[newpos]=I[oldpos]
   D,I=nextD,nextI
  else:
   RD=D[j:]+D[:j];RI=I[j:]+I[:j]
   D=[RD[3*i%83] for i in range(83)];I=[RI[3*i%83] for i in range(83)]
  states.append(list(I));label_states.append(list(D))
 return labels,positions,states,label_states

def encode_run(ranks,v,partial,entry_offset=0,start_event=0):
 a=entry_offset;phase=pow(3,start_event,83);cards=[]
 for p in ranks:
  if not integer(p) or p<0:raise ValueError("bad identified rank")
  j=(p+v)%83
  if j==0:raise ValueError("zero cut in ordinary run")
  a=(a+phase*j)%83
  if a not in partial:raise ValueError("unassigned original coordinate")
  cards.append(partial[a]);phase=3*phase%83
 return cards,a,phase

def decode_gap_trace(cards,v,n,partial):
 inverse={c:x for x,c in partial.items()}
 if len(inverse)!=len(partial):raise ValueError("noninjective partial map")
 events=[];runs=[];prev_x=0;prev_card=None;phase=1;current_run=None
 for t,c in enumerate(cards):
  x=inverse.get(c);entry=prev_x
  symbol="X("+str(c)+")" if x is None else x
  row={"event":t,"canonical_index":t+1,"card":c,"phase":phase,
       "entry_offset":entry if entry is not None else "X("+str(prev_card)+")",
       "original_coordinate":symbol,"next_offset":symbol,"next_phase":3*phase%83,
       "rank":None,"current_card_mapped":x is not None}
  if x is None:
   row["status"]="GAP_UNKNOWN_CARD"
  elif entry is None:
   row["status"]="GAP_UNKNOWN_ENTRY"
  else:
   j=pow(phase,-1,83)*(x-entry)%83;p=(j-v)%83
   row.update(cut=j,forced_rank=p)
   if j==0 or p>=n:
    row["status"]="INVALID_MAPPED_EDGE"
   else:
    row.update(status="IDENTIFIED",rank=p)
  if row["status"]=="IDENTIFIED":
   if current_run is None:
    current_run={"start_event":t,"start_canonical_index":t+1,"entry_offset":entry,
                 "entry_phase":phase,"ranks":[],"cards":[]}
    runs.append(current_run)
   current_run["ranks"].append(row["rank"]);current_run["cards"].append(c)
   current_run["end_event_exclusive"]=t+1
  else:current_run=None
  events.append(row);prev_x=x;prev_card=c;phase=3*phase%83
 for r in runs:
  encoded,finala,finalphase=encode_run(r["ranks"],v,partial,r["entry_offset"],r["start_event"])
  if encoded!=r["cards"]:raise AssertionError("conditional identified-run re-encryption")
  r.update(reencrypted=True,final_offset=finala,final_phase=finalphase)
 return {"events":events,"runs":runs,"known_invalid":any(r["status"]=="INVALID_MAPPED_EDGE" for r in events),
         "all_identified":all(r["status"]=="IDENTIFIED" for r in events),
         "unknown_coordinates_filled":0,"unknown_state_branches":0}

def gap_display(events,alphabet):
 out=[]
 for e in events:
  if e["status"]=="IDENTIFIED":out.append(alphabet[e["rank"]])
  elif e["status"]=="INVALID_MAPPED_EDGE":out.append("<INVALID:"+str(e["forced_rank"])+">")
  elif e["status"]=="GAP_UNKNOWN_CARD":out.append("<D0:"+str(e["card"])+">")
  else:out.append("<ENTRY:"+str(e["entry_offset"])+">")
 return "".join(out)


def controls():
 rows=[];fixtures=[];cells=0;scales=0
 def check(name,condition,**details):
  if not condition:raise AssertionError(name)
  rows.append({"name":name,"status":"PASS",**details})
 check("exact_small_orders",[len(a) for a in ALPHABETS.values()]==[27,30,31,34]
       and all(len(a)==len(set(a)) for a in ALPHABETS.values()))
 check("allowed_v_classes",[len(valid_vs(n)) for n in (27,30,31,34)]==[56,53,52,49])
 for z,(aid,alphabet) in enumerate(ALPHABETS.items()):
  n=len(alphabet);v=(7,11,17,23)[z]
  D=[((3,7,13,19)[z]*pow(i,3,83)+(6,18,35,67)[z])%83 for i in range(83)]
  check("NEW_nonaffine_deck_"+aid,len(set(D))==83 and (D[1]-D[0])%83!=(D[2]-D[1])%83 and allowed(v,n))
  first=next([p0,p1] for p0 in range(n) for p1 in range(n) if (p0+v+3*(p1+v))%83==0)
  A=first+[(7*t+z+1)%n for t in range(72)]
  B=first+[(11*t+z+1)%n for t in range(65)]
  wire,xa,states,labelstates=literal(A,v,D)
  scatterwire,sx,ss,slabels=literal(A,v,D,scatter=True)
  x,a,phase=compile_positions(A,v)
  check("literal_scatter_compiled_all_states_"+aid,wire==scatterwire and xa==sx==x and states==ss
        and labelstates==slabels and all(states[t]==[(x[t]+pow(3,t+1,83)*i)%83 for i in range(83)]
        for t in range(len(A))))
  cells+=len(A)*83
  for scale in range(1,83):
   original=[D[pow(scale,-1,83)*i%83] for i in range(83)]
   sw,sp,sstates,slabel=literal(A,v,original,scale,scatter=True)
   check("all82_scaling_gauge_"+aid+"_"+str(scale),sw==wire and sp==[scale*y%83 for y in x]
         and all([slabel[t][scale*i%83] for i in range(83)]==labelstates[t] for t in range(len(A))))
   scales+=1;cells+=len(A)*83
  check("nonzero_no_adjacent_repeats_"+aid,all(wire[t]!=wire[t-1] for t in range(1,len(wire))))
  bw,xb,_,_=literal(B,v,D);ma,ea=pattern_map(xa[:24],wire[:24]);mb,eb=pattern_map(xb[:20],bw[:20])
  joined,ej=merge_maps(ma,mb)
  check("exact_partial_joint_assignments_"+aid,ea is None and eb is None and ej is None and len(joined)<=44
        and all(D[k]==c for k,c in joined.items()) and all(D[k]==c for k,c in ma.items()))
  _,entry,startphase=compile_positions(A[:24],v)
  options=[]
  for pu in range(n):
   xu=(entry+startphase*(pu+v))%83
   if xu in joined:continue
   for pm in range(n):
    xm=(xu+3*startphase*(pm+v))%83
    if xm not in joined:continue
    for pk in range(n):
     xk=(xm+9*startphase*(pk+v))%83
     if xk in joined:options.append((pu,pm,pk))
   if options:break
  check("construct_unknown_then_two_mapped_"+aid,bool(options))
  extra=list(options[0]);test=A[:24]+extra+A[24:42]
  tw,tx,_,_=literal(test,v,D);trace=decode_gap_trace(tw,v,n,joined)
  check("genuine_gap_resync_and_known_letter_"+aid,
        [r["rank"] for r in trace["events"][:24]]==test[:24]
        and trace["events"][24]["status"]=="GAP_UNKNOWN_CARD"
        and trace["events"][25]["status"]=="GAP_UNKNOWN_ENTRY"
        and trace["events"][25]["next_offset"]==tx[25]
        and trace["events"][26]["rank"]==test[26]
        and trace["events"][26]["entry_offset"]==tx[25]
        and trace["unknown_coordinates_filled"]==trace["unknown_state_branches"]==0)
  check("every_identified_letter_truth_and_run_"+aid,
        not trace["known_invalid"] and all(r["rank"]==test[r["event"]] for r in trace["events"]
        if r["status"]=="IDENTIFIED") and all(r["reencrypted"] for r in trace["runs"]))
  full={i:D[i] for i in range(83)};fd=decode_gap_trace(wire,v,n,full)
  check("complete_known_truth_encoder_inverse_"+aid,fd["all_identified"]
        and [r["rank"] for r in fd["events"]]==A and encode_run(A,v,full)[0]==wire)
  headera,headerphase=xa[14],pow(3,15,83)
  check("metadata_commonreset_header15carry_"+aid,
        encode_run(A[15:],v,full,headera,15)[0]==wire[15:]
        and fd["events"][15]["entry_offset"]==headera and fd["events"][15]["phase"]==headerphase
        and decode_gap_trace(([0]+wire)[1:],v,n,full)==fd
        and decode_gap_trace(([82]+wire)[1:],v,n,full)==fd
        and decode_gap_trace(wire,v,n,full)==fd
        and [r["rank"] for r in decode_gap_trace(wire[15:],v,n,full)["events"]]!=A[15:])
  check("phase41_return_without_clock_reset_"+aid,fd["events"][41]["phase"]==1
        and fd["events"][41]["entry_offset"]==xa[40] and xa[40]==sum(pow(3,k,83)*A[k] for k in range(41))%83)
  check("original_slot0_ordinary_"+aid,xa[1]==0 and wire[1]==D[0] and fd["events"][1]["rank"]==A[1])
  slot=next(iter(ma));badcard=(ma[slot]+1)%83
  check("joint_slot_conflict_"+aid,merge_maps(ma,{slot:badcard})[0] is None)
  free=next(i for i in range(83) if i not in ma)
  check("joint_inverse_injectivity_conflict_"+aid,merge_maps(ma,{free:ma[slot]})[0] is None)
  fixtures.append({"inventory":aid,"v":v,"full_known_truth_D0":D,"cribA":A[:24],"cribB":B[:20],
        "partialA":sorted(ma.items()),"joint":sorted(joined.items()),"gap_continuation":test,
        "gap_events":[24,25],"resynchronized_known_event":26,"missing_D0_entries":83-len(joined)})
 check("pattern_both_collision_directions",pattern_map([4,9,4],[11,27,12])[0] is None
       and pattern_map([4,9,6],[11,27,11])[0] is None)
 D=list(range(83));D[1],D[2]=D[2],D[1];v=7
 w,x,_,_=literal([1,18],v,D);pd,_=pattern_map(x,w)
 check("card0_and_original_slot0_not_forbidden_cut0",x[1]==w[1]==0 and decode_gap_trace(w,v,27,pd)["all_identified"])
 check("physical_cut0_invalid",decode_gap_trace([D[0]],v,27,{0:D[0]})["events"][0]["status"]=="INVALID_MAPPED_EDGE")
 check("outside_inventory_invalid",decode_gap_trace([D[34]],v,27,{34:D[34]})["events"][0]["forced_rank"]==27)
 aftergap=decode_gap_trace([D[50],D[20],D[77]],v,27,{20:D[20],77:D[77]})
 check("invalid_mapped_edge_after_gap",[r["status"] for r in aftergap["events"]]==
       ["GAP_UNKNOWN_CARD","GAP_UNKNOWN_ENTRY","INVALID_MAPPED_EDGE"] and aftergap["known_invalid"])
 check("unknown_symbol_same_card_stable",decode_gap_trace([D[50],D[50]],v,27,{})["events"][0]["next_offset"]=="X(50)"
       and decode_gap_trace([D[50],D[50]],v,27,{})["events"][1]["entry_offset"]=="X(50)")
 return {"status":"PASS","checks":rows,"check_count":len(rows),"fixtures":fixtures,
         "new_nonaffine_partial_fixture_passes":4,"distinct_fresh_v":[7,11,17,23],
         "literal_coordinate_state_cell_checks":cells,"scale_gauge_cases":scales,
         "full_deck_recovery_claim":False,"blind_recovery_gate_completed":False,
         "canonical_reads":0,"preflight_gate_credit":0,"old09_fixture_reuses":0}

def run_actual(root,out,approval):
 if approval!="ROOT_APPROVED":raise ValueError("canonical launch requires root approval")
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
         "gap_trace_records":0,"conditional_run_reencrypt_checks":0,"identified_event_slots":0,
         "GAP_UNKNOWN_CARD":0,"GAP_UNKNOWN_ENTRY":0,"INVALID_MAPPED_EDGE":0,
         "ordinary_header_checks":0,"ordinary_full_checks":0,"ordinary_body_checks":0,
         "maps_with_known_contradiction":0,"maps_underidentified":0,"prior_negative_reuses":0,
         "unknown_coordinates_filled":0,"unknown_state_branches":0}
 classrows=[];singles=[];joinrows=[];keydict={};keys=[];by={};source_by_id={h["id"]:h for h in hs}
 def register(aid,v,partial,origin):
  identity=(aid,v,tuple(sorted(partial.items())))
  if identity not in keydict:
   kid="D%05d"%(len(keys)+1);keydict[identity]=len(keys)
   keys.append({"id":kid,"inventory":aid,"v":v,"assignments":sorted(partial.items()),
                "missing_D0_entries":83-len(partial),"complete_key":False,"origins":[]})
  idx=keydict[identity];keys[idx]["origins"].append(origin)
  return keys[idx]["id"]
 def check_cap():
  if time.time()-start>=3600 or time.gmtime()[:6]>=(2026,10,14,18,45,18):raise TimeoutError("UNKNOWN cap; no scope exclusion")
 for aid,alphabet in ALPHABETS.items():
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
    r={"hypothesis_id":h["id"],"inventory":aid,"v":v,"group":group}
    if partial is None:
     counts["individual_pattern_rejections"]+=1;per["rejections"]+=1
     r.update(status="PATTERN_CONTRADICTION",witness=witness)
    else:
     for member in GROUPS[group]:
      other,err=pattern_map(x,messages[member][1:1+len(ranks)])
      if err is not None or other!=partial:raise AssertionError("whole shared member")
     counts["shared_member_checks"]+=len(GROUPS[group])
     sid="S%05d"%(len(singles)+1)
     single={"id":sid,"hypothesis_id":h["id"],"inventory":aid,"v":v,"group":group,"length":len(ranks),
             "original_positions":x,"assignments":sorted(partial.items()),"missing_D0_entries":83-len(partial)}
     single["partial_map_id"]=register(aid,v,partial,["S",sid])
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
      joinrows.append({"left":left["id"],"right":right["id"],"status":"CONFLICT","witness":witness})
     else:
      kid=register(aid,v,merged,["J",left["id"],right["id"]])
      counts["joint_compatibilities"]+=1;per["joints"]+=1
      joinrows.append({"left":left["id"],"right":right["id"],"status":"COMPATIBLE_PARTIAL","partial_map_id":kid})
  by[aid]=per
 assert counts["nominal_individual_classes"]==65520
 assert counts["executed_individual_pattern_classes"]==40411
 assert counts["supported_nominal_join_classes"]==2093035
 assert counts["executed_individual_pattern_classes"]==counts["individual_pattern_rejections"]+counts["single_class_compatibilities"]
 assert counts["supported_nominal_join_classes"]==counts["individual_pattern_precluded_joins"]+counts["executed_join_merges"]
 assert counts["executed_join_merges"]==counts["join_conflicts"]+counts["joint_compatibilities"]
 single_by_id={s["id"]:s for s in singles}
 reading=[];reading_ids={};displays=[];display_ids={};source_refs={};source_index={h["id"]:h for h in hs}
 def source_origins(key,name):
  refs=[]
  for oi,origin in enumerate(key["origins"]):
   ss=[single_by_id[origin[1]]] if origin[0]=="S" else [single_by_id[origin[1]],single_by_id[origin[2]]]
   known=0;sourceids=[]
   for single in ss:
    h=source_index[single["hypothesis_id"]];sourceids.append(h["id"])
    source_refs[h["id"]]={"source_ref":"results/grimm_small_cribs_20261012/COMPACT_PREFIXES.json#"+h["id"],
       "text_UTF8_sha256":h["UTF8_sha256"],"group":h["group"],"length":h["length"],"origins":h["origins"]}
    if name in GROUPS[single["group"]]:known=single["length"]
   refs.append({"partial_map_id":key["id"],"map_origin_index":oi,"map_origin":origin,
                "message":name,"known_events":known,"source_ids":sourceids})
  return refs
 with JsonlWriter(out/"generated/GAP_TRACES.jsonl.gz") as tracewriter:
  for key in keys:
   check_cap();aid=key["inventory"];alphabet=ALPHABETS[aid];partial=dict(key["assignments"])
   assert len(partial)<=44
   dt={name:decode_gap_trace(messages[name][1:],key["v"],len(alphabet),partial) for name in NAMES}
   invalid=any(d["known_invalid"] for d in dt.values())
   key["identified_allnine_contradiction"]=invalid
   key["status"]="KNOWN_INVALID" if invalid else "UNDERIDENTIFIED"
   counts["maps_with_known_contradiction" if invalid else "maps_underidentified"]+=1
   for name in NAMES:
    d=dt[name];events=d["events"];refs=source_origins(key,name)
    for ref in refs:
     if ref["known_events"]:
      imposed=next(source_index[sid]["text"] for sid in ref["source_ids"] if name in GROUPS[source_index[sid]["group"]])
      if any(e["status"]!="IDENTIFIED" for e in events[:len(imposed)]) or "".join(alphabet[e["rank"]] for e in events[:len(imposed)])!=imposed:
       raise AssertionError("imposed source prefix lost")
    counts["gap_trace_records"]+=1;counts["conditional_run_reencrypt_checks"]+=len(d["runs"])
    counts["identified_event_slots"]+=sum(e["status"]=="IDENTIFIED" for e in events)
    for state in ("GAP_UNKNOWN_CARD","GAP_UNKNOWN_ENTRY","INVALID_MAPPED_EDGE"):
     counts[state]+=sum(e["status"]==state for e in events)
    header=all(e["status"]=="IDENTIFIED" for e in events[:15]);body=all(e["status"]=="IDENTIFIED" for e in events[15:])
    counts["ordinary_header_checks"]+=int(header);counts["ordinary_body_checks"]+=int(body)
    counts["ordinary_full_checks"]+=int(d["all_identified"])
    for run in d["runs"]:run["text"]="".join(alphabet[p] for p in run["ranks"])
    full_display=gap_display(events,alphabet)
    output={"id":key["id"]+"/"+name,"partial_map_id":key["id"],"map_status":key["status"],"message":name,
       "inventory":aid,"v":key["v"],"events":events,"identified_runs":d["runs"],"gap_display":full_display,
       "conditional_full_text":d["all_identified"],"header_identified":header,"body_identified":body,
       "c0_metadata":messages[name][0],"c0_plaintext_credit":0,"origin_refs":refs,
       "known_invalid":d["known_invalid"],"unknown_coordinates_filled":0,"unknown_state_branches":0}
    tracewriter.add(output)
    if invalid:continue
    if full_display not in display_ids:
     did="G%05d"%(len(displays)+1);display_ids[full_display]=len(displays)
     displays.append({"id":did,"display":full_display,"UTF8_sha256":sha(full_display.encode("utf-8")),
        "display_characters":len(full_display),"requires_reading":True,"origins":[]})
    display=displays[display_ids[full_display]]
    display["origins"].extend([{**ref,"output_id":output["id"]} for ref in refs])
    for ref in refs:
     for run in d["runs"]:
      left=max(run["start_event"],ref["known_events"]);right=run["end_event_exclusive"]
      if left>=right:continue
      text=run["text"][left-run["start_event"]:]
      if text not in reading_ids:
       rid="F%05d"%(len(reading)+1);reading_ids[text]=len(reading)
       reading.append({"id":rid,"text":text,"UTF8_sha256":sha(text.encode("utf-8")),
          "characters":len(text),"requires_reading":True,"origins":[]})
      entry=reading[reading_ids[text]]
      entry["origins"].append({**ref,"output_id":output["id"],"start_event":left,"end_event_exclusive":right,
          "run_start_event":run["start_event"],"run_entry_offset":run["entry_offset"],
          "run_entry_phase":run["entry_phase"],"conditional_run_reencrypted":True})
 tracepin=tracewriter.receipt()
 counts["unique_partial_maps"]=len(keys)
 assert counts["maps_with_known_contradiction"]+counts["maps_underidentified"]==len(keys)
 assert counts["gap_trace_records"]==len(keys)*9
 held(root,out)
 gen={"GAP_TRACES.jsonl.gz":tracepin}
 for filename,obj in (("CLASS_ROWS.json.gz",classrows),("SINGLE_CRIB_MAPS.json.gz",singles),
    ("JOIN_ROWS.json.gz",joinrows),("PARTIAL_MAPS.json.gz",keys),("READING_FRAGMENTS.json.gz",reading),
    ("READING_GAP_DISPLAYS.json.gz",displays),("SOURCE_ORIGIN_REFERENCES.json.gz",source_refs)):
  check_cap();gen[filename]=generated_json(out/"generated"/filename,obj)
 result={"status":"UNDERIDENTIFIED_READING_PENDING" if counts["maps_underidentified"] else "NOTHING",
     "counts":counts,"by_inventory":by,"settings":SETTINGS,"alphabet_orders":ALPHABETS,
     "source_pin":inputs["source_pin"],"canonical_pin":{"bytes":len(raw),"sha256":sha(raw)},
     "context_snapshot_pin":inputs["context_snapshot_pin"],"generated_pins":gen,
     "canonical_reads":1,"actual_attempts":1,"caps":0,"elapsed_seconds":time.time()-start,
     "distinct_valid_conditional_fragments":len(reading),"distinct_valid_fragment_characters":sum(r["characters"] for r in reading),
     "distinct_valid_gap_displays":len(displays),"distinct_gap_display_characters":sum(r["display_characters"] for r in displays),
     "displayed_fragments":0,"read_fragments":0,"displayed_gap_displays":0,"read_gap_displays":0,
     "automatic_language_claim":False,"complete_key_recovery_claim":False,"full_allnine_compatibility_claim":False,
     "scope":"ANY initialdeck for the declared canonical-affinecuts/pull3/312crib/reset/headercarry classes; passing maps partial"}
 dump(out/"RESULT.json",result)
 dump(out/"READING_HANDOFF.json",{"status":"STOP_FOR_VALID_FRAGMENTS_AND_GAP_DISPLAYS" if reading or displays else "NO_VALID_CONDITIONAL_READING",
     "valid_maps":counts["maps_underidentified"],"known_invalid_maps":counts["maps_with_known_contradiction"],
     "fragments_file":"generated/READING_FRAGMENTS.json.gz","gap_displays_file":"generated/READING_GAP_DISPLAYS.json.gz",
     "trace_file":"generated/GAP_TRACES.jsonl.gz","source_references":"generated/SOURCE_ORIGIN_REFERENCES.json.gz",
     "fragment_count":len(reading),"fragment_characters":result["distinct_valid_fragment_characters"],
     "gap_display_count":len(displays),"gap_display_characters":result["distinct_gap_display_characters"],
     "displayed_fragments":0,"read_fragments":0,"displayed_gap_displays":0,"read_gap_displays":0,
     "automatic_language_claim":False,"known_invalid_reading_credit":0})
 build_manifest(out,gen)
 print(json.dumps({"status":result["status"],"counts":counts,"valid_fragments":len(reading),"valid_gap_displays":len(displays),
    "elapsed_seconds":result["elapsed_seconds"],"source_held":True}))


class JsonlWriter:
 def __init__(self,path):
  self.path=path;self.rawsha=hashlib.sha256();self.size=0;self.records=0;self.closed=False
 def __enter__(self):
  self.path.parent.mkdir(parents=True,exist_ok=True);self.handle=self.path.open("wb")
  self.gz=gzip.GzipFile(filename="",mode="wb",fileobj=self.handle,mtime=0);return self
 def add(self,obj):
  raw=(json.dumps(obj,ensure_ascii=True,separators=(",",":"))+"\n").encode("ascii")
  self.gz.write(raw);self.rawsha.update(raw);self.size+=len(raw);self.records+=1
 def __exit__(self,*args):
  self.gz.close();self.handle.close();self.closed=True
 def receipt(self):
  if not self.closed:raise ValueError("trace stream still open")
  return {"stored":pin(self.path),"uncompressed_bytes":self.size,"uncompressed_sha256":self.rawsha.hexdigest(),
          "records":self.records,"format":"JSONL; one full conditional map/message trace per line"}

def support_documents(out):
 commands=("Python standard library only. Four fresh deterministic known decks are recorded in CONTROLS.json.\n"
  "Use a NEW output directory for separately authorized reproduction; do not reuse ACTUAL_STARTED.\n"
  "python "+SOURCE+" --mode controls --out "+OUT+"_fresh\n"
  "python "+SOURCE+" --mode prepare --root . --out "+OUT+"_fresh\n"
  "python "+SOURCE+" --mode actual --approval ROOT_APPROVED --root . --out "+OUT+"_fresh\n"
  "The last command accesses canonical data once and requires separate explicit launch authorization.\n"
  "GAP_TRACES is gzipped ASCII JSONL; other generated JSON gzip files decode to one JSON value.\n"
  "Conditional run entry offsets/phases are explicit. Unknown initial coordinates remain symbolic.\n"
  "SOURCE_SNAPSHOT.py and any CONTROL_SOURCE_EPOCH files preserve executed bytes.\n")
 (out/"COMMANDS.md").write_bytes(commands.encode("ascii"))
 sourcebytes=Path(__file__).read_bytes()
 dump(out/"PROVENANCE.json",{"source":{"path":SOURCE,"bytes":len(sourcebytes),"sha256":sha(sourcebytes)},
   "copy_as_text_only":["scripts/tier1_arbitrary_initial_deck_cribs.py parser/preparation/class-loop scaffolding",
       "scripts/tier1_rotate_cut_deck_cribs.py read-only equation/scatter convention inspection"],
   "old_program_imports":0,"old_program_executions":0,"old_fixture_reuses":0,"canonical_reads_before_launch":0,
   "new_controls":"four nonaffine cubic decks with distinct v=7,11,17,23; partial inference only",
   "new_scientific_logic":"cumulative rotate coordinates, symbolic gaps/resynchronization and mapped-edge invalidity",
   "full_key_recovery_gate_completed":False})
 status="READY_WAIT_ROOT_LAUNCH"
 if (out/"RESULT.json").exists():status=load(out/"RESULT.json")["status"]
 (out/"STATUS.md").write_bytes(("Status: "+status+"; Tier1 partial-deck inference, no complete-key or automatic language claim.\n"
    "Exact model and scopes are in INPUTS.json; valid conditional reading is handed to root.\n"
    "Known-invalid maps are separated. No missing coordinate was fitted or filled.\n").encode("ascii"))

def build_manifest(out,generated=None):
 support_documents(out);generated={} if generated is None else dict(generated)
 if (out/"INPUTS.json").exists():
  generated["CONTEXT_SNAPSHOTS.json.gz"]=load(out/"INPUTS.json")["context_snapshot_pin"]
 compact=("CONTROLS.json","INPUTS.json","PREPARE.json","ACTUAL_STARTED.json","RESULT.json",
          "READING_HANDOFF.json","COMMANDS.md","STATUS.md","PROVENANCE.json")
 entries=[]
 for name in compact:
  path=out/name
  if path.exists():entries.append({"path":name,**pin(path)})
 if (out/"generated/SOURCE_SNAPSHOT.py").exists():
  entries.append({"path":"generated/SOURCE_SNAPSHOT.py",**pin(out/"generated/SOURCE_SNAPSHOT.py")})
 for epoch in range(1,101):
  for template in ("CONTROL_SOURCE_EPOCH%02d.py","CONTROL_FAILURE_EPOCH%02d.json"):
   name=template%epoch;path=out/"generated"/name
   if path.exists():entries.append({"path":"generated/"+name,**pin(path)})
 for name,info in generated.items():
  row={"path":"generated/"+name,**info["stored"],"uncompressed_bytes":info["uncompressed_bytes"],
       "uncompressed_sha256":info["uncompressed_sha256"]}
  if "records" in info:row.update(records=info["records"],format=info["format"])
  entries.append(row)
 dump(out/"MANIFEST.json",{"schema":"arbitrary_rotate_raw_manifest_v1","algorithm":"SHA256 raw and decoded bytes",
   "source":{"path":SOURCE,**pin(Path(__file__))},"files":entries,"regeneration":"COMMANDS.md",
   "manifest_self_pin":"root import receipt separately pins this manifest to avoid recursive self-hashing"})

if __name__=="__main__":
 parser=argparse.ArgumentParser();parser.add_argument("--mode",choices=("controls","prepare","actual"),required=True)
 parser.add_argument("--root",type=Path);parser.add_argument("--out",type=Path,required=True)
 parser.add_argument("--approval",default="")
 args=parser.parse_args();args.out.mkdir(parents=True,exist_ok=True)
 if args.mode=="controls":run_controls(args.out)
 else:
  if args.root is None:parser.error("--root required")
  try:
   if args.mode=="prepare":run_prepare(args.root,args.out);build_manifest(args.out)
   else:run_actual(args.root,args.out,args.approval)
  except TimeoutError as error:
   dump(args.out/"CAPPED_UNKNOWN.json",{"status":"UNKNOWN","reason":str(error),"no_scope_exclusion":True,"attempt_not_retried":True});raise
