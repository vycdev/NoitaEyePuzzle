from common870 import *
from decision870 import *
from tables_base870 import summary,targets
from scipy.stats import t as tdist,ttest_1samp,fisher_exact
EVENTS=['CMm','CMm5','CM5F','LATE4','LATE5']
def rows(stage):
 rr=[]
 for slot in [0,1]:rr+=list(map(json.loads,(G/stage/f'part{slot}/rows.jsonl').open()))
 if stage=='main':
  for slot in [0,1]:
   p=G/'nulls'/f'part{slot}/rows.jsonl'
   if p.exists():rr+=list(map(json.loads,p.open()))
 return rr
def region(v):
 checks=[[2<=r['gap_counts'][0]<=8,3<=r['gap_counts'][1]<=15,18<=r['gap_counts'][2]<=34] for r in v]
 out={}
 for name,j in [('gap2',0),('gap3',1),('gap4',2),('joint',None)]:
  flags=[all(x) if j is None else x[j] for x in checks];k=sum(flags);late=sum(x and r['LATE5'] for x,r in zip(flags,v));out[name]=dict(k=k,n=len(v),fraction=k/len(v),exact95=interval(k,len(v)),with_LATE5=late,with_LATE5_exact95=interval(late,len(v)))
 return out
def contrasts(rs):
 by={(r['trial'],r['id']):r for r in rs if r['id'] in PRIMARY and r['id']!='I_ARC'};trials=sorted({t for t,a in by});cells=PRIMARY[:-1]
 levels=[SUPPORT,DELAY,READER,TEXT];base=[q[0] for q in levels];fields=['LATE5','CMm5','gap2','gap4'];out=[]
 def value(r,f):return r['gap_counts'][int(f[-1])-2] if f.startswith('gap') else int(r[f])
 def estimate(name,weights):
  for f in fields:
   v=np.array([sum(w*value(by[t,a],f) for a,w in weights.items()) for t in trials]);m=float(v.mean());se=float(v.std(ddof=1)/math.sqrt(len(v)));q=float(tdist.ppf(.975,len(v)-1));p=float(ttest_1samp(v,0).pvalue) if se else (1. if m==0 else 0.)
   out.append(dict(contrast=name,endpoint=f,n=len(v),effect=m,interval95=[m-q*se,m+q*se],paired_t_p=p,descriptive=True))
 for i,lv in enumerate(levels):
  for alternative in lv[1:]:
   pos=[a for a in cells if factors(a)[i]==alternative];neg=[a for a in cells if factors(a)[i]==lv[0]]
   estimate(f'main {i}: {alternative} minus {lv[0]}',{**{a:1/len(pos) for a in pos},**{a:-1/len(neg) for a in neg}})
 for i in range(4):
  for j in range(i+1,4):
   for vi in levels[i][1:]:
    for vj in levels[j][1:]:
     w={}
     for xi,si in [(vi,1),(levels[i][0],-1)]:
      for xj,sj in [(vj,1),(levels[j][0],-1)]:
       aa=[a for a in cells if factors(a)[i]==xi and factors(a)[j]==xj]
       for a in aa:w[a]=si*sj/len(aa)
     estimate(f'interaction {i},{j}: {vi} x {vj}',w)
 return out
def build(stage,writeout=True,require_null=True,powered=True):
 rs=rows(stage);counts=dict(Counter(r['id'] for r in rs));plans=read(D/'PLANS.json');validate(rs,counts,stage,plans);eye=targets();groups={}
 for a in counts:
  for lang in ['all','en','fi']:
   v=[r for r in rs if r['id']==a and(lang=='all' or r['language']==lang)]
   if v:groups[a+'/'+lang]=summary(v,eye)|dict(gap_region=region(v))
 z=dict(stage=stage,counts=counts,eye=eye,groups=groups,result=finalizer(rs,counts,stage,plans,powered=powered,require_null=require_null),contrasts=contrasts(rs),comparisons={})
 for a in SIDE:
  for b in [a.replace('K0Q','K0P'),'I_ARC',a+'_NULL']:
   if b.endswith('_NULL') and b not in counts:continue
   z['comparisons'][a+':'+b]={e:paired(rs,a,b,e) for e in EVENTS}
  g=z['result']['primitives']['groups'];k=g[a];arc=g['I_ARC']
  z['comparisons'][a+':quarter_I_ARC']=dict(p_conservative=ratio_p(k['LATE5'],k['n'],arc['LATE5'],arc['n']))
 if stage=='main':
  for a in [z['result']['primitives']['selected'],z['result']['primitives']['best_other']]:
   if a+'_NULL' in counts:z['comparisons'][a+':'+a+'_NULL']={e:paired(rs,a,a+'_NULL',e) for e in EVENTS}
 old=read(ROOT/'results/k0_lawful_support_parity_20261102/MAIN_COMPACT.json')['groups'];z['anchors']={}
 for a,previous in [('K0P_D0_FIXED_F1L','K0P_F1L/all'),('K0P_D0_FIXED_FSL','K0P_FSL/all'),('I_ARC','I_ARC/all')]:
  current=groups[a+'/all'];prev=old[previous]
  z['anchors'][a]={}
  for e in ['CMm5','LATE5']:
   k=current['events'][e]['k'];n=current['n'];j=prev['events'][e]['k'];m=prev['n'];p=float(fisher_exact([[k,n-k],[j,m-j]],alternative='two-sided').pvalue)
   z['anchors'][a][e]=dict(current=[k,n],historical=[j,m],two_sided_fisher_p=p)
 if writeout:
  path=G/'tables'/f'{stage}.json';write(path,z)
  write(D/f'{stage.upper()}_TABLES.json',dict(path=str(path.relative_to(ROOT)),sha256=filehash(path),counts=counts,result=z['result'],comparisons=z['comparisons'],anchors=z['anchors']))
  write(D/f'{stage.upper()}_COMPACT.json',dict(result=z['result'],groups={a:dict(n=g['n'],medians={f:q['median'] for f,q in g['scalar'].items()},raw_bins=[q['median'] for q in g['raw_bins']],events=g['events'],Omega_two_sided=g['Omega_two_sided'],gap_region=g['gap_region'],gap_means={f:q['mean'] for f,q in g['gaps_2_12'].items()}) for a,g in groups.items()}))
  write(D/f'{stage.upper()}_CONTRASTS.json',z['contrasts'])
 return z
def render_tables(z):
 lines=['Verdict: '+z['result']['label'],'','|Cell|n|CMm5|LATE5|Omega placement|','|---|---:|---:|---:|---:|']
 for a,g in z['groups'].items():
  if a.endswith('/all'):lines.append('|'+a[:-4]+'|'+str(g['n'])+'|'+str(g['events']['CMm5']['k'])+'|'+str(g['events']['LATE5']['k'])+'|'+str(g['Omega_two_sided'])+'|')
 return '\n'.join(lines)+'\n'
if __name__=='__main__':build(sys.argv[1],require_null=sys.argv[1]=='main')
