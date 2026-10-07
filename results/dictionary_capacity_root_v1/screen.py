"""Prefix-union capacity for shared index labels in independently reset dictionaries."""
import hashlib
import itertools
import json
import re
import sys
from datetime import datetime,timezone
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1]
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4']
LENGTHS=[98,102,117,101,136,123,118,119]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,v):
 with (OUT/n).open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,indent=2);f.write('\n')
def now():return datetime.now(timezone.utc).isoformat()
def capacity(bodies,h):
 earliest={}
 for body in bodies:
  for depth,c in enumerate(body,1):earliest[c]=min(depth,earliest.get(c,depth))
 order=sorted(earliest,key=lambda c:(earliest[c],c))
 seen=set();curve=[]
 for t in range(1,max(map(len,bodies))+1):
  for body in bodies:
   if t<=len(body):seen.add(body[t-1])
  curve.append({'depth':t,'union_labels':len(seen),'initial_entries_required':max(1,len(seen)-h-t+1)})
 bound=max(row['initial_entries_required'] for row in curve)
 key={c:i for i,c in enumerate(order)}
 assert all(key[c]<=bound+h+d-2 for c,d in earliest.items())
 return {'minimum_initial_entries_for_index_legality':bound,'maximizing_depths':[r['depth'] for r in curve if r['initial_entries_required']==bound],
  'curve':curve,'earliest_depths':earliest,'legal_index_assignment_at_bound':key,
  'scope':'Sharp for index availability alone. Does not enforce greedy canonical encoding, useful text, an authenticated label key, byte packing, or complete Eye decoding.'}
def literal_legal(codes,m):
 dictionary={i:(i,) for i in range(m)};nxt=m;old=None
 for c in codes:
  if old is None:
   if c not in dictionary:return False
   phrase=dictionary[c]
  elif c in dictionary:phrase=dictionary[c]
  elif c==nxt:phrase=old+(old[0],)
  else:return False
  if old is not None:dictionary[nxt]=old+(phrase[0],);nxt+=1
  old=phrase
 return True
def controls():
 save('CONTROLS_STARTED.json',{'utc':now(),'source_sha256':sha(Path(__file__)),
  'menu':'Every ordered pair of length3 bodies over0,1,2; h0/1; m1/2/3. Compare capacity with all injective index assignments within available maximum and literal dictionary construction, including code==next. Supplement six valid/invalid fixed streams. No actual input.'})
 save('CONTROLS_EXECUTION.json',{'utc':now()})
 count=0
 for a in itertools.product(range(3),repeat=3):
  for b in itertools.product(range(3),repeat=3):
   bodies=[a,b];labels=sorted(set(a+b))
   for h in (0,1):
    bound=capacity(bodies,h)['minimum_initial_entries_for_index_legality']
    for m in (1,2,3):
     possible=False
     for values in itertools.permutations(range(m+h+2),len(labels)):
      key=dict(zip(labels,values))
      if all(literal_legal(([0] if h else [])+[key[c] for c in body],m) for body in bodies):possible=True;break
     assert possible==(m>=bound),(bodies,h,m,bound)
     count+=1
 for codes,m,want in [([0,3],3,True),([0,4],3,False),([0,0,0],1,True),([1],1,False),([0,1,2],1,True),([0,2],1,False)]:
  assert literal_legal(codes,m)==want
 save('CONTROLS_RESULT.json',{'status':'PASS','exhaustive_cases':count,'fixed_literal_streams':6,
  'source_sha256':sha(Path(__file__)),'limits':'Literal decoder legality is weaker than encoder canonicality. E.g. m1 stream[0,0,0] is decodable but is not the greedy LZW encoding of aaa.'})
 print(json.dumps({'status':'PASS','exhaustive_cases':count}))
def actual():
 prior=read(OUT/'CONTROLS_RESULT.json');assert prior['status']=='PASS' and prior['source_sha256']==sha(Path(__file__))
 brief=(ROOT/'scratch/luna_breadth_brief_v3.md').read_text(encoding='utf-8')
 matches=re.findall(r'^SHA256:\s*([a-f0-9]{64})$',brief,re.M);assert len(matches)==1
 expected=matches[0]
 save('ACTUAL_STARTED.json',{'utc':now(),'source_sha256':sha(Path(__file__)),'controls_sha256':sha(OUT/'CONTROLS_RESULT.json'),
  'expected_input_sha256':expected,
  'hypothesis':'One common injective output-label to dictionary-index mapping; independently reset initial dictionary of m>=1 entries per body; append one entry after each decoded code except first; allow the next-index special case; no visible control/null codes. Up to one preceding omitted code is covered explicitly.',
  'menu':{'directions':['forward','reverse'],'prior_code_counts':[0,1],'initial_sizes':'all1..83 summarized by exact minimum','depths':'all prefix depths through maximum body length','names':NAMES,'lengths':LENGTHS},
  'decision':'Record full prefix-union curves and exact sharp index-legality minima. Only initial inventories below each minimum are excluded under that specific common mapping/reset/prefix convention. No language or generic LZW exclusion; larger/specially initialized dictionaries, body-specific keys, carry, controls and other growth rules remain outside this test.',
  'data_scope':'Isolated repeatedly reused first-eight bodies only; no raw/ninth/private access.'})
 save('ACTUAL_EXECUTION.json',{'utc':now()})
 path=ROOT/'scratch/luna_first_eight_input_v1.json';assert sha(path)==expected
 rows=read(path)['body_rows'];assert [x[0] for x in rows]==NAMES and list(map(lambda x:len(x[1]),rows))==LENGTHS
 assert all(type(c) is int and 0<=c<=82 for _,body in rows for c in body)
 results=[]
 for direction in ['forward','reverse']:
  bodies=[body if direction=='forward' else body[::-1] for _,body in rows]
  for h in [0,1]:results.append({'direction':direction,'prior_codes':h,**capacity(bodies,h)})
 save('ACTUAL_RESULT.json',{'status':'COMPLETE_PENDING_INDEPENDENT_REVIEW','input_sha256':expected,'cases':results,'eye_solution':False})
 print(json.dumps({'status':'COMPLETE','cases':[{k:r[k] for k in ['direction','prior_codes','minimum_initial_entries_for_index_legality','maximizing_depths']} for r in results]}))
if __name__=='__main__':
 if sys.flags.optimize:raise ValueError('Optimized Python')
 {'controls':controls,'actual':actual}[sys.argv[1]]()
