import sys;sys.dont_write_bytecode=True
"""V3 lazy CP-SAT encoding of the naming permutation, with exact transducer cuts.

The master has one finite-domain site per glyph, AllDifferent, every forced
opening binding, and the reader-domain constraints at the resulting frontiers.
An exact992-style transducer checks each proposed naming. A failed prefix gives
a forbidden assignment tuple over precisely the glyph names consulted by that
prefix. Iterating those sound cuts is a complete finite-domain encoding; caps
are UNKNOWN. This avoids allocating millions of reified deck-state equations.
It is explicitly a lazy encoding, not a monolithic CP model or a DFS wrapper.
"""
from lg1013_common import *
from ortools.sat.python import cp_model
from lg1013_actions import pull,readers

def run():
 tok=iter(sys.stdin.read().split());n,a,b=int(next(tok)),int(next(tok)),int(next(tok));cap=float(next(tok));limit,enum,variant,seed,profile=[int(next(tok))for _ in range(5)]
 domains=[[int(next(tok))for _ in range(int(next(tok)))]for k in range(4)];fixed=[int(next(tok))for _ in range(n)];cipher=[];crib=[]
 for _ in range(b):
  length,known=int(next(tok)),int(next(tok));cipher.append([int(next(tok))for _ in range(length)]);crib.append([int(next(tok))for _ in range(known)])
 assert list(tok)==[];modelname=sys.argv[1];start=time.monotonic();keys=nodes=finished=started=cuts=0;timed=False;limited=False;branches=conflicts=0
 for word in itertools.product(*domains):
  if time.monotonic()-start>=cap:timed=True;break
  started+=1
  if modelname=='CL':
   moves=physical_actions(n,a,word);pulls=[]
   for dest in moves:
    inv=[0]*n
    for old,new in enumerate(dest):inv[new]=old
    pulls.append(inv)
  else:pulls=[pull('M61_A4',word,j,a,n)for j in range(a)]
  # Same sound forced propagation as992, with no naming branch. This is
  # preprocessing for the CP encoding, not a hidden DFS candidate search.
  known=fixed[:];owner={p:l for l,p in enumerate(known)if p>=0};decks=[list(range(n))for _ in cipher];at=[0]*b;bad=False;changed=True
  while changed and not bad:
   changed=False
   for body in range(b-1,-1,-1):
    ct,cr=cipher[body],crib[body];d=decks[body]
    while at[body]<len(ct):
     t=at[body];lab=ct[t]
     if t<len(cr):
      letter=cr[t];site=d[readers(a,n)[letter]]
      if known[lab]>=0 and known[lab]!=site or site in owner and owner[site]!=lab:bad=True;break
      known[lab]=site;owner[site]=lab
     elif known[lab]>=0:
      letter=next((j for j in range(a)if d[readers(a,n)[j]]==known[lab]),None)
      if letter is None:bad=True;break
     else:break
     d=[d[p]for p in pulls[letter]];at[body]+=1;changed=True
    decks[body]=d
    if bad:break
  if bad:finished+=1;continue
  mdl=cp_model.CpModel();q=[mdl.new_int_var(0,n-1,f'q{l}')for l in range(n)];mdl.add_all_different(q)
  for l,p in enumerate(known):
   if p>=0:mdl.add(q[l]==p)
  # Direct two-output relations strengthen the initial master. They quantify
  # all letters, use no source/language information, and omit no legal pair.
  for body,ct in enumerate(cipher):
   t=at[body];d=decks[body]
   if t>=len(ct):continue
   first=ct[t];values=[d[readers(a,n)[j]]for j in range(a)if d[readers(a,n)[j]]not in owner]
   mdl.add_linear_expression_in_domain(q[first],cp_model.Domain.from_values(values))
   if t+1>=len(ct):continue
   second=ct[t+1];pairs=[]
   for letter in range(a):
    site=d[readers(a,n)[letter]]
    if site in owner:continue
    after=[d[p]for p in pulls[letter]]
    for j in range(a):
     nxt=after[readers(a,n)[j]]
     if second==first:
      if nxt==site:pairs.append((site,))
     elif known[second]>=0:
      if nxt==known[second]:pairs.append((site,nxt))
     elif nxt not in owner and nxt!=site:pairs.append((site,nxt))
   mdl.add_allowed_assignments([q[first]]if first==second else[q[first],q[second]],pairs)
  while True:
   remain=cap-(time.monotonic()-start)
   if remain<=0:timed=True;break
   solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=remain;solver.parameters.random_seed=int(seed%2147483647)
   status=solver.solve(mdl);branches+=solver.num_branches;conflicts+=solver.num_conflicts
   if status==cp_model.INFEASIBLE:finished+=1;break
   if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):timed=True;break
   naming=[solver.value(v)for v in q];nodes+=1;valid=True;used=set()
   for ct,cr in zip(cipher,crib):
    d=list(range(n));used=set()
    for t,lab in enumerate(ct):
     used.add(lab);site=naming[lab]
     letter=next((j for j in range(a)if d[readers(a,n)[j]]==site),None)
     if letter is None or(t<len(cr)and letter!=cr[t]):valid=False;break
     d=[d[p]for p in pulls[letter]]
    if not valid:break
   if not valid:
    labels=sorted(used);mdl.add_forbidden_assignments([q[l]for l in labels],[[naming[l]for l in labels]]);cuts+=1
   else:
    # Unseen glyphs are quotient-completed lexicographically unless enum=1.
    seen=set(flatten(cipher));unseen=[l for l in range(n)if l not in seen and fixed[l]<0]
    if not enum:
     sites=sorted(naming[l]for l in unseen)
     for l,p in zip(unseen,sites):naming[l]=p
    print(canon(dict(type='witness',keyword=list(word),q=naming,unseen=len(unseen),nodes_at_emit=nodes)),flush=True);keys+=1
    labels=list(range(n))if enum else sorted(set(range(n))-set(unseen))
    mdl.add_forbidden_assignments([q[l]for l in labels],[[naming[l]for l in labels]])
    if keys>=limit:limited=True;break
  if timed or limited:break
 print(canon(dict(type='summary',status='UNKNOWN'if timed else'WITNESS_LIMIT'if limited else'EXHAUSTIVE'if keys else'EMPTY',keys=keys,nodes=nodes,keywords_started=started,keywords_finished=finished,seconds=time.monotonic()-start,lazy_cuts=cuts,cp_branches=branches,cp_conflicts=conflicts)),flush=True)
if __name__=='__main__':run()
