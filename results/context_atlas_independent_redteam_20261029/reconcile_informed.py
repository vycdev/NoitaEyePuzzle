"""Schema-aware reconciliation written after the first seal and historical exposure.
This does not modify the frozen measurements or their producing code.
"""
import collections,json,math,pathlib,statistics,sys
from fractions import Fraction
from structure_new import verify_triangle,verify_cycles
root=pathlib.Path(__file__).resolve().parent;oldroot=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/context_atlas_prospective_replication_20261029')
old=[json.loads(x) for x in (oldroot/'generated/main/scores.jsonl').open()]
new=[json.loads(x) for x in (root/'generated/main/measurements.jsonl').open()]
packets=[json.loads(x) for x in (root/'generated/inputs/generated/main/packets.jsonl').open()]
hist=json.loads((oldroot/'SUMMARY.json').read_text());summ=json.loads((root/'generated/main/summary.json').read_text());idx={(x['trial'],x['model'],x['control']):x for x in new};pack={(x['trial'],x['model'],x['control']):x for x in packets}
assert len(old)==len(new)==len(idx)==192 and len(pack)==192
counts=collections.Counter();diff=[];caps=collections.Counter()
def check(key,a,b):
 counts[key]+=1
 def equal(x,y):
  if isinstance(x,(int,float)) and not isinstance(x,bool) and isinstance(y,(int,float)) and not isinstance(y,bool):return math.isclose(x,y,rel_tol=1e-12,abs_tol=1e-12)
  if isinstance(x,(tuple,list)) and isinstance(y,(tuple,list)):return len(x)==len(y) and all(equal(i,j) for i,j in zip(x,y))
  return x==y
 ok=equal(a,b)
 if not ok:diff.append({'field':key,'old':a,'new':b})
for row in old:
 key=row['trial'],row['model'],row['control'];q=idx[key];p=pack[key];check('language',row['language'],q['language']);check('book',row['book'],p['book']);v=q['scalars'];w=row['scalars']
 for field in ('b_num','C6_num','den','b','C6','S2','early','E8'):check(field,w[field],v[field])
 check('opportunities',w['opportunities'],sum(v['opportunities']));check('early_opportunities',w['early_opportunities'],sum(v['opportunities'][:8]))
 assert len(v['pair_rows'])==36
 for i in range(32):
  assert sum(x['hits'][i] for x in v['pair_rows'])==v['hits'][i]
  assert sum(x['opportunities'][i] for x in v['pair_rows'])==v['opportunities'][i]
 check('S2_from_lags',sum(v['hits']),v['S2']);check('early_from_lags',sum(v['hits'][:8]),v['early'])
 H=row['H'];J=q['passages'];check('passage_count',len(H),len(J))
 def canon(x):return (x['i'],x['j'],x['start'],x['end'],x['other_start'],x['other_end'],x['offset'],x['length'],tuple(tuple(a) for a in x['arrows']))
 check('passage_map_set',sorted(map(canon,H)),sorted(map(canon,J)))
 for h in H:
  s=p['S'][h['i']][h['start']:h['end']];z=p['S'][h['j']][h['other_start']:h['other_end']]
  check('map_distinct',h['distinct'],len(set(s)));check('map_strength',h['strength'],len(s)-len(set(s)));check('map_literals',h['literal_equalities'],sum(a==b for a,b in zip(s,z)))
 os=row['structure'];ns=q['structure'];aliases={'passages':'passages','extras':'extras','max_offsets':'offsets','closures':'closures','noncommuting':'noncommuting','triangle_agreements':'triangles'}
 for a,b in aliases.items():
  ov=os['values'][a];nv=ns[b];oh=os['hits'][a];nh=ns['hits'][b]
  check('floor_'+a,oh,nh)
  if a=='closures':
   caps[(os['closure_status'],ns['closure_status'])]+=1
   if os['closure_status']=='EXACT' and ns['closure_status']=='EXACT':check('closures_exact',ov,nv)
   elif os['closure_status']!='UNKNOWN' and ns['closure_status']!='UNKNOWN':check('closures_threshold',ov>=69,nv>=69)
  else:check('structure_'+a,ov,nv)
 for field,threshold in [('passages',18),('extras',13),('offsets',4),('closures',69),('noncommuting',119),('triangles',25)]:
  outcome=None if field=='closures' and ns['closure_status']=='UNKNOWN' and ns[field]<threshold else ns[field]>=threshold
  if field=='triangles':outcome=outcome and ns['triangle_failures']==0
  check('independent_floor_'+field,ns['hits'][field],outcome)
 hits=list(ns['hits'].values());joint=False if False in hits else None if None in hits else True
 check('independent_joint',ns['joint'],joint)
 check('triangle_failures',os['triangle_failures'],ns['triangle_failures']);verify_cycles(J,ns['closure_witnesses']);verify_triangle(p['S'],J,ns['triangle_witness'],ns['triangles'])
