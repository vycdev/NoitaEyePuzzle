"""Alternative consumer, independently rebuilds serialized summary and report."""
import collections,itertools,json,pathlib,time
import numpy as np
P=pathlib.Path('results/r63_gate_anatomy_census_20261030');G=P/'generated'
rows=json.loads((G/'rows.json').read_text());arms=('R_6_3','R_6_3_NULL','K0');fs=('passages','extras','closures','noncommuting','triangle_agreements');abc=('B','A','D');flags=('J5','R','C5','J6','C6','B','A','D')
def pat(r):return ''.join('u' if r[k] is None else str(int(r[k])) for k in abc)
def pats(v):
 c=collections.Counter(map(pat,v));return {**{''.join(x):c[''.join(x)] for x in itertools.product('01',repeat=3)},**{k:v for k,v in c.items() if 'u' in k}}
def tab(r):
 n=len(r);jr=[x for x in r if x['J5']];nr=[x for x in r if x['R']];c=sum(x['C5'] for x in r)
 group=['floor:'+f for f in fs]+list(abc)
 def ok(x,k):return x['floors'][k[6:]] if k.startswith('floor:') else bool(x[k])
 def failgroup(v):return {'individual':{k:sum(not ok(x,k) for x in v) for k in group},'pairwise':{a+' & '+b:sum(not ok(x,a) and not ok(x,b) for x in v) for a,b in itertools.combinations(group,2)}}
 def rat(den):return {'numerator':c,'denominator':den,'rate':c/den if den else None}
 a=c;b=len(jr)-a;cc=len(nr)-a;d=n-a-b-cc;nu=a*d;de=b*cc
 return {'n':n,'floors':{k:sum(x['floors'][k] for x in r) for k in fs},'counts':{k:sum(bool(x[k]) for x in r) for k in flags},'patterns':{'overall':pats(r),'within_J5':pats(jr),'outside_J5':pats([x for x in r if not x['J5']])},'S2_low_in_high':[sum(x['S2']<45 for x in r),sum(45<=x['S2']<=95 for x in r),sum(x['S2']>95 for x in r)],'undefined':{k:sum(x[k] is None for x in r) for k in ('A','D')},'failure_overlap':{'all':failgroup(r),'within_J5':failgroup(jr)},'J5_failure_overlap':{k:sum(not bool(x[k]) for x in jr) for k in abc},'J5_failure_pairs':{a+'_'+b:sum(not bool(x[a]) and not bool(x[b]) for x in jr) for a,b in itertools.combinations(abc,2)},'C5_given_J5':rat(len(jr)),'C5_given_R':rat(len(nr)),'association':{'cells_JR_11_10_01_00':[a,b,cc,d],'covariance':a/n-(a+b)*(a+cc)/n**2 if n else None,'odds_ratio':nu/de if de else ('infinity' if nu else None)}}
by={(x['trial'],x['id']):x for x in rows};trials=sorted({x['trial'] for x in rows});strata={};pairs={}
for lang in ('all','en','fi'):
 for arm in arms:strata[lang+':'+arm]=tab([x for x in rows if x['id']==arm and (lang=='all' or x['language']==lang)])
for other in arms[1:]:
 for lang in ('all','en','fi'):
  ts=[t for t in trials if lang=='all' or by[t,arms[0]]['language']==lang];pr=[(by[t,arms[0]],by[t,other]) for t in ts];cols={}
  for k in flags+tuple('floor:'+x for x in fs):
   def value(x):return x['floors'][k[6:]] if k.startswith('floor:') else bool(x[k])
   cols[k]=[sum(int(value(a))==i and int(value(b))==j for a,b in pr) for i,j in ((0,0),(0,1),(1,0),(1,1))]
  def patterns(p):
   c=collections.Counter(pat(a)+'->'+pat(b) for a,b in p); keys=[''.join(x) for x in itertools.product('01',repeat=3)];return {**{a+'->'+b:c[a+'->'+b] for a in keys for b in keys},**{k:v for k,v in c.items() if 'u' in k}}
  pairs[lang+':'+other]={'arm':other,'transitions_00_01_10_11':cols,'pattern_to_pattern':patterns(pr),'conditioned_on_both_J5':patterns([(a,b) for a,b in pr if a['J5'] and b['J5']]),'conditioned_on_R63_J5':patterns([(a,b) for a,b in pr if a['J5']])}
# Recompute the fixed-seed block bootstrap independently from retained rows.
def boot(lang):
 ts=[t for t in trials if lang=='all' or by[t,arms[0]]['language']==lang];strat=collections.defaultdict(list)
 for i,t in enumerate(ts):
  x=by[t,arms[0]];strat[x['language'],x['book']['id']].append(i)
 rng=np.random.default_rng(64820261030);samples=collections.defaultdict(list)
 for rep in range(2000):
  indices=np.concatenate([rng.choice(x,size=len(x),replace=True) for x in strat.values()])
  val={a:{k:np.array([by[t,a][k] for t in ts],dtype=float)[indices] for k in ('J5','R','C5','J6','C6')} for a in arms}
  for a in arms:
   m=val[a];j=m['J5'].sum();r=m['R'].sum();c=m['C5'].sum()
   for k in m:samples[a+':rate:'+k].append(float(m[k].mean()))
   samples[a+':C5/J5'].append(float(c/j) if j else None);samples[a+':C5/R'].append(float(c/r) if r else None)
  for a in arms[1:]:
   for k in val[a]:samples[a+':difference:'+k].append(float((val[arms[0]][k]-val[a][k]).mean()))
 out={}
 for k,values in samples.items():
  v=[x for x in values if x is not None];out[k]={'replicates':2000,'undefined':len(values)-len(v),'percentile_2_5_97_5':np.quantile(v,[.025,.975]).tolist() if v else None}
 return {'seed':64820261030,'resamples':2000,'strata':{f'{a}:{b}':len(x) for (a,b),x in strat.items()},'summary':out}
result={'status':'success','summary':{'strata':strata,'pairs':pairs,'block_count':len(trials)},'bootstrap':{lang:boot(lang) for lang in ('all','en','fi')}}
out=G/'independent_rebuild';out.mkdir(exist_ok=True)
(out/'tables.json').write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
md=['# R63 gate anatomy','','Status: success','','| Stratum | n | J5 | R | C5 | J6 | C6 |','|---|---:|---:|---:|---:|---:|---:|']
for k,v in strata.items():md.append('| '+k+' | '+str(v['n'])+' | '+' | '.join(str(v['counts'][f]) for f in ('J5','R','C5','J6','C6'))+' |')
(out/'report.md').write_text('\n'.join(md)+'\n')
assert (out/'tables.json').read_bytes()==(G/'full/tables.json').read_bytes()
assert (out/'report.md').read_bytes()==(G/'full/report.md').read_bytes()
(P/'CONSUMER_REBUILD.json').write_text(json.dumps({'canonical_json':'equal','markdown':'equal','rows':len(rows),'independent_bootstrap':True},indent=2)+'\n')
print('independent JSON and markdown identical')
