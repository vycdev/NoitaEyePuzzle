"""Step 435 isolated controller; all model and scoring kernels are copied unchanged."""
import copy, datetime, hashlib, itertools, json, os, random, subprocess, sys, time
from pathlib import Path
from common import ROOT, REPO, clock, digest, history, save
sys.path.insert(0,str(ROOT/'kernels'))
import solver349
from source_bounds import parameters, openings
from source_probability import probability

CAP=14400; RESERVE=1200

def strict(k):
 try:
  n,a,m=k['n'],k['a'],k['m']; sites=set(range(n)); r=k['read']; f=k['F']
  if len(k['deck'])!=n or set(k['deck'])!=sites or len(k['S'])!=n or set(k['S'])!=sites:return False
  if len(r)!=a or len(set(r))!=a or not set(r)<=sites or len(f)!=n//2 or len(set(f))!=len(f) or not set(r)<=set(f):return False
  if len(k['actions'])!=a or len(k['pairs'])!=a:return False
  for j in range(a):
   u=k['S'][:]
   if len(k['pairs'][j])!=m:return False
   for x,y in k['pairs'][j]:
    if x==y or x not in sites or y not in sites:return False
    u[x],u[y]=u[y],u[x]
   if u!=k['actions'][j] or r[j] in [u[x] for x in r]:return False
  return True
 except (KeyError,TypeError,ValueError,IndexError):return False

def inverse_encrypt(k,pt):
 if not strict(k):return None
 n=k['n']; invs=[]
 for u in k['actions']:
  inv=[0]*n
  for dest,src in enumerate(u):inv[src]=dest
  invs.append(inv)
 out=[]
 for row in pt:
  location=[0]*n
  for site,card in enumerate(k['deck']):location[card]=site
  result=[]
  for letter in row:
   if not isinstance(letter,int) or not 0<=letter<k['a']:return None
   result.append(location.index(k['read'][letter])); location=[invs[letter][v] for v in location]
  out.append(result)
 return out

def null_packet(packet,tag):
 r=random.Random(tag);n=packet['params']['n'];ct=[]
 for row in packet['ciphertext']:
  out=row[:7]
  for _ in row[7:]:
   x=r.randrange(n-1);out.append(x+(x>=out[-1]))
  ct.append(out)
 return dict(tag=tag,params=packet['params'],ciphertext=ct)

def validate_null(p,q):
 return (p['params']==q['params'] and len(p['ciphertext'])==len(q['ciphertext']) and all(len(a)==len(b) and a[:7]==b[:7] and all(x!=y for x,y in zip(b,b[1:])) for a,b in zip(p['ciphertext'],q['ciphertext'])))

def export(scale,tag):
 h=history();p,ct,ans=h.make_case(7,scale,tag)
 assert strict(ans['key']) and inverse_encrypt(ans['key'],ans['plaintext'])==ct
 packet=dict(tag=tag,params=p,ciphertext=ct)
 save(f'generated/solver/packet{tag}.input.json',packet);save(f'generated/evaluator/packet{tag}.answer.json',ans)
 return packet

def grade(packet,result,answer):
 ct=packet['ciphertext'];p=packet['params'];out=result.get('selected_text');key=result.get('selected_key')
 assert strict(answer['key']) and inverse_encrypt(answer['key'],answer['plaintext'])==ct
 if out is None:return dict(status='NO_CLASS_OR_TIMEOUT',accuracy=None,certificate=None)
 if not strict(key) or inverse_encrypt(key,out)!=ct:raise ValueError('invalid selected witness')
 if [len(x) for x in out]!=p['lengths']:raise ValueError('length')
 true=sum(answer['plaintext'],[]);ret=sum(out,[])
 d,perm=min((sum(x!=perm[y] for x,y in zip(true,ret)),perm) for perm in itertools.permutations(range(p['a'])))
 aligned=[[perm[x] for x in row] for row in out];order=[perm.index(i) for i in range(p['a'])]
 k={**key,**{field:[key[field][j] for j in order] for field in ('read','actions','pairs')}}
 assert strict(k) and inverse_encrypt(k,aligned)==ct
 residual=[[i,j] for i,(x,y) in enumerate(zip(answer['plaintext'],aligned)) for j,(a,b) in enumerate(zip(x,y)) if a!=b]
 assert len(residual)==d
 cert=dict(ciphertext=ct,planted=answer,returned=dict(key=k,plaintext=aligned),permutation=perm,residual=residual)
 return dict(status='SUCCESS' if 100*(len(true)-d)>=98*len(true) else 'WRONG_SELECTION',accuracy=1-d/len(true),distance=d,residual_equivalence=True,certificate=cert)

