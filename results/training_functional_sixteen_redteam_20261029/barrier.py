import itertools, math, json, copy
import core
from run import scatter, verify
checks=0; classes=0; tuples=0
# Complete legal tuples for N<=4: one reader/action, fixed identity shuffle,
# exact two-factor transcripts, every deck and every binary-length training word.
for n in range(2,5):
 pairs=list(itertools.combinations(range(n),2)); ident=tuple(range(n)); readers=[0]
 for fs in itertools.product(pairs,repeat=2):
  if not core.legal(n,readers,0,fs,ident):continue
  for length in range(4):
   words=[[0]*length]; r=core.construct(n,readers,[fs],words,ident); classes+=1
   unused=sorted(set(range(n))-r['initial'])
   for d in itertools.permutations(range(n)):
    base=core.action(n,fs,ident); expected=scatter(d,readers,[base],words[0])
    for order in itertools.permutations(unused):
     deck=list(d)
     for dst,src in zip(unused,order):deck[dst]=d[src]
     for act,recipe in r['banks'][0]:
      assert len(recipe)==2 and core.legal(n,readers,0,recipe,ident)
      assert scatter(deck,readers,[act],words[0])==expected
      assert all(act[q]==base[q] for q in r['queries'][0]);tuples+=1
    checks+=1
   assert r['count']==math.factorial(len(unused))*len(r['banks'][0])
# Complete product-graph equivalence versus paired full-deck state graph, n<=3,
# two readers, two arbitrary complete action permutations.
pairchecks=0
for n in (2,3):
 perms=list(itertools.permutations(range(n))); readers=tuple(range(min(2,n)))
 for a,b in itertools.product(itertools.product(perms,repeat=2),repeat=2):
  for d in perms:
   left=tuple(range(n)); graph={(left,d)}; todo=[(left,d)]; same=True
   for l,r in todo:
    if any(l[x]!=r[x] for x in readers):same=False;break
    for aa,bb in zip(a,b):
     state=(tuple(l[x] for x in aa),tuple(r[x] for x in bb))
     if state not in graph:graph.add(state);todo.append(state)
   assert core.equivalent(n,readers,left,a,d,b)==same;pairchecks+=1
# Real checker rejects bad edge, wrong root, valid-edge parent cycle, missing site.
banks=[[((1,2,0),())]]; parents={0:None,1:(0,0),2:(1,0)}
verify(3,[0],banks,parents)
for bad in [{0:None,1:(0,0),2:(0,0)},{0:(2,0),1:(0,0),2:(1,0)},{0:None,1:(2,0),2:(1,0)},{0:None,1:(0,0)}]:
 try:verify(3,[0],banks,bad)
 except (AssertionError,KeyError):pass
 else:raise AssertionError('accepted corrupt certificate')
print(json.dumps({'classes':classes,'deck_cases':checks,'members_replayed':tuples,'product_graph_pairs':pairchecks,'parent_corruptions_rejected':4}))
