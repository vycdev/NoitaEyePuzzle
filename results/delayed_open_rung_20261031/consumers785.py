"""Frozen row reducer, sealed-state finalizer, renderer, and independent adapter."""
from common785 import *
import statistics,copy
METHODS=['kissat404','sampler'];PRIMARY=['R3','R4','I4'];ORDER=list(CELLS)
LABELS={'R':['FAILED_CONTROL','INCOMPLETE','NOT_BUILT','NO_OPEN','NO_INSTRUMENT','R_OPENS','R_WALL','R_HARDER','R_MIDDLE'],'I':['FAILED_CONTROL','INCOMPLETE','NOT_BUILT','NO_OPEN','NO_INSTRUMENT','I_OPENS','I_SHUT','I_MIDDLE']}
def seal(state,name='CONTROL_LEDGER.json'):
 save(name,state);(D/(name+'.sha256')).write_text(objsha(state)+'\n')
def ledger(path):
 p=Path(path);x=json.loads(p.read_text());assert Path(str(p)+'.sha256').read_text().strip()==objsha(x);return x
def ordered(rows):return sorted(rows,key=lambda r:(ORDER.index(r['cell']) if r['cell'] in ORDER else 99,METHODS.index(r['method']),r['tag']))
def summarize(rows,fault=None):
 rows=copy.deepcopy(rows);out={}
 if fault=='pool_R_I':
  for r in rows:
   if r['cell']=='I4':r['cell']='R4'
 if fault=='pool_774':rows += [dict(tag=774200000+z,cell='R4',method='kissat404',fresh=True,status='FOUND',first_class_cpu=1,cap_cpu=240,grade={'plant_equivalent':False}) for z in range(8)]
 for cell in ORDER:
  out[cell]={}
  for method in METHODS:
   rs=[r for r in rows if r['cell']==cell and r['method']==method and r.get('fresh')]
   assert len({r['tag'] for r in rs})==len(rs)
   ran=[r for r in rs if r['status'] not in ['NOT_RUN','DROPPED_INSTRUMENT']];hits=[r for r in ran if (r.get('first_class_cpu') is not None or (fault=='cap_solve' and r['status']=='CAP')) and not (fault=='rival_failure' and not (r.get('grade') or {}).get('plant_equivalent'))]
   times=[r.get('wall',1) if fault=='wall_CPU' else r.get('first_class_cpu') or r['cap_cpu'] for r in hits]
   nc=sum(r.get('first_class_cpu') if r.get('first_class_cpu') is not None else r['cap_cpu'] for r in ran)
   out[cell][method]=dict(scheduled=len(rs),ran=len(ran),hits=len(hits),event_cpu_median=statistics.median(times) if times else None,censored_cpu_median=statistics.median([r['first_class_cpu'] if r.get('first_class_cpu') is not None else r['cap_cpu'] for r in ran]) if ran else None,plant=sum((r.get('grade') or {}).get('plant_equivalent',False) for r in hits),rival=sum((r.get('grade') or {}).get('plant_equivalent') is False for r in hits),plant_share=sum((r.get('grade') or {}).get('plant_equivalent',False) for r in hits)/len(hits) if hits else None,rate=len(hits)/len(ran) if ran and (hits or fault=='zero_rate') else None,zero_note=None if hits else 'no observed event; censored bound, not a population rate')
 return out
def finalize(path,rows,census=(),fault=None):
 st=ledger(path);summary=summarize(rows,fault);n=st['n'];assert n in [6,8];high=5 if n==6 else 6
 if fault=='threshold_reverse':high=6 if n==6 else 5
 counts={c:len({r['tag'] for r in rows if r['cell']==c and r.get('fresh') and r['method'] in METHODS and r.get('first_class_cpu') is not None}) for c in PRIMARY}
 if fault=='report_label':counts['R4']+=summary['R4D0']['kissat404']['hits']
 if fault=='pool_R_I':counts['R4']+=counts['I4']
 if fault=='pool_774':counts['R4']+=8
 labels={}
 for fam in ['R','I']:
  fs=st['families'][fam];cells=['R3','R4'] if fam=='R' else ['I4'];passed=[m for m in METHODS if fs['instruments'][m]];failed=not st['controls_pass'] or st['repairs']['logic']>2 or st['repairs']['no_value']>4 or st['repairs']['formatting']>3
  incomplete=fs['built'] and fs['open'] and bool(passed) and any(any(summary[c][m]['ran']<n for m in passed) for c in cells)
  if failed:label='FAILED_CONTROL'
  elif incomplete:label='INCOMPLETE'
  elif not fs['built']:label='NOT_BUILT'
  elif not fs['open']:label='NO_OPEN'
  elif not passed:label='NO_INSTRUMENT'
  elif counts[cells[-1]]>=high:label=fam+'_OPENS'
  elif fam=='I' and counts['I4']<=1:label='I_SHUT'
  elif fam=='R' and counts['R4']<=1 and counts['R3']>=high:label='R_WALL'
  elif fam=='R' and counts['R4']<=1 and counts['R3']<=1:label='R_HARDER'
  else:label=fam+'_MIDDLE'
  labels[fam]=label
 return dict(labels=labels,summary=summary,union=counts,n=n,weight=0,recovery_credit=1 if fault=='first_recovery' and any(counts.values()) else 0,census=list(census),control_sha=objsha(st))
