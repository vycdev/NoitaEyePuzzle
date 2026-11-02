from common881 import *
from scipy.stats import fisher_exact,binomtest
from functools import lru_cache
import statistics
A_OLD={'K0P_D0_FIXED_FSL':(26,12),'K0P_D0_FIXED_SB3L':(1,0),'K0Q_D0_FIXED_FSL':(58,9),'K0P_D3_FIXED_FSL':(13,12),'K0P_D3_IRREG_FSL':(182,10),'K0P_D3_IRREG_SB3L':(276,45),'K0P_D0_IRREG_F1L':(38,0),'K0P_D0_FIXED_FENCED':(28,9)}

def compare_counts(k,n,old,oldn=1024,method='two_sample_fisher',same_reference=False):
 assert method=='two_sample_fisher','ONE_SAMPLE_RATE';assert not same_reference,'SELF_REFERENCE'
 return float(fisher_exact([[k,n-k],[old,oldn-old]]).pvalue)
def summarize(rs):
 return dict(n=len(rs),LATE5=sum(r['LATE5']for r in rs),CMm5=sum(r['CMm5']for r in rs),S2=statistics.median(r['S2']for r in rs),S2_band=sum(r['S2_band']for r in rs),bins=[statistics.median(r['bins'][j]for r in rs)for j in range(5)],mean_bins=[statistics.mean(r['bins'][j]for r in rs)for j in range(5)],gap2=statistics.mean(r['gap_counts'][0]for r in rs),gap4=statistics.mean(r['gap_counts'][2]for r in rs),JOINT51=sum(r['JOINT51']for r in rs),first_fail=dict(collections.Counter(r['first_fail']for r in rs)))
def finalA(rows,state,checks=None):
 if state.get('faults'):return dict(label='FAILED_CONTROL',faults=state['faults'])
 if not state.get('complete',True):return dict(label='INCOMPLETE')
 if not state.get('powered',True):return dict(label='UNPOWERED')
 checks=checks or {};groups={c:summarize([r for r in rows if r['cell']==c])for c in sorted({r['cell']for r in rows})}
 dif=[]
 for c,g in groups.items():
  g['p']={f:compare_counts(g[f],g['n'],A_OLD[c][j],method=state.get('rate_method','two_sample_fisher'),same_reference=state.get('self_reference',False))for j,f in enumerate(['LATE5','CMm5'])}
  if min(g['p'].values())<=.002:dif.append(c)
 if not checks.get('encoder',True):dif.append('encoder')
 if not checks.get('counters',True):dif.append('counters')
 if not checks.get('sampler',True):dif.append('sampler')
 return dict(label='REBUILD_DISAGREES'if dif else'REBUILD_AGREES',differences=dif,groups=groups)
@lru_cache(None)
def exact(w,l):return float(binomtest(w,w+l,.5,alternative='greater').pvalue)if w+l else 1.
def half_test(real,other,cell):
 assert real is not other,'SELF_REFERENCE'
 n=min(len(real),len(other));rng=random.Random(seed('half-margin-test',cell));coins=[rng.random()<.5 for _ in range(n)]
 w=sum(real[i]['LATE5']and coins[i]and not other[i]['LATE5']for i in range(n));l=sum(other[i]['LATE5']and not(real[i]['LATE5']and coins[i])for i in range(n))
 return dict(p=exact(w,l),wins=w,losses=l,n=n,seed=seed('half-margin-test',cell))
def finalB(rows,plans,state):
 if state.get('faults'):return dict(label='FAILED_CONTROL',faults=state['faults'])
 if not state.get('complete',True):return dict(label='INCOMPLETE')
 if not state.get('powered',True):return dict(label='UNPOWERED')
 cells=['REAL','BIN_F','RUN_F','PAIR_F','SUM_F','NONE'];g={c:sorted([r for r in rows if r['cell']==c],key=lambda r:r['index'])for c in cells}
 if not all(g.values()):return dict(label='INCOMPLETE')
 summaries={c:summarize(rs)for c,rs in g.items()};rr=summaries['REAL']['LATE5']/len(g['REAL']);tests={}
 assert not state.get('self_reference',False),'SELF_REFERENCE'
 for c in cells[1:]:
  z=summaries[c];rate=z['LATE5']/z['n'];matched=plans[c]['status']=='MATCHED';tests[c]=dict(rate=rate,ratio=rate/rr if rr else None,matched=matched,graded=matched,S2_band=z['S2_band']/z['n'],**half_test(g['REAL'],g[c],c))
  if state.get('grade_unmatched')and not matched:raise AssertionError('GRADED_NOT_MATCHED')
 at=lambda c:tests[c]['matched']and tests[c]['rate']>=.5*rr
 below=lambda c:tests[c]['matched']and tests[c]['rate']<.5*rr and tests[c]['p']<.002
 if not tests['SUM_F']['matched']and not tests['RUN_F']['matched']:label='ANATOMY_NOT_MATCHED'
 elif at('SUM_F'):label='DOSE_SUFFICES'
 elif at('RUN_F')and below('PAIR_F'):label='PAIRS_MATTER'
 elif at('PAIR_F')and below('SUM_F'):label='RUNS_MATTER'
 elif below('BIN_F')and below('RUN_F')and all(tests[c]['S2_band']>=.7 for c in ['BIN_F','RUN_F']):label='POSITION_HOLDS'
 else:label='ANATOMY_MIXED'
 return dict(label=label,REAL_rate=rr,tests=tests,groups=summaries)
