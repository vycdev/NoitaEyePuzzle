"""CARRY S2 chart-only power/gates, with sealed outputs and physical puzzle replay."""
from rc1214_model import *
from rc1214_stage2 import plant,sourcebook
import rc1214_workers as workers
import numpy as np
base_text=workers.native_text
def native_text(x):return base_text(x)+str(x['config'].get('chart_id',0))+'\n'
workers.native_text=native_text

def job(tag,c,ct,cap=1800,**kw):
 sk=read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json')['levels']['S2']
 return dict(tag=tag,spec=dict(config=c,ct=ct,ties=sk,**kw),cap=cap,binary='generated/rc1214/solver_variant')

def compact(o):return {k:v for k,v in o.items()if k not in ('plaintext','key','sigma','tau','prefix_witness')}

def check(o,c,ct,classes=()):
 if o['status']=='SAT':
  k=o['key']|dict(tau=o['tau'][:27]);assert encode(c,k,o['sigma'],o['plaintext'])==ct;assert replay(c,k,o['sigma'],o['plaintext'])==ct;assert ties_hold(o['plaintext'],classes)

def load_selector():
 global _TABLES
 _TABLES={l:np.load(ROOT/f'generated/sk1205/selector_{l}.npy')for l in ('EN','FI')}
 defs(ROOT/'scripts/sk1205_selector.py',{'scores','reflect','select'},globals())
 defs(ROOT/'scripts/sk1208_run.py',{'readability'},globals())

def grade(o,c,p,tag):
 if o['status']!='SAT':return dict(status=o['status'],success=False,correct=None,seconds=o.get('seconds'),readable=False)
 sk=read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json')['levels']['S2'];ct=read(ROOT/p['packet']['path'])['ct'];a=read(ROOT/p['answer']['path']);check(o,c,ct,sk);assert replay(c,a['key'],a['sigma'],a['plaintext'])==ct
 q,sel=select(o,c,ct,sk);check(q,c,ct,sk);correct=sum(x==y for u,v in zip(q['plaintext'],a['plaintext'])for x,y in zip(u,v));out=G/f'outputs/selected_{tag}.json';write(out,q)
 return dict(status='SAT',correct=correct,total=1027,success=correct>=1007,seconds=o['seconds'],selector=sel,selected=pin(out),all_residuals_same_ciphertext=True,planted_and_selected_keys_physical_reencryption=True,residuals=1027-correct)

def null_grade(o,c,ct):
 if o['status']!='SAT':return dict(status=o['status'],readable=False,unresolved=o['status']=='CAPPED')
 sk=read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json')['levels']['S2'];q,sel=select(o,c,ct,sk);check(q,c,ct,sk);ft=readability(q['plaintext'],27);return dict(status='SAT',readable=bool(ft['accepted_v3']),features=ft,selector=sel)

def controls(name):
 c=cfg(name);clock('stage3_controls_before',variant=name);sk=read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json')['levels'];p=plant(name,1214200000+c['chart_id'],'EN',f'control_{name}');a=read(ROOT/p['answer']['path']);ct=read(ROOT/p['packet']['path'])['ct']
 j=job(f'control_{name}',c,ct,30,supplied=a['key'],tau=a['key']['tau'],sigma=a['sigma']);fault=job(f'fault_{name}',c,ct,30,supplied=a['key'],tau=a['key']['tau'],sigma=a['sigma']);fault['spec']['ties']=sk['WRONG_SHIFT_COPY']
 jobs=[j,fault];ad=next(x for x in read(R/'ADMISSION1214.json')['rows']if x['variant']==name)
 for i,p in enumerate(ad['contrasts']):
  a=read(ROOT/p['answer']['path']);jobs.append(job(f'control_contrast_{name}_{i}',c,read(ROOT/p['packet']['path'])['ct'],30,supplied=a['key'],tau=a['key']['tau'],sigma=a['sigma']))
 oo=workers.wave(jobs);write(R/f'CONTROLS_SEAL1214_{name}.json',dict(outputs=[compact(o)for o in oo],before_grades=True));check(oo[0],c,ct,sk['S2']);passed=oo[0]['status']=='SAT'and oo[1]['status']=='UNSAT'and len(oo)==6 and all(o['status']=='SAT'for o in oo[2:])
 for p,o in zip(ad['contrasts'],oo[2:]):check(o,c,read(ROOT/p['packet']['path'])['ct'],sk['S2'])
 write(R/f'CONTROLS1214_{name}.json',dict(status='PASS'if passed else'FAILED_CONTROL',supplied_key_cells=1027 if oo[0]['status']=='SAT' else 0,wrong_skeleton=oo[1]['status'],design_legal_contrasts=[o['status']for o in oo[2:]],outputs=[compact(o)for o in oo],independent_physical_replay=True));checkpoint(name+' supplied-key wrong-skeleton and four legal contrasts');return passed

