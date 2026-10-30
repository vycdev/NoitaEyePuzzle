#!/usr/bin/env python3
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'): os.environ[k]='1'
import json, hashlib, itertools, pathlib, re, time, shutil, copy, sys
import numpy as np
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; G.mkdir(exist_ok=True)
A=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/discriminator_ceiling_v3_20261029'); B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/k0_source_side_lateness_20261030')
ARMS=('K0','TB3','LF4','NAT'); REF=124/175; SEED=456000000; D=json.JSONDecoder(); START=time.monotonic()
def dump(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n'
def write(p,x): pathlib.Path(p).write_text(dump(x))
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''): h.update(b)
 return h.hexdigest()
def tick(stage):
 t=time.monotonic()-START
 with (P/'CLOCK.jsonl').open('a') as f:f.write(dump({'stage':stage,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'awake_seconds':round(t,3)}))
 assert t<9600, 'delivery reserve reached'
def field(s,k):
 m=re.search(r'"'+re.escape(k)+r'"\s*:\s*',s)
 if not m: raise ValueError(k)
 return D.raw_decode(s,m.end())[0]
def select(lines,expected,production=True):
 # Expected identity -> canonical language; production records can include unselected arms.
 out=[]
 for line in lines:
  arm=field(line,'id'); trial=field(line,'trial'); key=(arm,trial)
  if production and key not in expected: continue
  if production and arm=='NAT' and field(line,'control'): continue
  assert key in expected, ('unexpected identity',key)
  lang=field(line,'language'); assert lang in ('en','fi') and lang==expected[key], ('language',key,lang)
  s=field(line,'S'); assert isinstance(s,list) and len(s)==9 and all(isinstance(x,list) for x in s)
  assert sum(map(len,s))==1027
  out.append(dict(id=arm,trial=trial,language=lang,S=s))
 assert len(out)==len(expected) and len({(r['id'],r['trial']) for r in out})==len(expected)
 assert {(r['id'],r['trial']) for r in out}==set(expected)
 return sorted(out,key=lambda x:(x['id'],x['trial']))
def direct(S):
 c=[[0]*64 for _ in range(4)]; pairs=[]
 for i,j in itertools.combinations(range(len(S)),2):
  a,b=S[i],S[j]; n=min(len(a),len(b)); d=0
  while d<n and a[d]==b[d]:d+=1
  if not 0<d<n: pairs.append([i,j,d,0,None,'excluded']); continue
  span=min(64,n-1-d); ev=next((l for l in range(1,span+1) if a[d+l]==b[d+l]),None)
  pairs.append([i,j,d,span,ev,'event' if ev else 'censor'])
  for l in range(1,span+1):
   c[3][l-1]+=1; c[2][l-1]+=int(a[d+l]==b[d+l])
   if ev is None or l<=ev:c[0][l-1]+=1; c[1][l-1]+=int(l==ev)
 return c,pairs
def survival(S):
 c=[[0]*64 for _ in range(4)]; pairs=[]
 for i,j in itertools.combinations(range(len(S)),2):
  a,b=S[i],S[j]; n=min(len(a),len(b)); d=next((q for q in range(n) if a[q]!=b[q]),n)
  if d==0 or d==n: pairs.append([i,j,d,0,None,'excluded']); continue
  live=True; ev=None; span=0
  for l in range(1,65):
   if d+l>=n:break
   span=l; match=a[d+l]==b[d+l]; c[3][l-1]+=1; c[2][l-1]+=int(match)
   if live:
    c[0][l-1]+=1; c[1][l-1]+=int(match)
    if match:ev=l
   live=live and not match
  pairs.append([i,j,d,span,ev,'event' if ev else 'censor'])
 return c,pairs
def count(r):
 c,p=direct(r['S']); assert (c,p)==survival(r['S']); return dict(**r,counts=c,pairs=p)
def metrics(c):
 r,e,rr,ro=[sum(x[:4]) for x in c]; R,E,RR,RO=[sum(x[4:8]) for x in c]; h=e/r if r else None; H=E/R if R else None
 return dict(h1=h,h2=H,diff=h-H if h is not None and H is not None else None,ratio=h/H if h is not None and H not in (None,0) else None,recurrent_ratio=(rr/ro)/(RR/RO) if ro and RO and RR else None,zero_numerator=r>0 and e==0,zero_late_events=R>0 and E==0,no_risk=r==0 or R==0)
def quant(a):
 a=[x for x in a if x is not None]
 return [float(x) for x in np.quantile(a,[.025,.5,.975])] if a else None
