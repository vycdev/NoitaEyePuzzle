"""Frozen real gate/finalizer/report and strict serialized row validator."""
from common742 import *
from fractions import Fraction
STATUSES=['SAT','UNSAT','UNKNOWN','NOT_RUN']
VERDICTS=['FAILED_CONTROL','COMPILED_WEAK','INTEGRITY_STOP','UNKNOWN_CAP','ALL_ELIGIBLE_UNSAT','PARTIAL_UNSAT','ALL_SAT']
def gate(rows,L):return all(sum(r['kind']=='K0' and r['L']==L and r['cell']==c and r['status']=='UNSAT' for r in rows)>=15 for c in CELLS)
def futile(rows,L,c):return sum(r['kind']=='K0' and r['L']==L and r['cell']==c and r['status'] in ('SAT','UNKNOWN') for r in rows)>=2
def combine(es):
 if not es:return 'NOT_RUN'
 a=es[0]['status']
 if a!='UNSAT':return a
 if len(es)!=2:return 'UNKNOWN'
 if es[1]['status']=='SAT':raise ValueError('independent encoders disagree')
 return 'UNSAT' if es[1]['status']=='UNSAT' else 'UNKNOWN'
def binomial():
 out=[]
 for p in [Fraction(90,100),Fraction(97,100),Fraction(99,100)]:
  v=p**16+16*p**15*(1-p)
  out.append({'rate':str(p),'pass_at_least15of16_exact':str(v),'decimal':float(v)})
 return out

def validate(rows,plan):
 expected=[(L,j['id'],c) for L in plan['L_attempts'] for j in plan['jobs'] for c in plan['cells']]
 actual=[(r['L'],r['id'],r['cell']) for r in rows]
 assert actual==expected,'whole-pilot row order or coverage mismatch'
 stopped=set();counts={}
 for r in rows:
  assert r['status'] in STATUSES
  assert r['status']==combine(r['encoders'])
  assert len(r['encoders'])<=2
  if len(r['encoders'])==2:assert r['encoders'][0]['status']=='UNSAT'
  for e in r['encoders']:assert not e.get('assignment_returned',False)
  k=(r['L'],r['cell'])
  if r['kind']=='K0':
   if k in stopped:assert r['status']=='NOT_RUN'
   counts[k]=counts.get(k,0)+int(r['status'] in ('SAT','UNKNOWN'))
   if counts[k]>=2:stopped.add(k)
 return {'status':'PASS','rows':len(rows),'frozen_order':True,'no_assignments':True}

def finalizer(z):
 cells=z.get('cells',[x['id'] for x in read(G/'geometry.json')]);eyes=z.get('eyes',[])
 if z.get('control_failed'):v='FAILED_CONTROL'
 elif not z.get('pilot_pass',True):v='COMPILED_WEAK'
 elif z.get('gap_mismatch'):v='INTEGRITY_STOP'
 elif sum(s in ('UNKNOWN','NOT_RUN') for s in eyes)>len(cells)/2:v='UNKNOWN_CAP'
 elif len(eyes)==len(cells) and all(s=='UNSAT' for s in eyes):v='ALL_ELIGIBLE_UNSAT'
 elif 'UNSAT' in eyes:v='PARTIAL_UNSAT'
 elif len(eyes)==len(cells) and all(s=='SAT' for s in eyes):v='ALL_SAT'
 else:v='UNKNOWN_CAP'
 return {'verdict':v,'excluded':[c for c,s in zip(cells,eyes) if s=='UNSAT'] if v not in ('FAILED_CONTROL','COMPILED_WEAK','INTEGRITY_STOP') else [],'counts':{s:eyes.count(s) for s in STATUSES},'scoreboard_weight':0,'Eye_bits_removed':0,'binomial_per_cell':binomial()}
def table(rows):
 out='|L|Cell|Kind|SAT|UNSAT|UNKNOWN|NOT_RUN|Seconds|\n|---:|---|---|---:|---:|---:|---:|---:|\n'
 for L in sorted(set(r['L'] for r in rows)):
  for c in CELLS:
   for kind in ['K0','uniform']:
    rs=[r for r in rows if r['L']==L and r['cell']==c and r['kind']==kind]
    out+='|'+str(L)+'|'+c+'|'+kind+'|'+ '|'.join(str(sum(r['status']==s for r in rs)) for s in STATUSES)+'|'+format(sum(e.get('process_seconds',0) for r in rs for e in r['encoders']),'.3f')+'|\n'
 return out
def render(z):return '|Verdict|Excluded|Weight|Eye bits|\n|---|---|---:|---:|\n|'+z['verdict']+'|'+(', '.join(z['excluded']) or 'none')+'|0|0|\n'
def gap_table(value):
    """Recognize explicit gap/count rows or integer-keyed count maps; reject ambiguity."""
    candidates=[];count_keys=['equal_pairs','equal','count','pairs','total','observed','n_equal','equal_count']
    def count(v):
        if isinstance(v,int) and not isinstance(v,bool):return v
        if isinstance(v,list):return len(v)
        if isinstance(v,dict):
            found=[v[k] for k in count_keys if k in v and isinstance(v[k],int)]
            if found and len(set(found))==1:return found[0]
        return None
    def walk(v):
        if isinstance(v,dict):
            if all(str(g) in v for g in range(2,13)):
                out={str(g):count(v[str(g)]) for g in range(2,13)}
                if all(x is not None for x in out.values()):candidates.append(out)
            for x in v.values():walk(x)
        elif isinstance(v,list):
            rows={}
            for r in v:
                if isinstance(r,dict):
                    g=r.get('gap',r.get('lag'))
                    if isinstance(g,int) and 2<=g<=12:
                        c=count(r)
                        if c is not None:rows[str(g)]=c
            if len(rows)==11:candidates.append(rows)
            for x in v:walk(x)
    walk(value)
    unique={json.dumps(x,sort_keys=True):x for x in candidates}
    if len(unique)!=1:raise ValueError('gap receipt schema missing or ambiguous')
    return next(iter(unique.values()))