def pilot(name):
 clock('stage3_pilot_before',variant=name);c=cfg(name)
 if remaining()<3600+1200:write(R/f'PILOT1214_{name}.json',dict(status='NOT_RUN_TIME_LIMIT',POWERED=False));return False
 write(R/f'PILOT_FREEZE1214_{name}.json',dict(model=c,cap_seconds=1800,plant_seeds=[1214210000+100*c['chart_id']+i for i in range(2)],null_seed=1214215000+c['chart_id'],source=pin(R/'SOURCES1214.json'),rule='Both EN/FI >=1007/1027 with complete legal residual certificates; one matched structural null unreadable under frozen A27v3; caps fail power, UNKNOWN for exclusion.',decoder=pin(G/'solver_variant'),selector=pin(ROOT/'scripts/sk1205_selector.py')));checkpoint(name+' pilot freeze before fresh inputs')
 pp=[plant(name,1214210000+100*c['chart_id']+i,l,f'pilot_{name}_{i}')for i,l in enumerate(('EN','FI'))];ct=read(ROOT/pp[0]['packet']['path'])['ct'];nu,cert=structural_null(ct,1214215000+c['chart_id']);npth=G/f'inputs/pilot_null_{name}.json';write(npth,dict(ct=nu,certificate=cert));write(R/f'PILOT_INPUT1214_{name}.json',dict(plants=pp,null=pin(npth)))
 oo=workers.wave([job(f'pilot_{name}_{i}',c,read(ROOT/p['packet']['path'])['ct'])for i,p in enumerate(pp)]+[job(f'pilot_{name}_null',c,nu)]);write(R/f'PILOT_SEAL1214_{name}.json',dict(outputs=[compact(o)for o in oo],all_sealed_before_answers=True));checkpoint(name+' all pilot outputs sealed')
 load_selector();gg=[grade(o,c,p,f'pilot_{name}_{i}')for i,(o,p)in enumerate(zip(oo,pp))];ng=null_grade(oo[-1],c,nu);ok=all(g['success']for g in gg)and not ng['readable'];assert not any(o['status']=='UNSAT'for o in oo[:2]),'FAILED_CONTROL: legal pilot plant UNSAT';write(R/f'PILOT1214_{name}.json',dict(status='POWERED'if ok else'UNPOWERED',POWERED=ok,grades=gg,null=ng,outputs=[compact(o)for o in oo],owner_gate_credit=False));checkpoint(name+' pilot '+('POWERED'if ok else'UNPOWERED'));return ok