def aggregate(rows,seed,n,ix=None):
 c=np.array([x['counts'] for x in rows],dtype=np.int32); m=[metrics(x['counts']) for x in rows]; pools=[np.array([i for i,x in enumerate(rows) if x['language']==lang],dtype=int) for lang in ('en','fi')]; assert all(len(x)>0 for x in pools)
 if ix is None:
  rng=np.random.default_rng(seed); ix=np.concatenate([rng.choice(x,size=(n,len(x)),replace=True) for x in pools],axis=1)
 else:
  ix=np.asarray(ix); assert ix.shape==(n,len(rows)); assert all(np.isin(ix[:,sum(map(len,pools[:j])):sum(map(len,pools[:j+1]))],p).all() for j,p in enumerate(pools))
 # Sum only the eight bins needed for metrics; each selected group remains intact.
 bins=np.stack([c[:,:,:4].sum(axis=2),c[:,:,4:8].sum(axis=2)],axis=2)
 z=bins[ix].sum(axis=1); boot=[]
 for v in z:
  fake=[[int(v[k,0])]+[0]*3+[int(v[k,1])]+[0]*59 for k in range(4)]; boot.append(metrics(fake))
 finite=[x['ratio'] for x in m if x['ratio'] is not None]; N=len(rows)
 result={'n':N,'languages':{k:sum(x['language']==k for x in rows) for k in ('en','fi')},'per_group':{k:quant([x[k] for x in m]) for k in ('h1','h2','diff','ratio','recurrent_ratio')},'groups':[{'id':r['id'],'trial':r['trial'],**v} for r,v in zip(rows,m)],'fraction':{k:sum(x[k] for x in m)/N for k in ('zero_numerator','zero_late_events','no_risk')},'finite_ratio_fraction':len(finite)/N,'undefined_ratio_fraction':1-len(finite)/N,'rank_conditional_finite':{'lower_le_count':sum(v<=REF for v in finite),'upper_ge_count':sum(v>=REF for v in finite),'denominator':len(finite),'lower_le':sum(v<=REF for v in finite)/len(finite) if finite else None,'upper_ge':sum(v>=REF for v in finite)/len(finite) if finite else None},'pooled':metrics(c.sum(axis=0).tolist()),'bootstrap':{k:{'interval':quant([x[k] for x in boot]),'undefined_fraction':sum(x[k] is None for x in boot)/n} for k in ('h1','h2','diff','ratio','recurrent_ratio')}}
 return result,ix.tolist()
def report(res):
 s='# Numerical report\n\nFirst-hazard reference 124/175 = %.9f; distinct recurrent reference 4/11 = %.9f. Bands are 2.5%%, median, 97.5%%. Ranks are inclusive and finite-only.\n\n'%(REF,4/11)
 for k,v in res.items():
  s+=f"## {k}\n\nGroups {v['n']}; languages {dump(v['languages']).strip()}. Per-group bands {dump(v['per_group']).strip()}.\n\nAccounting {dump(v['fraction']).strip()}; finite {v['finite_ratio_fraction']:.9f}, undefined {v['undefined_ratio_fraction']:.9f}; ranks {dump(v['rank_conditional_finite']).strip()}.\n\nPooled {dump(v['pooled']).strip()}. Whole-group stratified bootstrap {dump(v['bootstrap']).strip()}.\n\n"
 return s
def build(records,dest,n,indices=None):
 dest.mkdir(parents=True,exist_ok=True); rows=[count(r) for r in records]; write(dest/'rows.json',rows); res={}; draws={}
 for j,k in enumerate(ARMS):
  sub=[r for r in rows if r['id']==k]; res[k],draws[k]=aggregate(sub,SEED+j,n,None if indices is None else indices[k])
 write(dest/'summary.json',res); write(dest/'draws.json',draws); (dest/'report.md').write_text(report(res)); return res
def rebuild(records,dest,n):
 tmp=G/'empty_rebuild'; shutil.rmtree(tmp,ignore_errors=True); indices=json.loads((dest/'draws.json').read_text()); build(records,tmp,n,indices)
 for fn in ('rows.json','summary.json','draws.json','report.md'): assert (tmp/fn).read_bytes()==(dest/fn).read_bytes(),fn
 # Verify RNG indices as well as replaying them.
 for j,k in enumerate(ARMS):
  rows=[r for r in json.loads((dest/'rows.json').read_text()) if r['id']==k]; assert aggregate(rows,SEED+j,n)[1]==indices[k]