def render(res):
 lines=[f"R: {res['labels']['R']}; I: {res['labels']['I']}; weight {res['weight']}; recovery credit {res['recovery_credit']}",'|Cell|Method|Ran|First|Event CPU median|Censored CPU median|Plant/rival|','|---|---|---:|---:|---:|---:|---:|']
 for cell in ORDER:
  for m in METHODS:
   r=res['summary'][cell][m];f=lambda x:'—' if x is None else f'{x:.6f}'
   lines.append(f"|{cell}|{m}|{r['ran']}|{r['hits'] if r['ran'] else 'NOT_RUN'}|{f(r['event_cpu_median'])}|{f(r['censored_cpu_median'])}|{r['plant']}/{r['rival']}|")
 return '\n'.join(lines)+'\n'
def validate(res,path,rows):
 st=ledger(path);assert res['weight']==res['recovery_credit']==0;assert res['n']==st['n'];assert ordered(rows)==rows;assert len({(r['tag'],r['method']) for r in rows})==len(rows)
 for r in rows:
  assert r['tag']>=785000000 and r.get('shape','OPEN')=='OPEN' and r.get('shape_origin','ciphertext')=='ciphertext';assert not r.get('plant_to_search',False)
  assert r.get('d',CELLS[r['cell']][2])==CELLS[r['cell']][2]
  t=r.get('first_class_cpu');assert t is None or (0<t<=r['cap_cpu'] and r['status']=='FOUND');assert r.get('cpu_kind','process')=='process'
  if r.get('physical_verified') is not None:assert (t is not None)==r['physical_verified']
 # Recount source rows independently of the reducer's selection and timing fields.
 for cell in ORDER:
  for m in METHODS:
   rr=[r for r in rows if (r['cell'],r['method'],r.get('fresh'))==(cell,m,True) and r['status'] not in ['NOT_RUN','DROPPED_INSTRUMENT']];hits=[r for r in rr if r.get('first_class_cpu') is not None];s=res['summary'][cell][m]
   assert s['ran']==len(rr) and s['hits']==len(hits)
   assert s['plant']==sum((r.get('grade') or {}).get('plant_equivalent',False) for r in hits) and s['rival']==sum((r.get('grade') or {}).get('plant_equivalent') is False for r in hits)
   assert s['event_cpu_median']==(statistics.median(r['first_class_cpu'] for r in hits) if hits else None)
   assert s['rate']==(len(hits)/len(rr) if hits else None)
 for fam in ['R','I']:assert res['labels'][fam] in LABELS[fam]
 # Independent decision predicates; no report-only or historical rows enter.
 n=st['n'];hi={6:5,8:6}[n];c={cell:len(set(r['tag'] for r in rows if r['cell']==cell and r.get('fresh') and r.get('first_class_cpu') is not None)) for cell in PRIMARY};assert res['union']==c
 for fam in ['R','I']:
  f=st['families'][fam];cs=['R3','R4'] if fam=='R' else ['I4'];passed=[m for m,v in f['instruments'].items() if v]
  fail=not st['controls_pass'] or any(st['repairs'][k]>v for k,v in [('logic',2),('no_value',4),('formatting',3)])
  incomplete=f['built'] and f['open'] and passed and any(sum(r['cell']==cc and r['method']==m and r.get('fresh') and r['status'] not in ['NOT_RUN','DROPPED_INSTRUMENT'] for r in rows)<n for cc in cs for m in passed)
  expected='FAILED_CONTROL' if fail else 'INCOMPLETE' if incomplete else 'NOT_BUILT' if not f['built'] else 'NO_OPEN' if not f['open'] else 'NO_INSTRUMENT' if not passed else fam+'_OPENS' if c[cs[-1]]>=hi else 'I_SHUT' if fam=='I' and c['I4']<=1 else 'R_WALL' if fam=='R' and c['R4']<=1 and c['R3']>=hi else 'R_HARDER' if fam=='R' and c['R4']<=1 and c['R3']<=1 else fam+'_MIDDLE'
  assert res['labels'][fam]==expected
 assert render(res).startswith('R: ');return True
def power():
 return {str(n):{str(p):{'high':sum(math.comb(n,j)*p**j*(1-p)**(n-j) for j in range(5 if n==6 else 6,n+1)),'low':sum(math.comb(n,j)*p**j*(1-p)**(n-j) for j in range(2))} for p in [.9,.5,.1]} for n in [8,6]}
