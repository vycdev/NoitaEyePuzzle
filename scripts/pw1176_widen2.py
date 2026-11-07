"""Move paid schedule choices into early shared maps before the final freeze."""
from pw1176_packets import *
from pw1176_wide import *
def main():
 clock('stage2_revision_start');old=read(R/'W_MODEL1176.json');write(R/'W_INITIAL_MODEL1176.json',old);base=old['base'];cfg=old|dict(revision=2,engine='CPP',multipliers=list(range(1,83)),powers=[e for e in range(1,82) if math.gcd(e,82)==1],body_offsets=[[0,1,2,3]]*5+[[0]]*4,source_sites='u*(a+1)^e mod83; u in1..82, e any of40 units modulo82',rank='Inherited rank construction at h=j+P*k; k in0..15',development_rationale='Initial2^28tuple family median170<250. Reallocate late-body offset bits to all nonzero multipliers and all bijective source powers; base family remains included. Selection uses synthetic controls only, before final decoder freeze.')
 cfg['mechanical_schedules']=4*16*82*40*4**5;cfg['mechanical_paid_bits']=math.log2(cfg['mechanical_schedules']);cfg['total_paid_bits']=cfg['mechanical_paid_bits']+cfg['naming_paid_bits'];cfg['counting_first_death_estimate']=cfg['total_paid_bits']/math.log2(83/27);cfg['target']=250;assert 16<=cfg['mechanical_paid_bits']<=28 and cfg['counting_first_death_estimate']>=250;write(R/'W_MODEL1176.json',cfg)
 print('REVISED_W_PAID_BITS',json.dumps(cfg),flush=True);write(R/'W_REVISION_FREEZE1176.json',dict(model=cfg,development_seed=1176200001,development_null_seed=1176250001,random_seeds=list(range(1176600500,1176600508)),controls='48 reduced complete keysets in C++ plus24 Python; two provedUNSATfaults and noinjectivitymutant; suppliedfullkey; six exact Python/C++ comparison packets.',probes=['NH24','R'],probe_cap=300,random_cap=600,fallback='If probe caps, remove free powers (fix e=5), then remove free period (fix base period), at mosttwo shrinksteps.',initial_results=pin(R/'W_RANDOM81176.json'),code=[pin(ROOT/f'scripts/{n}') for n in ('pw1176_solver.cpp','pw1176_cpp.py','pw1176_wide.py')]))
 checkpoint('stage2 revised early-map family freeze before synthetic controls')
 m=child('scripts/pw1176_cpp.py',['build'],120,'compile_cpp_final');assert m['reason']=='EXIT';op=G/'outputs/cpp_reduced.json';m=child('scripts/pw1176_cpp.py',['selftest',op],120,'cpp_reduced');assert m['reason']=='EXIT';write(R/'CPP_REDUCED1176.json',read(op));write(R/'CPP_BUILD1176.json',dict(source=pin(ROOT/'scripts/pw1176_solver.cpp'),driver=pin(ROOT/'scripts/pw1176_cpp.py'),binary=pin(G/'pw1176_solver'),runtime='os.execv replaces monitored Python PID with compiled solver; direct solver memory measured by libproc/wait4, no subprocess worker.'))
 mini=cfg|dict(periods=[13],multipliers=[1,2],powers=[3,5],body_offsets=[[0,1]]*2+[[0]]*7);cross=[]
 for i in range(6):
  rng=random.Random(1176003000+i);key=draw_key(1176003000+i,mini);sig=naming_draw(1176003000+i);pt=[[rng.randrange(27) for t in range(n)] for n in L];ct=physical_w(mini,key,sig,pt) if i%2==0 else random_packet(1176600600+i);h=[49,98,167,250,512,1027][i];ct=prefix(ct,h);spec=dict(config=mini,name=base,ct=ct,first_death=True);a=call(spec,300,f'cpp_cross_{i}',True);b=call(spec|dict(config=mini|dict(engine='PY')),300,f'py_cross_{i}',True);aa=read(ROOT/a['output']['path']);bb=read(ROOT/b['output']['path']);assert aa['status']==bb['status'] and aa.get('first_death_cell')==bb.get('first_death_cell')
  if aa['status']=='SAT':assert all(aa[k]==bb[k] for k in ('key','sigma','plaintext'))
  cross.append(dict(case=i,horizon=h,cpp=a,python=b,identical_status_death_and_selected_SAT_key=True))
 write(R/'CPP_CROSS1176.json',dict(status='PASS',rows=cross))
 faults=[]
 for i,(ct,crib) in enumerate([([[0],[0]],[[0],[1]]),([[0],[1]],[[0],[0]])]):
  rr=call(dict(config=cfg,name=base,ct=ct,crib=crib),120,f'w_revised_fault_{i}',True);assert rr['status']=='UNSAT';faults.append(rr)
 rng=random.Random(1176004000);key=draw_key(1176004000,cfg);sig=naming_draw(1176004000);pt=[[rng.randrange(27) for t in range(n)] for n in L];ct=physical_w(cfg,key,sig,pt);rr=call(dict(config=cfg,name=base,ct=ct,sigma=sig,supplied=key),120,'w_revised_fullkey',True);assert read(ROOT/rr['output']['path'])['plaintext']==pt;write(R/'W_REVISED_CONTROLS1176.json',dict(status='PASS',faults=faults,no_injectivity_mutant_caught=True,fullkey=rr,correct=1027,reduced=pin(R/'CPP_REDUCED1176.json'),cross=pin(R/'CPP_CROSS1176.json')))
 book=read(R/'SOURCES1176.json')['books'][10]['book'];probes=[]
 for shrink in range(3):
  if shrink:
   if shrink==1:cfg['powers']=[5]
   else:cfg['periods']=[DESIGNS[base]]
   cfg['mechanical_schedules']=len(cfg['periods'])*16*len(cfg['multipliers'])*len(cfg['powers'])*math.prod(map(len,cfg['body_offsets']));cfg['mechanical_paid_bits']=math.log2(cfg['mechanical_schedules']);cfg['total_paid_bits']=cfg['mechanical_paid_bits']+cfg['naming_paid_bits'];cfg['counting_first_death_estimate']=cfg['total_paid_bits']/math.log2(83/27);cfg['shrink']=shrink;write(R/'W_MODEL1176.json',cfg);write(R/f'W_SHRINK_FREEZE1176_{shrink}.json',dict(config=cfg,reason='Previous exposed probe capped; drop one predeclared freed part.'));checkpoint('stage2 predeclared shrink '+str(shrink))
  p=produce(base,1176200001,1176250001,book,f'w_revised_dev_{shrink}',True);aa=read(ROOT/p['answer']['path']);current=[]
  for rung in ('NH24','R'):
   rr=call(dict(config=cfg,name=base,ct=aa['ciphertext'],crib=crib_for(rung,aa)),300,f'w_revised_probe_{shrink}_{rung}',True);rr['grade']=grade_row(rr,p,True);current.append(dict(rung=rung,result=rr))
  probes.append(dict(shrink=shrink,packet=p,probes=current));write(R/'W_REVISED_DEVELOPMENT1176.json',dict(history=probes))
  if not any(x['result']['status']=='CAPPED' for x in current):break
 rows=[]
 for i in range(8):
  seed=1176600500+i;rr=call(dict(config=cfg,name=base,ct=random_packet(seed),first_death=True),600,f'w_revised_random8_{i}',True);rows.append(dict(seed=seed,result=rr));write(R/'W_FINAL_RANDOM81176.json',dict(rows=rows,config=cfg))
 vals=sorted(r['result']['first_death_cell'] for r in rows if r['result']['first_death_cell'] is not None);summary=dict(exact=len(vals),min=min(vals) if vals else None,median=(vals[3]+vals[4])/2 if len(vals)==8 else None,max=max(vals) if vals else None,target=250,target_met=len(vals)==8 and (vals[3]+vals[4])/2>=250);write(R/'W_FINAL_RANDOM81176.json',dict(rows=rows,config=cfg,summary=summary));clock('stage2_revision_complete',summary=summary);checkpoint('stage2 revised widened family exact controls probes and8random horizons')
if __name__=='__main__':main()