def pincheck():
 pins=json.loads((ROOT/'UPSTREAM_FREEZE.json').read_text())['pins'];mapping={}
 for path,expected in pins.items():
  name=Path(path).name
  if path=='common.py':target=REPO/'results/ciphertext_only_n9_v4_20261030/common.py'
  elif path.startswith('../'): target=ROOT/'kernels'/name
  elif name=='generated' or path=='generated/search349':continue
  elif (ROOT/name).exists():target=ROOT/name
  else:target=REPO/'results/ciphertext_only_n9_v4_20261030'/name
  actual=digest(target);mapping[path]=dict(expected=expected,actual=actual,match=expected==actual)
 assert all(v['match'] for v in mapping.values()),mapping
 return mapping

def geometry():
 rows=[];base=parameters(7,4)
 for scale in (2,4,8):
  p=parameters(7,scale);op=openings(p)
  assert all(p[k]==base[k] for k in p if k!='lengths')
  assert all(x==13*scale for x in p['lengths'])
  assert all(t+1+p['block_length']<=p['lengths'][i] for t,g,ch in p['forks'] for i in g)
  ranges=[]
  for i,off in zip((1,2),p['motif_offsets']):
   for m in range(p['motif_min'],p['motif_max']+1):
    lo=op[i]+1;hi=p['lengths'][i]-m-off
    assert hi>=lo and off>=m
    ranges.append(dict(body=i,motif=m,start_min=lo,start_max=hi,offset=off))
  rows.append(dict(scale=scale,lengths=p['lengths'],characters=sum(p['lengths']),opens=op,motif_starts=ranges,forks=[f[0] for f in p['forks']]))
 return rows

def controls():
 p=export(2,435000001);a=json.loads((ROOT/'generated/evaluator/packet435000001.answer.json').read_text());k=a['key'];ct=p['ciphertext'];pt=a['plaintext'];checks={}
 checks['actual_export_physical']=inverse_encrypt(k,pt)==ct and probability(p['params'],pt)>0
 for perm in itertools.permutations(range(p['params']['a'])):
  inv=[perm.index(i) for i in range(len(perm))];kk={**k,**{f:[k[f][j] for j in inv] for f in ('read','actions','pairs')}}
  assert inverse_encrypt(kk,[[perm[x] for x in row] for row in pt])==ct
 checks['all_global_namings']=True
 absent=[[0]*len(row) for row in pt];checks['absent_labels']=inverse_encrypt(k,absent)==history().old.encode(k,absent)
 bad=copy.deepcopy(k);bad['actions'].pop();checks['incomplete_key']=not strict(bad) and inverse_encrypt(bad,pt) is None
 bad=copy.deepcopy(k);bad['S'][0],bad['S'][1]=bad['S'][1],bad['S'][0];checks['changed_rehashed_key']=not strict(bad)
 badtext=copy.deepcopy(pt);badtext[0][0]=(badtext[0][0]+1)%k['a'];checks['changed_rehashed_text']=inverse_encrypt(k,badtext)!=ct
 null=null_packet(p,435001001);checks['null_law']=validate_null(p,null) and null==null_packet(p,435001001)
 checks['wrong_parent']=not validate_null({**p,'ciphertext':[[99]*len(x) for x in ct]},null)
 good=grade(p,{'selected_text':pt,'selected_key':k},a);checks['valid_final_report']=good['status']=='SUCCESS' and not good['certificate']['residual']
 try:grade(p,{'selected_text':badtext,'selected_key':k},a);checks['invalid_carrier']=False
 except ValueError:checks['invalid_carrier']=True
 from pool349 import pool
 empty=[dict(classes=[],stats={'draws':1}) for _ in range(2)]
 try:
  rows,selected,stability=pool(empty,k['a'],4);checks['empty_catalogue']=selected is None
 except Exception as e:checks['empty_catalogue']=False;checks['empty_detail']=repr(e)
 checks['timeout_unknown']=grade(p,{'selected_text':None,'selected_key':None},a)['status']=='NO_CLASS_OR_TIMEOUT'
 # Synthetic threshold arithmetic, independent of whether a legal pair exists.
 checks['boundary_arithmetic']=all((100*(100-d)>=98*100)==(d<=2) for d in (1,2,3))
 save('CONTROLS.json',dict(checks=checks,status='PASS' if all(v is True for v in checks.values()) else 'FAILED_CONTROL',checkpoint=clock('controls_checkpoint')))
 return checks

