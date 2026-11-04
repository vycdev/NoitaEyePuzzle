"""Separate serialized-packet puzzle recount; no solver search or Eye reads."""
import sys;sys.dont_write_bytecode=True
from jb1008_common import *
from tol1001_physical import encrypt

def parse_input(p):
 z=iter(Path(p).read_text().split());N,A,B,base=map(int,[next(z)for _ in range(4)]);cap=float(next(z));limit,mode,fault,skip,e,orth=map(int,[next(z)for _ in range(6)]);dom=[]
 for _ in range(4):dom.append([int(next(z))for _ in range(int(next(z)))])
 fixed=[int(next(z))for _ in range(N)];ct=[];crib=[]
 for _ in range(B):
  n,c=int(next(z)),int(next(z));ct.append([int(next(z))for _ in range(n)]);crib.append([int(next(z))for _ in range(c)])
 assert not list(z);return dict(N=N,A=A,B=B,cap=cap,limit=limit,mode=mode,fault=fault,e=e,orth=orth,dom=dom,fixed=fixed,ct=ct,crib=crib)
def pcost(x,y,A,orth):
 if x==y:return 0
 alpha='abcdefghijklmnopqrstuvwxyz 'if A==27 else'abcdefghijklmnopqrstuvwxyzäöå '
 groups=['vw','ck']+(['aäå','oö']if A==30 else[])
 return int(not orth or not any(alpha[x]in g and alpha[y]in g for g in groups))
