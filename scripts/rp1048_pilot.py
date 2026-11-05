from rp1048_common import *
import numpy as np
def table(a,model):return np.memmap(G/f'tables/{model}_A{a}.logs',dtype='float64',mode='r',shape=(a**(4 if model=='CL'else 2),65))
def score(ct,a,model):return table(a,model)@np.array(stats(ct)['post_open']['hist'],dtype=float)
def generate():
 clock('stage2_generation_start');assert read(R/'CONTROLS1048.json')['status']=='PASS'
 spec=read(R/'STAT_SPEC1048.json');write(R/'PILOT_PROTOCOL1048.json',dict(status='FROZEN_BEFORE_NEW_PLANTS',fresh=dict(A27_CL=8,A30_CL=4,A27_A4=4,A30_A4=4),historical=dict(A27_CL=6,A30_CL=4),pass_rule='CL alphabet passes top5percent retention in>=75percent of ALL its fresh+historical plants, otherwise top20percent retention in ALL. Fresh and historical also reported separately. A4 reported separately under same fraction rule. No tuning.',seeds='source1048200000+1000*A+i; key1048201000+1000*A+i+100*model_index;source rejection increments by1000',source_law=pin(ROOT/'scripts/hy1019_sourceplant.py'),books=read(R/'RESERVATIONS1048.json')['selected'],owner_gate_credit=0,procedural_separation='Generator and grader share filesystem; scorer receives ciphertext only; answers separate and opened after all score vectors sealed. Historical texts already exposed.',historical_policy='Only ciphertext supplied to scorer; no old cribs, sourcewindows,truth IDs or names supplied.1041FIbooks are used only through explicitly requested exposed ciphertexts/answers, never as source prose.'))
 ctx=source_context();inputs=[];answers=[]
 for a in [27,30]:
  books=[b['book']for b in read(R/'RESERVATIONS1048.json')['selected']if b['A']==a and b['role']=='pilot']
  for mi,model in enumerate(['CL','A4']):
   for i in range((8 if a==27 else 4)if model=='CL'else 4):
    seed=1048200000+1000*a+i
    for retry in range(50):
     try:src=ctx['packet']('A'+str(a),books[i%len(books)],seed+1000*retry);break
     except AssertionError as e:
      if str(e).find('CONDITIONED_PREFIX_ABSENT')<0:raise
    else:raise RuntimeError('SOURCE_CONSTRUCTION_EXHAUSTED')
    assert ctx['provenance'](src)==1027
    rng=random.Random(1048201000+1000*a+i+100*mi);w=[rng.randrange(a)for _ in range(4 if model=='CL'else 2)]+([]if model=='CL'else[0,0]);q=list(range(83));rng.shuffle(q)
    ct=encrypt(src['plaintext'],w,q,a,model);name=f'fresh_{model}_A{a}_{i}';ip=G/f'inputs/{name}.json';ap=G/f'answers/{name}.json'
    write(ip,dict(ct=ct,A=a,model=model));write(ap,dict(w=w,q=q,text=src['plaintext'],source=src,source_retry=retry))
    inputs.append(dict(name=name,A=a,model=model,cohort='fresh',input=pin(ip),answer=pin(ap)));answers.append(pin(ap))
 for c in read(ROOT/'results/cl_short_1035_20261104/LADDER_PROTOCOL1035.json')['calls']:
  if c['cell']!='eye_shape':continue
  assert sha(locate(c['packet']['path']))==c['packet']['sha256']
  p=read(locate(c['packet']['path']));name='historical1035_'+str(c['plant']);ip=G/f'inputs/{name}.json';write(ip,dict(ct=p['ct'],A=27,model='CL'))
  inputs.append(dict(name=name,A=27,model='CL',cohort='historical1035',input=pin(ip),answer=pin(locate(c['answer'])),original_packet=pin(locate(c['packet']['path']))))
 for i,c in enumerate(c for c in read(ROOT/'results/finnish_cl_1041_20261105/GATE_INPUT_SEAL1041.json')['calls']if c['kind']=='positive'):
  assert sha(locate(c['packet']['path']))==c['packet']['sha256'];assert sha(locate(c['answer']['path']))==c['answer']['sha256']
  p=read(locate(c['packet']['path']));name='historical1041_'+str(i);ip=G/f'inputs/{name}.json';write(ip,dict(ct=p['ct'],A=30,model='CL'))
  inputs.append(dict(name=name,A=30,model='CL',cohort='historical1041',input=pin(ip),answer=pin(locate(c['answer']['path'])),original_packet=pin(locate(c['packet']['path']))))
 write(R/'PILOT_INPUT_SEAL1048.json',dict(inputs=inputs,before_scoring=True,answers_opened_for_scoring=False))
 clock('stage2_generation_complete')
