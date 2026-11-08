"""Fresh ciphertext-only pilots and owner gate; Eye access is conditional."""
from bp1206_common import *
from bp1206_models import *
from bp1206_engine3 import call,ENGINE
from bp1206_pilot import plant
from bp1206_selector import select
ORDER=['M1_STERN17','M1_BEATTY17','M1_COSTAS19']
def freeze():
 clock('stage2_before_freeze');sw=read(R/'SWEEPS3_1206.json');eligible=sw['eligible'];controls=read(R/'CONTROLS3_1206.json');assert all(n in controls['passing']for n in eligible)
 ds={c['name']:c for c in designs()};order=[n for n in ORDER if n in controls['passing']]if eligible else[];caps={r['name']:(min(1800,max(600,math.ceil(3*r['slowest_full_sweep'])))if r['slowest_full_sweep']is not None else None)for r in sw['rows']if r['name']in order}
 stems=['common.py','models.py','supervisor.py','engine3.py','solver3.cpp','fast3.h','afhost.cpp','selector.py','sources.py','stat.py','pilot.py','campaign.py','null.py','nullnative.cpp','parent.py','readability.py','aliases.py','eye.py','stage2.py']
 frozen=dict(utc=utc(),order=order,designs=[ds[n]for n in order],engine=pin(ENGINE),pins=[pin(ROOT/'scripts'/('bp1206_'+n))for n in stems]+[pin(G/n)for n in ['selector_EN.npy','selector_FI.npy','independent.dylib','assets/TRAIN11.txt','assets/TRAIN84.txt','assets/lm27.npy']]+[pin(R/'SOURCES1206.json'),pin(R/'RESERVATIONS1206.json')]+[b['body']for b in read(R/'SOURCES1206.json')['books']]+[pin(ROOT/p)for p in ['scripts/rt1065_controls.py','scripts/rt1065_screen.py','scripts/cm1164_inputs.py','scripts/m74g_1014_v3.py','results/famdiv2_1148_20261106/OPENINGTREE1148.json']],model='Unchanged BASEMEM1203 M1-3 onSTERN17/BEATTY17/COSTAS19; exact site quotient and necessary domain/independent-body-offset prefilter only',quotient=[pin(R/f'QUOTIENT_{n[3:]}.json')for n in order],tau_quotient=[pin(R/f'TAU_QUOTIENT_{n[3:]}.json')for n in order],geometry=pin(R/'GEOMETRY1206.json'),joint_pipeline=pin(R/'JOINT_PIPELINE1206.json'),parent_controls=pin(R/'PARENT_CONTROLS1206.json'),controls=pin(R/'CONTROLS3_1206.json'),sweeps=pin(R/'SWEEPS3_1206.json'),selector='Byte-identical1203 EN/FI tables, identity/power1reflection, maximum add-one joint4gram mean; legal full re-encryption before selection; no language inR',pilot=dict(cap=1800,languages=['EN','FI'],books=[86,41053],seeds={n:[1206128000+100*ORDER.index(n)+i for i in range(2)]for n in order},success='2/2 >=1007/1027 and every residual certified by legal full all-nine-body reencryption'),gate=dict(cap_by_design=caps,gate_ready_designs=[r['name']for r in sw['rows']if len([x for x in r['rows']if x['full_sweep']])==2],incomplete_sweep_rule='Pilots may run after passing soundness and global3xspeed success; a design without two complete development sweeps cannot enter an in-step gate and needs post-job full-sweep qualification',books=[160,205,41120,51375],languages=['EN','EN','FI','FI'],seeds={n:[1206400000+100*ORDER.index(n)+i for i in range(4)]for n in order},null_seeds={n:[1206450000+100*ORDER.index(n)+i for i in range(4)]for n in order},null='Fixed first49 perbody, independently shuffled tails preserving perbody histograms; identical pipeline and cap',success='At least3/4 at98%+certified ciphertext equivalence, legal key exactly reencrypts all9bodies; ANY full legal null output conservatively fails; all8 outputs sealed before any answer;3/4 marginal'),Eye=dict(cache=read(ROOT/'results/basemem_1203_20261108/DECODER_FREEZE1203.json')['Eye']['cache'],sha256=SHA,one_R_call_per_fresh_PASS=True,cap_formula='min3600,floor((remaining_seconds-1800closeout-300builder)/2), at least gatecap',parents=1,parent_cap='equal Eye cap',parent_seeds='1206300000+100*original_design_index',parent_builder=pin(ROOT/'scripts/bp1206_null.py'),A27_v3_sha256=RULE,readability_report_only=True),Eye_bytes_opened=False,procedural_separation='Single executor, packet construction then ciphertext-only solver child; all pair/gate output seals durable before evaluator opens answer files; no independent or OS-blind claim')
 dump('DECODER_FREEZE1206',frozen);dump('GATE_FREEZE1206',frozen['gate']|dict(decoder=pin(R/'DECODER_FREEZE1206.json'),frozen_before_plants=True));checkpoint('stage2 DECODER_FREEZE1206 and GATE_FREEZE1206 before fresh plants');return frozen
