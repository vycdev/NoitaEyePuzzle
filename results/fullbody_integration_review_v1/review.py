"""Independent bounded-cache and bitset semantics review, generated input only."""
import hashlib
import importlib.util
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
PATH=ROOT/'results/variable_unit_fullbody_solver_v1/gate.py'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,v):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,indent=2);f.write('\n')
def oracle(body,text,key,width):
 result=0
 for start in range(len(text)+1):
  reachable={start}
  for c in body:
   following=set()
   for pos in reachable:
    if c in key:
     u=key[c]
     if text[pos:pos+len(u)]==u:following.add(pos+len(u))
    else:
     for length in range(1,width+1):
      if pos+length<=len(text):following.add(pos+length)
   reachable=following
  if reachable:result|=1<<start
 return result

def main():
 if sys.flags.optimize:raise ValueError('Assertions disabled')
 save('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'source_sha256':sha(PATH),'driver_sha256':sha(Path(__file__)),
  'menu':{'seed':202610075,'random_cases':512,'source_lengths':[0,18],'body_lengths':[1,8],'label_count':4,'widths':[1,2,3],'alphabet':'a.*\n\u00e4',
   'mask_cache_unique_units':160,'body_cache_unique_units':40,'whole_key_cache_unique_irrelevant_assignments':4200},
  'scope':'Bitset masks versus independent scalar placement; forced LRU evictions and replay; malformed irrelevant assignment cache order. No actual input, books or inference.'})
 save('EXECUTION.json',{'utc':datetime.now(timezone.utc).isoformat()})
 spec=importlib.util.spec_from_file_location('bounded_gate_review',PATH);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 rng=random.Random(202610075);alphabet='a.*\n\u00e4'
 for i in range(512):
  width=rng.randint(1,3);text=''.join(rng.choice(alphabet) for _ in range(rng.randint(0,18)))
  body=[rng.randrange(4) for _ in range(rng.randint(1,8))]
  key={c:''.join(rng.choice(alphabet) for _ in range(rng.randint(1,width))) for c in range(4) if rng.random()<.6}
  g=m.PlacementGate([body],[text],width)
  expected=oracle(body,text,key,width)
  assert g.start_mask(0,key)==expected and g.allowed(key)==bool(expected)
  assert g.allowed(key)==bool(expected)
 g=m.PlacementGate([[0,1,0]],['ababa'])
 for i in range(160):g.occurrences('ababa',chr(1024+i))
 assert len(g.masks)==128
 for i in range(40):assert g.start_mask(0,{0:chr(1024+i)})==0
 assert len(g.cached[0])==8
 for i in range(4200):assert g.allowed({0:'a',1:'b',100+i:'a'})
 assert len(g.allowed_cache)==4096 and all(len(c)<=8 for c in g.cached) and len(g.masks)<=128
 assert g.allowed({0:'a',1:'b',100:'a'}) and g.allowed({0:'a',1:'b',4299:'a'})
 assert g.start_mask(0,{0:'a',1:'b'})==5
 assert not g.allowed({0:'a',1:'b',99:''}) and g.allowed({0:'a',1:'b'})
 assert not g.start_mask(0,{0:'a',1:'b',99:None}) and g.start_mask(0,{0:'a',1:'b'})==5
 assert g.allowed({0:'a',1:'b'}) and not g.allowed({0:'a',1:'b',99:''})
 assert sha(PATH)==json.loads((OUT/'STARTED.json').read_text())['source_sha256']
 save('COMPLETION.json',{'status':'PASS','random_mask_comparisons':512,'forced_mask_eviction':True,'forced_body_eviction':True,'forced_whole_key_eviction':True,
  'cache_limits':[128,8,4096],'cache_call_order':True,'source_sha256':sha(PATH),'actual_access':False})
 print(json.dumps({'status':'PASS','random_mask_comparisons':512,'all_cache_evictions_and_replay':True}))

if __name__=='__main__':main()
