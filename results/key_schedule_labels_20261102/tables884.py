from parta884 import *
import numpy as np
def tables():
 clock('tables_before');rs=list(lines(G/'a_pilot/rows.jsonl'));summary=summarize(rs);comparisons={};seed={};anchor={};extra={};eye=read(ROOT/'results/marathon51_20261102/EYE_COMPARATOR.json')['values']
 for arm in ARMS:
  for text in TEXTS:
   name=arm+'_'+text;v=[r for r in rs if r['id']==name];ref=summary['REF_'+text+'/all'];a=summary[name+'/all'];ev={}
   for event in ('LATE5','CMm5'):
    k=a['events'][event];j=ref['events'][event];ev[event]=float(fisher_exact([[k,a['n']-k],[j,ref['n']-j]]).pvalue)
   comparisons[name]=dict(two_sided_Fisher_vs_REF=ev,n=a['n'],null_p=read(D/'A_PILOT.json')['pairs'].get(name,{}).get('p'),below_half_CP_p=read(D/'A_PILOT.json')['bounds'].get(name,{}).get('p'))
   extra[name]=dict(E8_eye_placement=float(np.mean([r['E8']<=eye['E8']for r in v])),Omega_eye_placement=float(np.mean([r['Omega']<=eye['Omega']for r in v])))
   if arm=='SEED':seed[text]=comparisons[name]
   if arm=='CL1':
    periods=[r['period']['order']for r in v];ties=[sum(r['ties'][j]for r in v)for j in(0,1)]
    extra[name].update(periods=dict(collections.Counter(periods)),period_median=float(np.median(periods)),period_range=[min(periods),max(periods)],ties=ties,tie_rate=ties[0]/ties[1])
 for step,counts in [('877',(327,49)),('873',(269,45)),('870',(306,52))]:
  a=summary['REF_SB3L/all'];anchor[step]={e:dict(historical_count=j,historical_n=1024,pilot_count=a['events'][e],pilot_n=128,p=float(fisher_exact([[a['events'][e],128-a['events'][e]],[j,1024-j]]).pvalue))for e,j in zip(('LATE5','CMm5'),counts)}
 build=read(D/'B_BUILD.json');raw=9*math.log2(83)+1018*math.log2(82);prefix=918*math.log2(83);plain=1027*math.log2(27)
 arithmetic=dict(no_double_cipher_bits=raw,unconstrained_cipher_bits=1027*math.log2(83),prefix_distinct_nodes=918,prefix_cipher_bits=prefix,plaintext_bits=plain,label_bits=math.lgamma(84)/math.log(2),margins=[prefix-plain,raw-plain],qualification='Upper counts, not observed independent information or a uniqueness/search theorem. Prefix-node918premise from867; no-double paths use9initial83choices and1018successive82choices.')
 write(D/'TABLES.json',dict(stage='pilot only; main gated off',n=128,summary=summary,comparisons=comparisons,SEED_vs_REF=seed,REF_SB3L_anchors=anchor,placements_and_CL1=extra,arithmetic=arithmetic))
 checkpoint('tables_complete',cells=len(summary),seed_pass=all(p>.002 for z in seed.values()for p in z['two_sided_Fisher_vs_REF'].values()))
if __name__=='__main__':tables()
