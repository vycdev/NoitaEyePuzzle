import hashlib, itertools, json, math, random, statistics, sys, time
from datetime import datetime, timezone
from pathlib import Path
P=Path('results/lf4_k0_band_widths_by_group_size_20261030')
L=Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030/generated')
K=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/generated/main')
E=Path('results/eye_first_hazard_schema_safe_recount_20261030/generated/projection.json')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x): p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.now(timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
def rows(p): return [json.loads(s) for s in p.open()]
def count(bodies):
 hits=[0]*64; opp=[0]*64
 for a,b in itertools.combinations(bodies,2):
  n=min(len(a),len(b));d=0
  while d<n and a[d]==b[d]:d+=1
  if d==0 or d==n:continue
  for lag in range(1,65):
   pos=d+lag
   if pos<n:
    opp[lag-1]+=1;hits[lag-1]+=int(a[pos]==b[pos])
 s=sum(hits[:32]);n1=sum(hits[:4]);n2=sum(hits[4:8]);o1=sum(opp[:4]);o2=sum(opp[4:8])
 assert s and o1 and o2
 return {'S2':s,'E8':sum(hits[:8])/s,'early':n1/o1,'late':n2/o2,'delta':n2/o2-n1/o1,'counts':hits,'opportunities':opp}
def check():
 expected={'eye':{'S2':66,'E8':15/66,'early':4/144,'late':11/144},'LF4':{'381100005':[66,19/66,7,12],'381100000':[47,5/47,3,2]},'K0':{'515100006':[119,71/119,35,36],'515100000':[103,53/103,29,24]}}
 save(P/'EXPECTED.json',expected)
 assert sha(E)=='f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d'
 e=count(json.loads(E.read_text()));assert all(e[k]==v for k,v in expected['eye'].items())
 out={'eye':{k:e[k] for k in expected['eye']},'groups':[],'fixes':[]}
 for fam,p,selector in [('LF4',L/'main_packets.jsonl',lambda x:x['id']=='TC6'),('K0',K/'raw.jsonl',lambda x:True)]:
  data=[x for x in rows(p) if selector(x) and str(x['trial']) in expected[fam]]
  assert len(data)==2
  for x in data:
   c=count(x['S']); got=[c['S2'],c['E8'],sum(c['counts'][:4]),sum(c['counts'][4:8])];exp=expected[fam][str(x['trial'])];assert got==exp,(fam,x['trial'],got,exp)
   out['groups'].append({'family':fam,'trial':x['trial'],'expected':exp,'observed':got})
 save(P/'CONTROLS.json',out)
def data():
 assert sha(K/'raw.jsonl')=='98da68d09bce05e98777d2be3065fdb3cea47e58018a9e711c7f95a10d320dc5'
 ls=rows(L/'main_scores.jsonl'); lp=rows(L/'main_packets.jsonl'); ks=rows(K/'scores.jsonl');kp=rows(K/'raw.jsonl')
 allrows={}
 for fam,pack,score,select in [('LF4-TC6',lp,ls,lambda x:x.get('id')=='TC6'),('K0',kp,ks,lambda x:True)]:
  ss={x['trial']:x for x in score if select(x)};pp=[x for x in pack if select(x)];assert len(ss)==len(pp)==(32 if fam=='LF4-TC6' else 384)
  out=[]
  for x in pp:
   c=count(x['S']);s=ss[x['trial']];assert c['S2']==s['S2'] and c['E8']==s['E8'] and c['counts']==s['lag_counts'] and c['opportunities']==s['opportunities']
   out.append({'trial':x['trial'],'language':s['language'],**{k:c[k] for k in ['S2','E8','early','late','delta']}})
  assert sum(x['language']=='en' for x in out)==len(out)//2
  allrows[fam]=out
 return allrows
def quant(a):
 a=sorted(a);return [a[math.ceil(len(a)*p)-1] for p in (.025,.5,.975)]
def threshold(a,b):
 # Candidate boundaries include all unique values, with ties assigned to the lower side.
 vals=sorted(set(a+b)); best=(-1,None,None)
 for v in vals:
  for direction in (1,-1):
   correct=sum((x<=v)==(direction==1) for x in a)+sum((x<=v)==(direction==-1) for x in b)
   if correct>best[0]:best=(correct,v,direction)
 return best[1:]
def compute(d):
 result={'seed':56420261030,'resamples_per_family_and_size':2000,'split':'first 1000 train, last 1000 test; equal class weights','sampling':'whole groups with replacement, equal EN/FI per cohort','quantiles':'nearest rank','families':{},'comparisons':{}}
 randomizer=random.Random(56420261030); stats=['S2','E8','early','late','delta']
 for size in [8,16,32]:
  sims={}
  for family in ['LF4-TC6','K0']:
   pools={l:[x for x in d[family] if x['language']==l] for l in ['en','fi']}; sims[family]={k:[] for k in stats}
   for i in range(2000):
    sample=[randomizer.choice(pools[l]) for l in ['en','fi'] for _ in range(size//2)]
    for k in stats:sims[family][k].append(statistics.median(x[k] for x in sample))
   result['families'].setdefault(family,{})[str(size)]={k:quant(sims[family][k]) for k in stats}
  cmp={}
  for k in stats:
   a,b=sims['LF4-TC6'][k],sims['K0'][k]; v,di=threshold(a[:1000],b[:1000]);correct=sum((x<=v)==(di==1) for x in a[1000:])+sum((x<=v)==(di==-1) for x in b[1000:]);x=quant(a);y=quant(b);lo=max(x[0],y[0]);hi=min(x[2],y[2])
   cmp[k]={'overlap':[lo,hi] if lo<=hi else None,'threshold':v,'lf4_is_lower':di==1,'held_out_correct':correct,'held_out_total':2000,'held_out_accuracy':correct/2000}
  result['comparisons'][str(size)]=cmp
 eye={'S2':66,'E8':.227,'early':4/144,'late':11/144,'delta':7/144}
 result['eye_published']=eye
 result['eye_inside']={f:{n:{k:v[0]<=eye[k]<=v[2] for k,v in st.items()} for n,st in sizes.items()} for f,sizes in result['families'].items()}
 best={n:max(result['comparisons'][n][k]['held_out_accuracy'] for k in ['S2','E8','delta']) for n in ['8','16','32']};result['best_accuracy']=best
 result['verdict']='SEPARATES_BY_16' if best['16']>=.9 else ('SEPARATES_BY_32' if best['32']>=.9 else 'NOT_SEPARABLE_AT_32')
 return result
if __name__=='__main__':
 if sys.argv[1]=='controls':check()
 elif sys.argv[1]=='run':
  d=data();save(P/'DATA_RECEIPT.json',{'counts':{k:len(v) for k,v in d.items()},'sha256':{str(p):sha(p) for p in [L/'main_packets.jsonl',L/'main_scores.jsonl',K/'raw.jsonl',K/'scores.jsonl',E]},'all_group_lag_counts_match_saved_scores':True});save(P/'generated/main/rows.json',d);save(P/'BANDS.json',compute(d))
 elif sys.argv[1]=='rebuild':
  out=P/'generated/rebuild';assert not out.exists();d=data();save(out/'rows.json',d);save(out/'BANDS.json',compute(d));assert json.loads((out/'rows.json').read_text())==json.loads((P/'generated/main/rows.json').read_text());assert json.loads((out/'BANDS.json').read_text())==json.loads((P/'BANDS.json').read_text());save(P/'REBUILD.json',{'status':'PASS','comparison':'parsed JSON structural equality','files':['rows.json','BANDS.json']})
 elif sys.argv[1]=='clock':clock(sys.argv[2])
