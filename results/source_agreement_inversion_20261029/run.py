"""Frozen grid runner, verification, exact paired sign power and conditional pilot."""
from common import *
import ast,collections,subprocess,types
from law_v2 import forecast
from scipy.stats import binom,binomtest
V=load('independent252',ROOT/'results/tc_late_onset_20261029/independent.py')
Onset=load('onset252',ROOT/'results/tc_late_onset_20261029/onset.py')
def card():
 # The scorer's imported SCALARS card is irrelevant to this task. Do not open
 # its extra Eye-reference file; retain score functions and published floors.
 p=ROOT/'scripts/marathon8b_card_20261029.py';tree=ast.parse(p.read_text())
 tree.body=[z for z in tree.body if not(isinstance(z,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='SCALARS' for x in z.targets))]
 m=types.ModuleType('card252');m.__file__=str(p);exec(compile(tree,str(p),'exec'),m.__dict__);return m
C=card()
def verify_seal():
 assert (OUT/'PROTOCOL.sha256').read_text().split()[0]==sha((OUT/'PROTOCOL.json').read_bytes())
 p=read('PROTOCOL.json')
 for x in p['code']+p['book_pins']+[p['input_closure']]:assert pin(ROOT/x['path'])==x,x['path']
 for x in read('INPUT_CLOSURE.json')['files']:assert pin(ROOT/x['path'])==x,x['path']
 return p
def generate(stage,base,n,cells):
 clock(stage+' before generation');p=verify_seal()
 jobs=[dict(stage=stage,index=i,trial=t,cell=cell) for cell in cells for i,t in enumerate(balanced(base,n))]
 src=GEN/(stage+'_jobs.json');dst=GEN/(stage+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n')
 remaining=CAP-clock(stage+' before single worker')['charged_awake_seconds']-600
 with (GEN/(stage+'.log')).open('x') as log:
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),str(src),str(dst),str(time.time()+remaining)],cwd=ROOT,env=env(),stdout=log,stderr=log,timeout=remaining,check=True)
 allowed={str((ROOT/x['path']).resolve()) for x in read('INPUT_CLOSURE.json')['files']}|{str(src.resolve())}
 actual=set(json.loads(Path(str(dst)+'.IO.json').read_text())['files']);assert actual<=allowed,actual-allowed
 save(stage.upper()+'_GENERATION.json',dict(status='PASS',groups=len(jobs),packets=2*len(jobs),files=[pin(src),pin(dst)],runtime_reads_within_sealed_closure=True))
 clock(stage+' generated checkpoint');return rows(dst)
def physical(q):
 assert V.decode(q)==q['pt']
 for seq,saved in zip(q['pt'],q['S']):
  d=q['key']['deck'][:];out=[]
  for a in seq:
   out.append(d[q['key']['read'][a]]);d=V.scatter(d,q['key']['actions'][a])
  assert out==saved
 assert len(q['S'])==9 and sum(map(len,q['S']))==1027
 assert all(x!=y for s in q['S'] for x,y in zip(s,s[1:]));assert all(0<=x<83 for s in q['S'] for x in s)
