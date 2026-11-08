"""Reduced complete key sets, exact physical positives and six negative controls."""
from bm1203_models import *
from bm1203_engine import *
from bm1203_selector import prepare
def audit(cfg):
 rows=[];keysets=[]
 for z in range(12):
  rng=random.Random(1203104000+z);n=3+z%3 if z<6 else 51
  pt=[[rng.choice([0,26])for _ in range(n)]for b in range(2)]
  reduced=cfg|dict(periods=[13],ranks=[0],multipliers=[1,82],powers=[1],shifts=[0,28],body_offsets=[[0]]*9)
  k,sig=draw(1203105000+z,reduced);k.update(period=13,rank=0,multiplier=1,power=1,shift=0,offsets=[0]*9)
  # Restrict the finite control's unused group values to zero; enumerate every
  # active predecessor group. Naming is supplied, plaintext never supplied.
  groups=sorted(set(cfg['groups'][a]for a in [0,26]));vals={g:rng.randrange(cfg['r'])for g in groups};k['tau']=[vals.get(g,0)for g in cfg['groups']]
  ct=encode(reduced,k,sig,pt);inv={g:x for x,g in enumerate(sig)};solutions=[]
  for u,c in [(1,0),(82,28)]:
   for values in itertools.product(range(cfg['r']),repeat=len(groups)):
    vals=dict(zip(groups,values));kk=k|dict(multiplier=u,shift=c,tau=[vals.get(g,0)for g in cfg['groups']]);out=[]
    for b,row in enumerate(ct):
     rr=[]
     for t,g in enumerate(row):
      base=t if t<49 else t-ALIGN[b]
      j=(base+(0 if inactive(cfg,t)else cfg['steps'][kk['tau'][rr[-1]]]))%13
      matches=[a for a in [0,26]if (chart(b)[rankperm(cfg['base_name'],j)[(u*(a+1)+c)%83]]if t>=49 else rankperm(cfg['base_name'],j)[(u*(a+1)+c)%83])==inv[g]]
      if len(matches)!=1:break
      rr.append(matches[0])
     else:out.append(rr);continue
     break
    if len(out)==len(ct):
     assert replay(reduced,kk,sig,out)==ct
     kind='identity'if out==pt else'reflection'if out==[[26-a for a in rr]for rr in pt]else'other_finite_trace'
     solutions.append(dict(mechanic=[u,c],group_values=list(values),plaintext=out,class_=kind))
  assert solutions
  assert all(q['class_']in('identity','reflection')for q in solutions),'Extra finite same-ciphertext naming class; drop design unless a proved selector extension exists'
  classes=collections.Counter(q['class_']for q in solutions)
  # Every finite key belongs to an explicitly retained class and carries its
  # independent exact re-encryption witness; do not erase extra collisions.
  rows.append(dict(case=z,cells=2*n,cross49=n>49,complete_key_count=len(solutions),candidate_keys=2*cfg['r']**len(groups),classes=dict(classes),all_classified_and_reencrypted=True))
  keysets.append(dict(case=z,solutions=solutions))
 p=G/f'outputs/symmetry_{cfg["name"]}.json';write(p,keysets)
 return dict(puzzles=12,complete_keys=sum(r['complete_key_count']for r in rows),classes=dict(sum((collections.Counter(r['classes'])for r in rows),collections.Counter())),rows=rows,keysets=pin(p),global_completeness_claim=False,reflection_proof='At power1, (-u)*(27-a)+(c+28u)=u*(a+1)+c mod83; reversed tau preserves clocks. A transform is admitted only if the fixed class equality constraints also hold. Other reduced collisions are recorded, not promoted to a global symmetry.')
def main():
 clock('stage2_start');admitted=read(R/'ADMISSION1203.json')['admitted'];ds={d['name']:d for d in designs()};rows=[]
 prepare()
 for name in admitted:
  began=time.monotonic();cfg=ds[name];p=G/f'inputs/selftest_{name}.txt';p.write_text(str(cfg['base_id'])+'\n');op=G/f'outputs/selftest_{name}.json'
  with (G/f'logs/selftest_{name}.log').open('w')as f:m=run([str(G/'bm1203_selftest'),str(p),str(op)],60,G/f'logs/selftest_{name}.resource.json',stdout=f)
  if m['reason']!='EXIT':
   rows.append(dict(name=name,status='DROPPED',reason='Complete-keyset oracle failure',resource=m));dump('CONTROLS1203',dict(rows=rows));continue
  finite=read(op);assert finite['status']=='PASS'
  rng=random.Random(1203106000+admitted.index(name));pt=[[rng.randrange(27)for _ in range(n)]for n in L];key,sig=draw(1203107000+admitted.index(name),cfg);ct=encode(cfg,key,sig,pt)
  spec=dict(config=cfg,ct=ct,supplied=key,tau=key['tau'],sigma=sig)
  o=call(spec,30,f'fullkey_{name}');g=grade(o,cfg,dict(key=key,sigma=sig,plaintext=pt,ciphertext=ct));assert g['correct']==1027
  mutations=[]
  for i,(b,t)in enumerate([(0,0),(0,1),(1,0),(2,7),(3,49),(8,112)]):
   broken=[r.copy()for r in ct];broken[b][t]=(broken[b][t]+1)%83
   q=call(spec|dict(ct=broken,crib=pt),10,f'mutant_{name}_{i}');assert q['status']=='UNSAT',(name,i,q)
   mutations.append(dict(body=b,cell=t,status=q['status'],caught=True,scope='Full key, plaintext and naming supplied: exact ciphertext corruption must be rejected at this clock/BOS/chart/reset position.'))
  symmetry=audit(cfg)
  rows.append(dict(name=name,status='PASS',finite_keysets=finite,fullkey=g,mutants=mutations,symmetry=symmetry,seconds=time.monotonic()-began,selector=pin(R/'SELECTOR1203.json')))
  dump('CONTROLS1203',dict(utc=utc(),rows=rows,passing=[r['name']for r in rows if r['status']=='PASS'],independent_enumerator='bm1203_selftest.cpp literal rank counter, all plaintexts, group tau tuples, shift0/1 and observed naming maps; exact native key-set equality, unused naming completions quotiented. No language in search.',Eye_bytes_opened=False));print('CONTROLS',name,rows[-1]['status'],rows[-1]['seconds'],flush=True)
 clock('stage2_complete')
if __name__=='__main__':main()
