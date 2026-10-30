from common397 import *
from triangle397 import triangle_audit
import csv,itertools,math,statistics,collections

def returns(S):
 counts=[0]*32
 for a,b in itertools.combinations(S,2):
  d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
  if not 0<d<min(len(a),len(b)):continue
  for k in range(1,min(33,len(a)-d,len(b)-d)):counts[k-1]+=a[d+k]==b[d+k]
 n=sum(counts);return n,sum(counts[:8])/n if n else None

def repeats(S):
 hits=[0]*16;n=sum(len(s)-1 for s in S)
 for s in S:
  for t in range(1,len(s)):
   gap=next((j for j in range(1,min(t,16)+1) if s[t-j]==s[t]),17)
   for k in range(gap,17):hits[k-1]+=1
 return [x/n for x in hits]

def main():
 begin=clock('Stage1 packet census')
 inputs=[];out=[]
 spec=[('370',Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon22_s2_late_returns_20261030'),['pilot','main'],['K0','LF4','TC4']),('381',Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030'),['pilot','main'],['K0','LF4','TC4','TC5','TC6','TC7']),('386',ROOT/'results/marathon23_late_returns_no_reader_20261030',['pilot'],['K0','LF4','AS8','LC8','EQ8','CW8'])]
 for study,base,stages,arms in spec:
  manifest=read(base/'GENERATED_MANIFEST.json')
  for stage in stages:
   path=base/'generated'/f'{stage}_packets.jsonl';scores=base/'generated'/f'{stage}_scores.jsonl'
   for p in [path,scores]:
    z=pin(p);matches=[q for q in manifest['files'] if q['path'].endswith('generated/'+p.name)]
    assert len(matches)==1,(p,matches)
    assert all(z[k]==matches[0][k] for k in ['sha256','bytes']),p
    inputs.append(z)
   sb={(s['trial'],s['id']):s for s in rows(scores)}
   for q in rows(path):
    arm=q['id'].removesuffix('_NULL')
    if arm not in arms:continue
    s=sb[q['trial'],q['id']];r,e=returns(q['S'])
    assert r==s['S2'] and e==s['E8']
    t=triangle_audit(q);assert t['best']==s['triangle_agreements'] and t['bad']==0
    best=max(t['triangles'],key=lambda x:(x['support'],x['overlap_length']),default=None)
    S=t['best'];L=best['overlap_length'] if best else 0
    rho=repeats(q['S'])
    out.append(dict(study=study,stage=stage,trial=q['trial'],language=q['language'],arm=q['id'],control=q['control'],E8=e,S2=r,support=S,L=L,delta=S/L if L else None,triangles=len(t['triangles']),**{f'rho{k}':rho[k-1] for k in range(1,17)}))
   print(study,stage,'done',flush=True)
 fields=list(out[0])
 with (OUT/'GROUPS.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator="\n");w.writeheader();w.writerows(out)
 by={(x['study'],x['stage'],x['trial'],x['arm']):x for x in out}
 paired=[]
 for x in out:
  if x['arm'].removesuffix('_NULL')=='K0':continue
  k=by[x['study'],x['stage'],x['trial'],'K0_NULL' if x['control'] else 'K0']
  valid=x['support']>0 and k['support']>0
  z={a:x[a] for a in ['study','stage','trial','language','arm','control']}
  z.update(valid=valid,arm_zero=x['support']==0,K0_zero=k['support']==0)
  if valid:
   gs=math.log(x['support']/k['support']);gl=math.log(x['L']/k['L']);gd=math.log(x['delta']/k['delta'])
   assert abs(gs-gl-gd)<1e-12
   z.update(log_support=gs,log_length=gl,log_density=gd)
  paired.append(z)
 with (OUT/'DECOMPOSITION.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(paired[0])+['log_support','log_length','log_density'],lineterminator="\n");w.writeheader();w.writerows(paired)
 power=[p for p in paired if p['study']=='370' and p['stage']=='main' and p['arm']=='LF4'][:8]
 signs=sum(p['valid'] and p['log_density']<0 for p in power)
 summaries=[]
 for study,stage,arm in dict.fromkeys((x['study'],x['stage'],x['arm']) for x in out):
  xx=[x for x in out if (x['study'],x['stage'],x['arm'])==(study,stage,arm)]
  pp=[p for p in paired if (p['study'],p['stage'],p['arm'])==(study,stage,arm)]
  zz=dict(study=study,stage=stage,arm=arm,n=len(xx),no_triangle=sum(x['L']==0 for x in xx))
  for key in ['E8','S2','support','L','delta',*[f'rho{k}' for k in range(1,17)]]:
   v=[x[key] for x in xx if x[key] is not None];zz[key]=statistics.median(v) if v else None
  good=[p for p in pp if p['valid']]
  if pp:
   zz['positive_pairs']=len(good);zz['zero_pairs']=len(pp)-len(good)
   for key in ['log_support','log_length','log_density']:zz['mean_'+key]=statistics.mean(p[key] for p in good) if good else None
   # Shares use aggregate signed log differences. Negative shares identify compensation.
   den=zz['mean_log_support']
   zz['length_share']=zz['mean_log_length']/den if den else None
   zz['density_share']=zz['mean_log_density']/den if den else None
   zz['negative_density']=sum(p['log_density']<0 for p in good)
  summaries.append(zz)
 save('INPUTS.json',dict(files=inputs,triangle_counter=pin(OUT/'triangle397.py'),counter_source=pin(ROOT/'results/marathon23_late_returns_no_reader_20261030/triangle.py'),read_only_other_clones=True))
 save('STAGE1.json',dict(status='COMPLETE',groups=len(out),power=dict(n=8,negative_density=signs,pass_=signs>=7,records=power),summaries=summaries,interpretation='confirmatory descriptive' if signs>=7 else 'EXPLORATORY: failed prespecified power check',zero_policy='No invented density or log at zero; zero cases remain in GROUPS and medians; positive-pair shares conditional.'))
 clock('Stage1 checkpoint')
if __name__=='__main__':main()
