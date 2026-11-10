"""Preproduction full-key, finite-set, fitted-table and legacy puzzle checks."""
from wd1259_solver import *

def tiny(i,n,s):
 a=2;rng=random.Random(1259000002000+i);key=model.wide_key(1259000002100+i,s,n,a);text=[[rng.randrange(a) for _ in range(12+i)] for _ in range(2)];p=dict(n=n,a=a,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,a),fixed_q=key['q'],fixed_actions={'0':key['T'][0]},cap=90,copies=[],support=s,fold_words=True)
 domains=[];converted=[]
 for j in range(a):
  raw=np.random.default_rng(1259000002200+i*10+j).uniform(.001,1,(n,n));prob=raw/raw.sum(axis=1,keepdims=True)
  d=[list(v) for v in itertools.permutations(range(n)) if model.wide_local(list(v),j,model.banks(n,a),s)];got,meta=candidates(prob,j,model.banks(n,a),limit=None,exhaustive=True,support=s);assert {tuple(v)for v in d}=={tuple(z['row'])for z in got},'TINY_ASSIGNMENT_DOMAIN'
  assert abs(got[0]['score']-max(np.log(prob[np.arange(n),v]).sum() for v in d))<1e-9,'TINY_ASSIGNMENT_SCORE';domains.append(d);converted.append([z['row']for z in got])
 brute={tuple(tuple(v)for v in T)for T in itertools.product(*domains)if model.physical(text,T,key['q'],n,a)==p['ciphertext']};cert={tuple(tuple(v)for v in T)for T in itertools.product(*converted)if replay(p,T)};assert brute==cert and brute,'TINY_CONVERTER_SOLUTION_SET'
 out=MatrixWords(dict(p,enumerate_all=True),G/'outputs'/f'tiny{i}.json').run();sat={tuple(tuple(v)for v in k['T'])for k in out['keys']};assert out['complete'] and sat==brute,'TINY_SAT_EXACT_SET'
 return dict(n=n,support=s,domain=len(domains[1]),brute=len(brute),converter=len(cert),SAT=len(sat),exact_sets_equal=True)

def main():
 clock('stage1_begin');checks=[]
 try:
  for i in range(10):
   s=[4,8,16,24,32][i%5];p,a=plant('EN' if i<5 else 'FI',1259000001000+i,s,30,supplied=True);write(G/'answers'/f'roundtrip{i}.json',a);out,r=launch(f'roundtrip{i}',p);assert out['status']=='SAT' and out['keys'],'FULLSIZE_KNOWN_KEY';model.verify(p,out['keys'][0]);checks.append(dict(kind='known',support=s,**r));dump('CHECKPOINT_CONTROLS1259',dict(rows=checks))
  faults=[]
  p,a=plant('EN',1259000001010,8,30,supplied=True);bad=[z[:]for z in p['ciphertext']];bad[0][0]=next(v for v in range(83)if v not in (bad[0][0],bad[0][1]));post=[];rs=model.banks()
  for text in p['crib']:
   deck=[a['q'].index(v)for v in range(83)];row=[]
   for x in text:
    deck=deck[1:]+deck[:1]
    for u,v in model.canonical_tape(a['T'][x]):deck[u],deck[v]=deck[v],deck[u]
    row.append(deck[rs[x]])
   post.append(row)
  for tag,ct in [('reset_fault',bad),('timing_fault',post)]:
   out,r=launch(tag,dict(p,ciphertext=ct));assert out['status']=='UNSAT' and not out['keys'],'FAULT_NOT_REJECTED';faults.append(r)
  dump('ROUNDTRIPS1259',dict(status='PASS',count=10,characters=10270,rows=checks));dump('FAULTS1259',dict(status='PASS',count=2,rows=faults))
  clock('stage1_finite');finite=[tiny(i,n,s)for i,(n,s)in enumerate([(4,2),(5,3),(6,4)])];dump('EXHAUSTIVE1259',dict(status='PASS',rows=finite))
  fitted=[]
  for s in (4,8):
   clock('stage1_fitted_s'+str(s));n=12;a=3;seed=1259000003000+s;rng=random.Random(seed);key=model.wide_key(seed,s,n,a);text=[[rng.randrange(a)for _ in range(114)]for _ in range(9)];p=dict(n=n,a=a,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,a),fixed_q=key['q'],fixed_actions={'0':key['T'][0]},cap=180,support=s,copies=[],fold_words=True);out,r=launch('fitted_s'+str(s),p);assert out['status']=='SAT' and out['keys'],'FITTED_TABLE_END_TO_END';model.verify(p,out['keys'][0]);assert out.get('soft',{}).get('iterations',0)>0,'NO_FITTED_TABLES';fitted.append(dict(support=s,exact_original=out['keys'][0]['T']==key['T'],soft_iterations=out['soft']['iterations'],stage=out['rounding']['stage'],**r));dump('FITTED1259',dict(status='PASS' if len(fitted)==2 else 'RUNNING',rows=fitted))
  clock('stage1_legacy');c=read(ROOT/'results/tcround_1256_20261110/INPUTS_pilot26.json')['cases'][0];src=Path('/Users/vycdev/code/NoitaEyePuzzle')/c['input']['path'];b=src.read_bytes();assert sha(b)==c['input']['sha256'];p=json.loads(b);p.update(support=4,legacy=True);out,r=launch('legacy1256_pilot26_EN',p);assert out['status']=='SAT' and out['keys'],'LEGACY_FITTED_RECOVERY';model.verify(p,out['keys'][0]);dump('LEGACY1259',dict(**r,check_status='PASS',fixture=c['input'],source_clone=str(src),no_historical_answer_read=True))
  dump('CONTROLS1259',dict(status='PASS',known_roundtrips=10,characters=10270,rejected_faults=2,finite_sets=3,fitted_s4_s8=2,legacy_pilot=1,elapsed=clock('stage1_complete')));checkpoint('Stage1 generalized law converter and fitted-table correctness checks pass')
 except Exception as e:
  dump('STOP1259',dict(status='CORRECTNESS_FAILURE',utc=utc(),error=repr(e),checks_completed=checks,elapsed=clock('stage1_failed',True)));checkpoint('Stop at failed Stage1 correctness check');raise
if __name__=='__main__':main()
