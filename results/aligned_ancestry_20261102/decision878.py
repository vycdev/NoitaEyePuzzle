"""One final-label path for controls, pilots, mains and row rebuild."""
from common878 import *
from scipy.stats import fisher_exact,binomtest,beta
import statistics
from functools import lru_cache
EVENTS=['CMm','CMm5','CM5F','LATE4','LATE5','JOINT51']
def stream(p):
 with Path(p).open()as f:
  for line in f:yield json.loads(line)
def rate(rows,event):return sum(bool(r[event])for r in rows)/len(rows)if rows else 0.
def fisher(a,b,event='MAPW',alternative='greater'):
 ka=sum(bool(r[event])for r in a);kb=sum(bool(r[event])for r in b)
 return float(fisher_exact([[ka,len(a)-ka],[kb,len(b)-kb]],alternative=alternative).pvalue)
@lru_cache(None)
def exact(w,l):return float(binomtest(w,w+l,.5,alternative='greater').pvalue)if w+l else 1.
def half(a,b,cell):
 n=min(len(a),len(b));rng=random.Random(seed('half-margin-test',cell));coins=[rng.random()<.5 for _ in range(n)]
 w=sum(a[i]['LATE5']and coins[i]and not b[i]['LATE5']for i in range(n));l=sum(b[i]['LATE5']and not(a[i]['LATE5']and coins[i])for i in range(n))
 return dict(p=exact(w,l),wins=w,losses=l,n=n,seed=seed('half-margin-test',cell))
def anatomy(rows,match):
 g={c:sorted([r for r in rows if r['cell']==c+'__I_ARC'],key=lambda r:r['index'])for c in ['REAL','BIN_M','RUN_M','PAIR_M','SUM_M']}
 if not all(g.values()):return dict(label='INCOMPLETE')
 rr=rate(g['REAL'],'LATE5');tests={c:dict(rate=rate(rs,'LATE5'),ratio=rate(rs,'LATE5')/rr if rr else None,S2_band=sum(45<=r['S2']<=95 for r in rs)/len(rs),matched=match[c]['status']=='MATCHED',**half(g['REAL'],rs,c))for c,rs in g.items()if c!='REAL'}
 at=lambda c:tests[c]['matched']and tests[c]['rate']>=.5*rr
 below=lambda c:tests[c]['matched']and tests[c]['rate']<.5*rr and tests[c]['p']<.002
 if not tests['SUM_M']['matched']and not tests['RUN_M']['matched']:label='ANATOMY_NOT_MATCHED'
 elif at('SUM_M'):label='DOSE_SUFFICES'
 elif at('RUN_M')and below('PAIR_M'):label='PAIRS_MATTER'
 elif at('PAIR_M')and below('SUM_M'):label='RUNS_MATTER'
 elif all(below(c)and tests[c]['S2_band']>=.7 for c in ['BIN_M','RUN_M']):label='POSITION_HOLDS'
 else:label='ANATOMY_MIXED'
 return dict(label=label,REAL_rate=rr,tests=tests)
def summary(rs):
 out=dict(n=len(rs),events={f:sum(bool(r[f])for r in rs)for f in EVENTS},median={},mean={},single_packet={})
 if not rs:return out
 for f in ['S2','E8','Omega','R','J','M','largest','passages','closures','closures_m','confinement','noncommuting','triangle_agreements']:
  v=[r[f]for r in rs if r.get(f)is not None]
  if v:out['median'][f]=statistics.median(v);out['mean'][f]=statistics.mean(v)
 for f in ['bins','gap_counts']:
  out['median_'+f]=[statistics.median(r[f][j]for r in rs)for j in range(len(rs[0][f]))];out['mean_'+f]=[statistics.mean(r[f][j]for r in rs)for j in range(len(rs[0][f]))]
 eye={'S2':66,'E8':15/66,'Omega':60/132,'R':363,'J':111,'M':12,'largest':5,'closures':69,'closures_m':7,'passages':18}
 for f,target in eye.items():
  v=[r[f]for r in rs if r.get(f)is not None];out['single_packet'][f]=dict(le=sum(x<=target for x in v),ge=sum(x>=target for x in v),n=len(v))
 out['single_packet']['bins']=[dict(le=sum(r['bins'][j]<=t for r in rs),ge=sum(r['bins'][j]>=t for r in rs),n=len(rs))for j,t in enumerate([4,11,17,34,17])]
 out['single_packet']['gaps']=[dict(le=sum(r['gap_counts'][j]<=t for r in rs),ge=sum(r['gap_counts'][j]>=t for r in rs),n=len(rs))for j,t in enumerate([5,9,26,11,12,12,11,18,11,10,7])]
 v=[r['Omega']for r in rs if r['Omega']is not None];p=(sum(x<60/132 for x in v)+.5*sum(x==60/132 for x in v))/len(v)if v else 0;out['Omega_placement_two_sided']=2*min(p,1-p)
 out['exact_closures']=all(r['closures_exact']and r['closures_m_exact']for r in rs)
 if 'anatomy'in rs[0]:out['mean_forced_bins']=[statistics.mean(r['anatomy']['forced_bins'][j]for r in rs)for j in range(6)]
 return out

