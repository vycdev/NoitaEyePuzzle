import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import datetime as dt, hashlib, json, math, sys, subprocess, time, random, importlib.util
from pathlib import Path
from itertools import combinations
from scipy.stats import rankdata, beta
import numpy as np
D=Path(__file__).resolve().parent; G=D/'generated'; RT=G/'runtime'; L2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2'); L4=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4'); L1=Path('/Users/vycdev/code/NoitaEyePuzzle'); START=dt.datetime.fromisoformat('2026-10-29T15:36:37+00:00')
sys.path.insert(0,str(D)); import independent as V, reference_counter as REF, onset
spec=importlib.util.spec_from_file_location('card',RT/'scripts/marathon8b_card_20261029.py'); C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
E=[4/66,34/66,0.010473108393564188,0.4958886780518659]; N=['F_early','F_late','log_rate_slope','R_early_over_R_flat']; OPEN=[24,24,24,5,9,5,20,20,20]; LENGTH=[98,102,117,101,136,123,118,119,113]
def read(p):return json.loads(Path(p).read_text())
def rows(p):return [json.loads(x) for x in Path(p).open() if x.strip()]
def save(n,x): (D/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);h=hashlib.sha256();n=0
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):n+=len(b);h.update(b)
 return dict(path=str(p.resolve()),bytes=n,sha256=h.hexdigest())
def clock(s):
 t=dt.datetime.now(dt.timezone.utc); elapsed=(t-START).total_seconds();assert elapsed<10800
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=s,utc=t.isoformat(),awake_seconds=elapsed,remaining=10800-elapsed))+'\n')
 print(s,round(elapsed),flush=True)
def counts(S):
 h=[0]*64;o=[0]*64
 for a,b in combinations(S,2):
  end=min(len(a),len(b));d=0
  while d<end and a[d]==b[d]:d+=1
  if 0<d<end:
   for pos in range(d+1,min(end,d+65)):
    k=pos-d-1;o[k]+=1;h[k]+=int(a[pos]==b[pos])
 return h,o
def marginal(h,o):
 c=[sum(h[a:b]) for a,b in ((0,4),(4,8),(8,16),(16,32),(32,64))]; w=[sum(o[a:b]) for a,b in ((0,4),(4,8),(8,16),(16,32),(32,64))];n=sum(c[:4])
 if not n or not all(w[:4]):return [None]*4
 x=(2.5,6.5,12.5,24.5); y=[math.log((c[i]+.5)/w[i]) for i in range(4)];tot=sum(w[:4]);xm=sum(x[i]*w[i] for i in range(4))/tot;ym=sum(y[i]*w[i] for i in range(4))/tot
 slope=sum(w[i]*(x[i]-xm)*(y[i]-ym) for i in range(4))/sum(w[i]*(x[i]-xm)**2 for i in range(4))
 a=(c[0]/w[0])/(sum(c[1:4])/sum(w[1:4])) if sum(c[1:4]) else None
 b=(c[3]/w[3])/(sum(c[1:3])/sum(w[1:3])) if sum(c[1:3]) else None
 ratio=a/b if a is not None and b else (math.inf if a and b==0 else None)
 return [c[0]/n,c[3]/n,slope,ratio]
def d66(h,o):
 c=[sum(h[a:b]) for a,b in ((0,4),(4,8),(8,16),(16,32))];w=[sum(o[a:b]) for a,b in ((0,4),(4,8),(8,16),(16,32))];n=sum(c)
 if not n:return 1000000.
 q=[w[0]*14/31,*w[1:]];total=sum(q);return max(0.,132*sum((v/n)*math.log((v/n)/(q[i]/total)) for i,v in enumerate(c) if v))
def node(jobs,dest):
 src=G/(dest+'_jobs.json');src.write_text(json.dumps(jobs)+'\n');out=G/(dest+'.jsonl');env=os.environ.copy();env['NOITA_DATA_ROOT']=str(L1);env['TMPDIR']=str(G);env['XDG_CACHE_HOME']=str(G)
 subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(RT/'results/tc_late_onset_20261029/worker.cjs'),'batch',str(src),str(out),str(time.time()+max(5,10800-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-1200))],env=env,check=True,timeout=8500);return rows(out)
def job(q):return {k:q[k] for k in ['id','trial','m','level','c','stage']}
def validate_packet(q):
 assert list(map(len,q['S']))==LENGTH and all(0<=v<83 for s in q['S'] for v in s) and all(x!=y for s in q['S'] for x,y in zip(s,s[1:]));assert all(z['guards']==0 for z in q['trace']);assert q['roundtrip_characters']==1027
 P=read(L2/'results/tc_late_onset_20261029/protocol.json')['framing']['prefix'];assert [V.lcp(a,b) for a,b in combinations(q['S'],2)]==P
 h,o=counts(q['S']);assert sum(h[:32])==q['values']['S2'] and all(0<=a<=b<=36 for a,b in zip(h,o));return h,o