# Rebuild every historical summary cell directly from new packet rows.
def quant(a,p):return sorted(a)[max(0,math.ceil(p*len(a))-1)]
for name,t in hist['tables'].items():
 lang,arm,c=name.split('/');ctl=bool(int(c));rows=[r for r in new if r['model']==arm and r['control']==ctl and (lang=='all' or r['language']==lang)]
 newcell=summ[f'{arm}/{"control" if ctl else "original"}/{lang}'];check('cell_n',len(rows),newcell['n'])
 for field,z in t['scalars'].items():
  vals=[sum(r['scalars']['opportunities'][:8]) if field=='early_opportunities' else sum(r['scalars']['opportunities']) if field=='opportunities' else r['scalars'][field] for r in rows];vals=[x for x in vals if x is not None]
  calc={'n':len(vals),'missing':len(rows)-len(vals),'mean':statistics.mean(vals),'median':statistics.median(vals),'interval':[quant(vals,.025),quant(vals,.975)]}
  for sub in calc:check('table_'+field+'_'+sub,z[sub],calc[sub])
  if field in newcell['scalars']:
   check('new_endpoint_'+field,newcell['scalars'][field]['central95'],calc['interval']);check('new_missing_'+field,newcell['scalars'][field]['missing'],calc['missing'])
 for field,z in t['floors'].items():
  alias={'max_offsets':'offsets','triangle_agreements':'triangles'}.get(field,field);v=newcell['floors'][alias]
  check('table_floor_'+field,z['hits'],v['hit']);check('table_unknown_'+field,z['unknown'],v['unknown']);check('table_total_'+field,z['total'],len(rows))
 check('triangle_vetoes',t['triangle_vetoes'],sum(r['structure']['triangle_failures']>0 for r in rows))
# Independently compute every paired fraction from integer hit totals.
for name,z in hist['paired_E8'].items():
 lang,arm,c=name.split('/');ctl=bool(int(c));rows=[r for r in new if r['model']==arm and r['control']==ctl and (lang=='all' or r['language']==lang)]
 differences=[]
 for r in rows:
  q=idx[(r['trial'],'TB3',ctl)];a=q['scalars'];b=r['scalars']
  if a['S2'] and b['S2']:
   exact=Fraction(a['early'],a['S2'])-Fraction(b['early'],b['S2']);differences.append(float(exact));counts['paired_individual']+=1
 nc=summ[f'paired/{arm}/{"control" if ctl else "original"}/{lang}']; paired_records={x[0]:x[1:] for x in nc['diff_by_trial']}
 for r in rows:
  v=idx[(r['trial'],'TB3',ctl)]['scalars'];check('individual_pair_record',paired_records[r['trial']],[v['E8'],r['scalars']['E8']])
 calc={'n':len(differences),'missing':len(rows)-len(differences),'mean':statistics.mean(differences),'median':statistics.median(differences),'interval':[quant(differences,.025),quant(differences,.975)],'positive':sum(x>1e-12 for x in differences),'negative':sum(x< -1e-12 for x in differences),'ties':sum(abs(x)<=1e-12 for x in differences)}
 for field,v in calc.items():
  check('pair_'+field,z[field],v)
  if field in nc:check('new_pair_'+field,nc[field],v)
result={'status':'PASS' if not diff else 'DISCREPANCY','checks':dict(counts),'closure_status_pairs':{'/'.join(k):v for k,v in caps.items()},'differences':diff,'not_in_predecessor_scores':['flatness','bc','T_b','T_bc','EW_b','per-pair lag arrays','joint floor intersection'],'historical_map_path_identity_required':False,'audit_written_after_seal_and_historical_exposure':True}
print(json.dumps(result,indent=2,sort_keys=True))
if diff:sys.exit(1)