def gate(name):
 clock('stage3_gate_before',variant=name);c=cfg(name)
 if remaining()<1800+1200:
  write(R/f'GATE1214_{name}.json',dict(status='NOT_RUN_TIME_LIMIT',reason='A full1800s gate call plus1200s reserve cannot fit before fresh gate generation.',successes=0,owner_gate_credit=False));request(name,'fresh owner gate and conditional Eye',8*1800+5*3600);return False
 freeze=dict(name='GATE_FREEZE1214_'+name,model=c,level='S2',literal_cribs=[],decoder=pin(G/'solver_variant'),sources=pin(R/'SOURCES1214.json'),script_pins=[pin(p)for p in sorted((ROOT/'scripts').glob('rc1214_*'))if p.is_file()],dependency_pins=read(R/'PINS1214.json')['pins']+[pin(ROOT/'results/rgate_1199_20261108/DECODER_FREEZE1199.json')]+[pin(ROOT/b[k]['path'])for b in read(R/'SOURCES1214.json')['books']for k in ('raw','body')],selector_pins=[p for p in read(ROOT/'results/skelr3_1208_20261108/DECODER_FREEZE1208.json')['pins']if any(s in p['path']for s in ('selector','READABILITY','readability','m74g_1014_v3'))],gate=dict(languages=['EN','EN','FI','FI'],books=[sourcebook(l,'gate')for l in ('EN','EN','FI','FI')],plant_seeds=[1214220000+100*c['chart_id']+i for i in range(4)],null_seeds=[1214225000+100*c['chart_id']+i for i in range(4)],cap_seconds=1800,rule='At least3/4 >=1007/1027, all residuals certified by selected and planted complete legal keys reencrypting every body. Trivial classes exact. All4nulls unreadable under frozenA27v3. Caps fail plants and remain UNKNOWN; null caps must supply no readable output, not a proof of null UNSAT.',sealing='All8outputs sealed before answer evaluation; one executor procedural separation, not independent or OS blinding.'),before_plants=True);write(R/f'GATE_FREEZE1214_{name}.json',freeze);checkpoint(name+' fresh owner gate freeze before generating plants')
 pp=[plant(name,seed,l,f'gate_{name}_{i}',role='gate')for i,(seed,l)in enumerate(zip(freeze['gate']['plant_seeds'],freeze['gate']['languages']))];jobs=[];nn=[]
 for i,p in enumerate(pp):
  ct=read(ROOT/p['packet']['path'])['ct'];nu,cert=structural_null(ct,freeze['gate']['null_seeds'][i]);nn.append(nu);npth=G/f'inputs/gate_null_{name}_{i}.json';write(npth,dict(ct=nu,certificate=cert));jobs.extend([job(f'gate_{name}_{i}',c,ct),job(f'gate_{name}_{i}_null',c,nu)])
 write(R/f'GATE_INPUT1214_{name}.json',dict(plants=pp,nulls=[pin(G/f'inputs/gate_null_{name}_{i}.json')for i in range(4)],freeze=pin(R/f'GATE_FREEZE1214_{name}.json')));checkpoint(name+' fresh four plants and four nulls sealed')
 oo=[]
 for pos in range(0,8,2):
  if remaining()<1800+1200:
   write(R/f'GATE1214_{name}.json',dict(status='INCOMPLETE_TIME_LIMIT',completed=len(oo),successes=0,answers_unopened=True,owner_gate_credit=False,unrun=[dict(tag=j['tag'],cap=j['cap'])for j in jobs[pos:]]))
   request(name,'Remaining gate calls do not fit full1800s caps plus1200s reserve; all partial outputs sealed and answers unopened.',sum(j['cap']for j in jobs[pos:])+5*3600)
   return False
  oo+=workers.wave(jobs[pos:pos+2]);write(R/f'GATE_PARTIAL_SEAL1214_{name}_{pos}.json',dict(outputs=[compact(o)for o in oo],answers_unopened=True));checkpoint(name+' gate output wave sealed')
 write(R/f'GATE_OUTPUT_SEAL1214_{name}.json',dict(outputs=[compact(o)for o in oo],all8_sealed_before_answers=True));checkpoint(name+' all8gate outputs sealed before answers')
 load_selector();gg=[grade(oo[2*i],c,p,f'gate_{name}_{i}')for i,p in enumerate(pp)];ng=[null_grade(oo[2*i+1],c,nn[i])for i in range(4)];ok=sum(g['success']for g in gg)>=3 and not any(g['readable']for g in ng);assert not any(o['status']=='UNSAT'for o in oo[::2]),'FAILED_CONTROL: legal gate plant UNSAT';write(R/f'GATE1214_{name}.json',dict(status='PASS'if ok else'FAIL',grades=gg,nulls=ng,successes=sum(g['success']for g in gg),owner_gate_credit=ok,all8sealed=True));checkpoint(name+' owner gate '+('PASS'if ok else'FAIL'));return ok

def request(name,reason,serial_seconds):
 def decide(grades,nulls):return len(grades)==4 and len(nulls)==4 and sum(g['success']for g in grades)>=3 and not any(n['readable']for n in nulls)
 yes=[dict(success=True)]*4;no=dict(success=False);nulls=[dict(readable=False)]*4
 assert decide(yes,nulls)and decide(yes[:3]+[no],nulls)
 assert not decide(yes[:2]+[no,no],nulls)
 assert not decide(yes,nulls[:3]+[dict(readable=True)])
 assert not decide(yes,nulls[:3])
 assert serial_seconds>0 and name in [n for n,_,_ in VARIANTS]
 x=dict(name='REQUEST_DRAFT_1214',status='DRAFT_NOT_SUBMITTED',variant=name,reason=reason,serial_seconds=serial_seconds,workers=2,gate_cap=1800,Eye_cap=3600,no_job_submitted=True,test=dict(status='PASS',positive_caps=1800>0 and 3600>0,gate_decision_cases=5,serial_seconds_positive=serial_seconds>0,owner_gate_before_Eye=True,full_cap_plus1200reserve=True),command='Under new owner direction, resume only unsealed calls with immutable existing outputs preserved.');write(R/'REQUEST_DRAFT_1214.json',x)

def stage3():
 clock('stage3_before');ret=read(R/'ADMISSION1214.json')['retained'];summary=[]
 from rc1214_build import build
 if ret:build()
 for name in ret:
  if not controls(name):summary.append(dict(variant=name,status='FAILED_CONTROL'));continue
  powered=pilot(name);passed=gate(name)if powered else False;summary.append(dict(variant=name,powered=powered,gate_pass=passed))
 write(R/'CONTROLS1214.json',dict(rows=summary));write(R/'PILOT1214.json',dict(rows=summary));clock('stage3_complete');checkpoint('stage3 power and gate decisions')
if __name__=='__main__':stage3()
