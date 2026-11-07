from pw1176_packets import *
from pw1176_wide import *
def make_config(base,shrink=0):
 cfg=dict(base=base,periods=[13,17,19,23],multipliers=list(range(1,16//(4**shrink)+1)),offsets=[0,1,2,3],source_order=ABC,source_sites='u*(a+1)^5 mod83',pre49='phase=t modP, identical for all bodies',post49='phase=(t-ALIGN[b]+offset[b])modP; inherited public body chart',rank='Inherited rank construction at h=j+P*k; k in0..15',naming='One arbitrary common S83 glyph permutation',shrink=shrink)
 cfg['mechanical_schedules']=len(cfg['periods'])*16*len(cfg['multipliers'])*len(cfg['offsets'])**9;cfg['mechanical_paid_bits']=math.log2(cfg['mechanical_schedules']);cfg['naming_paid_bits']=math.lgamma(84)/math.log(2);cfg['total_paid_bits']=cfg['mechanical_paid_bits']+cfg['naming_paid_bits'];cfg['counting_first_death_estimate']=cfg['total_paid_bits']/math.log2(83/27);cfg['counting_caveat']='First-moment paid-key union-count crossover, not a prediction theorem for median first death. Aliases and repeated-symbol conflicts can make the actual horizon much earlier.';cfg['target']=max(250,read(R/'BASE_SELECTION1176.json')['row']['eye']['first_death_cell']);return cfg
def main():
 clock('stage2_start');base=read(R/'BASE_SELECTION1176.json')['selected'];book=read(R/'SOURCES1176.json')['books'][10]['book'];history=[]
 for shrink in range(3):
  cfg=make_config(base,shrink);assert 16<=cfg['mechanical_paid_bits']<=28;assert cfg['counting_first_death_estimate']>=cfg['target'];write(R/'W_MODEL1176.json',cfg);print('W_PAID_BITS',json.dumps(cfg),flush=True)
  write(R/f'W_DEVELOPMENT_FREEZE1176_{shrink}.json',dict(config=cfg,controls='24 complete tiny keyset enumerations, two logical UNSAT faults, no-injectivity mutant, supplied-full-key recovery and independent mathematical map replay.',probe_seed=1176200000,probe_book=book,probe_rungs=['NH24','R'],probe_cap=300,random_seeds=list(range(1176600200,1176600208)),random_cap=600,fallback='Only on capped exposed probe, divide multiplier choices by4, at most2shrink steps. No score-guided search.'))
  checkpoint('stage2 widened family and development controls freeze '+str(shrink))
  cp=G/f'outputs/w_controls_{shrink}.json';m=child('scripts/pw1176_controls.py',['full',cp],300,f'w_controls_{shrink}');assert m['reason']=='EXIT',m;write(R/f'W_CONTROLS1176_{shrink}.json',read(cp))
  p=produce(base,1176200000,1176250000,book,f'w_dev_{shrink}',wide=True);probes=[]
  for rung in ('NH24','R'):
   a=read(ROOT/p['answer']['path']);r=call(dict(name=base,config=cfg,ct=a['ciphertext'],crib=crib_for(rung,a)),300,f'w_probe_{shrink}_{rung}',wide=True);r['grade']=grade_row(r,p,wide=True);probes.append(dict(rung=rung,result=r))
  history.append(dict(shrink=shrink,config=cfg,packet=p,probes=probes));write(R/'W_DEVELOPMENT1176.json',dict(history=history))
  if not any(x['result']['status']=='CAPPED' for x in probes):break
  if shrink==2:print('MAXIMUM_TWO_SHRINK_STEPS_REACHED',flush=True)
 rows=[]
 for i in range(8):
  seed=1176600200+i;r=call(dict(name=base,config=cfg,ct=random_packet(seed),first_death=True),600,f'w_random8_{i}',wide=True);rows.append(dict(seed=seed,result=r));write(R/'W_RANDOM81176.json',dict(rows=rows,config=cfg))
 vals=sorted(r['result']['first_death_cell'] for r in rows if r['result']['first_death_cell'] is not None);summary=dict(exact=len(vals),min=min(vals) if vals else None,median=(vals[3]+vals[4])/2 if len(vals)==8 else None,max=max(vals) if vals else None,target=cfg['target'],target_met=len(vals)==8 and (vals[3]+vals[4])/2>=cfg['target'],at_maximum_schedule_budget=cfg['mechanical_paid_bits']==28)
 write(R/'W_RANDOM81176.json',dict(rows=rows,config=cfg,summary=summary))
 old=G/'pw1176_wide_before_cache.py'
 if old.exists():
  cp=G/'outputs/w_controls_cached.json';m=child('scripts/pw1176_controls.py',['full',cp],300,'w_controls_cached');assert m['reason']=='EXIT';write(R/'W_CONTROLS_CACHED1176.json',read(cp));a=read(ROOT/history[-1]['packet']['answer']['path']);probes=[]
  for rung in ('NH24','R'):
   rr=call(dict(name=base,config=cfg,ct=a['ciphertext'],crib=crib_for(rung,a)),300,f'w_cached_probe_{rung}',True);rr['grade']=grade_row(rr,history[-1]['packet'],True);previous=next(x['result'] for x in history[-1]['probes'] if x['rung']==rung);oo=read(ROOT/previous['output']['path']);nn=read(ROOT/rr['output']['path']);assert all(oo[k]==nn[k] for k in ('status','key','sigma','plaintext'));probes.append(dict(rung=rung,result=rr,identical_selected_key_and_text=True))
  write(R/'CACHE_CHANGE1176.json',dict(before=pin(old),after=pin(ROOT/'scripts/pw1176_wide.py'),change='Bounded deterministic phase table cache only; before DECODER_FREEZE1176. No model, key order, matching order, output or success-rule change.',controls=pin(R/'W_CONTROLS_CACHED1176.json'),probes=probes,random_calls='First development calls use uncached implementation; subsequent calls cache exact public tables. Frozen final decoder is cached; semantic controls rerun before final freeze.'))
 clock('stage2_complete',summary=summary);checkpoint('stage2 exact widened controls probes and measured random horizons')
if __name__=='__main__':main()
