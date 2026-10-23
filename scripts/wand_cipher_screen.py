"""Predeclared Tier 1 wand-engine readings; no unknown-key fitting.

Read CIPHER_PROTOCOL.json for exact key, alphabet, frame, and validity policies.
Synthetic controls run before the separate --actual invocation can read Eyes.
"""
from __future__ import annotations
from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
import argparse,hashlib,json,random,zlib
from pathlib import Path
from wand_engine import Card,Wand
from wand_deck_audit import ROOT,OUT,GEN,write_json,sha

ALPHABETS={'EN27':'ABCDEFGHIJKLMNOPQRSTUVWXYZ ','FI30':'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '}
MODES=('nonshuffle','shuffle_t','shuffle_60t')
FRAMES={'full':0,'postmarker':1,'body16':16}
def frame(mode,t):return t*60 if mode=='shuffle_60t' else t

def keys():
 p=json.loads((OUT/'CIPHER_PROTOCOL.json').read_text())
 rows=[]
 for literal in p['literal_keys']:
  b=literal.encode('utf8');prefix=list(dict.fromkeys(v%83 for v in b))
  rows.append(dict(name=literal,seed=zlib.crc32(b),prefix=prefix))
 rows.append(dict(name='natural0..82',seed=1,prefix=[]))
 for lab in ('october2020','installed'):
  a=json.loads((GEN/lab/'METADATA.json').read_text())['actions'];ix={r['id']:r['position0'] for r in a}
  prefix=list(dict.fromkeys(ix[s]%83 for s in ('FREEZING_GAZE','BLOOD_MAGIC','X_RAY')))
  rows.append(dict(name=lab+'_eye_spell_order',seed=1,prefix=prefix))
 return rows

def wand(key,mode):
 order=key['prefix']+[v for v in range(83) if v not in key['prefix']]
 return Wand([Card(str(v),i,0,0) for i,v in enumerate(order)],shuffle=mode!='nonshuffle',world_seed=key['seed'])

def label(w,physical_index):return int(w.cards[physical_index].id)

def stream(key,mode,length):
 w=wand(key,mode);out=[]
 for t in range(length):
  w.cast(frame=frame(mode,t));out.append(int(w.events[-1][1]))
 return out

def encode_count(indices,key,mode):
 w=wand(key,mode);out=[]
 for t,p in enumerate(indices):out.append(label(w,w.sample_last(p+1,frame=frame(mode,t))))
 return out

def decode_count(cipher,key,mode,n):
 w=wand(key,mode);plain=[];failure=None
 for t,c in enumerate(cipher):
  w.start(1000000,frame(mode,t));found=False
  for p in range(n):
   before=len(w.events);w.draw_one(True)
   assert len(w.events)==before+1
   if int(w.events[-1][1])==c:
    plain.append(p);found=True;break
  if not found:failure=t;break
  w.reloading=False;w.finish()
 return plain,failure

def metrics(seq):
 return dict(length=len(seq),support=len(set(seq)),adjacent_repeats=sum(a==b for a,b in zip(seq,seq[1:])))
def mask(a,b):return ''.join('E' if x==y else 'D' for x,y in zip(a,b))
TARGET='E'*24+'D'*4+'E'*4+'D'*4+'E'*13

