"""Independent unary checker, using literal site construction and set intersections.

No import of a naming census, selector, historical adapters, or their checker.
A fact is one occurrence (body, offset) of the same observed glyph. It requires
that glyph's fixed site to belong to the rule's occupied bank at that position.
"""
from ud1100_common import *

def physical(m,ct):
 n=m['n'];bank=m['bank'];s=m['switch'];family=m.get('family','BANK1094');key=m.get('key',0);out=[]
 assert len(bank)==m['A'] and len(set(bank))==m['A']
 def tick(b,t):
  z=t
  if family=='BANK1094':z+=t//m['period'] if m['period'] else 0
  elif t>=s:
   if family=='OFFSET4' and b:z+=(key//(2**((b-1)%4)))%2
   elif family=='PULSE4':
    for k in range(t-s+1):z+=(key//(2**(k%4)))%2
   elif family=='PHASE7':z+=(t-s+key)//7-key//7
   elif family=='RATE8' and b:z+=(t-s+1)*((key//(2**(b-1)))%2)
  return z%n
 for b,body in enumerate(ct):
  p=list(range(n));q0=tick(b,s);fixed={(x+q0)%n for x in bank};coefficient=b+1
  if family=='ROUTE16':coefficient+=2*(key+1)
  tail=sorted((x for x in range(n) if x not in fixed),key=lambda x:((x*x+coefficient*x)%n,x));shift=7*b+1
  if family=='OFFSET4':shift+=3
  if family=='ROTOR4' and b:shift+=1+(key//(2**((b-1)%4)))%2
  if family=='CHART256' and b:shift+=1+(key//(2**(b-1)))%2
  if family=='OCTAVE24' and b:shift+=1+(key//(2**(3*(b-1))))%8
  if b:
   for i,x in enumerate(tail):p[x]=tail[(i+shift)%len(tail)]
  rows=[]
  for t in range(len(body)):
   q=tick(b,t);v=[]
   for x in bank:
    z=(x+q)%n;v.append(p[z] if t>=s else z)
   rows.append(v)
  out.append(rows)
 return out

def unary(m,ct,table=None):
 table=physical(m,ct) if table is None else table
 domains={y:set(range(m['n'])) for body in ct for y in body}
 for b,body in enumerate(ct):
  for t,y in enumerate(body):domains[y]=domains[y].intersection(table[b][t])
 return domains

def intersection(m,table,coords):
 d=set(range(m['n']))
 for b,t in coords:d=d.intersection(table[b][t])
 return d

def scalar_candidates(m,table,coords):
 # Deliberately avoid set intersection for certificate verification.
 return [x for x in range(m['n']) if all(x in table[b][t] for b,t in coords)]

def minimal_core(m,ct,table=None):
 table=physical(m,ct) if table is None else table
 by=collections.defaultdict(list)
 for b,body in enumerate(ct):
  for t,y in enumerate(body):by[y].append((b,t))
 empty=[(y,coords) for y,coords in by.items() if not intersection(m,table,coords)]
 assert empty,'NONEMPTY'
 # Prefer a 2-fact certificate, then a 3-fact prefix-only certificate. This
 # order is deterministic and fixed before examining the first Eye packet.
 for size in [2,3]:
  for y,coords in sorted(empty):
   scope=coords if size==2 else [c for c in coords if c[1]<m['switch']]
   for sub in itertools.combinations(scope,size):
    if not intersection(m,table,sub):
     if all(intersection(m,table,sub[:i]+sub[i+1:]) for i in range(size)):return certify(m,ct,table,y,list(sub))
 y,coords=min(empty,key=lambda q:(len(q[1]),q[0]));core=[];d=set(range(m['n']))
 for c in coords:
  core.append(c);d&=set(table[c[0]][c[1]])
  if not d:break
 for c in core[:]:
  other=[v for v in core if v!=c]
  if not intersection(m,table,other):core=other
 return certify(m,ct,table,y,core)

def certify(m,ct,table,y,coords):
 assert not scalar_candidates(m,table,coords)
 removals=[]
 for i,c in enumerate(coords):
  remaining=coords[:i]+coords[i+1:];xs=scalar_candidates(m,table,remaining);assert xs
  removals.append(dict(removed=list(c),sat_site=xs[0]))
 times=sorted(set(t for b,t in coords));onebody=len({b for b,t in coords})==1
 return dict(glyph=y,facts=[dict(body=b,offset=t,glyph=ct[b][t],constraint='fixed_glyph_site_in_occupied_bank',sites=sorted(table[b][t])) for b,t in coords],size=len(coords),unsat=True,deletion_minimal=True,removal_witnesses=removals,classification=('within_body' if onebody else 'cross_body')+('_common_prefix' if all(t<m['switch'] for b,t in coords) else '_tail_or_boundary'),relative_clocks=[t-min(times) for t in times])
