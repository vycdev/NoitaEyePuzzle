import collections,json,math,pathlib,time,hashlib
from counters673 import score,h_route,FLOORS
from recount673 import recount
from physical673 import verify
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';t=time.monotonic()
def lines(p):
 with p.open() as f:
  for s in f:yield json.loads(s)
def same(a,b):
 if isinstance(a,(float,int)) and isinstance(b,(float,int)):return math.isclose(a,b,rel_tol=2e-10,abs_tol=2e-9)
 return a==b
ps=list(lines(G/'prep/packets.jsonl'));rows=[];ident=[];faults={x:False for x in ('wrong_bin','wrong_mask','recurrent_first','fixed_denominator')};paired={};corners=collections.Counter()
for p in ps:
 a=score(p);b=recount(p['S'],p['H']);diff=[k for k,v in b.items() if not same(a[k],v)]
 assert not diff,(p['id'],p['trial'],diff,[(k,a[k],b[k]) for k in diff]);verify(p);rows.append(a)
 k=p['trial'];paired.setdefault(k,[]).append(p)
 for f in faults:
  if not faults[f]:
   z=h_route(p['S'],p['H'],fault=f)
   faults[f]=any(not same(a[k],v) for k,v in z.items())
 if a['group_corner']:corners[p['id']]+=1
for trial,pair in paired.items():
 assert len(pair)==2 and pair[0]['pt']==pair[1]['pt'] and pair[0]['source_hash']==pair[1]['source_hash'] and pair[0]['language']==pair[1]['language'] and pair[0]['book']==pair[1]['book']
 # Initial deck is exactly shared; S/read construction are separate arm-specific products.
 assert pair[0]['key']['deck']==pair[1]['key']['deck'];ident.append(trial)
# Fixed denominator fault needs a shortened valid-opportunity fixture.
s=[[0,1,2,3,4,5,6,7],[0,9,2,8,4,8,6,8]];a=h_route(s,[],opening=(0,0));b=h_route(s,[],opening=(0,0),fault='fixed_denominator');faults['fixed_denominator']=a['occupancy_1_4']!=b['occupancy_1_4']
assert all(faults.values()),faults
(G/'prep/rows.jsonl').write_text(''.join(json.dumps(r,sort_keys=True,allow_nan=False)+'\n' for r in rows))
# Completed 632 confirmation score values are a historical production oracle; no producer imported.
base=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030/generated/confirmation');saved={(r['id'],r['trial']):r for r in lines(base/'scores.jsonl')};n=0
fields=['joint','group_corner','S2','flatness','b','bc','T_b','T_bc','EW_b','C6','E8','P8','lag_counts','opportunities','first_counts','risk_counts',*FLOORS,'closure_status','triangle_failures','max_offsets','hits']
for p in lines(base/'packets.jsonl'):
 r=score(p);old=saved[p['id'],p['trial']]
 for f in fields:
  if f=='hits':continue # historic six-floor predicate versus five floors
  assert same(r[f],old[f]),(p['id'],p['trial'],f,r[f],old[f])
 for f in FLOORS:assert r['hits'][f]==old['hits'][f]
 for f,v in recount(p['S'],p['H']).items():assert same(r[f],v),(p['id'],p['trial'],f)
 n+=1
 if n==128:break
out={'status':'PASS','preparation_packets':len(ps),'paired_blocks_verified':len(ident),'physical_characters':len(ps)*1027,'corner_counts':dict(corners),'archived_production_matches':n,'faults_caught_in_actual_counter':faults,'seconds':time.monotonic()-t}
(D/'PREP_CONTROLS.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out),flush=True)