def synthetic():
 p=json.loads((OUT/'CIPHER_PROTOCOL.json').read_text());ks=keys();rng=random.Random(20261023)
 engine=json.loads((OUT/'ENGINE_VALIDATION.json').read_text());assert engine['status']=='PASS'
 assert engine['source_port_sha256']==sha((ROOT/'scripts/wand_engine.py').read_bytes())
 natural=next(k for k in ks if k['name']=='natural0..82')
 # W1: actually execute first-source-order spell cards, including trigger draws.
 from wand_engine_validate import DRAWS
 w1=[]
 for lab in ('october2020','installed'):
  actions=json.loads((GEN/lab/'METADATA.json').read_text())['actions']
  for aname,alpha in ALPHABETS.items():
   text=('HELLO WORLD THIS IS A WAND DECK TEST ' if aname=='EN27' else 'TÄMÄ ON KORTTIPAKKA JA SILMÄ NÄKEE ')*3
   for sh in (False,True):
    cs=[]
    for i,ch in enumerate(text):
     a=actions[alpha.index(ch)];cs.append(Card(a['id'],i,a['type'],a.get('mana'),-1,True,DRAWS.get(a['id'],0)))
    w=Wand(cs,shuffle=sh,world_seed=1);seq=[];last=0
    while len(w.events)<len(cs):
     w.cast(frame=60*len(seq));seq.extend(w.events[last:]);last=len(w.events)
    codes=[next(a['position0']%83 for a in actions if a['id']==id) for _,id in seq[:len(cs)]]
    w1.append(dict(build=lab,alphabet=aname,shuffle=sh,synthetic_text=text,metrics=metrics(codes),universal_support_bound=len(alpha)))
 # W2 fixed eye spell sets. Eye artwork is distinguished from unrelated animal faces.
 w2=[]
 for lab in ('october2020','installed'):
  actions=json.loads((GEN/lab/'METADATA.json').read_text())['actions'];byid={a['id']:a for a in actions}
  for ids in (['FREEZING_GAZE','X_RAY'],['FREEZING_GAZE','BLOOD_MAGIC','X_RAY']):
   for unlimited in (False,True):
    for sh in (False,True):
     cs=[]
     for i,id in enumerate(ids):
      a=byid[id];cs.append(Card(id,i,a['type'],a.get('mana'),-1 if unlimited else a.get('max_uses',-1),True,DRAWS.get(id,0)))
     w=Wand(cs,shuffle=sh,world_seed=1)
     for t in range(120):w.cast(frame=60*t)
     seq=[byid[id]['position0']%83 for _,id in w.events]
     w2.append(dict(build=lab,ids=ids,unlimited=unlimited,shuffle=sh,metrics=metrics(seq),universal_support_bound=len(ids)))
 # W3 terminal cards cannot reappear inside one complete83-draw cycle.
 w3=[]
 for mode in MODES:
  seq=stream(natural,mode,1000)
  w3.append(dict(mode=mode,metrics=metrics(seq),first_cycles_support=[len(set(seq[i:i+83])) for i in range(0,4*83,83)]))
 # Native-shuffle changes of a frame are compared with independent uniform83 permutations.
 pairs=[];nullpairs=[]
 def summary(a,b):
  eq=[x==y for x,y in zip(a,b)];prefix=next((i for i,v in enumerate(eq) if not v),len(eq));best=run=0
  for v in eq:run=run+1 if v else 0;best=max(best,run)
  return dict(common_prefix=prefix,longest_equal_run=best,equalities=sum(eq),target_mask=mask(a,b)==TARGET)
 for t in range(256):
  a=wand(natural,'shuffle_t');a.frame=2*t;a.order();b=wand(natural,'shuffle_t');b.frame=2*t+1;b.order()
  pairs.append(summary([int(x.id) for x in a.deck[:49]],[int(x.id) for x in b.deck[:49]]))
  a=list(range(83));b=a[:];rng.shuffle(a);rng.shuffle(b);nullpairs.append(summary(a[:49],b[:49]))
 # Known key round trips in exactly the W4/W5 observation/inversion tasks.
 roundtrips=[]
 for key in ks:
  for mode in MODES:
   for aname,alpha in ALPHABETS.items():
    text=('THE WAND DRAWS CARDS AND THE EYE CAN SEE ' if aname=='EN27' else 'SILMÄ NÄKEE JA PAKKA ANTAA KORTIN ')*4
    values=[alpha.index(ch) for ch in text]
    k=stream(key,mode,len(values))
    for sign in (1,-1):
     c=[(v+sign*r)%83 for v,r in zip(values,k)];got=[(x-sign*r)%83 for x,r in zip(c,k)]
     assert got==values and [(v+sign*r)%83 for v,r in zip(got,k)]==c
     roundtrips.append(dict(rule='W4',key=key['name'],mode=mode,alphabet=aname,sign=sign,symbols=len(c),passed=True))
    c=encode_count(values,key,mode);got,fail=decode_count(c,key,mode,len(alpha))
    assert fail is None and got==values and encode_count(got,key,mode)==c
    roundtrips.append(dict(rule='W5',key=key['name'],mode=mode,alphabet=aname,symbols=len(c),passed=True))
 # Deliberately constructed49-position compatibility example, with no actual values.
 left=[3]*32+[20]*4+[3]*13;right=[3]*24+[2,2,2,7]+[3]*4+[19,19,19,25]+[3]*13
 a=encode_count([n-1 for n in left],natural,'nonshuffle');b=encode_count([n-1 for n in right],natural,'nonshuffle')
 assert mask(a,b)==TARGET and metrics(a)['adjacent_repeats']==metrics(b)['adjacent_repeats']==0
 # Wrapping+end-of-cast reload resets can allow adjacent equal emitted labels.
 counter_counts=[1]*82+[2,1];counter=encode_count([n-1 for n in counter_counts],natural,'nonshuffle')
 assert counter[-1]==counter[-2]==0
 # A common additive stream copies any same-position equality mask; this is weak compatibility.
 pleft=[rng.randrange(27) for _ in range(49)];pright=[(v+1)%27 if flag=='D' else v for v,flag in zip(pleft,TARGET)]
 k=stream(natural,'shuffle_t',49);addleft=[(v+r)%83 for v,r in zip(pleft,k)];addright=[(v+r)%83 for v,r in zip(pright,k)]
 assert mask(addleft,addright)==TARGET
 random_structures=[]
 for mode in MODES:
  values=[rng.randrange(30) for _ in range(3000)]
  counts=encode_count(values,natural,mode);k=stream(natural,mode,3000);add=[(v+r)%83 for v,r in zip(values,k)]
  null=[rng.randrange(83) for _ in range(3000)]
  random_structures.append(dict(mode=mode,count_sampler=metrics(counts),additive=metrics(add),uniform_null=metrics(null)))
 result=dict(status='PASS',protocol_sha256=sha((OUT/'CIPHER_PROTOCOL.json').read_bytes()),engine_validation_sha256=sha((OUT/'ENGINE_VALIDATION.json').read_bytes()),
  script_sha256=sha(Path(__file__).read_bytes()),engine_sha256=sha((ROOT/'scripts/wand_engine.py').read_bytes()),keys=ks,W1=w1,W2=w2,W3=w3,
  shuffle_pair_checks=dict(count=256,native=pairs,uniform_permutation_null=nullpairs,seed=20261023),
  roundtrips=roundtrips,roundtrip_count=len(roundtrips),
  W5_profile=dict(counts_left=left,counts_right=right,output_left=a,output_right=b,mask=mask(a,b),metrics_left=metrics(a),metrics_right=metrics(b),meaning='Constructed compatibility only. Wrap resets give equal states after the two differing blocks; no Eye values or plaintext fitted.'),
  W5_adjacent_counterexample=dict(counts=counter_counts,final_outputs=counter[-8:],meaning='The source hand/discard mechanism does not universally prevent repeats in this sampled-output reading.'),
  W4_profile=dict(mask=mask(addleft,addright),meaning='Common keystream copies the imposed plaintext equality mask. This is not an explanation or prediction of that mask.'),random_structures=random_structures,
  actual_input_reads=0,unknown_key_fits=0,original_key_gate_credit=0)
 write_json(OUT/'SYNTHETIC.json',result)
 print(json.dumps(dict(status='PASS',roundtrips=len(roundtrips),W1_support_bound=[27,30],W2_support_bound=[2,3],W5_mask=mask(a,b),W5_counterexample_tail=counter[-8:],random_structures=random_structures)))

