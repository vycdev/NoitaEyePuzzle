#!/usr/bin/env python3
"""Tier1 screen20: arbitrary initial book, fixed inverse action, no completion."""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path
import random
import time

Q=83
J=tuple([0]+[pow(i,-1,Q) for i in range(1,Q)])
ALPHABETS={"EN27":"ABCDEFGHIJKLMNOPQRSTUVWXYZ ","FI30":"ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ",
           "EN31":"ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?","FI34":"ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?"}
NAMES=("east1","west1","east2","west2","east3","west3","east4","west4","east5")
GROUPS={"G24":("east1","west1","east2"),"G20":("east4","west4","east5")}
CAP={"G24":24,"G20":20}
LENGTHS=dict(zip(NAMES,(99,103,118,102,137,124,119,120,114)))
CONTEXT=("AGENTS.md","notes/SOLVE_GOAL.md","notes/IDEAS.md",
 "notes/ARBITRARY_INVERSE_DECK_PLAN_20261015.md","notes/SMALL_ALPHABET_DECK_PLAN_20261012.md",
 "notes/KEYWORD_INVERSE_DECK_PLAN_20261013.md","notes/CYCLE82.md","data/research-map.json")
AUTHORITY=("AGENTS.md","notes/SOLVE_GOAL.md","notes/ARBITRARY_INVERSE_DECK_PLAN_20261015.md")
RAW_PIN=(834847,"b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08")
PACKET_PINS={
 "COMPACT_PREFIXES.json":(400837,"192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3"),
 "ALPHABETS.json":(3855,"a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08"),
 "RESULT.json":(6146,"50a571e7a8e1b816398a7fef9f6deeb291e5b93df09c29a40dd30c023b16074e"),
 "INPUTS.json":(4745,"731485d2e436efc8cb771fef48676af5d8b218d30c2862caa315278387c841d2"),
 "MANIFEST.json":(2987,"7258a9c096718579ab1bc8e70fab3ac1a27b9a4f532f9532ce76c34b712212a2"),
}
SETTINGS={"model":"D0=B arbitrary common permutation; j=p+v; emitD[j]; newD[i]=oldD[j+J(i)]",
 "J":"J0=0; nonzero multiplicative inverse inF83", "v":"all83 residues; fixed slope1, no scaling gauge",
 "frame":"c0 metadata; c1 first text; 15 plaintext header events carry; common reset beforec1",
 "zero":"first cut0 legal; later zero repeats previous output; unused zero letter allowed",
 "map":"both slot and label injectivity; partial B never completed", "join":"same inventory/v only; every G24/G20 surviving pair",
 "read":"allnine fromc1; known inverseB then inverseF; unknown/invalid stop BEFOREupdate, no gap jumps",
 "credit":"at most44 identified entries, at least39 unknown; partial compatibility is not a complete key",
 "controls":"four fresh public known-key implementation fixtures; zero blind fitted-key gate credit",
 "ABA":"identity control only; actual uses full compiler with no ABA pruning", "actual_cap_seconds":3600,
 "hard_deadline_UTC":"2026-10-17 05:46:59 UTC", "prior_negative_transfers":0}

def utc():return time.strftime('%Y-%m-%d %H:%M:%S UTC',time.gmtime())
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(path):
 h=hashlib.sha256();size=0
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b);size+=len(b)
 return {'bytes':size,'sha256':h.hexdigest()}
def dump(path,obj):
 Path(path).parent.mkdir(parents=True,exist_ok=True)
 Path(path).write_bytes((json.dumps(obj,ensure_ascii=True,sort_keys=True,indent=2)+'\n').encode('ascii'))
def load(path):return json.loads(Path(path).read_bytes().decode('utf-8-sig'))
def integer(x):return type(x) is int
def require_pin(path,expected):
 actual=pin(path)
 if (actual['bytes'],actual['sha256'])!=tuple(expected):raise ValueError('pin mismatch: '+str(path))
 return actual