def source_stats(rows,proposals):
 tables={}
 for ident in sorted(proposals):
  table={}
  for part in ['selection','confirmation']:
   a=[r for r in rows if r['setting']==ident and r['half']==part];b=[r for r in rows if r['setting']==ident+'_NULL'and r['half']==part];p=[r for r in rows if r['setting']=='PROSE'and r['half']==part]
   table[part]=dict(n=len(a),MAPW=sum(r['MAPW']for r in a),rate=rate(a,'MAPW'),mean_ties=[statistics.mean(r['tie_bins'][j]for r in a)for j in range(5)],null_MAPW=sum(r['MAPW']for r in b),vs_null=fisher(a,b)if b else None,vs_prose=fisher(a,p)if p else None)
  n,rej=proposals[ident];table['rejection']=dict(proposals=n,rejected=rej,rate=rej/n,price_bits=-math.log2(1-rej/n),eligible=rej/n<=.5)
  z=table['confirmation'];table['map_part']=ident!='PROSE'and table['rejection']['eligible']and z['rate']>=.1 and z['vs_null']<.002 and z['vs_prose']<.002
  tables[ident]=table
 return tables

def select(rows,frame):
 assert rows and all(r['half']=='selection'for r in rows),'CONFIRMATION_SELECTION'
 ids=sorted({r['setting']for r in rows if r['law']==frame and not r['setting'].endswith('_NULL')});target=[28.9,46.7,66.1,172.2,86.4]
 qualified=[i for i in ids if rate([r for r in rows if r['setting']==i],'MAPW')>=.05]
 def chi(i):
  a=[r for r in rows if r['setting']==i];return sum((statistics.mean(r['tie_bins'][j]for r in a)-b)**2/b for j,b in enumerate(target))
 chosen=min(qualified or ids,key=lambda i:(chi(i),i));return dict(setting=chosen,qualified=bool(qualified),selection_chi=chi(chosen))

def verdict(rows,state,source):
 if state.get('faults'):return 'FAILED_CONTROL'
 if not state.get('complete',True):return 'INCOMPLETE'
 if not state.get('powered',True):return 'UNPOWERED'
 if not state.get('reachable',True):return 'CANNOT_REACH'
 anymap=anymachine=False
 for law,ss in source.items():
  mp=ss['map_part'];anymap|=mp
  for m in ['I_ARC','K0P']:
   a=[r for r in rows if r['cell']==law+'__'+m];n=[r for r in rows if r['cell']==law+'__'+m+'_NULL'];rr=[r for r in rows if r['cell']=='REAL__I_ARC']
   if not a or not n:continue
   threshold=all(rate(a,f)>=.5*rate(rr,f)for f in ['CMm5','LATE5'])if m=='I_ARC'and rr else all(rate(a,f)>=v/1024 for f,v in [('CMm5',5),('LATE5',14)])if m=='K0P'else False
   machine=threshold and fisher(a,n,'LATE5')<.002;anymachine|=machine
   if mp and machine:return 'ANCESTRY_JOINS'
 if anymachine:return 'TIES_WITHOUT_MAP'
 if anymap:return 'MAP_WITHOUT_LATE'
 return 'ANCESTRY_MIXED'

def reduce(rows,state,source,match):
 return dict(label=verdict(rows,state,source),state=state,source=source,anatomy=anatomy(rows,match),groups={c:summary([r for r in rows if r['cell']==c])for c in sorted({r['cell']for r in rows})},splits={l:{c:summary([r for r in rows if r['cell']==c and r['language']==l])for c in sorted({r['cell']for r in rows})}for l in ['en','fi']})
def render(z):
 text=['Label: '+z['label'],'Anatomy: '+z['anatomy']['label'],'','|Cell|n|CMm5|LATE5|S2|bins|JOINT51|gap2|gap4|','|---|---:|---:|---:|---:|---|---:|---:|---:|']
 for c,g in z['groups'].items():text.append(f"|{c}|{g['n']}|{g['events']['CMm5']}|{g['events']['LATE5']}|{g['median'].get('S2')}|{g.get('median_bins')}|{g['events']['JOINT51']}|{g.get('mean_gap_counts',[0,0,0])[0]:.3f}|{g.get('mean_gap_counts',[0,0,0])[2]:.3f}|")
 return '\n'.join(text)+'\n'