def main():
 clock('stage7_recount_before');logged=[json.loads(x)for x in(G/'calls1008.jsonl').read_text().splitlines()];byname={x['name']:x for x in logged};assert len(byname)==len(logged)
 replays=[json.loads(x)for x in(G/'replays.jsonl').read_text().splitlines()];meta={Path(x['output']).stem:dict(ip=Path(x['input']),expected=x)for x in replays};rows=[];witnesses=[];counts=collections.Counter();chars=valid=intentional=devinvalid=paid=free=0;native_seconds=0
 for op in sorted((G/'outputs').glob('*.jsonl')):
  name=op.stem;ip=meta[name]['ip']if name in meta else G/'inputs'/(name+'.in');assert ip.is_file(),name;d=parse_input(ip);rr=[json.loads(x)for x in op.read_text().splitlines()];s=rr[-1];assert s.get('summary');hs=[x for x in rr if 'q'in x];ks=[x for x in rr if x.get('keyword_stats')];assert len(hs)==s['hits'];native_seconds+=s['seconds'];development=name.startswith('Cpaid_');baddev=name=='Cpaid_new_1';stage='development'if development else'stage0'if name in meta else'controls'if name.startswith('R1_')else name.split('_')[0];counts[stage]+=1
  if name in byname:
   m=byname[name];assert sha(ip)==m['input_sha256']and sha(op)==m['output_sha256'];assert all(m[k]==v for k,v in s.items()),name
  elif name in meta:
   assert sha(ip)==meta[name]['expected']['input_sha256']and sha(op)==meta[name]['expected']['output_sha256']
  else:assert baddev,('UNLOGGED_SEARCH_CALL',name)
  if s['exhaustive']:assert s['words']==math.prod(map(len,d['dom']))
  if ks:assert len(ks)==s['words']and sum(x['root_pruned']for x in ks)==s['root_pruned']and sum(x['hits']for x in ks)==s['hits']and sum(x['nodes']for x in ks)==s['nodes']
  for j,h in enumerate(hs):
   legal=sorted(h['q'])==list(range(83))and all(w in dm for w,dm in zip(h['w'],d['dom']))and all(f<0 or f==q for f,q in zip(d['fixed'],h['q']))
   physical=legal and encrypt('M61_A4',h['w'],h['q'],h['text'],d['A'])==d['ct'];cc=[];err=[];groups={}
   for b,c in enumerate(d['crib']):
    total=0
    for t,x in enumerate(c):
     y=h['text'][b][t];n=pcost(x,y,d['A'],d['orth']);total+=n
     if x!=y:
      cc.append([b,t,x,y,n]);key=(t,tuple(d['ct'][b][:t+1]),x,y,n);groups.setdefault(key,[]).append([b,t])
    err.append(total)
   if not physical:
    assert baddev,('INVALID_PHYSICAL_WITNESS',name,j);devinvalid+=1;continue
   # Every physical witness, even a deliberately budget-invalid fault output,
   # was re-encrypted above. Fault outputs get no accepted-witness credit.
   if d['fault']:
    intentional+=1;assert max(err,default=0)>d['e']or cc!=h.get('corrections',cc)or err!=h.get('errors',err);continue
   assert max(err,default=0)<=d['e'],(name,j,err)
   if d['e']or d['orth']:assert cc==h['corrections']and err==h['errors']
   valid+=1;chars+=sum(map(len,h['text']));paid+=sum(x[4]for x in cc);free+=sum(1-x[4]for x in cc)
   corrected=[dict(coordinates=coords,supplied=x,recovered=y,paid_cost=n,reset_prefix_sha256=digest(pre))for(t,pre,x,y,n),coords in groups.items()]
   witnesses.append(dict(call=name,witness=j,A=d['A'],key=dict(w=h['w'],q=h['q']),text=h['text'],path_paid=err,corrected_crib=corrected,development_only=development))
  rows.append(dict(name=name,stage=stage,status=s['status'],hits=len(hs),A=d['A'],e=d['e'],fault=d['fault'],input_sha256=sha(ip),output_sha256=sha(op),keyword_records=len(ks)))
 assert set(byname)<={x['name']for x in rows};assert set(p.stem for p in(G/'inputs').glob('*.in'))==set(x['name']for x in rows)-set(meta)
 pins=read(R/'PINS1008.json')['pins']
 for p in pins:
  f=Path(p['path']);f=f if f.is_absolute()else ROOT/f;assert f.stat().st_size==p['bytes']and sha(f)==p['sha256'],('PIN_CHANGED',str(f))
 dep=read(R/'DEPENDENCY_PINS1008.json')
 for pin in dep['supplemental_dependency_pins']:
  assert sha(ROOT/pin['path'])==pin['sha256'],('DEPENDENCY_CHANGED',pin['path'])
 for tab in dep['old_new_tables']:
  A=tab['A'];assert sha(G/'tables'/f'{A}_M61_A4.actions')==tab['sha256']and sha(ROOT/f'results/tolerant_crib_1001_20261104/generated/tables/{A}_M61_A4.actions')==tab['sha256']
 seals=0;planned_unrun=0;planned={}
 for jp in G.glob('*_jobs.json'):
  for j in read(jp):planned[j['name']]=j
 for p in sorted(R.glob('*OUTPUT_SEAL*.json')):
  for x in read(p)['outputs']:assert sha(G/'outputs'/(x['name']+'.jsonl'))==x['sha256'];seals+=1
 # Reconcile all input answer and packet seals without trusting campaign counts.
 for p in sorted(R.glob('*INPUT_SEAL*.json')):
  obj=read(p)
  for x in obj.get('answers',[]):assert sha(ROOT/x['path'])==x['sha256']
  jobs=obj.get('jobs',obj.get('packets',[]))
  for x in jobs:
   ip=G/'inputs'/(x['name']+'.in')
   if ip.exists():d=parse_input(ip)
   else:d=planned[x['name']];planned_unrun+=1
   assert digest([d['ct'],d['crib']])==x['sha256'];seals+=1
 write(G/'CORRECTED_WITNESSES1008.json',witnesses);write(G/'CALL_RECOUNT1008.json',rows)
 out=dict(status='PASS',total_native_calls=len(rows),ledger_calls=len(logged),stage0_calls=len(meta),unlogged_development_calls=1,stage_counts=dict(counts),valid_physically_reencrypted_witnesses=valid,physical_characters=chars,intentional_budget_invalid_fault_witnesses=intentional,development_invalid_physical_witnesses=devinvalid,paid_correction_coordinates=paid,free_correction_coordinates=free,sealed_output_and_input_records=seals,planned_unrun_seal_records=planned_unrun,pins_unchanged=len(pins),supplemental_pins_unchanged=len(dep['supplemental_dependency_pins']),complete_action_tables_unchanged=2,caps=sum(x['status']=='UNKNOWN'for x in rows),native_search_seconds=native_seconds,logged_solver_wall_seconds=sum(s['wall_seconds']for s in logged),logged_child_cpu_seconds=sum(s['cpu_seconds']for s in logged),witness_packet_sha256=sha(G/'CORRECTED_WITNESSES1008.json'),call_recount_sha256=sha(G/'CALL_RECOUNT1008.json'),all_output_files_accounted=True,all_witnesses_physically_checked=True)
 write(R/'RECOUNT1008.json',out);clock('stage7_recount_checkpoint',calls=len(rows),witnesses=valid,development_invalid=devinvalid)
if __name__=='__main__':main()
