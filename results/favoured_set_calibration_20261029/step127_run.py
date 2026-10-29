import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
import sys,json,hashlib,datetime,time,collections,statistics,importlib.util
from pathlib import Path
import numpy as np
from scipy.stats import beta
sys.dont_write_bytecode=True
R=Path('results/favoured_set_calibration_20261029'); G=R/'generated'; OLD=Path('results/favoured_set_preflight_20261029'); L=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results')
START=datetime.datetime.fromisoformat('2026-10-29T14:12:48+00:00'); MASK=[24,24,24,5,9,5,20,20,20]; GROUP=[[0,1,2],[3,4],[5],[6,7,8]]
def clock(stage):
 t=datetime.datetime.now(datetime.timezone.utc); elapsed=(t-START).total_seconds(); assert elapsed<9600, 'research cutoff; reserve delivery'; z={'stage':stage,'utc':t.isoformat(),'awake_seconds':elapsed}; print(json.dumps(z),flush=True)
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
def dump(name,x): (R/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):
 with open(p) as f:
  for l in f: yield json.loads(l)
def calc(x,seed):
 h=np.array([np.bincount(b[s:],minlength=83) for b,s in zip(x['S'],MASK)]); assert h.shape==(9,83) and h.sum()==876
 def sel(c):return sorted(range(83),key=lambda a:(-int(c[a]),a))[:41]
 allsel=sel(h.sum(axis=0)); sels=[];hold=[]
 for g in GROUP:
  test=h[g].sum(axis=0);sels.append(sel(h.sum(axis=0)-test));hold.append(test)
 counts=np.array(hold); hits=sum(int(counts[i,sels[i]].sum()) for i in range(4)); rng=np.random.default_rng(seed); ix=np.argpartition(rng.random((1999,4,83)),40,axis=2)[:,:,:41]; sims=np.take_along_axis(np.broadcast_to(counts,(1999,4,83)),ix,axis=2).sum(axis=(1,2)); p=(1+int((sims>=hits).sum()))/2000
 return {'trial':x['trial'],'language':x['language'],'book':x['book'],'all':allsel,'folds':sels,'heldout_hits':hits,'denominator':876,'advantage':hits/876-41/83,'p':p}
def literal(x,seed):
 b=[v[s:] for v,s in zip(x['S'],MASK)]
 def rank(indices):
  c=collections.Counter(v for i in indices for v in b[i]);return sorted(range(83),key=lambda a:(-c[a],a))[:41]
 allsel=rank(range(9)); sels=[rank([i for i in range(9) if i not in g]) for g in GROUP]; counts=[[sum(v==a for i in g for v in b[i]) for a in range(83)] for g in GROUP]; hits=sum(sum(counts[j][a] for a in sels[j]) for j in range(4))
 rng=np.random.default_rng(seed); u=rng.random((1999,4,83));ix=np.argpartition(u,40,axis=2)[:,:,:41]; count=0
 for draw in ix:
  count+=sum(counts[j][int(a)] for j in range(4) for a in draw[j])>=hits
 return allsel,sels,hits,(1+count)/2000

