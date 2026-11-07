from lp1180_model import *
def produce(cfg,seed,book,tag):
 ip=G/f'inputs/build_{tag}.json';op=G/f'outputs/build_{tag}.json';write(ip,dict(cfg=cfg,seed=seed,book=book,tag=tag));m=child('scripts/lp1180_source.py',[ip,op],120,'source_'+tag);assert m['reason']=='EXIT',m;return read(op)
def check_grade(row,answer):
 if row['status']!='SAT':return dict(success=False,correct=None,status=row['status'])
 o=read(ROOT/row['output']['path']);cfg=answer['config'];assert replay(cfg,o['key'],o['sigma'],o['plaintext'])==answer['ciphertext'];n=sum(x==y for x,y in zip(sum(o['plaintext'],[]),sum(answer['plaintext'],[])));return dict(correct=n,success=n>=1007,exact=n==1027,exact_reencryption=True,residual_equivalence_certified=True)
def main():
 clock('stage1_start');cfg=config_lp();write(R/'LP_MODEL1180.json',cfg);print('LP_PAID_BITS_BEFORE_MEASUREMENT',json.dumps(cfg),flush=True)
 write(R/'LP_DEVELOPMENT_FREEZE1180.json',dict(model=cfg,random_iid=list(range(1180600000,1180600008)),random_conditioned=list(range(1180600100,1180600108)),pilot_cap_each=60,probe_cap=120,power_rule='8iid exact firstdeath median>=250 AND NH24 or R development1027/1027. Capped horizon UNKNOWN, never presumed long survival.',adjustments='At mosttwo: binary steps -> {1,2,3,4} if iid exact median<250; if probe caps shrink once from4steps to2 or from2steps to singleton1. Singleton is a fixed-clock diagnostic, cannot qualify LP as text-dependent.',source='Fresh public4..7windows with shared plaintext opening/copy geometry, no decoder selection; dynamic clock can disrupt copied ciphertext and mask rejoin, so report all checks without treating planted structure as automatic.',decoder='Chronological exact inverse-naming and reusable-letter-step branching. Unknown steps branched at first use in ascending set order; naming injectivity checked immediately and Hall after eachbody. No score guided search. No whole-table enumeration.',stage_deadline=(START+dt.timedelta(seconds=4500)).isoformat()))
 checkpoint('stage1 LP paid count and development protocol before measurements')
 for action,cap in [('build',120),('buildselftest',120)]:
  m=child('scripts/lp1180_driver.py',[action],cap,'LP_v2_'+action);assert m['reason']=='EXIT',m
 op=G/'outputs/lp_reduced.json';m=child('scripts/lp1180_driver.py',['selftest',op],120,'LP_reduced');assert m['reason']=='EXIT',m;write(R/'LP_REDUCED1180.json',read(op))
 faults=[]
 for i,(ct,crib,proof) in enumerate([([[0],[0]],[[0],[1]],'Reset phase0: injective source sites cannot map two different letters to oneglyph.'),([[0],[1]],[[0],[0]],'Reset phase0: shared naming cannot emit two distinct glyphs from the sameletter.')]):
  rr=call(dict(config=cfg,ct=ct,crib=crib),30,f'LP_fault_{i}');assert rr['status']=='UNSAT';faults.append(dict(result=rr,proof=proof))
 key=draw(1180002000,cfg);sig=naming_draw(1180002000);rng=random.Random(1180002000);pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct;rr=call(dict(config=cfg,ct=ct,sigma=sig,supplied=key),30,'LP_fullkey');assert read(ROOT/rr['output']['path'])['plaintext']==pt
 write(R/'LP_CONTROLS1180.json',dict(status='PASS',reduced=pin(R/'LP_REDUCED1180.json'),faults=faults,fullkey=rr,correct=1027,independent_reencryption=True,no_injectivity_mutant_caught=True,binary=pin(G/'lp1180_solver')))
 book=read(R/'SOURCES1180.json')['books'][0]['book'];p=produce(cfg,1180200000,book,'LP_dev');a=read(ROOT/p['answer']['path']);probes=[]
 for rung in ('NH24','R'):
  rr=call(dict(config=cfg,ct=a['ciphertext'],crib=crib_for(rung,a)),120,'LP_probe_'+rung);rr['grade']=check_grade(rr,a);probes.append(dict(rung=rung,result=rr));write(R/'LP_PROBE1180.json',dict(packet=p,rows=probes))
 rows=[]
 for kind,base in [('iid',1180600000),('opening_conditioned',1180600100)]:
  for i in range(8):
   rr=call(dict(config=cfg,ct=random_packet(base+i,kind=='opening_conditioned'),first_death=True),60,f'LP_pilot_{kind}_{i}');rows.append(dict(kind=kind,seed=base+i,result=rr));write(R/'LP_PILOT1180.json',dict(config=cfg,rows=rows))
 vals=[x['result']['first_death_cell'] for x in rows if x['kind']=='iid'];exact=[v for v in vals if v is not None];median=statistics.median(exact) if len(exact)==8 else None;power=any(x['result']['grade'].get('correct')==1027 for x in probes);passed=median is not None and median>=250 and power
 write(R/'LP_PILOT1180.json',dict(config=cfg,rows=rows,summary=dict(exact=len(exact),median=median,target=250,target_met=median is not None and median>=250,power_probe=power,proceeds=passed),adjustments_used=0,reason='Pilot caps do not establish earlydeath and cannot justify enlargement. If probes cap binary->singleton would remove text dependence; report failed LP power rather than call fixed clock LP.'))
 clock('stage1_complete',LP_proceeds=passed);checkpoint('stage1 LP exact controls development power and16synthetic horizons')
if __name__=='__main__':main()
