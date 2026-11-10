"""Preproduction full-key, finite-set, fitted-table and legacy puzzle checks."""
from sp1265_fit import *
from sp1265_solver import *
from sp1265_jobs import batch
def launch(tag,p):
 r=batch([(tag,p)])[tag];return read(ROOT/r["output"]["path"]),r

def tiny(i,n,s):
 a=2;rng=random.Random(1265000002000+i);key=model.wide_key(1265000002100+i,s,n,a);text=[[rng.randrange(a) for _ in range(12+i)] for _ in range(2)];p=dict(n=n,a=a,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,a),fixed_q=key['q'],fixed_actions={'0':key['T'][0]},cap=90,copies=[],support=s,fold_words=True)
 fitted,soft=relax(dict(p,method="width_project"),30,seed=1265,max_iterations=240);np.save(G/"outputs"/f"tiny{i}.fitted.npy",fitted);write(G/"outputs"/f"tiny{i}.soft.json",soft);assert soft["iterations"]>0
 domains=[];converted=[]
 for j in range(a):
  d=[list(v) for v in itertools.permutations(range(n)) if model.wide_local(list(v),j,model.banks(n,a),s)]
  # Fit unknown tables first; complete exhaustive conversion uses these scores.
  prob=fitted[j];got,meta=candidates(prob,j,model.banks(n,a),limit=None,exhaustive=True,support=s);assert {tuple(v)for v in d}=={tuple(z['row'])for z in got},'TINY_ASSIGNMENT_DOMAIN'
  assert abs(got[0]['score']-max(np.log(np.maximum(prob[np.arange(n),v],1e-250)).sum() for v in d))<1e-9,'TINY_ASSIGNMENT_SCORE';domains.append(d);converted.append([z['row']for z in got])
 brute={tuple(tuple(v)for v in T)for T in itertools.product(*domains)if model.physical(text,T,key['q'],n,a)==p['ciphertext']};cert={tuple(tuple(v)for v in T)for T in itertools.product(*converted)if replay(p,T)};assert brute==cert and brute,'TINY_CONVERTER_SOLUTION_SET'
 out=MatrixWords(dict(p,enumerate_all=True),G/'outputs'/f'tiny{i}.json').run();sat={tuple(tuple(v)for v in k['T'])for k in out['keys']};assert out['complete'] and sat==brute,'TINY_SAT_EXACT_SET'
 return dict(n=n,support=s,domain=len(domains[1]),brute=len(brute),converter=len(cert),SAT=len(sat),exact_sets_equal=True,fitted_iterations=soft['iterations'],width_max_error=soft['width_max_error'],row_error=soft['row_error'],column_error=soft['column_error'])

