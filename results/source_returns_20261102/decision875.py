"""The single row-to-final-label consumer, used by controls and every study."""
from common875 import *
from counter875 import card,tie_bins_independent
from stage1_875 import paired
from scipy.stats import binomtest,beta,fisher_exact
from functools import lru_cache
import statistics
EVENTS=['CMm','CMm5','CM5F','LATE4','LATE5']
@lru_cache(None)
def exact(w,l):return float(binomtest(w,w+l,.5,alternative='greater').pvalue) if w+l else 1.
def below_half(a,b,variant):
 n=min(len(a),len(b));rng=random.Random(seed('half-margin-test',variant));coins=[rng.random()<.5 for _ in range(n)]
 w=sum(bool(a[i]['LATE5']) and coins[i] and not b[i]['LATE5'] for i in range(n));l=sum(b[i]['LATE5'] and not (a[i]['LATE5'] and coins[i]) for i in range(n))
 return dict(p=exact(w,l),wins=w,losses=l,n=n,thinning_seed=seed('half-margin-test',variant))
def anatomy(rows):
 g={a:sorted([r for r in rows if r['cell']==a+'__I_ARC'],key=lambda r:r['index']) for a in ['REAL','BIN','SHIFT','HALF','NONE']};a=g['REAL']
 rate=lambda b:sum(r['LATE5'] for r in b)/len(b)
 if not all(g.values()):return dict(label='INCOMPLETE')
 rr=rate(a);tests={v:dict(rate=rate(g[v]),ratio=rate(g[v])/rr if rr else None,**below_half(a,g[v],v)) for v in g if v!='REAL'}
 if all(tests[v]['rate']<.5*rr and tests[v]['p']<.002 for v in ['BIN','SHIFT']):label='SITES_POSITION'
 elif tests['NONE']['rate']>=.5*rr:label='SITES_NOT_NEEDED'
 elif all(tests[v]['rate']>=.5*rr for v in ['BIN','SHIFT']) and tests['NONE']['rate']<.5*rr and tests['NONE']['p']<.002:label='SITES_DOSE'
 else:label='SITES_MIXED'
 return dict(label=label,REAL_rate=rr,tests=tests)
def summarize(rs):
 n=len(rs);out=dict(n=n,events={f:sum(bool(r[f]) for r in rs) for f in EVENTS},median={},mean={})
 for f in ['S2','E8','Omega','R','J','M','largest','passages','closures','closures_m','confinement','noncommuting','triangle_agreements']:
  v=[r[f] for r in rs if r.get(f)is not None]
  if v:out['median'][f]=statistics.median(v);out['mean'][f]=statistics.mean(v)
 for f in ['bins','gap_counts']:
  out['median_'+f]=[statistics.median(r[f][j] for r in rs) for j in range(len(rs[0][f]))];out['mean_'+f]=[statistics.mean(r[f][j] for r in rs) for j in range(len(rs[0][f]))]
 vs=[r['Omega'] for r in rs if r['Omega'] is not None];p=(sum(v<60/132 for v in vs)+.5*sum(v==60/132 for v in vs))/len(vs) if vs else 0
 out['Omega_placement_two_sided']=2*min(p,1-p)
 out['exact_closures']=all(r['closures_exact'] and r['closures_m_exact'] for r in rs)
 if 'anatomy' in rs[0]:
  out['anatomy']={f:[statistics.mean(r['anatomy'][f][j] for r in rs) for j in range(len(rs[0]['anatomy'][f]))] for f in ['anchor_bins','requested_bins','selected_bins','loss_bins','forced_bins','realized_bins']}
 return out
def census():return read(D/'FRESH_MAP.json'),read(D/'REVISION_CENSUS.json'),read(D/'REVISION_SELECTION.json')
def source_flags():
 fresh,rev,selected=census();allgroups=[dict(v,rate=v['MAPW']/v['n']) for k,v in fresh['groups'].items() if k in read(D/'FRAMES.json').values()]
 allgroups += [dict(v,rate=v['confirmation']['MAPW']/v['confirmation']['n']) for k,v in rev.items()]
 return dict(map_part=any(v.get('map_part',False) for v in allgroups),no_map=not any(v['rejection']['eligible'] and v['rate']>=.05 for v in allgroups),revision_map={law:rev[k]['map_part'] for law,k in selected.items()})
