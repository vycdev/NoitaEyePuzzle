"""Resume after the recorded development-only chronological source cap."""
from lp1180_stage1 import check_grade
from lp1180_model import *
def produce(cfg,seed,book,tag):
 ip=G/f'inputs/build_{tag}.json';op=G/f'outputs/build_{tag}.json';write(ip,dict(cfg=cfg,seed=seed,book=book,tag=tag));m=child('scripts/lp1180_source_gac.py',[ip,op],210,'source_'+tag);assert m['reason']=='EXIT',m;return read(op)
def suite(cfg,tag,probecap=120,pilotcap=60,seed=1180200000):
 book=read(R/'SOURCES1180.json')['books'][0]['book'];p=produce(cfg,seed,book,tag+'_dev');a=read(ROOT/p['answer']['path']);probes=[]
 for rung in ('NH24','R'):
  rr=call(dict(config=cfg,ct=a['ciphertext'],crib=crib_for(rung,a)),probecap,tag+'_probe_'+rung);rr['grade']=check_grade(rr,a);probes.append(dict(rung=rung,result=rr));write(R/f'{tag}_PROBE1180.json',dict(packet=p,rows=probes))
 rows=[]
 for kind,base in [('iid',1180600000),('opening_conditioned',1180600100)]:
  for i in range(8):
   rr=call(dict(config=cfg,ct=random_packet(base+i,kind=='opening_conditioned'),first_death=True),pilotcap,f'{tag}_pilot_{kind}_{i}');rows.append(dict(kind=kind,seed=base+i,result=rr));write(R/f'{tag}_PILOT1180.json',dict(config=cfg,rows=rows))
 vals=[x['result']['first_death_cell'] for x in rows if x['kind']=='iid'];exact=[v for v in vals if v is not None];median=statistics.median(exact) if len(exact)==8 else None;power=any(x['result']['grade'].get('correct')==1027 for x in probes);passed=median is not None and median>=250 and power and len(cfg['steps'])>1
 out=dict(config=cfg,rows=rows,summary=dict(exact=len(exact),median=median,target=250,target_met=median is not None and median>=250,power_probe=power,proceeds=passed));write(R/f'{tag}_PILOT1180.json',out);return out,probes

def main():
 clock('stage1_resume_after_source_cap');cfg=read(R/'LP_MODEL1180.json');assert read(R/'LP_CONTROLS1180.json')['status']=='PASS'
 write(R/'LP_SOURCE_CORRECTION1180.json',dict(previous='Chronological finite-window source reached120second cap before returning aplant; no probe or randomresult existed.',replacement='Build inherited finite-table GAC propagation rather than treat missing source implementation as blocker; same grammar and fixed key/seed. Two seed-replayed traversals. All previous logs retained.',source_code=pin(ROOT/'scripts/lp1180_source_gac.py')))
 out,probes=suite(cfg,'LP')
 if any(x['result']['status']=='CAPPED' for x in probes):
  small=config_lp((1,));write(R/'LP_SHRINK_FREEZE1180.json',dict(before_measurement=True,reason='Binary-step exposed probe cap; apply one stated shrink tosingleton1. This collapses to a fixed clock and is diagnostic only, not a successful text-dependent LP.',model=small));checkpoint('stage1 one preregistered LP shrink before new development calls');shrunken,sp=suite(small,'LP_SHRUNK',60,30,1180200001)
  out['adjustments']=[dict(type='SHRINK_STEPS_TO_SINGLETON',summary=shrunken['summary'])]
 else:out['adjustments']=[]
 out['verdict']='PROCEEDS' if out['summary']['proceeds'] else 'FAIL_STAGE1';write(R/'LP_RESULT1180.json',out);clock('stage1_complete',LP_proceeds=out['summary']['proceeds']);checkpoint('stage1 LP exact controls probes16horizons and bounded sizing diagnostic')
if __name__=='__main__':main()
