"""Independent file recount after the mandatory control stop; no search calls."""
from sf1026_common import *
from sf1026_menu import parse
from sf1026_physical import encrypt,decode
def holds(text,p,ties=True,neq=True):
 if any(v>=0 and text[b][t]!=v for b,row in enumerate(p['known'])for t,v in enumerate(row)):return False
 if ties:
  for b,t,c,u,n in p['ties']:
   if any(text[b][t+k]!=text[c][u+k]for k in range(n)):return False
 if neq:
  for b,t,c,u,n in p['unequal_fields']:
   if all(text[b][t+k]==text[c][u+k]for k in range(n)):return False
 return True
def signature(h):return(tuple(h['w']),tuple(h['q']),tuple(map(tuple,h['text'])))
def tiny_decode(w,q,ct):
 buf=(G/'tables/reduced_A4.actions').read_bytes();u,v=w[:2];pulls=[list(buf[((u*2+v)*2+a)*6:((u*2+v)*2+a+1)*6])for a in range(2)];forward=[[P.index(p)for p in range(6)]for P in pulls];texts=[]
 for body in ct:
  positions=list(q);text=[]
  for label in body:
   site=positions[label]
   if site not in[0,3]:return None
   a=site//3;text.append(a);positions=[forward[a][p]for p in positions]
  texts.append(text)
 return texts
def main():
 clock('stage4_recount_start');rows=records(G/'CALLS1026.jsonl');assert len({r['name']for r in rows})==len(rows);groups=collections.defaultdict(lambda:dict(calls=0,keys=0,caps=0,seconds=0.,nodes=0));full=tiny=characters=0
 for row in rows:
  ip=ROOT/row['input'];op=ROOT/row['output'];assert sha(ip)==row['input_sha256']and sha(op)==row['output_sha256'];p=parse(ip);raw=records(op);hs=[h for h in raw if'q'in h];assert raw[-1]['hits']==row['hits']==len(hs)and raw[-1]['exhaustive']==row['exhaustive']
  kind='replay'if row['name']=='REPLAY1024'else'fault'if p['fault']else'exposed_truth'if p['N']==83 else'finite_complete_sets';g=groups[kind];g['calls']+=1;g['keys']+=len(hs);g['caps']+=not row['exhaustive'];g['seconds']+=row['wall_seconds'];g['nodes']+=row['nodes']
  for h in hs:
   assert sorted(h['q'])==list(range(p['N']))and all(h['w'][k]in p['domains'][k]for k in range(4))
   if p['N']==83:
    assert encrypt('M61_A4',h['w'],h['q'],h['text'],p['A'])==p['ct'];assert decode('M61_A4',h['w'],h['q'],p['ct'],p['A'])==h['text'];full+=1
   else:assert tiny_decode(h['w'],h['q'],p['ct'])==h['text'];tiny+=1
   assert holds(h['text'],p,ties=p['fault']!=7,neq=p['fault']!=8);characters+=sum(map(len,h['text']))
 # Separate physical exhaustive enumeration, reconstructing each finite set.
 checks=[];fault8_checks=[]
 for i in range(12):
  p=parse(G/'inputs'/f'C_TINY{i:02}.in');expected=set()
  for u,v in itertools.product(range(2),repeat=2):
   w=(u,v,0,0)
   for q in itertools.permutations(range(6)):
    text=tiny_decode(w,q,p['ct'])
    if text is not None and holds(text,p):expected.add((w,q,tuple(map(tuple,text))))
  raw=records(G/'outputs'/f'C_TINY{i:02}.jsonl');got={signature(h)for h in raw if'q'in h};assert raw[-1]['exhaustive']and got==expected
  raw8=records(G/'outputs'/f'C_FAULT8_TINY{i:02}.jsonl');got8={signature(h)for h in raw8 if'q'in h};assert raw8[-1]['exhaustive']and got8==expected
  checks.append(dict(i=i,keys=len(expected),set_sha256=digest(sorted(expected))));fault8_checks.append(dict(i=i,complete_set_identical=True,remaining_constraints_imply_tested_inequality=True))
 c=read(R/'CONTROLS1026.json');assert not c['passed']and len(c['faults'])==1 and c['faults'][0]['fault']==7
 assert not any(r['name'].startswith(('P_','GATE_','EYE_'))for r in rows)
 pins=read(R/'PINS1026.json');preservation=[]
 for row in pins['files']:
  p=Path(row['path']);p=p if p.is_absolute()else ROOT/p;assert sha(p)==row['sha256'];preservation.append(dict(path=str(p),unchanged=True))
 for m in read(R/'MENUS1026.json')['menus']:assert sha(ROOT/m['path'])==m['sha256']
 assert sha(G/'engine')==read(R/'MENUS1026.json')['binary_sha256']and sha(ROOT/'scripts/sf1026_relation.cpp')==read(R/'MENUS1026.json')['source_sha256']
 write(R/'RECOUNT1026.json',dict(passed=True,total_native_calls=len(rows),groups=dict(groups),fullsize_witnesses_replayed=full,reduced_witnesses_replayed=tiny,characters_physically_replayed=characters,complete_oracle_sets=checks,dropped_inequality_sets=fault8_checks,faults_caught=1,faults_failed=1,faults_unrun=1,production_control_status='FAIL_NO_REPAIR',pilot_calls=0,gate_calls=0,eye_calls=0,eye_null_calls=0,no_search_rerun=True))
 write(R/'PRESERVATION1026.json',dict(passed=True,pins=preservation,consumer_and_menus_unchanged=True,no_post_exposure_repair=True));clock('stage4_recount_done',calls=len(rows),full=full,tiny=tiny,characters=characters)
if __name__=='__main__':main()