def score(stage,qs):
 clock(stage+' before conditional forecasts and all-packet physical replay')
 forecasts=[]
 for q in qs:
  physical(q);forecasts.append(dict(cell=q['cell']['id'],index=q['index'],arm=q['arm'],trial=q['trial'],forecast=forecast({**q['key'],'id':'TB3'},q['pt'])))
 fp=GEN/(stage+'_forecasts.jsonl')
 with fp.open('x') as f:
  for z in forecasts:f.write(json.dumps(z)+'\n')
 save(stage.upper()+'_FORECAST_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),conditional_forecasts=pin(fp),outcomes_not_yet_aggregated=True,independent_population_prediction=False))
 clock(stage+' forecasts sealed before outcome aggregation')
 out=[];checks=[];maxerr=0.
 for k,(q,f) in enumerate(zip(qs,forecasts)):
  s,m=C.score(q);o=Onset.recount(q['S']);assert o['S2']==q['values']['S2']
  assert o['S2']==f['forecast']['S2'] and o['bins'][:4]==f['forecast']['bins'] and o['E8']==f['forecast']['E8']
  s.update(cell=q['cell']['id'],index=q['index'],arm=q['arm'],trial=q['trial'],language=q['language'],book=q['book']['id'],S2=o['S2'],E8=o['E8'],bins=o['bins'][:4],F_late=o['bins'][3]/o['S2'] if o['S2'] else None,C6=q['values']['C6'],repeat_positions=q['repeat_map']['positions_constrained'],repeat_classes=q['repeat_map']['nontrivial_classes'],plaintext_X2=V.pearson([a for i,seq in enumerate(q['pt']) for a in seq[OPEN[i]:]],len(q['key']['read'])),predicted=f['forecast'])
  if q['index'] in [0,1] and (q['cell']['id'] in [0,7,14,23]):
   indep=V.measure(q,OPEN);err=max(abs(v-s[name]) for name,v in indep.items() if v is not None);assert err<1e-9;maxerr=max(maxerr,err)
   checks.append(dict(cell=q['cell']['id'],index=q['index'],arm=q['arm'],max_scalar_error=err,all_bins_equal=True))
  if q['arm']=='candidate':
   bits=q['mask'];edits=sum(sum(a) for a in bits);eligible=sum(d['eligible'] for d in q['mask_details'])
   runs=[];uncensored=[]
   for i,b in enumerate(bits):
    at=OPEN[i]+1
    while at<len(b):
     if not b[at]:at+=1;continue
     start=at
     while at<len(b) and b[at]:at+=1
     runs.append(at-start)
     if start>OPEN[i]+1 and at<len(b):uncensored.append(at-start)
   s.update(mask_occupancy=edits/eligible,mask_run_mean=statistics.mean(runs) if runs else 0,mask_uncensored_run_mean=statistics.mean(uncensored) if uncensored else None)
  out.append(s)
  if (k+1)%64==0:clock(stage+' score '+str(k+1)+'/'+str(len(qs)))
 with (GEN/(stage+'_scores.jsonl')).open('x') as f:
  for s in out:f.write(json.dumps(s)+'\n')
 save(stage.upper()+'_VERIFICATION.json',dict(status='PASS',packets=len(qs),producer_roundtrip_characters=1027*len(qs),independent_scatter_decode_and_forward_characters=1027*len(qs),independent_recounts=len(checks),max_scalar_error=maxerr,receipts=checks,guard_firings=0,conditional_law_exact_packets=len(out)))
 clock(stage+' score/replay checkpoint');return out
def summary(xs):
 z={k:dist([s[k] for s in xs]) for k in ['S2','E8','b','C6','F_late','repeat_positions','repeat_classes','plaintext_X2','flatness','bc','T_b','T_bc','EW_b']}
 z.update(n=len(xs),bins=[dist([s['bins'][k] for s in xs]) for k in range(4)],doubles=sum(s['doubles'] for s in xs))
 z['structure']={k:dict(hits=sum(s['hits'][k] is True for s in xs),unknown=sum(s['hits'][k] is None for s in xs),required=math.ceil(.1*len(xs))) for k in C.THRESHOLDS}
 z['six_floors']=all(v['hits']>=v['required'] for v in z['structure'].values())
 z['feasible']=inside(z['S2'],66) and inside(z['E8'],.227) and z['E8']['median']<=.30 and z['b']['median']>=110.904 and z['doubles']==0
 z['law']={k:dist([s['predicted'][k] for s in xs]) for k in ['S2','E8']}
 z['law']['bins']=[dist([s['predicted']['bins'][k] for s in xs]) for k in range(4)]
 z['law']['S2_within20']=abs(z['law']['S2']['median']-z['S2']['median'])<=.2*z['S2']['median']
 z['law']['bin_within20']=[abs(z['law']['bins'][k]['median']-z['bins'][k]['median'])<=.2*z['bins'][k]['median'] for k in range(4)]
 if 'mask_occupancy' in xs[0]:
  for k in ['mask_occupancy','mask_run_mean','mask_uncensored_run_mean']:z[k]=dist([s[k] for s in xs])
 return z
def pilot():
 p=verify_seal();cells=[c for c in p['cells'] if c['status']=='RUNNABLE'];ss=score('grid_pilot_v2',generate('grid_pilot_v2',252020000,4,cells))
 out={str(c['id']):summary([s for s in ss if s['cell']==c['id'] and s['arm']=='candidate']) for c in cells}
 contrasts=[]
 for e in [.05,.15,.3,.5,.7]:
  ids=[next(c['id'] for c in cells if (c['e'],c['L'],c['d'])==(e,12,d)) for d in [0,-.5]]
  contrasts.append(out[str(ids[1])]['F_late']['median']-out[str(ids[0])]['F_late']['median'])
 delta=statistics.mean(contrasts);sd=statistics.stdev(z['F_late']['median'] for z in out.values());passed=abs(delta)>sd
 save('GRID_PILOT.json',dict(status='PASS' if passed else 'CAPABILITY FAIL',cells=out,positive_control=dict(paired_cell_median_changes=contrasts,average_change=delta,cell_to_cell_sd=sd,pass_control=passed),runnable_cells=len(cells),impossible_cells=[c for c in p['cells'] if c['status']=='IMPOSSIBLE']))
 clock('Stage2 pilot/runtime/positive-control checkpoint '+str(passed))
def power_exact(deltas,n):
 wins=sum(d<0 for d in deltas);loss=sum(d>0 for d in deltas);ties=len(deltas)-wins-loss;rho=(wins+loss)/len(deltas);theta=wins/(wins+loss) if wins+loss else .5
 power=0.;critical=[]
 for m in range(n+1):
  ks=[k for k in range(m+1) if binom.sf(k-1,m,.5)<.01]
  if ks:power+=binom.pmf(m,n,rho)*binom.sf(min(ks)-1,m,theta);critical.append([m,min(ks)])
 return dict(n=n,power=float(power),grid_wins=wins,grid_losses=loss,grid_ties=ties,non_tie_probability=rho,conditional_decrease_probability=theta,mean_delta=statistics.mean(deltas),variance=statistics.variance(deltas),critical=critical)
def main_grid():
 p=verify_seal();cells=[c for c in p['cells'] if c['status']=='RUNNABLE'];ss=score('grid',generate('grid',252100000,16,cells));out={};selection=[]
 for c in cells:
  xs=[s for s in ss if s['cell']==c['id'] and s['arm']=='candidate'];z=summary(xs);z['first8']=summary(xs[:8]);z['other8']=summary(xs[8:]);out[str(c['id'])]=z
  joint=sum(s['S2']>=66 and s['E8'] is not None and s['E8']<=.227 and s['b']>=110.904 for s in xs[:8]);contain=sum([inside(z['first8']['S2'],66),inside(z['first8']['E8'],.227),inside(z['first8']['b'],110.904)])
  selection.append(((-joint,-contain,c['id']),c['id']))
 feasible=[int(k) for k,z in out.items() if z['feasible']];confirmed=[i for _,i in sorted(selection) if i in feasible and out[str(i)]['first8']['feasible'] and out[str(i)]['other8']['feasible']]
 below=[(z['bins'][3]['median'],int(k)) for k,z in out.items() if z['E8']['median'] is not None and z['E8']['median']<=.227]
 packets=[s for s in ss if s['arm']=='candidate' and s['E8'] is not None and s['E8']<=.227];best=max(packets,key=lambda s:s['bins'][3]) if packets else None
 envelope=dict(cell_envelope=max(below) if below else None,qualifying_cells=[i for _,i in below],packet_max={k:best[k] for k in ['cell','index','trial','S2','E8','b','C6','bins']} if best else None,qualifying_packets=len(packets),scope='Finite observed grid envelope only; no universal upper bound or extrapolation from the conditional law identity.')
 result=dict(status='COMPLETE',cells=out,feasible_cells=feasible,confirmed_cells=confirmed,selected=confirmed[0] if confirmed else None,law_accuracy=[sum(z['law']['S2_within20'] for z in out.values()),len(out)],bin_accuracy=[sum(sum(z['law']['bin_within20']) for z in out.values()),4*len(out)],envelope=envelope,impossible_cells=[c for c in p['cells'] if c['status']=='IMPOSSIBLE'])
 save('GRID.json',result)
 if not feasible:label='INFEASIBLE';reason='No valid source-grid cell satisfies frozen feasibility.'
 elif not read('GRID_PILOT.json')['positive_control']['pass_control']:label='CAPABILITY FAIL';reason='Pilot drift positive control failed; Stage3 blocked by frozen rule.'
 elif not confirmed:label='CAPABILITY FAIL';reason='No feasible cell confirms in the untouched second8.'
 else:label='PENDING_POWER';reason='Proceed to predeclared power check.'
 if label=='PENDING_POWER':
  chosen=confirmed[0];ca=sorted([s for s in ss if s['cell']==chosen and s['arm']=='candidate'],key=lambda s:s['index']);ba=sorted([s for s in ss if s['cell']==chosen and s['arm']=='TB3-S0'],key=lambda s:s['index']);d=[a['E8']-b['E8'] for a,b in zip(ca,ba) if a['E8'] is not None and b['E8'] is not None]
  pw=[power_exact(d,n) for n in [32,48]];n=next((z['n'] for z in pw if z['power']>=.80),None);save('POWER.json',dict(selected=chosen,checks=pw,selected_n=n,qualification='Empirical plug-in paired-sign power from16 grid pairs, uncertain; not a power guarantee.'))
  if n is None:label='CAPABILITY FAIL';reason='Estimated power below.80 at both32 and48 pairs.'
  else:
   cell=next(c for c in cells if c['id']==chosen);ps=score('paired_pilot',generate('paired_pilot',252200000,n,[cell]));a=[s for s in ps if s['arm']=='candidate'];b=[s for s in ps if s['arm']=='TB3-S0'];d=[x['E8']-y['E8'] for x,y in zip(a,b)];wins=sum(x<0 for x in d);losses=sum(x>0 for x in d);pv=binomtest(wins,wins+losses,.5,alternative='greater').pvalue if wins+losses else 1.;z=summary(a)
   passed=z['six_floors'] and z['doubles']==0 and inside(z['S2'],66) and z['b']['median']>=110.904 and pv<.01
   save('PAIRED_PILOT.json',dict(status='CANDIDATE SOURCE LAW' if passed else 'NONE',n=n,cell=cell,candidate=z,baseline=summary(b),decreases=wins,increases=losses,ties=n-wins-losses,sign_p=float(pv),paired_E8_delta=dist(d),pass_binding=passed));label='CANDIDATE SOURCE LAW' if passed else 'NONE';reason='Fresh binding pilot completed.'
 save('DECISION.json',dict(label=label,reason=reason,stage3_ran=(OUT/'PAIRED_PILOT.json').exists(),grid_feasible_cells=feasible,positive_control_pass=read('GRID_PILOT.json')['positive_control']['pass_control']))
 clock('Stage2 main/Stage3 conditional checkpoint '+label)
def replay():
 clock('Verification before four-seed complete replay');verify_seal();qs=rows(GEN/'grid_packets.jsonl');selected=[q for q in qs if q['arm']=='candidate' and q['cell']['id']==0 and q['index'] in [0,1,8,9]];jobs=[{k:q[k] for k in ['stage','index','trial','cell']} for q in selected]
 src=GEN/'replay_jobs.json';dst=GEN/'replay_packets.jsonl';src.write_text(json.dumps(jobs)+'\n')
 with (GEN/'replay.log').open('x') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),str(src),str(dst),str(time.time()+300)],cwd=ROOT,env=env(),stdout=log,stderr=log,check=True,timeout=300)
 original={(q['cell']['id'],q['trial'],q['arm']):q for q in qs}
 for q in rows(dst):assert q==original[q['cell']['id'],q['trial'],q['arm']]
 save('REPLAY.json',dict(status='PASS',seeds=4,paired_packets=8,complete_packet_objects_equal=True,jobs=jobs))
 clock('Verification four-seed replay checkpoint PASS')
if __name__=='__main__':globals()[sys.argv[1]]()
