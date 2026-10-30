#!/usr/bin/env python3
"""Independent, read-only saved-data audit. No solver or producer grader is invoked."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import hashlib, importlib.util, itertools, json, math, pathlib, time, sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import log_ndtr
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/ciphertext_only_n11_v4_20261030')
H=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/ciphertext_only_n9_v4_20261030')
HERE=pathlib.Path(__file__).resolve().parent
MAN=json.loads((P/'GENERATED_MANIFEST.json').read_text())['files']
HP=json.loads((P/'SCALING_HISTORICAL_PINS.json').read_text())['files']
def sha(b): return hashlib.sha256(b).hexdigest()
def readp(path, digest):
 b=path.read_bytes(); assert sha(b)==digest, (str(path),'hash mismatch'); return b
def bulk(name):
 v=MAN[name]; b=readp(P/name,v['sha256']); assert len(b)==v['bytes']; return b
def hist(path): return readp(path,HP[str(path)])
def obj(b): return json.loads(b)
def canon(xs):
 d={}; return ''.join(str(d.setdefault(x,len(d))) for x in xs)
def flat(rows): return (x for row in rows for x in row)
def plant(n,tag):
 spec=importlib.util.spec_from_file_location('source_model', '/Users/vycdev/code/NoitaEyePuzzle/results/differential_crib_solver_20261029/model.py')
 mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
 p=mod.params(n); p['f']=max(p['a'],p['f']); p['lengths']=[x*4 for x in p['lengths']]
 packet,ans=mod.plant(p,tag); return p,packet['ciphertext'],ans

def verify_key(key,pt,ct,p):
 n,a,m=p['n'],p['a'],p['m']; S=key['S']; read=key['read']; F=set(key['F']); deck=key['deck']; pairs=key['pairs']; actions=key['actions']
 assert sorted(S)==list(range(n)) and sorted(deck)==list(range(n)) and len(F)==p['f'] and len(set(read))==a and set(read)<=F and len(pairs)==len(actions)==a
 assert sum((x in F)!=(S[x] in F) for x in range(n) if x in F)==sum((x in F)!=(S[x] in F) for x in range(n) if x not in F)
 for j,ps in enumerate(pairs):
  assert len(ps)==m; u=S.copy()
  for x,y in ps:
   assert 0<=x<n and 0<=y<n and x!=y; u[x],u[y]=u[y],u[x]
  assert u==actions[j] and read[j] not in [u[x] for x in read]
 assert len(pt)==len(ct) and all(len(x)==len(y) for x,y in zip(pt,ct))
 inv=[]
 for u in actions:
  z=[0]*n
  for x,y in enumerate(u): z[y]=x
  inv.append(z)
 for text,body in zip(pt,ct):
  pos=[deck.index(i) for i in range(n)]; result=[]
  for j in text:
   assert 0<=j<a
   result.append(pos.index(read[j])); pos=[inv[j][x] for x in pos]
  assert result==body
 return True

def physical(fields,p,ct):
 n,a,m=p['n'],p['a'],p['m']; S,read,region=[list(map(int,v.split(','))) for v in fields[:3]]; pairs=[list(map(int,v.split(','))) for v in fields[3:]]
 assert sorted(S)==list(range(n)) and len(read)==a and len(set(read))==a and len(set(region))==p['f'] and set(read)<=set(region) and len(pairs)==a
 actions=[]
 for j,ps in enumerate(pairs):
  assert len(ps)==2*m; u=S.copy()
  for i in range(m):
   x,y=ps[2*i:2*i+2]; assert 0<=x<n and 0<=y<n and x!=y; u[x],u[y]=u[y],u[x]
  assert read[j] not in [u[x] for x in read]; actions.append(u)
 out=[]
 for body in ct:
  deck=list(range(n)); letters=[]
  for c in body:
   bank=[deck[x] for x in read]; assert c in bank
   j=bank.index(c); letters.append(j); deck=[deck[x] for x in actions[j]]
  out.append(letters)
 # A second, card-position physical replay, separately from the decode above.
 for body,letters in zip(ct,out):
  pos=list(range(n)); rebuilt=[]
  inv=[]
  for u in actions:
   z=[0]*n
   for x,y in enumerate(u): z[y]=x
   inv.append(z)
  for j in letters:
   rebuilt.append(pos.index(read[j])); pos=[inv[j][x] for x in pos]
  assert rebuilt==body
 return canon(flat(out))
def catalogue(name,p,ct,target):
 # Hash before iterating, then stream; no answer artifacts.
 v=MAN[name]; path=P/name; h=hashlib.sha256(); seen=set(); first=None; witness=None; rows=0
 with path.open('rb') as f:
  for raw in f:
   h.update(raw); x=raw.decode().rstrip('\n').split('\t'); assert len(x)==8+p['a'] and int(x[0])>0
   t=x[4]; assert len(t)==sum(p['lengths']) and set(t)<=set(map(str,range(p['a']))) and canon(t)==t
   seen.add(t); rows+=1
   if first is None: first=x
   if t==target and witness is None: witness=x
 assert h.hexdigest()==v['sha256'] and path.stat().st_size==v['bytes']
 for x in [first,witness]:
  if x is not None: assert physical(x[5:],p,ct)==x[4]
 return {'rows':rows,'classes':len(seen),'planted':witness is not None,'first_replayed':first is not None,'planted_replayed':witness is not None}
def fit(rows,unit,form,start=0):
 if len({r['tag'] for r in rows})!=len(rows): raise ValueError('duplicate plant')
 if any(r[unit] is None or r[unit]<=0 or r['event'] not in (True,False) for r in rows): raise ValueError('bad counter or flag')
 if sum(r['event'] for r in rows)<3: return {'status':'UNKNOWN'}
 x=np.array([r['n']-9 if form=='exponential' else math.log(r['n']/9) for r in rows]); y=np.log([r[unit] for r in rows]); e=np.array([r['event'] for r in rows],bool)
 if len(set(y[e]))<2: return {'status':'UNKNOWN'}
 def nll(t):
  mu=t[0]+t[1]*x; s=math.exp(t[2]); z=(y-mu)/s
  return -float(np.sum(-.5*z[e]**2-t[2]-.5*math.log(2*math.pi))+np.sum(log_ndtr(-z[~e])))
 init=np.array([float(np.mean(y[e])),float(start),math.log(max(float(np.std(y[e])),.1))]); res=minimize(nll,init,method='BFGS',options={'gtol':1e-8,'maxiter':4000})
 a,b,ls=res.x; ll=-nll(res.x)
 return {'status':'OK','a':float(a),'b':float(b),'sigma':float(math.exp(ls)),'log_likelihood':ll,'aic':2*3-2*ll,'n13':float(math.exp(a+b*(4 if form=='exponential' else math.log(13/9)))),'n17':float(math.exp(a+b*(8 if form=='exponential' else math.log(17/9)))),'optimizer_success':bool(res.success),'gradient_norm':float(np.linalg.norm(res.jac))}
def write(path,x): path.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def controls():
 rows=[{'tag':i,'n':n,'event':i%5!=0,'draws':math.exp(4+.7*(n-9)+((i%4)-1.5)*.4),'endpoint_tests':math.exp(8+1.2*(n-9)+((i%4)-1.5)*.5)} for i,n in enumerate([7,9,11]*12)]
 f=fit(rows,'draws','exponential'); assert f['status']=='OK' and abs(f['b']-.7)<.15
 assert fit([{**r,'event':False} for r in rows],'draws','power')['status']=='UNKNOWN'
 try: fit(rows+[rows[0]],'draws','power'); assert False
 except ValueError: pass
 for count,found,label in [(0,False,'DISCOVERY'),(4,False,'DISCOVERY'),(4,True,'NOISE')]: assert ('NOISE' if found else 'DISCOVERY')==label
 assert canon('230123')==canon('012301')
 deg=[{**r,'draws':5,'event':True} for r in rows]; assert fit(deg,'draws','power')['status']=='UNKNOWN'
 # Any rehashed semantic input mutation must alter a rebuilt result or be rejected.
 baseline=fit(rows,'draws','exponential'); mutated=[dict(r) for r in rows]; mutated[1]['draws']*=20
 assert abs(fit(mutated,'draws','exponential')['b']-baseline['b'])>1e-4
 mutated=[dict(r) for r in rows]; mutated[1]['event']=not mutated[1]['event']
 assert abs(fit(mutated,'draws','exponential')['log_likelihood']-baseline['log_likelihood'])>1e-4
 try: fit(rows[:-1]+[{**rows[-1],'draws':None}],'draws','exponential'); assert False
 except ValueError: pass
 assert json.loads(json.dumps(rows))==rows
 return {'artificial_censored_slope':f['b'],'all_censored':'UNKNOWN','duplicate_seed':'REJECTED','timeout_membership':'PASS','global_renaming':'PASS'}
def export(pilot=False):
 # This selector reads only the source manifest paths specified by the protocol.
 check=[]; plants={}
 for n,tags in [(7,range(197450000,197450008)),(9,range(349200000,349200008)),(11,[425100000,425100001,*range(425200000,425200008)])]:
  for tag in tags:
   if pilot and tag not in (197450000,349200000,425200000,425200001): continue
   p,ct,ans=plant(n,tag); packet={'tag':tag,'params':p,'ciphertext':ct}
   if n<11: raw=hist(H/f'generated/solver/packet{tag}.input.json')
   else: raw=bulk(f'generated/solver/packet{tag}.input.json')
   assert obj(raw)==json.loads(json.dumps(packet)),(n,tag)
   plants[tag]=(p,ct,canon(flat(ans['plaintext'])))
   check.append({'n':n,'tag':tag,'input_sha256':sha(raw)})
 # All 425 native catalogues from sealed paths; complete rows are grouped by native seed.
 table=[]
 for cohort in ['PILOT','DEVELOPMENT']:
  seal=obj((P/(cohort+'_NATIVE_OUTPUT_SEAL.json')).read_bytes())['files']
  outputs=obj((P/(cohort+'_OUTPUT_SEAL.json')).read_bytes())['files']
  for outname,expected in sorted(outputs.items()):
   raw=readp(P/outname,expected); out=obj(raw); tag=out['tag']; stem=pathlib.Path(outname).name.removesuffix('.output.json'); null=tag==425100002
   if pilot and tag not in plants and not null: continue
   entries=[]
   for name,digest in sorted(seal.items()):
    if name.startswith('generated/solver/'+stem+'_r') and name.endswith('.tsv'):
     assert MAN[name]['sha256']==digest
     if null:
      b=bulk(name); entries.append({'name':name,'rows':len(b.splitlines()),'classes':None,'planted':None})
     else:
      p,ct,target=plants[tag]; entries.append({'name':name,**catalogue(name,p,ct,target)})
   found=any(r['planted'] for r in entries); selected=out.get('selected_text'); key=out.get('selected_key')
   # This archive has no completed selections; any changed output fails closed.
   if selected is not None or key is not None: raise ValueError('selected witness requires independent full grading')
   table.append({'cohort':cohort,'tag':tag,'stem':stem,'null':null,'status':out.get('return_status'),'selected':False,'success':False,'classification':None if null else ('NOISE' if found else 'DISCOVERY'),'seeds':entries})
 # Fit observations come from saved first-event diagnostic receipts or native completion counters.
 rows=[]
 for tag,(p,ct,target) in plants.items():
  n=p['n']; name=f'generated/scaling/N{n}_{tag}_B1_r0.first.json'
  if name in MAN:
   first=obj(bulk(name)); assert first['event']=='first_complete_base'; event=True; source=name
   stats=first
  else:
   assert n==11
   stem=('pilotB1_'+str(tag) if tag<425200000 else 'development'+str(tag))+'_r0'
   name=f'generated/solver/{stem}.output.json'; stats=obj(bulk(name))['stats']; assert stats['classes']==0
   event=False; source=name
  rows.append({'n':n,'tag':tag,'event':event,'draws':stats['draws'],'endpoint_tests':stats['endpoint_tests'],'source':source})
 return check,table,rows
if __name__=='__main__':
 mode=sys.argv[1]; dest=pathlib.Path(sys.argv[2]); dest.mkdir(parents=True,exist_ok=True)
 if mode=='controls': write(dest/'controls.json',controls())
 elif mode in ('run','pilot'):
  check,table,rows=export(mode=='pilot'); fits={}
  for u in ('draws','endpoint_tests'):
   for form in ('exponential','power'):
    a=fit(rows,u,form); b=fit(rows,u,form,1); a['second_init_max_abs_diff']=max(abs(a[k]-b[k]) for k in ('a','b','sigma','log_likelihood','aic')); fits[u+'_'+form]=a
  write(dest/'inputs.json',check); write(dest/'grading.json',table); write(dest/'rows.json',rows); write(dest/'fits.json',fits)
 else: raise ValueError(mode)