class JsonLines:
 def __init__(self,path):
  self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
  self.raw=self.path.open('wb');self.gz=gzip.GzipFile(fileobj=self.raw,filename='',mode='wb',mtime=0)
  self.h=hashlib.sha256();self.size=0;self.rows=0;self.closed=False
 def write(self,obj):
  b=(json.dumps(obj,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')
  self.gz.write(b);self.h.update(b);self.size+=len(b);self.rows+=1
 def close(self):
  if not self.closed:self.gz.close();self.raw.close();self.closed=True
  return {'stored':pin(self.path),'uncompressed_bytes':self.size,'uncompressed_sha256':self.h.hexdigest(),'rows':self.rows}

def update(F,j):return [F[(j+J[i])%Q] for i in range(Q)]
def compile_positions(ranks,v):
 F=list(range(Q));positions=[]
 for p in ranks:
  j=(p+v)%Q;positions.append(F[j]);F=update(F,j)
 return positions,F

def literal(ranks,v,B):
 D=list(B);I=list(range(Q));labels=[];positions=[];states=[]
 for p in ranks:
  j=(p+v)%Q;labels.append(D[j]);positions.append(I[j])
  rotated=D[j:]+D[:j];rotatedI=I[j:]+I[:j]
  new=[None]*Q;newI=[None]*Q
  for old_slot in range(Q):
   target=0 if old_slot==0 else pow(old_slot,-1,Q)
   new[target]=rotated[old_slot];newI[target]=rotatedI[old_slot]
  D,I=new,newI;states.append((list(D),list(I)))
 return labels,positions,states

def encode_prefix(ranks,v,partial):
 positions,_=compile_positions(ranks,v)
 if any(x not in partial for x in positions):raise ValueError('unassigned encoding slot')
 return [partial[x] for x in positions]

def decode_partial(cards,v,n,partial):
 inverse={c:x for x,c in partial.items()};F=list(range(Q));Finv=list(range(Q));ranks=[]
 for t,c in enumerate(cards):
  if c not in inverse:
   return {'ranks':ranks,'stop':'STOP_UNKNOWN_B','stop_event':t,'stop_card':c,'F':F,'state_updated_at_stop':False}
  j=Finv[inverse[c]];p=(j-v)%Q
  if (t>0 and j==0) or p>=n:
   return {'ranks':ranks,'stop':'STOP_INVALID','reason':'LATER_ZERO_CUT' if t>0 and j==0 else 'INVALID_SMALL_RANK',
    'stop_event':t,'stop_card':c,'cut':j,'invalid_rank':p,'F':F,'state_updated_at_stop':False}
  ranks.append(p);F=update(F,j)
  for i,x in enumerate(F):Finv[x]=i
 return {'ranks':ranks,'stop':'END','stop_event':len(cards),'F':F,'state_updated_at_stop':False}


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


def controls():
 checks=[];fixtures=[]
 def check(name,condition,**info):
  if not condition:raise AssertionError(name)
  checks.append(dict(name=name,status='PASS',**info))
 check('four_exact_small_orders',[len(x) for x in ALPHABETS.values()]==[27,30,31,34] and all(len(set(x))==len(x) for x in ALPHABETS.values()))
 check('total_inverse_self_inverse',all(J[J[x]]==x for x in range(Q)))
 check('all83offsets_no_all_letter_zero_guard',len(range(Q))==83)
 for z,(aid,alphabet) in enumerate(ALPHABETS.items()):
  seed=202610152000+z;rng=random.Random(seed);n=len(alphabet);v=36+z
  B=list(range(Q));rng.shuffle(B)
  check('new_nonaffine_book_'+aid,len(set(B))==Q and len({(B[(i+1)%Q]-B[i])%Q for i in range(Q)})>1,seed=seed)
  allowed=[p for p in range(n) if (p+v)%Q!=0]
  A=[rng.choice(allowed) for _ in range(24)];Btext=[rng.choice(allowed) for _ in range(20)]
  ca,xa,sa=literal(A,v,B);cb,xb,sb=literal(Btext,v,B)
  F=list(range(Q));all_states=True
  for t,p in enumerate(A):
   F=update(F,(p+v)%Q)
   all_states=all_states and F==sa[t][1] and [B[x] for x in F]==sa[t][0]
  check('literal_compiler_every_state_'+aid,compile_positions(A,v)==(xa,sa[-1][1]) and all_states)
  ma,ea=pattern_map(xa,ca);mb,eb=pattern_map(xb,cb);merged,em=merge_maps(ma,mb)
  check('true_offset_exact_partial_join_'+aid,ea is None and eb is None and em is None and all(B[x]==c for x,c in merged.items()) and len(merged)<=44)
  check('strict_identification_ceiling_'+aid,Q-len(merged)>=39,identified=len(merged),unknown=Q-len(merged))
  recovered=[]
  for trialv in range(Q):
   xx,_=compile_positions(A,trialv);mm,ee=pattern_map(xx,ca)
   if ee is None:recovered.append(trialv)
  check('true_offset_retained_not_unique_recovery_'+aid,v in recovered,compatible_offsets=len(recovered))
  prefix=list(A)
  for unused in range(3):
   _,F=compile_positions(prefix,v)
   options=[p for p in allowed if F[(p+v)%Q] in merged]
   if not options:raise AssertionError('known continuation fixture unavailable')
   prefix.append(options[0])
  _,F=compile_positions(prefix,v);options=[p for p in allowed if F[(p+v)%Q] not in merged]
  if not options:raise AssertionError('unknown stop fixture unavailable')
  full=prefix+[options[0]]+A[:6];cipher,_,_=literal(full,v,B)
  decoded=decode_partial(cipher,v,n,merged)
  check('known_then_unknown_no_gap_jump_'+aid,decoded['ranks']==prefix and decoded['stop']=='STOP_UNKNOWN_B' and decoded['stop_event']==len(prefix) and decoded['F']==F and not decoded['state_updated_at_stop'])
  check('ordinary_identified_prefix_reencryption_'+aid,encode_prefix(prefix,v,merged)==cipher[:len(prefix)])
  invalid_options=[p for p in range(n,Q) if (p+v)%Q!=0]
  badp=invalid_options[0];badcipher,_,_=literal(prefix+[badp],v,B)
  fullmap=dict(enumerate(B));bad=decode_partial(badcipher,v,n,fullmap)
  check('invalid_before_update_no_rank_modN_'+aid,bad['stop']=='STOP_INVALID' and bad['ranks']==prefix and bad['F']==F and bad['invalid_rank']==badp)
  check('metadata_common_reset_header_carry_'+aid,decode_partial(([82]+cipher)[1:],v,n,merged)==decoded and decoded['ranks'][15:]==prefix[15:] and decode_partial(cipher[15:],v,n,merged)['ranks']!=prefix[15:])
  fixtures.append({'inventory':aid,'seed':seed,'v':v,'B':B,'cribA':A,'cribB':Btext,'cipherA':ca,'cipherB':cb,
   'partialA':sorted(ma.items()),'joint':sorted(merged.items()),'identified':len(merged),'unknown':Q-len(merged),
   'forced_continuation_ranks':prefix[24:],'stop_event':decoded['stop_event'],'full_key_recovery':False})
 check('slot_conflict',pattern_map([4,7,4],[11,12,13])[0] is None)
 check('label_conflict',pattern_map([4,7,9],[11,12,11])[0] is None)
 check('join_slot_conflict',merge_maps({4:11},{4:12})[0] is None)
 check('join_label_conflict',merge_maps({4:11},{5:11})[0] is None)
 check('compatible_join',merge_maps({4:11},{4:11,5:12})[0]=={4:11,5:12})
 # Exhaust the two trailing cuts of the ABA condition, including singular zero.
 aba_ok=True;quadratic_ok=True;different_output_ok=True
 for a in range(Q):
  for b in range(Q):
   x,_=compile_positions([7,a,b],0)
   aba_ok=aba_ok and ((x[2]==x[0])==((a+J[b])%Q==0))
   if a and b:quadratic_ok=quadratic_ok and ((x[2]==x[0])==(a*b%Q==Q-1))
   if a==b and a:different_output_ok=different_output_ok and x[2]!=x[0]
 check('ABA_identity_all6889_pairs_including_zero',aba_ok,pairs=Q*Q)
 check('ABA_nonzero_quadratic_and_nonsquare',quadratic_ok and different_output_ok)
 fullmap=dict(enumerate(range(Q)))
 zero_ranks=[0,1,2,3];cipher,_,_=literal(zero_ranks,0,list(range(Q)))
 check('first_zero_ordinary_card0_allowed',cipher[0]==0 and decode_partial(cipher,0,27,fullmap)['ranks']==zero_ranks)
 unusedzero=[0,2,4,2];cipher,_,_=literal(unusedzero,82,list(range(Q)))
 check('unused_zero_letter_allowed',decode_partial(cipher,82,27,fullmap)['ranks']==unusedzero)
 laterzero=[1,0];cipher,_,_=literal(laterzero,0,list(range(Q)));stop=decode_partial(cipher,0,27,fullmap)
 check('later_zero_repeats_and_stops',cipher[0]==cipher[1] and stop['stop']=='STOP_INVALID' and stop['ranks']==[1] and stop['F']==update(list(range(Q)),1))
 check('empty_map_no_completion',decode_partial([0],0,27,{})['stop']=='STOP_UNKNOWN_B')
 check('all_action_inverse_positions',all(J[(update(list(range(Q)),j)[i]-j)%Q]==i for j in range(Q) for i in range(Q)))
 checks.extend(parser_controls())
 return {'status':'PASS','checks':checks,'check_count':len(checks),'fixtures':fixtures,
  'fresh_known_nonaffine_book_fixture_passes':4,'fixture_seeds':[202610152000+i for i in range(4)],
  'complete_key_recovery_claim':False,'blind_fitted_key_gate_credit':0,'canonical_reads':0}

def run_controls(out):
 r=controls();r['source_pin']=pin(Path(__file__));dump(out/'CONTROLS.json',r)
 (out/'generated').mkdir(parents=True,exist_ok=True)
 (out/'generated/SOURCE_SNAPSHOT.py').write_bytes(Path(__file__).read_bytes())
 print(json.dumps({'status':'PASS','checks':r['check_count'],'fresh_known_partial_fixtures':4,'canonical_reads':0,'source_pin':r['source_pin']}))

def run_prepare(root,out):
 c=load(out/'CONTROLS.json');sp=pin(Path(__file__))
 if c['status']!='PASS' or c['source_pin']!=sp:raise ValueError('controlled source changed')
 hs,elig=packet(root);contexts={};snap={}
 for rel in CONTEXT:
  b=(root/rel).read_bytes();contexts[rel]={'bytes':len(b),'sha256':sha(b)};snap[rel]={'pin':contexts[rel],'raw_base64':base64.b64encode(b).decode('ascii')}
 w=JsonLines(out/'generated/CONTEXT_SNAPSHOTS.jsonl.gz');w.write(snap);snapshot=w.close()
 by={};joins=0
 for aid in ALPHABETS:
  ga=sum(h['group']=='G24' and aid in h['eligible_inventory_ids'] for h in hs)
  gb=sum(h['group']=='G20' and aid in h['eligible_inventory_ids'] for h in hs)
  by[aid]={'supported_cribs':elig[aid],'G24':ga,'G20':gb,'offsets':83,'eligible_tuples':elig[aid]*83,'nominal_join_pairs':ga*gb*83}
  joins+=ga*gb*83
 inputs={'schema':'arbitrary_inverse_inputs_v1','source_pin':sp,'settings':SETTINGS,'alphabet_orders':ALPHABETS,
  'context_pins':contexts,'context_snapshot_pin':snapshot,'strict_authority':list(AUTHORITY),'mutable_progress':'IDEAS provenance only',
  'packet_pins':{k:pin(root/'results/grimm_small_cribs_20261012'/k) for k in PACKET_PINS},
  'canonical_expected_pin':{'bytes':RAW_PIN[0],'sha256':RAW_PIN[1]},'canonical_reads':0,
  'all_nine_previously_exposed':True,'dependencies':'Python standard library','fixture_seeds':c['fixture_seeds']}
 dump(out/'INPUTS.json',inputs)
 prepared={'status':'READY_WAIT_ROOT_LAUNCH','hypotheses':312,'inventory_crib_pairs':1248,'eligible_inventory_crib_pairs':779,
  'nominal_tuples':312*4*83,'eligible_tuples':779*83,'unsupported_tuples':469*83,'by_inventory':by,
  'nominal_join_pairs':joins,'canonical_reads':0,'source_pin':sp,'complete_key_recovery_possible_under_no_filling_rule':False}
 assert prepared['nominal_tuples']==103584 and prepared['eligible_tuples']==64657 and prepared['unsupported_tuples']==38927
 dump(out/'PREPARE.json',prepared)
 repro="""Status: prepared deterministic partial-map screen; no complete-key claim.
Python standard library only. Four public known-book controls use seeds202610152000..2003.
Use a new output directory; the actual marker rejects a duplicate actual launch.
The canonical packet is public and already exposed, not a fresh holdout.

python scripts/tier1_arbitrary_inverse_deck.py --mode controls --out results/tier1_arbitrary_inverse_deck_FRESH
python scripts/tier1_arbitrary_inverse_deck.py --mode prepare --root . --out results/tier1_arbitrary_inverse_deck_FRESH
python scripts/tier1_arbitrary_inverse_deck.py --mode actual --root . --out results/tier1_arbitrary_inverse_deck_FRESH

The hard deadline prevents new actual launches after2026-10-17 05:46:59 UTC.
Regeneration after that requires explicit user authorization and a separately recorded source revision;
the historical executed source and receipts must stay unchanged. Controls/prepare do not read ciphertext.
The five pinned source-packet files are named in INPUTS.json. All bulk is ignored under generated/.
JSONL gzip manifests include compressed and uncompressed SHA256/size/record counts.
All partial book entries are forced by supplied cribs, never completed. Allnine readings stop at first
unknown or invalid event; retained strings may echo imposed sources. Root reading is a separate receipt.
"""
 (out/'REPRODUCE.md').write_bytes(repro.encode('ascii'))
 print(json.dumps(prepared))

def held(root,out):
 inp=load(out/'INPUTS.json');sp=pin(Path(__file__))
 if inp['source_pin']!=sp:raise ValueError('prepared source changed')
 for rel in AUTHORITY:
  e=inp['context_pins'][rel];require_pin(root/rel,(e['bytes'],e['sha256']))
 for name,e in inp['packet_pins'].items():require_pin(root/'results/grimm_small_cribs_20261012'/name,(e['bytes'],e['sha256']))
 if inp['settings']!=SETTINGS or inp['alphabet_orders']!=ALPHABETS:raise ValueError('settings changed')
 c=load(out/'CONTROLS.json')
 if c['status']!='PASS' or c['source_pin']!=sp or c['fresh_known_nonaffine_book_fixture_passes']!=4:raise ValueError('controls changed')
 return inp

def deadline_reached():return time.gmtime()[:6]>=(2026,10,17,5,46,59)

def run_actual(root,out):
 if deadline_reached():raise TimeoutError('hard deadline; no canonical access')
 inp=held(root,out);hs,_=packet(root);prepared=load(out/'PREPARE.json');start=time.monotonic()
 with (out/'ACTUAL_STARTED.json').open('xb') as f:f.write((json.dumps({'attempt':1,'UTC':utc(),'source_pin':inp['source_pin']})+'\n').encode('ascii'))
 raw=(root/'data/derived/messages.json').read_bytes()
 if (len(raw),sha(raw))!=RAW_PIN:raise ValueError('canonical pin')
 data=json.loads(raw.decode('utf-8-sig'))
 if not isinstance(data,dict) or not isinstance(data.get('messages'),dict) or set(data['messages'])!=set(NAMES):raise ValueError('canonical schema')
 messages={}
 for name in NAMES:
  row=data['messages'][name];c=row.get('values') if isinstance(row,dict) else None
  if not isinstance(c,list) or len(c)!=LENGTHS[name] or not all(integer(x) and 0<=x<Q for x in c):raise ValueError('canonical values')
  messages[name]=c
 for group,members in GROUPS.items():
  if any(messages[m][1:CAP[group]+1]!=messages[members[0]][1:CAP[group]+1] for m in members):raise ValueError('shared geometry')
 counts={k:0 for k in ('nominal_tuples','unsupported_tuples','eligible_tuples','pattern_contradictions','single_compatibilities',
  'shared_member_checks','nominal_join_pairs','precluded_join_pairs','executed_join_merges','join_conflicts','joint_compatibilities',
  'unique_partial_maps','complete_keys','prefix_outputs','identified_prefix_reencrypt_checks','ordinary_header_checks',
  'whole_message_identified_replays','whole_body_identified_replays','STOP_UNKNOWN_B','STOP_INVALID','END',
  'maps_with_known_contradiction','maps_underidentified','prior_negative_transfers','ABA_pruned_tuples')}
 names=('TRIALS','SINGLES','JOINS','PARTIAL_MAPS','PREFIX_OUTPUTS','READING_PREFIXES','SOURCE_ORIGINS')
 writers={n:JsonLines(out/'generated'/(n+'.jsonl.gz')) for n in names};gen={};keys=[];keyindex={};singles={};by={};source={h['id']:h for h in hs}
 def cap():
  if time.monotonic()-start>=3600 or deadline_reached():raise TimeoutError('capped UNKNOWN; no scope exclusion')
 def register(aid,v,partial,origin):
  ident=(aid,v,tuple(sorted(partial.items())))
  if ident not in keyindex:
   kid='D%05d'%(len(keys)+1);keyindex[ident]=len(keys)
   keys.append({'id':kid,'inventory':aid,'v':v,'assignments':sorted(partial.items()),'identified':len(partial),
    'unknown':Q-len(partial),'complete_key':False,'origins':[]})
  key=keys[keyindex[ident]];key['origins'].append(origin)
  assert key['identified']<=44 and key['unknown']>=39
  return key['id']
 try:
  for aid,alphabet in ALPHABETS.items():
   per={k:0 for k in ('eligible','contradictions','singles','nominal_joins','merges','conflicts','joints')}
   for v in range(Q):
    cap();bucket={'G24':[],'G20':[]};supported={'G24':0,'G20':0}
    for h in hs:
     counts['nominal_tuples']+=1;row={'inventory':aid,'v':v,'crib':h['id'],'group':h['group']}
     if aid not in h['eligible_inventory_ids']:
      counts['unsupported_tuples']+=1;row['status']='UNSUPPORTED';writers['TRIALS'].write(row);continue
     ranks=[alphabet.index(ch) for ch in h['text']];group=h['group'];supported[group]+=1
     counts['eligible_tuples']+=1;per['eligible']+=1;x,_=compile_positions(ranks,v)
     checks=[];partial=None;first_error=None
     for member in GROUPS[group]:
      mm,err=pattern_map(x,messages[member][1:1+len(ranks)])
      counts['shared_member_checks']+=1
      checks.append({'message':member,'status':'CONTRADICTION' if err else 'COMPATIBLE','witness':err})
      if err is not None:first_error=first_error or err
      elif partial is None:partial=mm
      elif partial!=mm:raise AssertionError('shared member partial mismatch')
     row['member_checks']=checks
     if first_error is not None:
      counts['pattern_contradictions']+=1;per['contradictions']+=1;row['status']='PATTERN_CONTRADICTION'
     else:
      sid='S%05d'%(len(singles)+1)
      single={'id':sid,'crib':h['id'],'inventory':aid,'v':v,'group':group,'length':len(ranks),'original_positions':x,
       'assignments':sorted(partial.items()),'identified':len(partial),'unknown':Q-len(partial)}
      single['partial_map_id']=register(aid,v,partial,{'kind':'S','singles':[sid]})
      singles[sid]=single;bucket[group].append(single);writers['SINGLES'].write(single)
      counts['single_compatibilities']+=1;per['singles']+=1;row.update(status='COMPATIBLE_PARTIAL',single=sid)
     writers['TRIALS'].write(row)
    nominal=supported['G24']*supported['G20'];merges=len(bucket['G24'])*len(bucket['G20'])
    counts['nominal_join_pairs']+=nominal;counts['precluded_join_pairs']+=nominal-merges;per['nominal_joins']+=nominal
    for left in bucket['G24']:
     for right in bucket['G20']:
      cap();counts['executed_join_merges']+=1;per['merges']+=1
      merged,witness=merge_maps(dict(left['assignments']),dict(right['assignments']))
      row={'inventory':aid,'v':v,'left':left['id'],'right':right['id']}
      if witness is not None:
       counts['join_conflicts']+=1;per['conflicts']+=1;row.update(status='CONFLICT',witness=witness)
      else:
       kid=register(aid,v,merged,{'kind':'J','singles':[left['id'],right['id']]})
       counts['joint_compatibilities']+=1;per['joints']+=1;row.update(status='COMPATIBLE_PARTIAL',partial_map_id=kid)
      writers['JOINS'].write(row)
   by[aid]=per
  assert counts['nominal_tuples']==103584 and counts['eligible_tuples']==64657 and counts['unsupported_tuples']==38927
  assert counts['eligible_tuples']==counts['pattern_contradictions']+counts['single_compatibilities']
  assert counts['shared_member_checks']==3*64657
  assert counts['nominal_join_pairs']==prepared['nominal_join_pairs']==counts['precluded_join_pairs']+counts['executed_join_merges']
  assert counts['executed_join_merges']==counts['join_conflicts']+counts['joint_compatibilities']
  reading=[];reading_ids={};source_refs={}
  for key in keys:
   cap();aid=key['inventory'];alphabet=ALPHABETS[aid];partial=dict(key['assignments'])
   decoded={name:decode_partial(messages[name][1:],key['v'],len(alphabet),partial) for name in NAMES}
   invalid=any(d['stop']=='STOP_INVALID' for d in decoded.values());key['known_allnine_contradiction']=invalid
   key['status']='KNOWN_INVALID' if invalid else 'UNDERIDENTIFIED'
   counts['maps_with_known_contradiction' if invalid else 'maps_underidentified']+=1
   for name,d in decoded.items():
    ranks=d['ranks'];text=''.join(alphabet[p] for p in ranks)
    assert encode_prefix(ranks,key['v'],partial)==messages[name][1:1+len(ranks)]
    counts['identified_prefix_reencrypt_checks']+=1;counts[d['stop']]+=1
    if len(ranks)>=15:counts['ordinary_header_checks']+=1
    if d['stop']=='END':counts['whole_message_identified_replays']+=1;counts['whole_body_identified_replays']+=1
    refs=[];outputid=key['id']+'/'+name
    for oi,origin in enumerate(key['origins']):
     known=0;echo=0;sourceids=[]
     for sid in origin['singles']:
      s=singles[sid];h=source[s['crib']];sourceids.append(h['id'])
      source_refs[h['id']]={'id':h['id'],'text':h['text'],'UTF8_sha256':h['UTF8_sha256'],'group':h['group'],'origins':h['origins']}
      reference=messages[GROUPS[s['group']][0]][1:1+s['length']]
      echoed=0
      for current,old in zip(messages[name][1:1+len(ranks)],reference):
       if current!=old:break
       echoed+=1
      echo=max(echo,echoed)
      if name in GROUPS[s['group']]:
       known=max(known,s['length']);assert text[:s['length']]==h['text']
     uncribbed=text[known:]
     if uncribbed not in reading_ids:
      rid='R%05d'%(len(reading)+1);reading_ids[uncribbed]=len(reading)
      reading.append({'id':rid,'text':uncribbed,'UTF8_sha256':sha(uncribbed.encode('utf-8')),'characters':len(uncribbed),'requires_reading':bool(uncribbed),'origins':[]})
     r=reading[reading_ids[uncribbed]]
     rr={'output_id':outputid,'map':key['id'],'origin_index':oi,'source_ids':sourceids,'message':name,'known_prefix_events':known,
      'crib_mask':[True]*known+[False]*(len(ranks)-known),'source_echo_prefix_events':echo,
      'source_echo_mask':[True]*echo+[False]*(len(ranks)-echo),
      'uncribbed_string_echo_mask':[i<echo for i in range(known,len(ranks))],
      'novel_continuation_characters':max(0,len(ranks)-max(known,echo)),
      'stop':d['stop'],'map_known_invalid':invalid}
     r['origins'].append(rr);refs.append({'origin_index':oi,'known_prefix_events':known,'reading_id':r['id']})
    output={'id':outputid,'map':key['id'],'message':name,'prefix_text':text,'ranks':ranks,'stop':d['stop'],'reason':d.get('reason'),
     'stop_event':d['stop_event'],'stop_card':d.get('stop_card'),'invalid_rank':d.get('invalid_rank'),
     'state_at_stop_sha256':sha(bytes(d['F'])),'state_updated_at_stop':False,'identified_prefix_reencrypted':True,
     'full_identified_message':d['stop']=='END','complete_B_key':False,'map_known_invalid':invalid,'c0_metadata':messages[name][0],
     'header_events':15,'reading_refs':refs}
    writers['PREFIX_OUTPUTS'].write(output);counts['prefix_outputs']+=1
   writers['PARTIAL_MAPS'].write(key)
  for row in reading:writers['READING_PREFIXES'].write(row)
  for row in source_refs.values():writers['SOURCE_ORIGINS'].write(row)
  counts['unique_partial_maps']=len(keys)
  nonempty=[r for r in reading if r['requires_reading']]
  handoff={'status':'READING_PENDING' if nonempty else 'NO_NONEMPTY_PREFIXES','file':'generated/READING_PREFIXES.jsonl.gz',
   'distinct_nonempty_strings':len(nonempty),'characters':sum(r['characters'] for r in nonempty),'reading_items_include_known_invalid_diagnostics':True,
   'read_count':0,'displayed_count':0,'automatic_language_claim':False,
   'items':[{'id':r['id'],'characters':r['characters'],'UTF8_sha256':r['UTF8_sha256'],'origins':len(r['origins'])} for r in nonempty]}
  dump(out/'READING_HANDOFF.json',handoff)
  for name,w in writers.items():gen['generated/'+name+'.jsonl.gz']=w.close()
  result={'schema':'arbitrary_inverse_result_v1','status':'UNDERIDENTIFIED_READING_PENDING' if keys else 'NOTHING',
   'counts':counts,'by_inventory':by,'source_pin':inp['source_pin'],'canonical_pin':{'bytes':len(raw),'sha256':sha(raw)},
   'actual_attempts':1,'canonical_reads':1,'elapsed_seconds':time.monotonic()-start,'finished_UTC':utc(),'caps':0,
   'settings':SETTINGS,'alphabet_orders':ALPHABETS,'generated_pins':gen,
   'distinct_nonempty_reading_strings':len(nonempty),'reading_characters':handoff['characters'],'read_count':0,
   'max_identified_entries':max((k['identified'] for k in keys),default=0),'min_unknown_entries':min((k['unknown'] for k in keys),default=83),
   'complete_key_recovery_claim':False,'blind_fitted_key_gate_credit':0,'substantive_plaintext_claim':False,
   'scope':'fixed slope1 inverse action, four inventories,312 source openings,c0metadata,c1text/commonreset/headercarry; arbitraryB stays partial'}
  dump(out/'RESULT.json',result)
  compact=('CONTROLS.json','INPUTS.json','PREPARE.json','ACTUAL_STARTED.json','RESULT.json','READING_HANDOFF.json','REPRODUCE.md')
  files={name:pin(out/name) for name in compact};files['generated/SOURCE_SNAPSHOT.py']=pin(out/'generated/SOURCE_SNAPSHOT.py')
  files['generated/CONTEXT_SNAPSHOTS.jsonl.gz']=pin(out/'generated/CONTEXT_SNAPSHOTS.jsonl.gz')
  for name in gen:files[name]=gen[name]['stored']
  dump(out/'MANIFEST.json',{'source_pin':inp['source_pin'],'files':files,'decoded':gen,'context_decoded':inp['context_snapshot_pin'],'created_UTC':utc()})
  print(json.dumps({'status':result['status'],'counts':counts,'nonempty_reading_strings':len(nonempty),'reading_characters':handoff['characters'],'elapsed_seconds':result['elapsed_seconds']}))
 finally:
  for w in writers.values():w.close()

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--mode',choices=('controls','prepare','actual'),required=True)
 parser.add_argument('--root',type=Path);parser.add_argument('--out',type=Path,required=True)
 args=parser.parse_args();args.out.mkdir(parents=True,exist_ok=True)
 if args.mode=='controls':run_controls(args.out)
 else:
  if args.root is None:parser.error('--root required')
  try:(run_prepare if args.mode=='prepare' else run_actual)(args.root,args.out)
  except TimeoutError as error:
   dump(args.out/'CAPPED_UNKNOWN.json',{'status':'UNKNOWN','reason':str(error),'retry':False,'scope_exclusion':False});raise
