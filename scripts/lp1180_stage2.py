"""Fallback AF, built only after LP fails its synthetic power prerequisite."""
from lp1180_model import *
from lp1180_stage1 import check_grade

def produce(cfg,seed,book,tag):
 ip=G/f'inputs/build_{tag}.json';op=G/f'outputs/build_{tag}.json';write(ip,dict(cfg=cfg,seed=seed,book=book,tag=tag));m=child('scripts/lp1180_afsource.py',[ip,op],240,'source_'+tag);assert m['reason']=='EXIT',m;return read(op)
def make_null(parent,seed,tag):
 ip=G/f'inputs/nullbuild_{tag}.json';op=G/f'outputs/nullbuild_{tag}.json';write(ip,dict(parent=parent,seed=seed));m=child('scripts/lp1180_null.py',[ip,op],120,'null_'+tag);assert m['reason']=='EXIT';x=read(op);assert x['status']=='PASS',x;return pin(op)
def main():
 clock('stage2_start');assert not read(R/'LP_RESULT1180.json')['summary']['proceeds']
 op=G/'outputs/af_aliases.json';m=child('scripts/lp1180_alias.py',[op],90,'AF_aliases');assert m['reason']=='EXIT';alias=read(op);cfg=alias['model'];write(R/'AF_ALIAS1180.json',alias);write(R/'AF_MODEL1180.json',cfg);print('AF_PAID_BITS_BEFORE_MEASUREMENTS',json.dumps(cfg),flush=True)
 write(R/'AF_DEVELOPMENT_FREEZE1180.json',dict(before_measurement=True,model=cfg,alias=pin(R/'AF_ALIAS1180.json'),iid=list(range(1180600200,1180600208)),conditioned=list(range(1180600300,1180600308)),pilot_cap_each=180,probe_cap=120,rule='Exact iid8 median>=250 plus exposed NH24 orR recovery1027/1027; if both families miss choose later exact iidmedian, capped median UNKNOWN.',decoder='Global finite enumeration plus exact Hall matching; longest feasible prefix frontier with per-tuple monotone bisection, no scoreguided search. Every global tuple is tested at the current bestprefix+1; those failing cannot beat the incumbent. Successful tuples bisect their longestprefix. Exhausting all tuples proves exact firstdeath.',source='Inherited exact natural4..7window source, same heldkey and independent uniformS83, opening/ptcopy/no-double/all83/flat conditioning. No solver based selection.'))
 checkpoint('stage2 AF alias quotient paid bits and pilot freeze')
 for script,args,tag in [('scripts/lp1180_afbuild.py',[],'AF_compile'),('scripts/lp1180_driver.py',['buildalias'],'AF_compile_alias'),('scripts/lp1180_null.py',['build'],'AF_compile_detector')]:
  m=child(script,args,120,tag);assert m['reason']=='EXIT',m
 op=G/'outputs/af_aliasaudit.json';m=child('scripts/lp1180_driver.py',['aliasaudit',op],300,'AF_aliasaudit');assert m['reason']=='EXIT',m;audit=read(op);pairs=audit.pop('extra_alias_pairs');audit.update(extra_alias_pairs_count=len(pairs),examples=pairs[:12],bulk=pin(op));write(R/'AF_FULL_ALIAS_AUDIT1180.json',audit);write(R/'BUILD1180.json',dict(LP=pin(G/'lp1180_solver'),AF=pin(G/'lp1180_affine'),AF_source=pin(ROOT/'scripts/lp1180_affine.cpp'),builder=pin(ROOT/'scripts/lp1180_afbuild.py')))
 op=G/'outputs/af_cpp_reduced.json';m=child('scripts/lp1180_driver.py',['afselftest',op],120,'AF_cpp_reduced');assert m['reason']=='EXIT',m;write(R/'AF_CPP_REDUCED1180.json',read(op))
 op=G/'outputs/af_reduced.json';m=child('scripts/lp1180_afcontrols.py',[op],120,'AF_reduced');assert m['reason']=='EXIT';write(R/'AF_REDUCED1180.json',read(op));cross=[]
 mini=cfg|dict(periods=[13],ranks=[0,1],multipliers=[1,2],powers=[3,5],shifts=[0,1],body_offsets=[[0,1]]*2+[[0]]*7)
 for i,h in enumerate([49,98,167,250,512,1027]):
  key=draw(1180003000+i,mini);sig=naming_draw(1180003000+i);rng=random.Random(1180003000+i);pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=prefix(encode(mini,key,sig,pt) if i%2==0 else random_packet(1180600500+i),h)
  rr=call(dict(config=mini,ct=ct,first_death=True),60,f'AF_cross_{i}');ip=G/f'inputs/pycross_{i}.json';op=G/f'outputs/pycross_{i}.json';write(ip,dict(cfg=mini,ct=ct));m=child('scripts/lp1180_afpython.py',[ip,op],60,f'AF_pycross_{i}');assert m['reason']=='EXIT';py=read(op);cpp=read(ROOT/rr['output']['path']);assert cpp['status']==py['status']
  # Frontier may choose a different valid SATkey. Every returnedkey replays independently.
  if cpp['status']=='SAT':assert replay(mini,cpp['key'],cpp['sigma'],cpp['plaintext'])==ct
  if cpp.get('prefix_witness'):
   w=cpp['prefix_witness'];assert replay(mini,w['key'],w['sigma'],w['plaintext'])==prefix(ct,cpp['solved_horizon'])
   fd=cpp['first_death_cell'];assert fd is not None
   for hh in (fd-1,fd):
    ip2=G/f'inputs/pyboundary_{i}_{hh}.json';op2=G/f'outputs/pyboundary_{i}_{hh}.json';write(ip2,dict(cfg=mini,ct=prefix(ct,hh)));mm=child('scripts/lp1180_afpython.py',[ip2,op2],60,f'AF_pyboundary_{i}_{hh}');assert mm['reason']=='EXIT';assert read(op2)['status']==('SAT' if hh<fd else 'UNSAT')
  cross.append(dict(case=i,horizon=h,cpp=rr,python=pin(op),same_status=True,independent_exact_boundary=True))
 write(R/'AF_CROSS1180.json',dict(status='PASS',rows=cross));faults=[]
 for i,(ct,crib) in enumerate([([[0],[0]],[[0],[1]]),([[0],[1]],[[0],[0]])]):
  rr=call(dict(config=cfg,ct=ct,crib=crib),60,f'AF_fault_{i}');assert rr['status']=='UNSAT';faults.append(rr)
 key=draw(1180004000,cfg);sig=naming_draw(1180004000);rng=random.Random(1180004000);pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=encode(cfg,key,sig,pt);rr=call(dict(config=cfg,ct=ct,sigma=sig,supplied=key),30,'AF_fullkey');assert read(ROOT/rr['output']['path'])['plaintext']==pt;assert replay(cfg,key,sig,pt)==ct;write(R/'AF_CONTROLS1180.json',dict(status='PASS',faults=faults,fullkey=rr,correct=1027,no_injectivity_mutant_caught=True,reduced=pin(R/'AF_REDUCED1180.json'),cross=pin(R/'AF_CROSS1180.json')))
 book=read(R/'SOURCES1180.json')['books'][1]['book'];p=produce(cfg,1180200010,book,'AF_dev');a=read(ROOT/p['answer']['path']);probes=[]
 for rung in ('NH24','R'):
  rr=call(dict(config=cfg,ct=a['ciphertext'],crib=crib_for(rung,a)),120,'AF_probe_'+rung);rr['grade']=check_grade(rr,a);probes.append(dict(rung=rung,result=rr));write(R/'AF_PROBE1180.json',dict(packet=p,rows=probes))
 rows=[]
 for kind,base in [('iid',1180600200),('opening_conditioned',1180600300)]:
  for i in range(8):
   rr=call(dict(config=cfg,ct=random_packet(base+i,kind=='opening_conditioned'),first_death=True),180,f'AF_pilot_{kind}_{i}');rows.append(dict(kind=kind,seed=base+i,result=rr));write(R/'AF_PILOT1180.json',dict(config=cfg,rows=rows))
 vals=[x['result']['first_death_cell'] for x in rows if x['kind']=='iid'];exact=[v for v in vals if v is not None];median=statistics.median(exact) if len(exact)==8 else None;power=any(x['result']['grade'].get('correct')==1027 for x in probes);passed=median is not None and median>=250 and power
 out=dict(config=cfg,rows=rows,summary=dict(exact=len(exact),median=median,target=250,target_met=median is not None and median>=250,power_probe=power,proceeds=passed));write(R/'AF_RESULT1180.json',out);write(R/'AF_PILOT1180.json',out)
 lp=read(R/'LP_RESULT1180.json');lm=lp['summary']['median'];selected='LP' if lp['summary']['proceeds'] or lm is not None and (median is None or lm>median) else 'AF';write(R/'SELECTION1180.json',dict(selected=selected,rule='LP if passes; else AF if passes; if bothmiss later exactiidmedian, exact median beats UNKNOWN, ties AF. Singleton LP diagnostic excluded.',LP=lp['summary'],AF=out['summary'],target_missed=not passed and not lp['summary']['proceeds']));clock('stage2_complete',selected=selected,AF=out['summary']);checkpoint('stage2 fallback exact alias controls power probes and16synthetic horizons')
if __name__=='__main__':main()
