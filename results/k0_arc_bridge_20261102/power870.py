from report870 import *
def fromarrays(cells):
 groups={a:dict(n=len(v),CMm5=int(v[:,0].sum()),LATE5=int(v[:,1].sum())) for a,v in cells.items() if not a.endswith('_NULL')}
 selected=select(groups,SIDE);other=select(groups,[a for a in PRIMARY if a not in SIDE]);pairs={}
 for a in SIDE:
  for b in [a.replace('K0Q','K0P'),a+'_NULL']:
   n=min(len(cells[a]),len(cells[b]));x=cells[a][:n];y=cells[b][:n];q={}
   for j,e in enumerate(['CMm5','LATE5']):
    w=int(((x[:,j]>0)&(y[:,j]==0)).sum());l=int(((y[:,j]>0)&(x[:,j]==0)).sum());q[e]=dict(n=n,wins=w,losses=l,p=tail(w,l),p_reverse=tail(l,w))
   pairs[a+':'+b]=q
 return dict(selected=selected,best_other=other,groups=groups,pairs=pairs,Omega={a:place(cells[a][:,2].tolist(),60/132) for a in SIDE})
def run():
 checkpoint('power_before');rs=rows('pilot');z=build('pilot',require_null=False)
 arrays={a:{lang:np.asarray([[r[f] for f in ['CMm5','LATE5','Omega']] for r in sorted(rs,key=lambda r:r['trial']) if r['id']==a and r['language']==lang],float) for lang in ['en','fi']} for a in PRIMARY+[a+'_NULL' for a in SIDE]}
 rng=np.random.default_rng(870500000);out={};reps=2000;n=1024;nn=512
 # The row and array paths agree on actual pilot primitives before simulation.
 nts={r['trial'] for r in rs if r['id']==SIDE[0]+'_NULL'}
 ordered={a:np.asarray([[r[f] for f in ['CMm5','LATE5','Omega']] for r in sorted(rs,key=lambda r:(r['trial'] not in nts,r['trial'])) if r['id']==a],float) for a in arrays}
 p=primitives(rs);q=fromarrays(ordered);assert p['selected']==q['selected'] and p['Omega']==q['Omega']
 for name,events in p['pairs'].items():
  for e,v in events.items():assert all(v[f]==q['pairs'][name][e][f] for f in ['n','wins','losses','p','p_reverse'])
 bridge=[a for a in PRIMARY if factors(a)[0]=='K0Q' and (factors(a)[1]==3 or factors(a)[2]=='IRREG') and factors(a)[3] in ['F1L','FSL']]
 measured_bridge=max(bridge,key=lambda a:sum(arrays[a][l][:,1].sum() for l in ['en','fi']))
 for alt in ['K0_JOINS','K0_CANNOT']:
  labels=Counter()
  for it in range(reps):
   cells={a:np.empty((nn if a.endswith('_NULL') else n,3)) for a in arrays}
   for parity,lang in enumerate(['en','fi']):
    idx=rng.integers(0,len(arrays['I_ARC'][lang]),n//2)
    for a in PRIMARY:cells[a][parity::2]=arrays[a][lang][idx]
    for a in SIDE:
     ni=rng.integers(0,len(arrays[a+'_NULL'][lang]),nn//2);cells[a+'_NULL'][parity::2]=arrays[a+'_NULL'][lang][ni]
     donor='I_ARC' if alt=='K0_JOINS' else a.replace('K0Q','K0P')
     cells[a][parity::2]=arrays[donor][lang][rng.integers(0,len(arrays[donor][lang]),n//2)]
   labels[decide(fromarrays(cells))]+=1
  k=labels[alt];out[alt]=dict(replicates=reps,labels=dict(labels),power=k/reps,exact95=interval(k,reps),passes=k/reps>=.8)
 tt=[read(D/f'PILOT_COUNTS_PART{i}.json') for i in [0,1]]
 forecast=max(x['seconds']*8 for x in tt)*1.25+600
 alloc=dict(n=1024,null_n=512,forecast_seconds=forecast,cuts=[],main_limit_seconds=6000)
 if forecast>6000:alloc['cuts']=['FSL cells first if runtime forecast is still above100min'];alloc['forecast_warning']=True
 passed=all(v['passes'] for v in out.values()) and forecast<=6000
 write(D/'MAIN_ALLOCATION.json',alloc)
 write(D/'POWER.json',dict(**{'pass':passed},alternatives=out,measured_bridge=measured_bridge,pilot_counts={a:{e:sum(r[e] for r in rs if r['id']==a) for e in ['CMm5','LATE5']} for a in arrays},forecast=alloc,interpretation='Plug-in conditional alternatives: K0-side whole joint tuples replaced by independent measured I_ARC tuples for JOINS and own-text K0P tuples for CANNOT. All other built bridge cells retain their paired measured pilot law. Measured own-machine null marginals, selector, quarter-ratio test, Omega and first-match order are retained. No uniform guarantee for arbitrarily small or boundary effects.'))
 write(D/'MAIN_RULE_FREEZE.json',dict(utc=utc(),code={p.name:filehash(p) for p in D.iterdir() if p.suffix in ['.py','.cpp','.cjs']},protocol_sha256=filehash(D/'PROTOCOL.json'),power_sha256=filehash(D/'POWER.json'),allocation=alloc))
 checkpoint('power_complete',passed=passed,powers=out,forecast_seconds=forecast)
if __name__=='__main__':run()
