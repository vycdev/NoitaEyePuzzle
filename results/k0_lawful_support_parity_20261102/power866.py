"""Conditional whole-rule power with the actual two-look selector/final rule."""
from common866 import *
from decision866 import *
from tables866 import rows,build,render_tables
def primitives_arrays(cells,nulln):
 counts={a:int(cells[a][:,0].sum()) for a in NULL_PARENTS};K=max(NULL_PARENTS,key=lambda a:(counts[a],a=='K0P_F1L'));pairs={}
 for a in NULL_PARENTS:
  for b in [a.replace('K0P','K0'),a+'_NULL','I_ARC']:
   n=min(len(cells[a]),len(cells[b]));q={}
   for j,e in enumerate(['CMm5','LATE5']):
    x=cells[a][:n,j].astype(bool);y=cells[b][:n,j].astype(bool);w=int((x&~y).sum());l=int((y&~x).sum());q[e]=dict(p=tail(w,l),p_reverse=tail(l,w),wins=w,losses=l,n=n)
   pairs[a+':'+b]=q
 return dict(K=K,corner_counts=counts,pairs=pairs,Omega={a:place(cells[a][:,2],60/132) for a in NULL_PARENTS})
def power(rs,n,nn,reps=2000):
 ids=PRIMARY+[a+'_NULL' for a in NULL_PARENTS];by={a:{r['trial']:r for r in rs if r['id']==a} for a in ids};allts=sorted(by['I_ARC']);nts=sorted(by[NULL_PARENTS[0]+'_NULL'])
 full={lang:[t for t in allts if by['I_ARC'][t]['language']==lang] for lang in ['en','fi']};nulls={lang:[t for t in nts if by['I_ARC'][t]['language']==lang] for lang in ['en','fi']}
 arrays={a:{lang:np.asarray([[by[a][t][f] for f in ['CMm5','LATE5','Omega']] for t in (nulls if a.endswith('_NULL') else full)[lang]],float) for lang in ['en','fi']} for a in ids}
 # Separate arrays for primary tuples on the null-cohort trials preserve joins.
 joined={a:{lang:np.asarray([[by[a][t][f] for f in ['CMm5','LATE5','Omega']] for t in nulls[lang]],float) for lang in ['en','fi']} for a in PRIMARY}
 out={};rng=np.random.default_rng(866500000+n)
 for alt in ['JOINS','MISSES']:
  labels=Counter();chosen=Counter()
  for it in range(reps):
   cells={a:np.empty((nn if a.endswith('_NULL') else n,3),float) for a in ids}
   for parity,lang in enumerate(['en','fi']):
    common=rng.integers(0,len(full[lang]),n//2);nc=rng.integers(0,len(nulls[lang]),nn//2)
    for a in PRIMARY:
     cells[a][parity::2]=arrays[a][lang][common];cells[a][parity:nn:2]=joined[a][lang][nc]
    for a in NULL_PARENTS:cells[a+'_NULL'][parity::2]=arrays[a+'_NULL'][lang][nc]
    for a in NULL_PARENTS:
     donor='I_ARC' if alt=='JOINS' else a.replace('K0P','K0')
     cells[a][parity::2]=arrays[donor][lang][rng.integers(0,len(full[lang]),n//2)]
   z=primitives_arrays(cells,nn);labels[decide(z)]+=1;chosen[z['K']]+=1
  target='K0P_'+alt;k=labels[target];out[alt]=dict(replicates=reps,labels=dict(labels),selected=dict(chosen),power=k/reps,exact95=interval(k,reps),passes=k/reps>=.8)
 return out
def main():
 checkpoint('power_before');rs=rows('pilot');z=build('pilot');re=build('rehearsal')
 assert re['result']['label']!='FAILED_CONTROL' and re['result']['label'] in render_tables(re),'actual report path'
 # Array primitives are checked against the row path before Monte Carlo.
 nts={r['trial'] for r in rs if r['id']==NULL_PARENTS[0]+'_NULL'}
 cells={a:np.asarray([[r[f] for f in ['CMm5','LATE5','Omega']] for r in sorted([r for r in rs if r['id']==a],key=lambda r:(r['trial'] not in nts,r['trial']))],float) for a in PRIMARY+[a+'_NULL' for a in NULL_PARENTS]}
 p=primitive(rs);q=primitives_arrays(cells,64)
 assert p['K']==q['K'] and p['Omega']==q['Omega']
 for name,pair in p['pairs'].items():
  for e,v in pair.items():assert all(v[f]==q['pairs'][name][e][f] for f in ['n','wins','losses','p','p_reverse'])
 # Forecast uses the slowest measured slot, scales originals/nulls separately,
 # and includes a 25% timing margin. No main outcomes enter allocation.
 timings=[read(D/f'PILOT_COUNTS_PART{i}.json') for i in [0,1]]
 def forecast(n,report):
  return max((x['seconds']-x['timing'].get('null',0))*n/256+x['timing'].get('null',0)*1024/64 for x in timings)*1.25+(max(x['seconds'] for x in timings)*1024/256*2/5*1.25 if report else 0)
 n=4096;report=True;cuts=[]
 if forecast(n,report)>6600:report=False;cuts.append('drop report-only')
 if forecast(n,report)>6600:n=3072;cuts.append('all primaries3072')
 alloc=dict(n=n,nulln=1024,report_n=1024 if report else 0,forecast_s=forecast(n,report),cuts=cuts,main_stage_limit_s=6600)
 powers=power(rs,n,1024);passed=all(x['passes'] for x in powers.values()) and alloc['forecast_s']<=6600
 write(D/'MAIN_ALLOCATION.json',alloc);write(D/'POWER.json',dict(pass_=passed,**{'pass':passed},planned=alloc,alternatives=powers,pilot_counts={a:{e:sum(r[e] for r in rs if r['id']==a) for e in ['CMm5','LATE5']} for a in cells},rehearsal_real_report_passed=True,primitives_arrays_equal_row_path=True,conditional='Explicit JOIN equal-I_ARC and MISS equal-parent alternatives, language balanced. Not a uniform guarantee for arbitrarily small effects; pilot plug-in and null marginals uncertain.'))
 write(D/'MAIN_RULE_FREEZE.json',dict(utc=utc(),allocation=alloc,protocol_sha256=filehash(D/'PROTOCOL.json'),controls_sha256=filehash(D/'CONTROLS.json'),code={p.name:filehash(p) for p in D.iterdir() if p.suffix in ['.py','.cjs']},power_sha256=filehash(D/'POWER.json')))
 checkpoint('power_complete',powered=passed,power=powers,allocation=alloc)
 print('866_POWER',canonical(read(D/'POWER.json')),flush=True)
if __name__=='__main__':main()