def verifyfreeze(f):
 for p in f['pins']+[f['engine']]:assert pin(ROOT/p['path'])==p,('FROZEN_PIN_DRIFT',p['path'])
def batch(cfg,phase,f):
 clock(('stage3_gate_start_'if phase=='gate'else'stage2_pilot_start_')+cfg['name'])
 verifyfreeze(f);name=cfg['name'];gate=phase=='gate';assert not gate or name in f['gate']['gate_ready_designs'],'Full-sweep qualification incomplete; no gate plants generated';rule=f['gate']if gate else f['pilot'];cap=rule['cap_by_design'][name]if gate else 1800
 count=4 if gate else 2;pp=[];jobs=[]
 for i in range(count):
  tag=f'{phase}_{name}_{i}';p=plant(cfg,rule['seeds'][name][i],rule['languages'][i],rule['books'][i],tag);pp.append(p);ct=read(ROOT/p['packet']['path'])['ct'];jobs.append((tag,ct))
  if gate:
   rng=random.Random(rule['null_seeds'][name][i]);null=[]
   for row in ct:
    tail=row[49:].copy();rng.shuffle(tail);null.append(row[:49]+tail)
   assert null!=ct and all(a[:49]==b[:49]and collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,null));jobs.append((tag+'_null',null))
 dump(phase.upper()+'_INPUT_SEAL_'+name,dict(packets=pp,jobs=[dict(tag=t,ct_sha256=hashlib.sha256(json.dumps(c).encode()).hexdigest())for t,c in jobs],cap=cap,all_before_decode=True,freeze=pin(R/'DECODER_FREEZE1206.json')))
 outputs=[]
 for tag,ct in jobs:
  clock('stage'+('3'if gate else'2')+'_before_'+tag);o=call(dict(config=cfg,ct=ct),cap,tag,heartbeat=lambda:print(tag,utc(),flush=True));outputs.append(o)
 dump(phase.upper()+'_OUTPUT_SEAL_'+name,dict(seals=[pin(G/f'outputs/{t}.seal.json')for t,c in jobs],all_sealed_before_answers=True))
 grades=[];nulls=[]
 for i,p in enumerate(pp):
  tag=f'{phase}_{name}_{i}';o=outputs[next(j for j,(t,c)in enumerate(jobs)if t==tag)];a=read(ROOT/p['answer']['path']);assert o['status']!='UNSAT','FAILED_CONTROL: legal planted puzzle rejected'
  q,s=select(o,cfg,a['ciphertext']);g=grade(q,cfg,a);g['gate_success']=g['gate_success']and o.get('seconds',cap+1)<=cap;g.update(language=p['language'],book=p['book'],seconds=o.get('seconds'),selection=s);grades.append(g)
  if q['status']=='SAT':write(G/f'outputs/selected_{tag}.json',q)
  if gate:
   j=next(j for j,(t,c)in enumerate(jobs)if t==tag+'_null');o=outputs[j]
   if o['status']=='SAT':valid(o,cfg,jobs[j][1]);nulls.append(dict(status='SAT',success=False,reason='Any full legal plaintext conservatively fails null bar',readable=None))
   else:
    reason=read(G/f'outputs/{tag}_null.seal.json')['resource']['reason'];nulls.append(dict(status=o['status'],success=reason in ('EXIT','TIME','MEMORY'),readable=False,cap_not_UNSAT=o['status']=='CAPPED',resource_reason=reason))
 n=sum(g['gate_success']for g in grades);passed=(n>=3 and all(v['success']for v in nulls))if gate else n==2
 result=dict(name=name,status=('PASS'if passed else'FAIL')if gate else('POWERED'if passed else'UNPOWERED'),plant_successes=n,grades=grades,nulls=nulls,cap=cap,all_outputs_sealed_before_answers=True,owner_gate_credit=gate and passed,marginal=gate and n==3)
 dump(('OWNER_GATE_'if gate else'PILOT_')+name,result);print(json.dumps(result),flush=True);checkpoint(('stage3 fresh gate 'if gate else'stage2 fresh pilots ')+name+' '+result['status']);return result
def main():
 if sys.argv[1]=='freeze':freeze();return
 f=read(R/'DECODER_FREEZE1206.json');cfg=next(c for c in f['designs']if c['name']==sys.argv[2]);batch(cfg,sys.argv[1],f)
if __name__=='__main__':main()