def actual():
 synth=json.loads((OUT/'SYNTHETIC.json').read_text());assert synth['status']=='PASS'
 assert synth['protocol_sha256']==sha((OUT/'CIPHER_PROTOCOL.json').read_bytes())
 assert synth['script_sha256']==sha(Path(__file__).read_bytes())
 assert synth['engine_sha256']==sha((ROOT/'scripts/wand_engine.py').read_bytes())
 write_json(OUT/'ACTUAL_STARTED.json',dict(utc=datetime.now(timezone.utc).isoformat(),protocol_sha256=synth['protocol_sha256'],synthetic_sha256=sha((OUT/'SYNTHETIC.json').read_bytes()),packet='data/derived/messages.json',previously_exposed_all_nine=True,fresh_holdout=False,actual_recovery=False,unknown_key_fitting=False))
 source=ROOT/'data/derived/messages.json';messages=json.loads(source.read_text(encoding='utf8'))['messages'];ks=keys();rows=[];texts=[]
 structural=[]
 for name,m in messages.items():
  seq=m['values'];gap=min((j-i for i,x in enumerate(seq) for j in range(i+1,len(seq)) if seq[j]==x),default=None)
  first_cycles={label:dict(length=len(seq[offset:offset+83]),distinct=len(set(seq[offset:offset+83])),required_distinct=len(seq[offset:offset+83])) for label,offset in FRAMES.items()}
  structural.append(dict(message=name,**metrics(seq),minimum_return_gap=gap,first_draw_cycle_by_framing=first_cycles))
 for key in ks:
  for mode in MODES:
   for framing,offset in FRAMES.items():
    for aname,alpha in ALPHABETS.items():
     for name,m in messages.items():
      cipher=m['values'][offset:];k=stream(key,mode,len(cipher))
      for sign in (1,-1):
       v=[(c-sign*r)%83 for c,r in zip(cipher,k)];ok=[n<len(alpha) for n in v]
       runs=[];run=0
       for good in ok:run=run+1 if good else 0;runs.append(run)
       text=''.join(alpha[n] if n<len(alpha) else '·' for n in v)
       row=dict(rule='W4',key=key['name'],mode=mode,framing=framing,alphabet=aname,sign=sign,message=name,length=len(cipher),valid_symbols=sum(ok),longest_valid_run=max(runs,default=0),complete_valid=all(ok),invalid_positions=[offset+i for i,g in enumerate(ok) if not g])
       # Number-domain replay is a control even when not valid language symbols.
       assert [(n+sign*r)%83 for n,r in zip(v,k)]==cipher
       rows.append(row);texts.append(dict(**row,text=text,decoded_values=v))
      plain,failed=decode_count(cipher,key,mode,len(alpha));text=''.join(alpha[n] for n in plain)
      assert encode_count(plain,key,mode)==cipher[:len(plain)]
      row=dict(rule='W5',key=key['name'],mode=mode,framing=framing,alphabet=aname,message=name,length=len(cipher),decoded_prefix=len(plain),first_invalid_original_position=None if failed is None else offset+failed,complete_valid=failed is None)
      rows.append(row);texts.append(dict(**row,text=text))
 write_json(GEN/'TRIAL_ROWS.json',rows);write_json(GEN/'TRANSCRIPTS.json',texts)
 w4=[r for r in texts if r['rule']=='W4'];w5=[r for r in texts if r['rule']=='W5']
 pick4=sorted(w4,key=lambda r:(-r['longest_valid_run'],-r['valid_symbols'],r['key'],r['mode'],r['framing'],r['alphabet'],r['sign'],r['message']))[:24]
 pick5=sorted(w5,key=lambda r:(-r['decoded_prefix'],r['key'],r['mode'],r['framing'],r['alphabet'],r['message']))[:24]
 complete=[r for r in texts if r['complete_valid']]
 selected=complete+pick4+pick5
 write_json(GEN/'SELECTED_TEXT.json',selected)
 result=dict(status='COMPLETE',input=dict(path=source.relative_to(ROOT).as_posix(),bytes=source.stat().st_size,sha256=sha(source.read_bytes())),
  previously_exposed_all_nine=True,holdout=False,keys=len(ks),modes=len(MODES),alphabets=len(ALPHABETS),framings=len(FRAMES),
  W4_settings=len(ks)*len(MODES)*len(ALPHABETS)*len(FRAMES)*2,W5_settings=len(ks)*len(MODES)*len(ALPHABETS)*len(FRAMES),
  message_trials=len(rows),W4_message_trials=len(w4),W5_message_trials=len(w5),complete_valid_messages=len(complete),
  W4_max_valid_run=max(r['longest_valid_run'] for r in w4),W5_max_prefix=max(r['decoded_prefix'] for r in w5),
  selected_text_records=len(selected),inspection_file='generated/SELECTED_TEXT.json',
  structural=structural,raw_trace_rejected_by_first_cycle_repeats=all(v['distinct']<v['required_distinct'] for r in structural for v in r['first_draw_cycle_by_framing'].values()),
  unknown_key_fits=0,original_key_gate_credit=0,limitations='Finite predeclared literal keys and frames only. W4 adds a cipher operation not found in the game; W5 adds a plaintext-controlled sampling rule. Invalid W4 symbols are retained by value and position, displayed as middle dots. W5 stops at first unsupported label; remaining suffix is not decoded. No guessed plaintext, arbitrary parameter fitting or automatic broader search.')
 write_json(OUT/'CIPHER_RESULT.json',result)
 print(json.dumps(result,indent=2))

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--synthetic',action='store_true');p.add_argument('--actual',action='store_true');a=p.parse_args()
 if a.synthetic:synthetic()
 if a.actual:actual()