def verdict(rows,state,source=None):
 if state.get('faults'):return 'FAILED_CONTROL'
 if not state.get('complete',True):return 'INCOMPLETE'
 if not state.get('powered',True):return 'UNPOWERED'
 sf=source or source_flags()
 for law in ['RW','RD']:
  if not sf['revision_map'][law]:continue
  for m in ['I_ARC','K0P']:
   aa=sorted([r for r in rows if r['cell']==law+'__'+m],key=lambda r:r['index']);bb=[r for r in rows if r['cell']=='REAL__'+m];nn=sorted([r for r in rows if r['cell']==law+'__'+m+'_NULL'],key=lambda r:r['index'])
   if not aa or not bb or not nn:continue
   if all(sum(r[f] for r in aa)/len(aa)>=.5*sum(r[f] for r in bb)/len(bb) for f in ['CMm5','LATE5']) and paired(aa[:len(nn)],nn,'LATE5')['p']<.002:return 'REVISION_JOINS'
 if sf['map_part']:return 'MAP_ONLY'
 if sf['no_map']:return 'NO_MAP'
 return 'REVISION_MIXED'
def audit(p,source=None):
 faults=[];r=p['row']
 if source is not None:
  if source['law'] in ['RW','RD','C1','G3L','PROSE'] and any(any(x in q.lower() for x in ['eye','site','lag','passage','offset']) for q in source.get('generator_inputs',[])):faults.append('GENERATOR_LEAK')
  if 'tie_bins' in source and source['tie_bins']!=tie_bins_independent(source['pt']):faults.append('TIE_LAG')
 if not r.get('closures_exact',True) or not r.get('closures_m_exact',True):faults.append('CAPPED_CLOSURES')
 if r.get('null_law') is not None and r['null_law']!=r['law']:faults.append('WRONG_NULL_LAW')
 if 'MAPW' in r and r['MAPW']!=card(r):faults.append('PASSAGE_FLOOR')
 return faults
def reduce(rows,state):
 out=dict(label=verdict(rows,state),state=state,anatomy=anatomy(rows),groups={c:summarize([r for r in rows if r['cell']==c]) for c in sorted({r['cell'] for r in rows})},splits={},machine={})
 for lang in ['en','fi']:out['splits'][lang]={c:summarize([r for r in rows if r['cell']==c and r['language']==lang]) for c in out['groups'] if any(r['cell']==c and r['language']==lang for r in rows)}
 for c,g in out['groups'].items():
  if not c.startswith(('RW__','RD__')) or c.endswith('_NULL'):continue
  m=c.split('__')[1];anchor=out['groups'].get('REAL__'+m)
  a=sorted([r for r in rows if r['cell']==c],key=lambda r:r['index']);n=sorted([r for r in rows if r['cell']==c+'_NULL'],key=lambda r:r['index']);tests={}
  for f in ['CMm5','LATE5']:
   k=g['events'][f];b=anchor['events'][f];tests[f]=dict(anchor_ratio=(k/g['n'])/(b/anchor['n']) if b else None,anchor_p_two=float(fisher_exact([[k,g['n']-k],[b,anchor['n']-b]]).pvalue),own_null=paired(a[:len(n)],n,f) if n else None)
  out['machine'][c]=tests
 return out
def render(z):
 lines=['Label: '+z['label'],'Anatomy: '+z['anatomy']['label'],'','|Cell|n|CMm5|LATE5|S2|bins|gap2|gap4|','|---|---:|---:|---:|---:|---|---:|---:|']
 for c,g in z['groups'].items():lines.append(f"|{c}|{g['n']}|{g['events']['CMm5']}|{g['events']['LATE5']}|{g['median']['S2']}|{g['median_bins']}|{g['mean_gap_counts'][0]:.3f}|{g['mean_gap_counts'][2]:.3f}|")
 return '\n'.join(lines)+'\n'