def precheck():
 clock('precheck_before'); est=list(rows(OLD/'generated/confirm_estimates.jsonl')); assert digest(OLD/'generated/confirm_estimates.jsonl')==json.loads((OLD/'CONFIRM_SEAL.json').read_text())['sha256']
 u=[x for x in est if x['cohort']=='step98-uniform']; tc=[x for x in est if x['cohort']=='TC-m16-L3']; inds=[10,20,34,66,80,104,110,115,118,156,158,239,240,247,0,1,2,3,4,5,6,7,8,9]; assert sum(u[i]['p']<=.01 for i in inds)==14
 rawu=list(rows(L/'finite_m_redteam_20261029/generated/main_m16.jsonl')); rawtc=[x for x in rows(L/'two_class_deck_20261029/generated/confirm_packets.jsonl') if x['id']=='TC-m16-L3']; cases=[(rawu[i],u[i],114020000+i) for i in inds]+[(rawtc[i],tc[i],114010000+i) for i in range(8)]
 tied=untied=0; books=collections.Counter(); same=0
 for x,e,seed in cases:
  a,s,h,p=literal(x,seed); assert a==e['all'] and s==e['folds'] and h==e['heldout_hits'] and p==e['p'] and h/876-41/83==e['advantage']; assert sum(len(z[m:]) for z,m in zip(x['S'],MASK))==876
  b=[v[m:] for v,m in zip(x['S'],MASK)]
  for j,g in enumerate(GROUP):
   c=collections.Counter(v for i in range(9) if i not in g for v in b[i]); perm=list(reversed(range(83))); cr={perm[k]:c[k] for k in range(83)}; rank=sorted(range(83),key=lambda k:(-cr[k],k))[:41]; values=sorted((c[k] for k in range(83)),reverse=True)
   if values[40]==values[41]: tied+=1
   else: untied+=1; assert set(rank)=={perm[k] for k in s[j]}
  pt=x.get('plaintext',x.get('pt')); assert pt is not None; same+=sum(pt[i][0]==pt[j][0] for i in range(9) for j in range(i+1,9)); books[str(x['book'] if isinstance(x['book'],int) else x['book']['id'])]+=1
 assert sorted(range(83),key=lambda x:(0,x))[:41]==list(range(41))
 dump('PRECHECK.json',{'pass':True,'n':len(cases),'fixed_uniform_indices':inds,'tc_indices':list(range(8)),'uniform_flagged':14,'tied_fold_boundaries':tied,'untied_fold_boundaries':untied,'untied_renaming_equivariant':True,'tied_rule':'ascending numerical labels; no general equivariance assertion','identity_zero_counts_select':list(range(41)),'shared_first_plaintext_character_pair_count':same,'book_counts':dict(books),'note':'post-result diagnostic selection; p random variates exactly replayed, independently summed'});clock('precheck_after')
def uniform(stage):
 clock(stage+'_generation_before'); spec=importlib.util.spec_from_file_location('u',R/'step127_uniform.py');u=importlib.util.module_from_spec(spec);spec.loader.exec_module(u); books=u.load_books(); ids=json.loads((R/'PROTOCOL.json').read_text())['ids'][stage]; path=G/(stage+'_uniform.jsonl')
 with path.open('x') as f:
  for trial in ids:
   x=u.packet(stage,trial,'m16',books); f.write(json.dumps(x,separators=(',',':'))+'\n')
 clock(stage+'_generation_after')
def estimate(stage,kind):
 clock(stage+'_'+kind+'_estimate_before'); src=G/(stage+'_'+kind+'.jsonl'); dest=G/(stage+'_'+kind+'_estimates.jsonl'); seedbase={'calibration':127500000,'pilot':127600000,'validation':127700000}[stage]+(10000 if kind=='tc' else 0)
 with dest.open('x') as f:
  for i,x in enumerate(rows(src)):
   clean={k:x[k] for k in ('S','trial','language','book')}; y=calc(clean,seedbase+i);f.write(json.dumps(y,separators=(',',':'))+'\n')
 dump(stage.upper()+'_'+kind.upper()+'_SEAL.json',{'file':str(dest),'sha256':digest(dest),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});clock(stage+'_'+kind+'_estimate_after')
def calibration():
 estimate('calibration','uniform'); e=list(rows(G/'calibration_uniform_estimates.jsonl')); vals=sorted(x['advantage'] for x in e); assert len(vals)==256; tau=vals[254];dump('CALIBRATION.json',{'n':256,'order_one_based':255,'tau':tau,'strict':True,'nominal_flags':sum(x['p']<=.01 for x in e),'min':vals[0],'q25':vals[63],'median':statistics.median(vals),'q75':vals[191],'max':vals[-1],'sorted_values_sha256':hashlib.sha256(json.dumps(vals,separators=(',',':')).encode()).hexdigest(),'seal':digest(G/'calibration_uniform_estimates.jsonl')})