def score(q):
 h,o=validate_packet(q);z=C.score(q)[0];oo=onset.recount(q['S']);z.update({k:oo[k] for k in ['P8','median_onset','pairs_with_returns','bins']});z.update(attempts=q['structural_attempts'],rejections=q['rejections'],guards=sum(x['guards'] for x in q['trace']));z.update({k:q[k] for k in ('id','trial','language','book')});z.update(S2=sum(h[:32]),E8=sum(h[:8])/sum(h[:32]) if sum(h[:32]) else None,C6=q['values']['C6'],lag_counts=h,opportunities=o,D66=d66(h,o),marginals=marginal(h,o));return z
def finite(v):return 'Infinity' if v==math.inf else v
def clean(z):
 if isinstance(z,float) and math.isinf(z):return 'Infinity'
 if isinstance(z,list):return [clean(x) for x in z]
 if isinstance(z,dict):return {k:clean(v) for k,v in z.items()}
 return z
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for pair in zip(*a) for x in pair]
def rank(xs,e):
 a=sorted(x for x in xs if x is not None);n=len(a);lo=math.ceil(.025*n);hi=math.ceil(.975*n);l=sum(x<=e for x in a);u=sum(x>=e for x in a)
 def ci(k):return [0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))]
 return dict(n=n,undefined=len(xs)-n,ranks=[lo,hi],interval=[finite(a[lo-1]),finite(a[hi-1])],inside=a[lo-1]<=e<=a[hi-1],lower=[l+1,n+1],upper=[u+1,n+1],lower_count=l,upper_count=u,lower_binomial95=ci(l),upper_binomial95=ci(u),p_two=min(1,2*min(l+1,u+1)/(n+1)))
def precheck():
 clock('saved precheck start');saved=[q for q in rows(L2/'results/tc_late_onset_20261029/generated/confirm_packets.jsonl') if q['id']=='TB3'];refs={(q['id'],q['trial']):q for q in rows(L2/'results/tc_late_onset_20261029/generated/confirm_scores.jsonl')};lag={(q['id'],q['trial']):q for q in rows(L2/'results/tc_lag_profile_20261029/generated/saved_shape_scores.jsonl')};new=node([job(q) for q in saved[:16]],'pre_replay')
 for q,z in zip(saved,new):
  assert q==z;assert V.decode(z)==z['pt'];s=score(z);r=refs[q['id'],q['trial']]
  for k,v in s.items():
   if k in r:
    if isinstance(v,float):assert abs(v-r[k])<1e-9,(k,v,r[k])
    else:assert v==r[k],k
  old=lag[q['id'],q['trial']];assert s['lag_counts']==old['lag_counts'] and s['opportunities']==old['opportunities']
  c,o=REF.pool(REF.count_packet(q['S']));assert all((a==b or (a is not None and b is not None and abs(a-b)<1e-12)) for a,b in zip(marginal(s['lag_counts'],s['opportunities']),REF.stats(c,o)))
 # Entire saved cohort reproduces four all / four filtered inclusive ranks from step155.
 old=read(L4/'results/lag_shape_redteam_20261029/STAGE2.json');ss=[score(q) for q in saved]
 for mode in ('all','S2_40_100'):
  sub=[s for s in ss if mode=='all' or 40<=s['S2']<=100]
  for i,name in enumerate(N):
   r=rank([s['marginals'][i] for s in sub],E[i]);ref=next(x for x in old['tests'] if x['cohort']=='TB3' and x['mode']==mode and x['statistic']==name)
   assert (r['lower'][0],r['upper'][0],r['lower'][1],r['undefined'])==(ref['lower_num'],ref['upper_num'],ref['den'],ref['dropped']),name
 assert counts([[1,2,3,4,5],[1,9,3,8,5]]+[[i]*2 for i in range(2,9)])[0][:3]==[1,0,1]
 assert marginal([0]*64,[1]*64)==[None]*4
 h=[0]*64;h[0]=1;h[4]=1;o=[1]*64;assert marginal(h,o)[3]==math.inf
 assert rank([1,1,2],1)['lower']==[3,4] and rank([1,1,2],1)['upper']==[4,4]
 clock('saved precheck complete');save('PRECHECK.json',dict(status='PASS',full_packet_source_key_ciphertext_replay=16,independent_scatter_decodes=16,all_available_scores_and_statuses=16,all64_counts_and_opportunities=16,saved_marginal_ranks=8,hand_boundaries_ties_infinity='PASS'))
 clock('saved capability pilot start');other=[q for q in rows(L4/'results/marathon12_20261029/generated/confirm_packets.jsonl') if q['id']=='O3'][:32];a=[marginal(*counts(q['S'])) for q in saved[:32]];b=[marginal(*counts(q['S'])) for q in other];rng=np.random.default_rng(15520261029);tests=[]
 for i,name in enumerate(N):
  left=[x[i] for x in a if x[i] is not None];right=[x[i] for x in b if x[i] is not None];r=rankdata(left+right);n=len(left);m=len(right);center=n*(n+m+1)/2;obs=abs(sum(r[:n])-center);ex=0
  for _ in range(99999):ex+=abs(sum(rng.permutation(r)[:n])-center)>=obs-1e-10
  tests.append(dict(statistic=name,n_TB3=n,n_O3=m,absolute_rank_deviation=obs,p=(1+int(ex))/100000))
 assert tests==read(L4/'results/lag_shape_redteam_20261029/PILOT.json')['tests'];assert any(t['p']<.01 for t in tests)
 save('PILOT.json',dict(status='PASS',tests=tests,scope='Reused saved-family capability check; not fresh validation or power to exclude Eye',permutations=99999));clock('saved capability pilot complete')
