"""Independent literal-card reachability and exact one-card core certificates.

No production domain, circuit, source generator or selector is imported.
Only finite physical-site sets, public action permutations and observation facts
are used. This checker never chooses a glyph naming or emits source text.
"""
from dd1104_common import *

def public_model(name,n=83,A=27):
 port={'PORT10':10,'PORT7':7}.get(name,4);b={'BANK1':1,'BANK2':2}.get(name,0)
 cycle=[(s+1)%n for s in range(n)];active=[]
 for s in cycle:active.append(port if s==1 else 1 if s==port else s)
 return dict(name=name,n=n,A=A,bank=[(3*a+b)%n for a in range(A)],actions=[cycle,active],unknown=name=='H27')

def occupied(model,lengths):
 """All marginal origin sites by literal card-array union, each body reset."""
 n=model['n'];out=[]
 for length in lengths:
  deck=[{s}for s in range(n)];body=[]
  for t in range(length):
   body.append(set().union(*(deck[s]for s in model['bank'])))
   deck=[set().union(*(deck[U[s]]for U in model['actions']))for s in range(n)]
  out.append(body)
 return out

def naive_match(domains,n):
 """Separate augmenting-path implementation; return Hall or a site matching."""
 assigned={}
 def add(g,seen):
  for s in sorted(domains[g]):
   if s in seen:continue
   seen.add(s)
   if s not in assigned or add(assigned[s],seen):assigned[s]=g;return True
  return False
 for g in sorted(range(n),key=lambda q:len(domains[q])):
  if not add(g,set()):
   L={g};R=set();pending=[g]
   while pending:
    a=pending.pop()
    for s in domains[a]:
     if s in R:continue
     R.add(s)
     if s in assigned and assigned[s]not in L:L.add(assigned[s]);pending.append(assigned[s])
   assert len(R)<len(L)
   return dict(status='EMPTY',Hall_glyphs=sorted(L),Hall_sites=sorted(R))
 return dict(status='OPEN',matching=[next(s for s,g2 in assigned.items()if g2==g)for g in range(n)])

def unary(model,ct,facts=None,tables=None):
 n=model['n'];tables=occupied(model,list(map(len,ct)))if tables is None else tables;dom=[set(range(n))for _ in range(n)]
 if facts is None:facts=[(b,t,ct[b][t])for b,row in enumerate(ct)for t in range(len(row))]
 for b,t,g in facts:dom[g]&=tables[b][t]
 result=naive_match(dom,n);result['domains']=[sorted(s)for s in dom];return result

def card_support(model,facts,lengths,keep_paths=False):
 """Exact single named-card feasibility under fixed public parity actions.

Other glyphs are unobserved. At a constrained emission the card must occupy a
bank site; that site's rank chooses its parity action. Else either parity action
can be realized by an unspecified source rank. For H27, fixed parity gives legal
removal witnesses; allowing either action at constrained cells is used only as
an overapproximation for an EMPTY certificate.
"""
 n=model['n'];bank={s:a for a,s in enumerate(model['bank'])};inv=[]
 for U in model['actions']:inv.append([U.index(s)for s in range(n)])
 grouped=collections.defaultdict(dict)
 glyphs={g for _,_,g in facts};assert len(glyphs)<=1
 for b,t,g in facts:grouped[b][t]=g
 origins=[];paths={}
 for origin in range(n):
  good=True;allpaths={}
  for b,obs in grouped.items():
   states={origin:[]}
   for t in range(max(obs)+1):
    nxt={}
    for pos,path in states.items():
     if t in obs:
      if pos not in bank:continue
      choices=range(2)if model.get('unknown',False)else[bank[pos]%2]
     else:choices=range(2)
     for c in choices:
      q=inv[c][pos]
      if q not in nxt:nxt[q]=path+[(pos,c)]if keep_paths else []
    states=nxt
    if not states:break
   if not states:good=False;break
   if keep_paths:allpaths[str(b)]=next(iter(states.values()))
  if good:
   origins.append(origin)
   if keep_paths:
    paths[str(origin)]=allpaths
    break
 return dict(status='OPEN'if origins else'EMPTY',origins=origins,paths=paths)

def minimal_core(model,ct):
 """Prefer the shortest independent unary contradiction, no naming branch."""
 tables=occupied(model,list(map(len,ct)));occ=collections.defaultdict(list)
 for b,row in enumerate(ct):
  for t,g in enumerate(row):occ[g].append((b,t,g))
 # Deterministic shortest2fact selection. It does not prespecify Eye coordinates.
 for g in sorted(occ):
  for a,b in itertools.combinations(occ[g],2):
   if not(tables[a[0]][a[1]]&tables[b[0]][b[1]]):return [a,b],dict(method='literal_unary_disjoint',glyph=g)
 whole=unary(model,ct,tables=tables)
 if whole['status']=='EMPTY':
  # Restrict to the Hall-deficient glyphs first, then delete facts to fixed point.
  relevant=set(whole['Hall_glyphs']);core=[q for g in sorted(occ)if g in relevant for q in occ[g]]
  for q in list(core):
   trial=core.copy();trial.remove(q)
   if unary(model,ct,trial,tables)['status']=='EMPTY':core=trial
  return core,dict(method='literal_unary_Hall')
 return None,dict(method='no_independent_unary_core')