def interval(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def summarize(es,over=None):
 tau=json.loads((R/'CALIBRATION.json').read_text())['tau']; n=len(es); a=sum(e['advantage']>tau for e in es);b=sum(e['p']<=.01 for e in es)
 return {'n':n,'calibrated':a,'calibrated_cp95':interval(a,n),'nominal':b,'nominal_cp95':interval(b,n),'both':sum(e['advantage']>tau and e['p']<=.01 for e in es),'mean_T':statistics.mean(e['advantage'] for e in es),'mean_overlap':statistics.mean(over) if over else None,'median_overlap':statistics.median(over) if over else None}
def evaluate(stage):
 clock(stage+'_evaluate_before'); out={}; truth=[]; ovs=[]
 for kind in ['uniform','tc']:
  p=G/(stage+'_'+kind+'_estimates.jsonl');assert digest(p)==json.loads((R/(stage.upper()+'_'+kind.upper()+'_SEAL.json')).read_text())['sha256']; es=list(rows(p)); packets=list(rows(G/(stage+'_'+kind+'.jsonl'))); assert len(es)==len(packets)
  overlap=[]
  if kind=='tc':
   for e,x in zip(es,packets):
    assert e['trial']==x['trial']; F=set(x['key']['favorites']); assert len(F)==41; overlap.append(len(F.intersection(e['all'])));truth.append(F)
   ovs=overlap
  def subset(ii):return summarize([es[i] for i in ii],[overlap[i] for i in ii] if overlap else None)
  out[kind]=subset(list(range(len(es))));out[kind]['language']={l:subset([i for i,e in enumerate(es) if e['language']==l]) for l in ['en','fi']}; books=sorted({str(e['book'] if isinstance(e['book'],int) else e['book']['id']) for e in es});out[kind]['book_omissions']={b:subset([i for i,e in enumerate(es) if str(e['book'] if isinstance(e['book'],int) else e['book']['id'])!=b]) for b in books}
 if stage=='pilot':
  rng=np.random.default_rng(127899999); total=sum(ovs); c=0
  for j in range(9999):c+=sum(len(set(rng.choice(83,41,replace=False)) & f) for f in truth)>=total
  out['paired_random_p']=(1+c)/10000;out['pass']=out['uniform']['calibrated']<=2 and out['tc']['calibrated']>=8 and statistics.mean(ovs)>=24 and out['paired_random_p']<.01;out['reading']='PASS' if out['pass'] else 'STOP TOO WEAK'
 else:
  out['reading']='CALIBRATED AND ESTIMABLE' if out['uniform']['calibrated']<=8 and out['tc']['calibrated']>=64 and statistics.median(ovs)>=27 else 'NOT ESTABLISHED'
 dump(stage.upper()+'.json',out);clock(stage+'_evaluate_after');print(json.dumps({'reading':out['reading'],'uniform':out['uniform']['calibrated'],'tc':out['tc']['calibrated'],'overlap_mean':statistics.mean(ovs)},flush=True))
def audit():
 clock('audit_before'); cases=[]
 for kind in ('uniform','tc'):
  es=list(rows(G/('validation_'+kind+'_estimates.jsonl')));pack=list(rows(G/('validation_'+kind+'.jsonl')))
  for i in range(16):
   a,s,h,p=literal(pack[i],127700000+(10000 if kind=='tc' else 0)+i);e=es[i];assert (a,s,h,p)==(e['all'],e['folds'],e['heldout_hits'],e['p']);cases.append([kind,e['trial']])
 dump('RECOUNT.json',{'n':32,'all_match':True,'cases':cases});clock('audit_after')
if __name__=='__main__':
 action=sys.argv[1]; {'precheck':precheck,'calibration':calibration,'audit':audit}.get(action,lambda: (uniform(sys.argv[2]) if action=='uniform' else estimate(sys.argv[2],sys.argv[3]) if action=='estimate' else evaluate(sys.argv[2])))()
