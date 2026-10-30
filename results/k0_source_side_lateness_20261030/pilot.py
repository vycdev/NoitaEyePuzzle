from study import *
def power(ss):
 nat={s['trial']:s for s in ss if s['id']=='NAT'};plant={s['trial']:s for s in ss if s['id']=='PLANT'}
 shifts=[plant[t]['E8']-nat[t]['E8'] for t in nat];rng=random.Random(398060000);est=[]
 bylang=[[t for t in nat if nat[t]['language']==l] for l in ('en','fi')]
 for _ in range(2000):est.append(statistics.mean(shifts[list(nat).index(rng.choice(pool))] for pool in bylang for t in pool))
 interval=distribution(est)['central95'];physical=dict(paired_shifts=shifts,mean_shift=statistics.mean(shifts),bootstrap95_mean_shift=interval,median_shift=statistics.median(shifts),detected=interval[1]<0,at_least_point10=statistics.median(shifts)<=-.10)
 # A literal .10 score plant, kept separate from the realizable source plant.
 raw=[]
 for j,t in enumerate(nat):
  for a,early in [('NAT',40+j),('PLANT',30+j)]:
   v=copy.deepcopy(nat[t]);v['lag_counts']=[0]*64;v['opportunities']=[360]*64
   for k in range(early):v['lag_counts'][k%8]+=1
   for k in range(100-early):v['lag_counts'][8+k%24]+=1
   v.update(S2=100,E8=early/100)
   for suffix in ('','_NULL'):raw.append(dict(id=a+suffix,trial=t,stage='power_instrument',language=nat[t]['language'],control=bool(suffix),artificial=True,measurements=v))
 z,ps=export_finalize(raw,['NAT','PLANT'],list(nat),GEN/'power_instrument');dd=[next(s for s in ps if s['id']=='PLANT' and s['trial']==t)['E8']-next(s for s in ps if s['id']=='NAT' and s['trial']==t)['E8'] for t in nat]
 assert all(abs(d+.10)<1e-12 for d in dd)
 baseline=statistics.median(s['E8'] for s in nat.values());ok=.38<=baseline<=.52 and physical['detected'] and physical['at_least_point10']
 return dict(status='PASS' if ok else 'FAILED_CONTROL',baseline_E8=baseline,baseline_band=[.38,.52],physical_late_source_plant=physical,serialized_point10_instrument=dict(paired_shift=dd,detected=True,scope='Score-only measurement sensitivity; not physical source power.'),main_authorized=ok)
if __name__=='__main__':
 clock('Stage2 before frozen pilot')
 for x in read(OUT/'PILOT_FREEZE.json')['pins']:assert pin(x['path'])==x
 z,ss=stage('pilot',balanced(398100000,8),ARMS);p=power(ss);save(OUT/'POWER.json',p)
 save(OUT/'SELECTION.json',dict(selected=ARMS if p['main_authorized'] else [],rule='All eight arms advance if full pilot physics/frequency/null checks pass and the mandatory baseline/physical late-source power gate passes; no outcome-based arm pruning.'))
 print(json.dumps(p));clock('Stage2 pilot/power checkpoint')
