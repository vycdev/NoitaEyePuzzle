"""One frozen Eye R call per fresh PASS, with equal-cap structural parents."""
from bp1206_common import *
from bp1206_models import *
from bp1206_engine3 import call
from bp1206_campaign import verifyfreeze,ORDER
from bp1206_selector import select
from bp1206_supervisor import run

def main(name):
 clock('stage4_before_freeze_'+name);f=read(R/'DECODER_FREEZE1206.json');verifyfreeze(f);gate=read(R/f'OWNER_GATE_{name}.json');assert gate['status']=='PASS'and gate['owner_gate_credit']
 cfg=next(c for c in f['designs']if c['name']==name);gatecap=f['gate']['cap_by_design'][name]
 cap=min(3600,math.floor((remaining()-1800-300)/2));assert cap>=gatecap,'TIME_LIMIT: at least one equal-cap parent plus gate-cap Eye and30min closeout cannot fit'
 frozen=dict(utc=utc(),name=name,decoder=pin(R/'DECODER_FREEZE1206.json'),gate=pin(R/f'OWNER_GATE_{name}.json'),Eye_cap=cap,parent_cap=cap,parents=1,one_Eye_R_call=True,Eye_bytes_not_opened=True,parent_law='1196 structural block shuffle with all nine first49 spans locked; histograms forks isomorph blocks/borders preserved',parent_seed=1206300000+100*ORDER.index(name),cap_allocation='min3600,floor((timeleft-30mincloseout-300sparentbuilder)/2), at least frozen gate cap; reserve one equally capped parent')
 dump('FREEZE1206_'+name,frozen);dump('FREEZE1206',dict(designs=[pin(p)for p in sorted(R.glob('FREEZE1206_M1_*.json'))],Eye_bytes_opened=False));checkpoint('stage4 FREEZE1206 '+name+' PASS before any Eye bytes')
 commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();assert subprocess.run(['git','merge-base','--is-ancestor',commit,'refs/remotes/origin/main']).returncode==0
 cache=G/f'inputs/eye_{name}.json';marker=G/f'inputs/eye_{name}.reserved.json'
 if cache.exists():ct=read(cache)['ct']
 else:
  assert not marker.exists(),'Interrupted reservation: do not read Eye again';write(marker,dict(utc=utc(),freeze_commit=commit))
  old=read(ROOT/'results/basemem_1203_20261108/DECODER_FREEZE1203.json')['Eye'];raw=(ROOT/old['cache']).read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA==old['sha256'];ct=json.loads(raw)['ciphertext'];assert list(map(len,ct))==L;write(cache,dict(ct=ct))
 ip=G/f'inputs/parent_{name}.json';op=G/f'outputs/parent_{name}.json';write(ip,dict(ct=ct,seeds=[frozen['parent_seed']]))
 with(G/f'logs/parent_{name}.log').open('w')as log:m=run([PY,'-B','scripts/bp1206_parent.py',str(ip),str(op)],300,G/f'logs/parent_{name}.resource.json',stdout=log)
 assert m['reason']=='EXIT'and read(op)['status']=='PASS','Structural parent external budget exhausted; no Eye R call launched'
 parents=read(op)['parents'];jobs=[('eye_'+name,ct)]+[(f'eye_{name}_null{i}',p['ct'])for i,p in enumerate(parents)]
 dump('EYE_INPUT_SEAL_'+name,dict(parent=pin(cache),parents=pin(op),jobs=[t for t,c in jobs],cap=cap,all_inputs_before_R=True,one_Eye_R_call=True));rows=[]
 from bp1206_readability import score
 for tag,data in jobs:
  clock('stage4_before_'+tag);o=call(dict(config=cfg,ct=data),cap,tag,heartbeat=lambda:print(tag,utc(),flush=True));q,s=select(o,cfg,data);row=dict(tag=tag,status=o['status'],seconds=o.get('seconds'),selector=s,raw_outer_entered=o.get('global_settings'),raw_sweep_fraction_entered=o.get('global_settings',0)/17423360,representative_fraction_entered=(o.get('global_settings',0)-o.get('alias_skips',0))/17205568,horizon=o.get('solved_horizon',0),horizon_scope='Returned full legal text ifSAT; no exact first-death search ifUNSAT/CAPPED',readable=False)
  if q['status']=='SAT':valid(q,cfg,data);sc=score(q['plaintext']);row.update(score=sc,readable=sc['accepted_v3'],plaintext=[''.join(ABC[a]for a in rr)for rr in q['plaintext']],exact_independent_reencryption=True);write(G/f'outputs/selected_{tag}.json',q)
  rows.append(row)
 dump('EYE_'+name,dict(rows=rows,Eye_imports=1,Eye_R_calls=1,cap_each=cap,readability_report_only=True,freeze_commit=commit));checkpoint('stage4 one frozen Eye decode and matched parent '+name)
if __name__=='__main__':main(sys.argv[1])