def rankall():
 clock('stage2_scoring_start');rows=[]
 for row in read(R/'PILOT_INPUT_SEAL1048.json')['inputs']:
  p=read(row['input']['path']);s=score(p['ct'],p['A'],p['model']);path=G/f'scores/{row["name"]}.npy';np.save(path,s);rows.append(dict(name=row['name'],score=pin(path),statistic=stats(p['ct'])))
 write(R/'PILOT_SCORE_SEAL1048.json',dict(status='ALL_SCORES_SEALED_BEFORE_ANSWER_READ',scores=rows,inputs=pin(R/'PILOT_INPUT_SEAL1048.json')))
 clock('stage2_scoring_sealed')
def grade():
 clock('stage2_grading_start');rows=[]
 for row in read(R/'PILOT_INPUT_SEAL1048.json')['inputs']:
  answer=read(row['answer']['path']);w=answer['w'];a=row['A'];s=np.load(G/f'scores/{row["name"]}.npy');ident=0
  for v in w[:4 if row['model']=='CL'else 2]:ident=ident*a+v
  rank=int(np.count_nonzero(s>=s[ident]-1e-10));order=np.lexsort((np.arange(len(s)),-s));ordinal=int(np.flatnonzero(order==ident)[0])+1
  rows.append(dict(name=row['name'],A=a,model=row['model'],cohort=row['cohort'],true_id=ident,true_keyword=w,rank=rank,ordinal_rank=ordinal,domain=len(s),percentile=rank/len(s),bits_saved=math.log2(len(s)/rank),in_top5=rank<=math.ceil(.05*len(s)),in_top20=rank<=math.ceil(.2*len(s))))
 verdicts=[]
 for a in [27,30]:
  for model in ['CL','A4']:
   rr=[r for r in rows if r['A']==a and r['model']==model];n=len(rr);n5=sum(r['in_top5']for r in rr);n20=sum(r['in_top20']for r in rr);k=.05 if n5>=math.ceil(.75*n)else .2
   passed=n5>=math.ceil(.75*n)or n20==n
   verdicts.append(dict(A=a,model=model,plants=n,in_top5=n5,in_top20=n20,status='PASS'if passed else'ROOTPRIOR_WEAK',chosen_k=k,mean_bits_saved=float(np.mean([r['bits_saved']for r in rr])),median_bits_saved=float(np.median([r['bits_saved']for r in rr])),fresh=dict(plants=sum(r['cohort']=='fresh'for r in rr),top5=sum(r['in_top5']for r in rr if r['cohort']=='fresh'),top20=sum(r['in_top20']for r in rr if r['cohort']=='fresh'))))
 power_label='ROOTPRIOR_WEAK'if not any(v['model']=='CL'and v['status']=='PASS'for v in verdicts)else'CL_POWER_PASS'
 write(R/'PILOT_RANKS1048.json',dict(status='COMPLETE',power_label=power_label,rows=rows,verdicts=verdicts,stage4_admitted=any(v['A']==27 and v['model']=='CL'and v['status']=='PASS'for v in verdicts)))
 # Exposed historical root sets are opened only now, after all vectors were sealed.
 rootpath=locate(ROOT/'results/cl_short_1035_20261104/generated/TRUE_ROOTS_TARGET_FULL1035.json');expected=next(p for p in read(R/'ROOTSET_PINS1048.json')['files']if p['path'].endswith('TRUE_ROOTS_TARGET_FULL1035.json'));assert sha(rootpath)==expected['sha256'];old=read(rootpath);fractions=[]
 chosen=next(v['chosen_k']for v in verdicts if v['A']==27 and v['model']=='CL')
 for check in old['checks']:
  name='historical1035_'+str(check['plant']);s=np.load(G/f'scores/{name}.npy');order=np.lexsort((np.arange(len(s)),-s));rank=np.empty(len(s),dtype=int);rank[order]=np.arange(len(s));roots=np.array(check['call']['summary']['survivor_ids'],dtype=int)
  fractions.append(dict(plant=check['plant'],before=len(roots),cuts=[dict(fraction=f,after=int(sum(rank[roots]<math.ceil(f*len(s)))),fraction_retained=float(np.mean(rank[roots]<math.ceil(f*len(s)))))for f in [.01,.05,.2]],chosen_k=chosen,true_root_rank=next(r['rank']for r in rows if r['name']==name)))
 write(R/'PILOT_ROOT_FRACTIONS1048.json',dict(status='COMPLETE',rows=fractions,root_sets=pin(locate(ROOT/'results/cl_short_1035_20261104/generated/TRUE_ROOTS_TARGET_FULL1035.json'))))
 clock('stage2_complete')
if __name__=='__main__':globals()[sys.argv[1]]()