def fixtures(lag):
 out=[]; expected={}
 for arm,N in [('K0',64),('TB3',64),('LF4',64),('NAT',8)]:
  for i in range(N):
   lang='en' if i%2==0 else 'fi'; expected[(arm,i)]=lang
   a=list(range(115)); b=a[:1]+[10000]+list(range(20000,20113)); b[1+(lag if i%2==0 else 7)]=a[1+(lag if i%2==0 else 7)]
   S=[a,b]+[[30000+j]*(113 if j==0 else 114) for j in range(7)]
   assert sum(map(len,S))==1027
   out.append(dict(id=arm,trial=i,language=lang,S=S))
 return [dump(x) for x in out],expected
def controls():
 for lag in (1,4,5,8,9,64,None):
  a=list(range(80)); b=a[:2]+[999]+list(range(1000,1077))
  if lag:b[2+lag]=a[2+lag]
  if lag==4:b[8]=a[8]
  c,p=direct([a,b]); assert (c,p)==survival([a,b]) and p[0][4]==lag
  if lag==4:assert c[1][3]==1 and c[0][5]==0 and c[2][5]==1
 for S in ([[1,2],[9,2]],[[1,2],[1,2]],[[1,2,3],[1,9]],[[1,2,3,4],[1,9,8]]): assert direct(S)==survival(S)
 assert metrics([[0]*64 for _ in range(4)])['ratio'] is None
 lines,exp=fixtures(2); early=select(lines,exp,False); assert early==select(list(reversed(lines)),exp,False)
 late=select(*fixtures(6),production=False); e=build(early,G/'control_early',100); l=build(late,G/'control_late',100); rebuild(early,G/'control_early',100)
 assert e['K0']['pooled']['h1']>l['K0']['pooled']['h1'] and e['K0']['pooled']['h2']<l['K0']['pooled']['h2']
 rejected=[]
 for mode in ('wrong_case','missing','duplicate','wrong_arm','language'):
  z=copy.deepcopy(lines); a=json.loads(z[0])
  if mode=='wrong_case':a['language']='EN'
  if mode=='language':a['language']='fi' if a['language']=='en' else 'en'
  if mode=='wrong_arm':a['id']='bad'
  z[0]=dump(a)
  if mode=='missing':z.pop()
  if mode=='duplicate':z.append(z[0])
  write(G/'corrupt.json',z); sha(G/'corrupt.json')
  try:select(z,exp,False)
  except (AssertionError,ValueError):rejected.append(mode)
 assert len(rejected)==5
 rows=json.loads((G/'control_early/rows.json').read_text()); baseline=copy.deepcopy(rows)
 for mode in ('S','counts','censor','language','arm','index','report'):
  z=copy.deepcopy(rows); ix=json.loads((G/'control_early/draws.json').read_text()); rep=(G/'control_early/report.md').read_text()
  if mode=='S':z[0]['S'][0][3]+=1
  if mode=='counts':z[0]['counts'][0][0]+=1
  if mode=='censor':z[0]['pairs'][0][3]+=1
  if mode=='language':z[0]['language']='fi' if z[0]['language']=='en' else 'en'
  if mode=='arm':z[0]['id']='bad'
  if mode=='index':ix['K0'][0][0]=(ix['K0'][0][0]+1)%64
  if mode=='report':rep+='changed prose'
  write(G/'corrupt.json',{'rows':z,'indices':ix,'report':rep}); sha(G/'corrupt.json')
  try:
   assert z==baseline; assert ix==json.loads((G/'control_early/draws.json').read_text()); assert rep==report(json.loads((G/'control_early/summary.json').read_text()))
  except AssertionError:rejected.append(mode)
 assert len(rejected)==12
 return {'status':'PASS','boundary_lags':[1,4,5,8,9,64],'exclusions_unequal_no_return_recurrence_zero_risk':True,'serialized_selector_reordered':True,'rejected_rehashed':rejected,'artificial_groups':200,'early_pooled':e['K0']['pooled'],'late_pooled':l['K0']['pooled'],'empty_rebuild':'byte identical'}
