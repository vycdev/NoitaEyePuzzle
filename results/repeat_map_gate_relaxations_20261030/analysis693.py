"""Frozen threshold-removal consumer; input is own compact carrier records."""
import collections, itertools, json
from instrument693 import GATES
ARMS=('K0','R_6_3','R_8_0','R_6_2','R_4_3')
UNDEFINED={'unknown_closure','early_undefined','next_undefined'}
EVENTS=('C','E')+tuple('C-'+x for x in GATES)+tuple('E-'+x for x in GATES)
def outcomes(r):
 good=r['eligible'];fail=r['fail'];q=r['q']
 c=good and not fail
 return [c,c and q]+[good and not(fail & ~(1<<i)) for i in range(8)]+[q and good and not(fail & ~(1<<i)) for i in range(8)]
def consume(rows,expected=None):
 bytrial={};cells={}
 for r in rows:
  key=(r['trial'],r['id'])
  if key in cells:raise ValueError('duplicate '+str(key))
  cells[key]=r;bytrial.setdefault(r['trial'],{})[r['id']]=r
 if expected is not None:
  want={(j['trial'],j['id']) for j in expected}
  if set(cells)!=want or len(expected)!=len(want) or [(r['trial'],r['id']) for r in rows]!=[(j['trial'],j['id']) for j in expected]:raise ValueError('authenticated ordered role allocation mismatch')
  for t,rr in bytrial.items():
   if any(x['language']!=rr['K0']['language'] or x['book']!=rr['K0']['book'] or x['source_hash']!=rr['K0']['source_hash'] for x in rr.values()):raise ValueError('paired metadata mismatch')
 return bytrial
def cell(rows):
 z={'allocated':len(rows),'eligible':0,'excluded':collections.Counter(),'Q':0,'C':0,'E':0,'relaxed_C':{},'relaxed_E':{},'new_C':{},'new_E':{},'Q_failure_patterns':{f'{i:08b}':0 for i in range(256)},'Q_eligible_failure_patterns':{f'{i:08b}':0 for i in range(256)},'Q_pattern_undefined':0}
 vals=[0]*18
 for r in rows:
  z['Q']+=r['q'];z['eligible']+=r['eligible']
  for reason in r['reasons']:z['excluded'][reason]+=1
  if r['q']:
   if UNDEFINED.intersection(r['reasons']):z['Q_pattern_undefined']+=1
   else:z['Q_failure_patterns'][f"{r['fail']:08b}"]+=1
   if r['eligible']:z['Q_eligible_failure_patterns'][f"{r['fail']:08b}"]+=1
  vals=[x+y for x,y in zip(vals,outcomes(r))]
 z['C'],z['E']=vals[:2];z['ineligible']=sum(not x['eligible'] for x in rows);z['undefined']=sum(bool(UNDEFINED.intersection(x['reasons'])) for x in rows);z['Q_and_not_C']=z['Q']-z['E']
 z['Q_and_not_C_eligible']=sum(r['q'] and r['eligible'] and r['fail']!=0 for r in rows)
 for i,g in enumerate(GATES):
  z['relaxed_C'][g]=vals[2+i];z['relaxed_E'][g]=vals[10+i];z['new_C'][g]=vals[2+i]-z['C'];z['new_E'][g]=vals[10+i]-z['E']
 z['recovered_fraction']={g:(z['new_E'][g]/z['Q_and_not_C'] if z['Q_and_not_C'] else None) for g in GATES}
 z['eligible_recovered_fraction']={g:(z['new_E'][g]/z['Q_and_not_C_eligible'] if z['Q_and_not_C_eligible'] else None) for g in GATES}
 z['excluded']=dict(z['excluded']);return z
def pair(blocks,arm):
 result={e:{'00':0,'01':0,'10':0,'11':0,'excluded':0,'undefined':0,'difference':None} for e in EVENTS}
 for rs in blocks:
  if arm not in rs or 'K0' not in rs:continue
  a,b=rs['K0'],rs[arm]; av,bv=outcomes(a),outcomes(b)
  for i,e in enumerate(EVENTS):
   z=result[e]
   if not a['eligible'] or not b['eligible']:
    z['excluded']+=1
    if UNDEFINED.intersection(a['reasons']) or UNDEFINED.intersection(b['reasons']):z['undefined']+=1
   else:z[str(int(av[i]))+str(int(bv[i]))]+=1
 for z in result.values():
  n=sum(z[x] for x in ('00','01','10','11'));z['defined_n']=n;z['difference']=(z['01']-z['10'])/n if n else None
 return result
def tables(rows,expected=None):
 blocks=consume(rows,expected);out={'cells':{},'paired':{},'books':{}}
 for scope in ('all','en','fi'):
  sample=[r for r in rows if scope=='all' or r['language']==scope]
  out['cells'][scope]={a:cell([r for r in sample if r['id']==a]) for a in ARMS}
  out['paired'][scope]={a:pair([rs for rs in blocks.values() if scope=='all' or rs['K0']['language']==scope],a) for a in ARMS[1:]}
 for b in sorted({(r['language'],str(r['book'])) for r in rows}):
  out['books'][','.join(b)]={a:cell([r for r in rows if (r['language'],str(r['book']))==b and r['id']==a]) for a in ARMS}
 return out
def render(z):
 lines=['| Scope | Arm | Allocated | Eligible | Ineligible | Undefined | Q | C | E | Q and not C |','|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
 for scope,arms in z['cells'].items():
  for arm,x in arms.items():lines.append('| '+' | '.join(map(str,[scope,arm,x['allocated'],x['eligible'],x['ineligible'],x['undefined'],x['Q'],x['C'],x['E'],x['Q_and_not_C']]))+' |')
 lines+=['','| Scope | Arm | Removed | Relaxed C | New C | Relaxed E | New E | Fraction of all Q and not C |','|---|---|---|---:|---:|---:|---:|---:|']
 for scope,arms in z['cells'].items():
  for arm,x in arms.items():
   for g in GATES:
    f=x['recovered_fraction'][g];lines.append('| '+' | '.join(map(str,[scope,arm,g,x['relaxed_C'][g],x['new_C'][g],x['relaxed_E'][g],x['new_E'][g],'undefined' if f is None else f'{f:.8f}']))+' |')
 lines+=['','| Scope | Arm | Event | 00 | 01 | 10 | 11 | Excluded | Undefined | Difference arm − K0 |','|---|---|---|---:|---:|---:|---:|---:|---:|---:|']
 for scope,arms in z['paired'].items():
  for arm,events in arms.items():
   for e,x in events.items():lines.append('| '+' | '.join(map(str,[scope,arm,e,*[x[k] for k in ('00','01','10','11','excluded','undefined')],'undefined' if x['difference'] is None else f"{x['difference']:.8f}"]))+' |')
 return '\n'.join(lines)+'\n'