def summary(ss):
 out={};
 for i,n in enumerate(N):out[n]=rank([s['marginals'][i] for s in ss],E[i])
 order=sorted(out,key=lambda n:out[n]['p_two']);acc=0
 for i,n in enumerate(order):acc=max(acc,(4-i)*out[n]['p_two']);out[n]['holm_p']=min(1.,acc)
 card=C.summarize(ss);structure=all(x['pass'] is True for x in card['structure'].values());s2=rank([s['S2'] for s in ss],66);e8=rank([s['E8'] for s in ss],.227)
 corner=sum(s['b']>=110.904 and s['S2']<=66 for s in ss);triple=sum(s['b']>=110.904 and s['S2']<=66 and s['C6']>=32.5091324 for s in ss);onset=sum(s['b']>=110.904 and s['S2']<=66 and s['C6']>=32.5091324 and s['E8'] is not None and s['E8']<=.227 for s in ss)
 return clean(dict(n=len(ss),marginals=out,verdict='REPLICATED' if all(x['inside'] for x in out.values()) else 'NOT REPLICATED',card=card,card_s2_joint=card['pass'] and s2['inside'],structure_pass=structure,S2=s2,E8=e8,corner=corner,triple=triple,onset_corner=onset,D66=rank([s['D66'] for s in ss],0.5686394154512553)))
def freeze():
 clock('freeze start');assert read(D/'PRECHECK.json')['status']=='PASS' and read(D/'PILOT.json')['status']=='PASS'
 worker=RT/'results/tc_late_onset_20261029/worker.cjs';s=worker.read_text();assert '[121000000,...tags]' in s;worker.write_text(s.replace('[121000000,...tags]','[166000000,...tags]'))
 trials=balanced(166000000,256);assert len(set(trials))==256 and sum(t%9<3 for t in trials)==128 and len({t%9 for t in trials})==9
 inputs=[L2/'results/tc_late_onset_20261029/generated/confirm_packets.jsonl',L2/'results/tc_late_onset_20261029/generated/confirm_scores.jsonl',L2/'results/tc_lag_profile_20261029/generated/saved_shape_scores.jsonl',L4/'results/marathon12_20261029/generated/confirm_packets.jsonl',L4/'results/lag_shape_redteam_20261029/STAGE2.json',L4/'results/lag_shape_redteam_20261029/PILOT.json']
 p121=read(L2/'results/tc_late_onset_20261029/protocol.json');inputs += [L1/x['path'] for x in p121['source']['books']];inputs += [L2/'results/tc_late_onset_20261029/protocol.json',L4/'results/lag_shape_redteam_20261029/PROTOCOL.json',D/'study.py',D/'independent.py',D/'reference_counter.py',D/'onset.py']
 runtime=sorted(x for x in RT.rglob('*') if x.is_file());pins=[pin(x) for x in inputs+runtime];save('PINS.json',pins)
 orig=[]
 for f in runtime:
  rel=f.relative_to(RT);src=(L2/rel)
  if rel==Path('scripts/b_decomposition_20261029.cjs'):src=L1/rel
  if src.exists():orig.append(dict(copy=str(f),original=pin(src),actual=pin(f)))
 save('RUNTIME_ORIGINS.json',orig)
 protocol=dict(task=166,start_utc=START.isoformat(),frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),budget_seconds=10800,namespace=166000000,trials=trials,model='121 unchanged TC-m16-L3 + BE(3), key RNG salt 109000000, only edit-source namespace changed',allocation='first increasing balanced EN/FI, alternate retained languages; no score conditioning; 9 books',sample=256,main_validation_indices=list(range(32)),replay_indices=list(range(8)),statistic_names=N,published=E,interval='ceil(.025n),ceil(.975n) inclusive order statistics, undefined excluded; infinity valid',rank='inclusive add-one lower and upper; two-sided twice smaller capped at 1; exact binomial Clopper-Pearson intervals on inclusive counts',holm='one family of four two-sided tests, Holm .05; minimum p=2/257=.007782, first threshold=.0125',verdict='all four published constants inside intervals means REPLICATED; otherwise NOT REPLICATED; not equivalence or typicality',v5='No per-packet tolerance supplied; cohort containment only where adopted card accessible',limitations='fresh plants, published Eye profile already known, no Eye held-out, shared historical generator source and structure detector',pins_sha256=pin(D/'PINS.json')['sha256'],precheck_sha256=pin(D/'PRECHECK.json')['sha256'],pilot_sha256=pin(D/'PILOT.json')['sha256'])
 save('PROTOCOL.json',protocol);(D/'PROTOCOL.sha256').write_text(pin(D/'PROTOCOL.json')['sha256']+'\n');clock('freeze complete')