def run_case(packet,stem,seed):
 save(f'generated/solver/packet{packet["tag"]}.input.json',packet)
 cmd=[sys.executable,'-B',str(ROOT/'run435.py'),'worker',str(packet['tag']),stem,str(seed)]
 before=time.monotonic()
 try:
  result=subprocess.run(cmd,capture_output=True,text=True,timeout=420)
  if result.returncode:raise RuntimeError(result.stderr[-4000:])
  output=json.loads((ROOT/f'generated/solver/{stem}.output.json').read_text())
 except subprocess.TimeoutExpired:
  output=dict(tag=packet['tag'],selected_text=None,selected_key=None,classes=[],accepted=False,stats={},return_status='WHOLE_CASE_TIMEOUT',seconds=time.monotonic()-before)
  save(f'generated/solver/{stem}.output.json',output)
 return output

def worker(tag,stem,seed):
 packet=json.loads((ROOT/f'generated/solver/packet{tag}.input.json').read_text());orig=solver349.search; counter=iter(range(4))
 def seeded(packet,stem,cap,ignored):return orig(packet,stem,cap,seed+next(counter))
 solver349.search=seeded;solver349.solve(packet,stem,60,seed)

def main():
 pins=pincheck();geom=geometry();save('PINS_AND_GEOMETRY.json',dict(pins=pins,geometry=geom,compiled_binary_sha256=digest(ROOT/'generated/search349'),checkpoint=clock('geometry_and_pins')))
 checks=controls()
 if not all(v is True for v in checks.values()):return
 # Freeze every decision before any pilot plant or null.
 schedule=[dict(scale=scale,case=case,tag=(435100000+10*i+case if case<2 else 435101000+i),seed=435120000+100*i+10*case) for i,scale in enumerate((2,4,8)) for case in range(3)]
 sources=['run435.py','common.py','solver349.py','solver_single349.py','solver270.py','pool349.py','prior270.py','search349.cpp','V4_PROTOCOL.json']+[f'kernels/{x}' for x in ('model.py','source_bounds.py','source_probability.py','posterior.py','prefix.py','likelihood_signature.py','regression.py','confidence.py')]
 save('FREEZE.json',dict(schedule=schedule,pilot=dict(plant=435010000,null=435010001,seeds=[435110000,435110010]),native_seconds=60,min_seeds=2,max_seeds=4,stability=.8,whole_case_seconds=420,reserve_seconds=RESERVE,forecast='2 * (9 * 420 + deterministic measured input/decision reconstruction) + 1200 reserve',seed_rule='native seeds base+replicate; unchanged v4 selection',null='first seven preserved, rest uniform except previous',success='global A permutation >=98%, every residual two legal witnesses exact reencrypt',hashes={x:digest(ROOT/x) for x in sources},checkpoint=clock('before_pilot_freeze')))
 before=time.monotonic();p=export(8,435010000);q=null_packet(p,435010001);assert validate_null(p,q)
 rows=[]
 for packet,stem,seed in [(p,'pilot_plant',435110000),(q,'pilot_null',435110010)]:
  o=run_case(packet,stem,seed);rows.append(o)
  save('PILOT_PROGRESS.json',dict(done=len(rows),checkpoint=clock(stem+'_complete')))
 save('PILOT_SEAL.json',dict(files={s:digest(ROOT/f'generated/solver/{s}.output.json') for s in ('pilot_plant','pilot_null')}))
 answer=json.loads((ROOT/'generated/evaluator/packet435010000.answer.json').read_text());g=grade(p,rows[0],answer)
 if g.get('certificate'):save('generated/certificates/pilot.json',g.pop('certificate'))
 status='PASS' if g['status'] in ('SUCCESS','WRONG_SELECTION') and not rows[0].get('return_status') and validate_null(p,q) and not rows[1].get('return_status') else 'PILOT_STOP'
 elapsed=time.monotonic()-before;remaining=clock('pilot_checkpoint')['remaining_seconds'];rebuild=max(1.0,elapsed-sum(x['seconds'] for x in rows));forecast=2*(9*420+rebuild)+RESERVE
 if status=='PASS' and forecast>remaining:status='SCHEDULE_STOP'
 save('PILOT.json',dict(status=status,plant=g,null_accepted=rows[1]['accepted'],seconds=elapsed,case_seconds=[x['seconds'] for x in rows],forecast_seconds=forecast,remaining_seconds=remaining,checkpoint=clock('pilot_decision')))
 if status!='PASS':return
 packets={}
 for i,scale in enumerate((2,4,8)):
  for case in (0,1):packets[(i,case)]=export(scale,435100000+10*i+case)
  packets[(i,2)]=null_packet(packets[(i,0)],435101000+i);assert validate_null(packets[(i,0)],packets[(i,2)])
 save('INPUT_SEAL.json',dict(files={str(k):hashlib.sha256(json.dumps(v,sort_keys=True).encode()).hexdigest() for k,v in packets.items()},checkpoint=clock('main_inputs_generated')))
 outputs={}
 for row in schedule:
  i=(2,4,8).index(row['scale']);case=row['case'];stem=f'main_{i}_{case}'
  assert clock(stem+'_before')['remaining_seconds']>=420+RESERVE
  outputs[(i,case)]=run_case(packets[(i,case)],stem,row['seed'])
  save('PROGRESS.json',dict(completed=len(outputs),checkpoint=clock(stem+'_complete')))
 save('OUTPUT_SEAL.json',dict(files={f'main_{i}_{c}':digest(ROOT/f'generated/solver/main_{i}_{c}.output.json') for i,c in outputs},checkpoint=clock('all_main_sealed_before_truth')))
 report=[]
 for (i,c),o in outputs.items():
  row=dict(scale=(2,4,8)[i],case=c,tag=packets[(i,c)]['tag'],characters=sum(packets[(i,c)]['params']['lengths']),seconds=o['seconds'],seeds=len(o.get('replicate_stems',[])),stats=o.get('stats',{}),accepted=o['accepted'],return_status=o.get('return_status','COMPLETE'))
  if c<2:
   a=json.loads((ROOT/f'generated/evaluator/packet{row["tag"]}.answer.json').read_text());g=grade(packets[(i,c)],o,a);cert=g.pop('certificate',None)
   if cert:save(f'generated/certificates/main_{i}_{c}.json',cert);g['certificate_sha256']=digest(ROOT/f'generated/certificates/main_{i}_{c}.json')
   row.update(g)
  else:row.update(null_valid=validate_null(packets[(i,0)],packets[(i,c)]),status='ACCEPTED' if o['accepted'] else 'REJECTED_OR_TIMEOUT')
  report.append(row)
 save('RESULTS.json',dict(rows=report,checkpoint=clock('grading_complete')))

if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='worker':worker(int(sys.argv[2]),sys.argv[3],int(sys.argv[4]))
 else:raise SystemExit('FAILED_CONTROL: scientific execution disabled; see FAILURE.json')