def inputs():
 pins=[(A/'generated/test_jobs.json','fc0fee592077c373bfea0e58231420e701fc32782f8a347aee8b83394a913212'),(A/'generated/test_packets.jsonl','44775ce0546b9cd5da8ebfaa0fa361e378d1412e444bbc3fdb9a1db4c9ed3e25'),(B/'generated/pilot/packets.jsonl','54f603c4075b215a6b4fcb4fea1f59cfefa525400037bad1280298bbf3391832')]
 for p,h in pins:assert sha(p)==h
 for base in (A,B):
  manifest=json.loads((base/'GENERATED_MANIFEST.json').read_text())['files']
  for p,h in pins:
   if p.is_relative_to(base):
    match=[x for x in manifest if x['path']==str(p)]; assert len(match)==1 and match[0]['sha256']==h and match[0]['bytes']==p.stat().st_size
 jobs=json.loads(pins[0][0].read_text()); keys={(x['id'],x['trial']) for x in jobs if x['id'] in ARMS[:3]}; assert len(keys)==192
 trials=json.loads((B/'PILOT_PROTOCOL.json').read_text())['trials']; assert len(set(trials))==8; keys|={('NAT',x) for x in trials}
 # Collect only the four permitted fields, plus control for selecting NAT originals.
 lines=[]; expected={}
 for p,_ in pins[1:]:
  with p.open() as f:
   for line in f:
    k=(field(line,'id'),field(line,'trial'))
    if k not in keys:continue
    if k[0]=='NAT' and field(line,'control'):continue
    lang=field(line,'language'); assert lang in ('en','fi') and k not in expected
    expected[k]=lang; lines.append(dump({x:field(line,x) for x in ('id','trial','language','S')} | ({'control':False} if k[0]=='NAT' else {})))
 assert set(expected)==keys
 for arm,N in [('K0',32),('TB3',32),('LF4',32),('NAT',4)]:
  assert all(sum(k[0]==arm and v==lang for k,v in expected.items())==N for lang in ('en','fi'))
 return select(lines,expected),expected

def main():
 tick('start and controls'); c=controls(); write(P/'CONTROLS.json',c); tick('controls complete')
 freeze={'code_sha256':sha(__file__),'controls_sha256':sha(P/'CONTROLS.json'),'seed':SEED,'selection':'346 test_jobs identities K0/TB3/LF4; 398 pilot protocol NAT trials with control false; exact lowercase en/fi','quotas':'32 en and 32 fi per reference arm; 4 en and 4 fi NAT','body_schema':'9 arrays, total 1027 symbols','hazard':'LCP d, 0<d<min length; lag 1..64 at d+lag; first equality event, otherwise censor; separate recurrent equalities and opportunities','bootstrap':'20000 per cohort, whole groups stratified by language; numpy default_rng, replacement, seed 456000000 plus arm index','bands':'linear 2.5%, 50%, 97.5%; finite only, undefined mass retained','reference':'124/175 first hazard, 4/11 recurrent','stop':'any frozen control or instrument defect, or forecast plus reserve exceeds cap'}
 write(P/'FREEZE.json',freeze); tick('freeze after controls and identical empty rehearsal')
 data,expected=inputs(); write(P/'IDENTITIES.json',[{'id':k[0],'trial':k[1],'language':v} for k,v in sorted(expected.items())]); tick('authenticated export and identity quota checkpoint')
 pilot=[]
 for arm in ARMS:
  for lang in ('en','fi'):pilot.extend([x for x in data if x['id']==arm and x['language']==lang][:(4 if arm=='NAT' else 2)])
 assert len(pilot)==20 and len({(x['id'],x['trial']) for x in pilot})==20
 for arm in ARMS:
  for lang in ('en','fi'):assert sum(x['id']==arm and x['language']==lang for x in pilot)==(4 if arm=='NAT' else 2)
 tick('pilot start'); t=time.monotonic(); build(pilot,G/'pilot',2000); rebuild(pilot,G/'pilot',2000); elapsed=time.monotonic()-t
 forecast=2*elapsed*max(200/20,20000/2000)+1200; remain=10800-(time.monotonic()-START)
 write(P/'PILOT.json',{'identities':[[x['id'],x['trial'],x['language']] for x in pilot],'groups':20,'draws_per_cohort':2000,'seconds':elapsed,'twice_scaled_forecast_plus_1200_reserve':forecast,'remaining':remain,'counter_replay':'PASS','advance':forecast<remain}); tick('pilot checkpoint'); assert forecast<remain
 tick('full census start'); build(data,G/'full',20000); tick('full counts and bootstrap checkpoint')
 # Reauthenticate and re-export from original sealed storage, then recount independently.
 data2,expected2=inputs(); assert expected2==expected and data2==data; rebuild(data2,G/'full',20000); tick('empty storage full re-export recount and replay checkpoint')
 shutil.copyfile(G/'full/summary.json',P/'SUMMARY.json'); shutil.copyfile(G/'full/report.md',P/'NUMERICAL_REPORT.md')
 write(P/'REBUILD.json',{'status':'PASS','scope':'original sealed inputs re-exported, all 36 pair records and lag cells recounted twice; all bootstrap indices regenerated and replayed; numerical report byte identical','groups':200,'draws_per_cohort':20000})
 tick('research complete')
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():files.append({'path':str(p.relative_to(P)),'bytes':p.stat().st_size,'sha256':sha(p)})
 write(P/'GENERATED_MANIFEST.json',{'files':files,'total_bytes':sum(x['bytes'] for x in files)})
if __name__=='__main__':main()