def verify_core(model,ct,core):
 tables=occupied(model,list(map(len,ct)));check=unary(model,ct,core,tables);assert check['status']=='EMPTY'
 removals=[]
 for j in range(len(core)):
  sub=core[:j]+core[j+1:];z=unary(model,ct,sub,tables);assert z['status']=='OPEN'
  # For a single-glyph core, a complete one-card physical DP proves EMPTY and
  # supplies actual transition paths after each deletion, beyond unary matching.
  phys=None
  if len({g for _,_,g in sub})<=1:
   fixed=copy.deepcopy(model);fixed['unknown']=False;phys=card_support(fixed,sub,list(map(len,ct)),True)
   assert phys['status']=='OPEN'
  removals.append(dict(deleted=list(core[j]),matching=z['matching'],physical_one_card=phys))
 physical_empty=None
 if len({g for _,_,g in core})==1:
  physical_empty=card_support(model,core,list(map(len,ct)));assert physical_empty['status']=='EMPTY'
 return dict(status='PASS',independent_unary=check,physical_one_card_empty=physical_empty,one_fact_deletions=removals,minimality='Every single deletion has an independent matching witness; single-glyph cores additionally have physical card-path witnesses under one fixed public parity map. No source text or naming key is selected.')

def literal_fixedpoint(model,ct,facts):
 """Separate literal-card conditional-union checker for non-unary cores.

This uses physical slot arrays directly, rather than the production conjugated
swap coordinates. No branching. Matching edge support is computed by transitive
reachability of the alternating graph, separately from production SCCs.
"""
 n=model['n'];A=model['A'];vals=[]
 def new(s):vals.append(set(s));return len(vals)-1
 root=[new({s})for s in range(n)];names=[new(range(n))for g in range(n)];H=[new({0,1}if model.get('unknown')else{a%2})for a in range(A)];rel=[];trans=[];obs=[];keep={(b,t):g for b,t,g in facts}
 for b,row in enumerate(ct):
  deck=root.copy()
  for t in range(len(row)):
   a=new(range(A));p=new(range(2));rel.append((a,p))
   if (b,t)in keep:obs.append((a,names[keep[b,t]],[deck[s]for s in model['bank']]))
   out=[]
   for s in range(n):
    candidates=[deck[U[s]]for U in model['actions']]
    if candidates[0]==candidates[1]:out.append(candidates[0])
    else:
     z=new(range(n));trans.append((p,z,candidates));out.append(z)
   deck=out
 iterations=0
 while True:
  iterations+=1;changed=False
  def intersect(v,s):
   nonlocal changed
   q=vals[v]&s
   if q!=vals[v]:changed=True;vals[v]=q
  for a,p in rel:
   valid={aa for aa in vals[a]if vals[H[aa]]&vals[p]};possible=set().union(*(vals[H[aa]]&vals[p]for aa in valid))if valid else set();intersect(a,valid);intersect(p,possible)
   if len(vals[a])==1:intersect(H[next(iter(vals[a]))],vals[p])
  for p,z,xs in trans:
   valid={c for c in vals[p]if vals[z]&vals[xs[c]]};intersect(p,valid);intersect(z,set().union(*(vals[xs[c]]for c in valid))if valid else set())
   if len(vals[p])==1:intersect(xs[next(iter(vals[p]))],vals[z])
  for a,g,xs in obs:
   valid={aa for aa in vals[a]if vals[g]&vals[xs[aa]]};intersect(a,valid);intersect(g,set().union(*(vals[xs[aa]]for aa in valid))if valid else set())
   if len(vals[a])==1:intersect(xs[next(iter(vals[a]))],vals[g])
  if any(not s for s in vals):return dict(status='EMPTY',reason='empty_literal_card_domain',iterations=iterations)
  mat=naive_match([vals[v]for v in names],n)
  if mat['status']=='EMPTY':return dict(status='EMPTY',reason='Hall',certificate=mat,iterations=iterations)
  mate=mat['matching'];owner={s:g for g,s in enumerate(mate)};reach=[{owner[s]for s in vals[v]}for v in names]
  for k in range(n):
   for g in range(n):
    if k in reach[g]:reach[g]|=reach[k]
  for g,v in enumerate(names):intersect(v,{s for s in vals[v]if g in reach[owner[s]]})
  if not changed:return dict(status='OPEN',iterations=iterations,naming_domain_sizes=[len(vals[v])for v in names])
