"""Synthetic soundness controls and measured old/fast outer-sweep comparison."""
from bp1206_common import *
from bp1206_models import *
from bp1206_engine3 import call,serialize,ENGINE
from bp1206_supervisor import run
from bp1206_sources import source_packet
ORDER=['M1_STERN17','M1_BEATTY17','M1_COSTAS19']
def build():
 for src,dst,flags in [('bp1206_solver3.cpp','bp1206_solver3',[]),('bp1206_finite3.cpp','finite_fast3',[]),('bp1206_finite3.cpp','finite_old',['-DORIGINAL1203']),('bp1206_prefilter3.cpp','prefilter3',[]),('bp1206_baselinesweep.cpp','baselinesweep',[])]:
  with (G/f'logs/build_{dst}.log').open('w')as f:m=run(['/usr/bin/clang++','-O3','-std=c++17',*flags,'scripts/'+src,'-o',str(G/dst)],120,G/f'logs/build_{dst}.resource.json',stdout=f)
  assert m['reason']=='EXIT',(dst,(G/f'logs/build_{dst}.log').read_text())
def native(binary,args,tag,cap):
 op=G/f'outputs/{tag}.json'
 with(G/f'logs/{tag}.log').open('w')as f:m=run([str(G/binary),*map(str,args),str(op)],cap,G/f'logs/{tag}.resource.json',stdout=f,heartbeat=lambda:print(tag,utc(),flush=True))
 assert m['reason']=='EXIT',(m,(G/f'logs/{tag}.log').read_text())
 return read(op)
def controls(cfg,di):
 name=cfg['name'];old=native('finite_old',[cfg['base_id']],f'finite_old3_{name}',120);fast=native('finite_fast3',[cfg['base_id']],f'finite_fast3_{name}',120);assert old==fast
 pref=native('prefilter3',[cfg['base_id']],f'prefilter3_{name}',120);assert pref['fresh_plants']==200 and pref['planted_rejected']==0
 rng=random.Random(1206107000+di);pt=[[rng.randrange(27)for _ in range(n)]for n in L];k,s=draw(1206107100+di,cfg);ct=encode(cfg,k,s,pt);assert replay(cfg,k,s,pt)==ct
 spec=dict(config=cfg,ct=ct,supplied=k,tau=k['tau'],sigma=s);o=call(spec,20,'fullkey3_'+name);g=grade(o,cfg,dict(key=k,sigma=s,plaintext=pt,ciphertext=ct));assert g['correct']==1027
 mutants=[]
 for z,(b,t)in enumerate([(0,0),(0,1),(0,48),(0,49),(1,0),(1,49),(2,7),(3,49),(4,60),(5,99),(7,118),(8,112)]):
  broken=[r.copy()for r in ct];broken[b][t]=(broken[b][t]+1)%83;q=call(spec|dict(ct=broken,crib=pt),10,f'mutant3_{name}_{z}');assert q['status']=='UNSAT';mutants.append(dict(body=b,cell=t,status=q['status']))
 bad=call(dict(config=cfg,ct=[[7],[7]],crib=[[0],[1]],supplied=k,tau=k['tau']),10,'BOS_fault3_'+name);assert bad['status']=='UNSAT'
 return dict(name=name,status='PASS',complete_keysets=fast,old_engine_identical=old==fast,planted_prefilter=pref,mutants=mutants,proved_UNSAT=dict(status=bad['status'],proof='A27 site map and rank are injective at BOS; one common glyph cannot name two distinct states.'),supplied_key=g)
def measure(cfg,di):
 rows=[];name=cfg['name']
 for i,(lang,book)in enumerate([('EN',83),('FI',34722)]):
  clock('stage1_sweep_'+name+'_'+lang);seed=1206120000+di*100+i;pt,prov=source_packet(lang,seed,book=book);k,s=draw(seed,cfg);ct=encode(cfg,k,s,pt);assert replay(cfg,k,s,pt)==ct
  tag=f'dev3_{name}_{i}';write(G/f'answers/{tag}.json',dict(key=k,sigma=s,plaintext=pt,ciphertext=ct,seed=seed,book=book,provenance=prov))
  o=call(dict(config=cfg,ct=ct,mode=4),400,tag,heartbeat=lambda:print(tag,utc(),flush=True));total=17423360
  if o['status']=='SAT':valid(o,cfg,ct)
  row=dict(language=lang,seed=seed,book=book,fast_status=o['status'],fast_seconds=o.get('seconds',400),outer_entered=o.get('global_settings',0),full_sweep=o.get('global_settings',0)==total,fast=pin(G/f'outputs/{tag}.json')if(G/f'outputs/{tag}.json').exists()else None,prefilter_rejection_rate=o.get('prefilter_rejected',0)/max(1,o.get('prefilter_tested',0)),aliases=o.get('alias_skips'),SAT_witness_reencrypted=o['status']=='SAT')
  # A timed same-data original-engine prefix supplies a measured rate, not an
  # invented full sweep. Full old sweep is explicitly extrapolated when capped.
  ip=G/f'tmp/old_{tag}.txt';ip.write_text(serialize(dict(config=cfg,ct=ct),25));old=native('baselinesweep',[ip],f'old_{tag}',31)
  row['old']=old;row['old_full_sweep_estimate_seconds']=old['seconds']*total/old['global_settings'];row['estimated_speedup']=row['old_full_sweep_estimate_seconds']/row['fast_seconds']if row['full_sweep']else None
  rows.append(row);dump('SWEEP_PROGRESS3_1206',dict(current_design=name,rows=rows));print(json.dumps(row),flush=True)
 return dict(name=name,rows=rows,eligible=all(r['full_sweep']and r['estimated_speedup']>=3 for r in rows),slowest_full_sweep=max((r['fast_seconds']for r in rows if r['full_sweep']),default=None),comparison='Measured full fast sweeps versus same-data25s original-engine prefix rate extrapolation; historical1203 counters separate. No full original sweep is claimed.')
def main():
 clock('stage1_controls_start');build();ds={c['name']:c for c in designs()};controls_rows=[];sweeps=[]
 for di,name in enumerate(ORDER):
  clock('stage1_controls_'+name);began=time.monotonic()
  try:c=controls(ds[name],di)
  except Exception as e:
   dump('SOUNDNESS_FAILURE_'+name,dict(exception=repr(e),seconds=time.monotonic()-began,drop=True));c=dict(name=name,status='DROPPED',reason=repr(e))
  controls_rows.append(c);dump('CONTROLS3_1206',dict(rows=controls_rows,passing=[r['name']for r in controls_rows if r['status']=='PASS'],Eye_imports=0))
  if c['status']=='PASS':sweeps.append(measure(ds[name],di));dump('SWEEPS3_1206',dict(rows=sweeps,eligible=[r['name']for r in sweeps if r['eligible']],Eye_imports=0))
 clock('stage1_complete');checkpoint('stage1 exact quotient sound prefilter controls and synthetic sweeps')
if __name__=='__main__':main()