def main():
 from sp1265_jobs import batch
 from sp1265_campaign import ensure_freeze
 clock('stage2_checks_begin');ensure_freeze();checks=[]
 try:
  packets=[]
  for i in range(10):
   width=[4,5,6,8,12][i%5];p,answer=plant('EN' if i<5 else 'FI',1265000001000+i,width,30,supplied=True);write(G/'answers'/f'roundtrip{i}.json',answer);packets.append((f'roundtrip{i}',p))
  done=batch(packets)
  for tag,p in packets:
   r=done[tag];out=read(ROOT/r['output']['path']);assert out['status']=='SAT' and out['keys'] and r['seconds']<=p['cap'],'FULLSIZE_KNOWN_KEY';model.verify(p,out['keys'][0]);checks.append(r)
  dump('ROUNDTRIPS1265',dict(status='PASS',count=10,characters=10270,rows=checks,scope='Known-key orientation and exact replay controls; unknown-table fitting is separately checked below.'))
  clock('stage2_injected_faults');p,answer=plant('EN',1265000001010,8,30,supplied=True);bad=[z[:]for z in p['ciphertext']];bad[0][0]=next(v for v in range(83) if v not in (bad[0][0],bad[0][1]));post=[];rs=model.banks()
  for text in p['crib']:
   deck=[answer['q'].index(v)for v in range(83)];row=[]
   for x in text:
    deck=deck[1:]+deck[:1]
    for u,v in model.canonical_tape(answer['T'][x]):deck[u],deck[v]=deck[v],deck[u]
    row.append(deck[rs[x]])
   post.append(row)
  faults=[]
  for tag,ct in [('reset_fault',bad),('timing_fault',post)]:
   out,r=launch(tag,dict(p,ciphertext=ct));assert out['status']=='UNSAT' and not out['keys'],'FAULT_NOT_REJECTED';faults.append(r)
  dump('FAULTS1265',dict(status='PASS',count=2,rows=faults))
  clock('stage2_fitted_exact_sets');finite=[]
  for i,(n,width) in enumerate(((4,2),(7,6),(8,8))):
   finite.append(tiny(i,n,width));dump('EXHAUSTIVE1265',dict(status='PASS' if len(finite)==3 else 'RUNNING',rows=finite))
  fitted=[]
  for width in (6,8,12):
   clock('stage2_fitted_s'+str(width));n=14;a=2;seed=1265000003000+width;rng=random.Random(seed);key=model.wide_key(seed,width,n,a);text=[[rng.randrange(a)for _ in range(114)]for _ in range(9)];p=dict(n=n,a=a,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,a),fixed_q=key['q'],fixed_actions={'0':key['T'][0]},cap=600,support=width,copies=[],fold_words=True,method='width_project')
   write(G/'answers'/('fitted_s'+str(width)+'.json'),dict(key,plaintext=text));out,r=launch('fitted_s'+str(width),p);op=ROOT/r['output']['path'];dump('SEAL_FITTED_s'+str(width),dict(utc=utc(),output=pin(op),marginals=pin(Path(str(op)+'.marginals.npy'))));from sp1265_campaign import queried,accuracy
   probs=np.load(str(op)+'.marginals.npy');score=accuracy(probs,key,queried(p,key));rd=read(str(op)+'.round.json');selected=sum(len(set(meta['pool'])&{i for i,v in enumerate(key['T'][meta['letter']]) if i!=v})for meta in rd['letters']);dump('ANATOMY_FITTED_s'+str(width),dict(utc=utc(),status=out['status'],certified=bool(out['keys']),accuracy=score,support_selected=selected,support_total=width*(a-1),rounding_stage=out.get('rounding',{}).get('stage'),soft=out.get('soft'),call=r));assert out['status']=='SAT' and out['keys'] and r['seconds']<=p['cap'],'FITTED_TABLE_END_TO_END_s'+str(width);model.verify(p,out['keys'][0]);assert out.get('soft',{}).get('iterations',0)>0,'NO_FITTED_TABLES';fitted.append(dict(support=width,exact_original=out['keys'][0]['T']==key['T'],soft_iterations=out['soft']['iterations'],width_max_error=out['soft']['width_max_error'],stage=out['rounding']['stage'],call=r));dump('FITTED1265',dict(status='PASS' if len(fitted)==3 else 'RUNNING',rows=fitted))
  clock('stage2_old_s5');src=ROOT/'generated/wf1261/inputs/width5_plant0_EN.json';p=read(src);p.update(method='width_project',cap=600);out,r=launch('legacy1261_s5_EN',p);assert out['status']=='SAT' and out['keys'] and r['seconds']<=p['cap'],'PUSHED_s5_FITTED_RECOVERY';model.verify(p,out['keys'][0]);dump('LEGACY1265',dict(check_status='PASS',call=r,fixture=pin(src),no_historical_answer_read=True))
  dump('CONTROLS1265',dict(status='PASS',known_roundtrips=10,characters=10270,finite_fitted_sets=3,small_fitted_s6_s8_s12=3,old_s5_certified=1,rejected_faults=2,elapsed=clock('stage2_checks_complete')));checkpoint('Stage2 all width-aware fitted and exact correctness checks pass')
 except Exception as e:
  dump('STOP1265',dict(status='CORRECTNESS_FAILURE',utc=utc(),error=repr(e),known_checks=len(checks),elapsed=clock('stage2_check_failed',True)));checkpoint('Stop at failed width-aware qualification check');raise
if __name__=='__main__':main()