def verify_pins():
 assert pin(D/'PROTOCOL.json')['sha256']==(D/'PROTOCOL.sha256').read_text().strip();assert pin(D/'PINS.json')['sha256']==read(D/'PROTOCOL.json')['pins_sha256']
 for p in read(D/'PINS.json'):assert pin(p['path'])==p,p['path']
def main():
 clock('main before generation');verify_pins();p=read(D/'PROTOCOL.json');jobs=[dict(id='TB3',trial=t,m=16,level=3,c=.015673386,stage='fresh') for t in p['trials']];packets=node(jobs,'main_packets');assert len(packets)==256
 clock('main generated checkpoint');out=G/'main_scores.jsonl'
 with out.open('x') as f:
  for i,q in enumerate(packets):
   f.write(json.dumps(clean(score(q)),separators=(',',':'),allow_nan=False)+'\n')
   if (i+1)%32==0:clock('main scoring '+str(i+1))
 save('SEAL.json',dict(sealed_utc=dt.datetime.now(dt.timezone.utc).isoformat(),packets=pin(G/'main_packets.jsonl'),scores=pin(out),before_aggregation=True));clock('packets and scores sealed')
def restore_score(s):s['marginals']=[math.inf if v=='Infinity' else v for v in s['marginals']];return s
def aggregate():
 clock('aggregate start');verify_pins();seal=read(D/'SEAL.json');assert pin(seal['packets']['path'])==seal['packets'] and pin(seal['scores']['path'])==seal['scores'];ss=[restore_score(s) for s in rows(G/'main_scores.jsonl')]
 z=summary(ss);z['language']={k:summary([s for s in ss if s['language']==k]) for k in ['en','fi']};books=sorted({str(s['book']['id']) for s in ss});z['book_omissions']={b:summary([s for s in ss if str(s['book']['id'])!=b]) for b in books};z['book_counts']={b:sum(str(s['book']['id'])==b for s in ss) for b in books};save('RESULT.json',z);clock('aggregate complete')
def validation():
 clock('validation start');verify_pins();qs=rows(G/'main_packets.jsonl');ss=[restore_score(s) for s in rows(G/'main_scores.jsonl')];p=read(D/'PROTOCOL.json');checks=[]
 for i in p['main_validation_indices']:
  q=qs[i];s=ss[i];assert V.decode(q)==q['pt'];v=V.measure(q,OPEN)
  for k,x in v.items():
   if x is not None:assert abs(x-s[k])<1e-9,(i,k,x,s[k])
  h,o=counts(q['S']);c,w=REF.pool(REF.count_packet(q['S']));a=marginal(h,o);b=REF.stats(c,w)
  for x,y in zip(a,b):assert x==y or (x is not None and y is not None and abs(x-y)<1e-12)
  assert abs(d66(h,o)-REF.deviance(c,w))<1e-9;assert h==s['lag_counts'] and o==s['opportunities'];checks.append(q['trial'])
 replay=node([job(qs[i]) for i in p['replay_indices']],'validation_replay');assert replay==[qs[i] for i in p['replay_indices']];assert summary(ss)=={k:v for k,v in read(D/'RESULT.json').items() if k not in ('language','book_omissions','book_counts')};verify_pins();save('VALIDATION.json',dict(status='PASS',independent_scatter_decode_and_scalar_recount=checks,independent_64_lag_and_marginals=32,seed_replay=8,integer_conservation_all=256,pre_draw_pins='PASS',final_table_reproduced=True,limitations='Independent statistic and scatter decode, shared historical generator/source/detector'));clock('validation complete')
if __name__=='__main__':globals()[sys.argv[1]]()
