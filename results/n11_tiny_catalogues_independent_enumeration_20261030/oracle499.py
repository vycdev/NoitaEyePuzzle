"""Unpruned named-key physical oracle against the owned C++ loops, N=4."""
import itertools,json,re,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
pref=[5,5,1,1,1,1,1,1,5,1,1,1,1,1,1,1,1,1,1,1,1,1,2,2,2,2,2,2,3,3,3,2,2,2,4,4,4]
def oracle(ct):
 n=4; pairs=list(itertools.combinations(range(n),2)); decoded=tree=0; witnesses=[]
 for S in itertools.permutations(range(n)):
  for R in itertools.permutations(range(n),3):
   for T in itertools.product(range(len(pairs)),repeat=3):
    U=[]
    for t in T:
     x,y=pairs[t]; v=list(range(n));v[x],v[y]=v[y],v[x];U.append([S[z] for z in v])
    if any(R[a] in [U[a][r] for r in R] for a in range(3)):continue
    plain=[];valid=True
    for row in ct:
     deck=list(range(n));out=[]
     for symbol in row:
      bank=[deck[r] for r in R]
      if symbol not in bank:valid=False;break
      a=bank.index(symbol);out.append(a);deck=[deck[x] for x in U[a]]
     if not valid:break
     plain.append(out)
    if not valid:continue
    flat=sum(plain,[]); seen=[]
    for a in flat:
     if a not in seen:seen.append(a)
    if seen!=list(range(len(seen))):continue
    decoded+=1
    actual=[]
    for i in range(9):
     for j in range(i+1,9):actual.append(next((k for k in range(11) if plain[i][k]!=plain[j][k]),11))
    if actual!=pref:continue
    tree+=1;witnesses.append((R,S,T,tuple(flat)))
 return decoded,tree,sorted(witnesses)
def run(ct):
 s=' '.join(map(str,[4]+sum(ct,[])))+'\n'
 p=subprocess.run([str(root/'generated/enumerate499')],input=s,text=True,capture_output=True,check=True)
 m=re.search(r'decoded (\d+) tree (\d+) complete 1',p.stderr);assert m,p.stderr
 return int(m[1]),int(m[2]),p.stdout
# First sequence is a complete legal physical encoding with repeated reads;
# the second is impossible because legal no-double updates prohibit equal neighbours.
pairs=list(itertools.combinations(range(4),2)); R=(0,1,2)
for S in itertools.permutations(range(4)):
 legal=[]
 for a in range(3):
  opts=[]
  for t,(x,y) in enumerate(pairs):
   v=list(range(4));v[x],v[y]=v[y],v[x]
   if R[a] not in [S[v[r]] for r in R]:opts.append(t)
  legal.append(opts)
 if all(legal):break
else:raise AssertionError('no legal key')
T=tuple(x[0] for x in legal)
def encode():
 out=[]
 for b in range(9):
  deck=list(range(4));row=[]
  for t in range(11):
   a=(b+t)%3;row.append(deck[R[a]]);x,y=pairs[T[a]];v=list(range(4));v[x],v[y]=v[y],v[x];deck=[deck[S[v[j]]] for j in range(4)]
  out.append(row)
 return out
cases=[encode(),[[0]*11 for _ in range(9)]];results=[]
for ct in cases:
 a,b,w=oracle(ct);x,y,out=run(ct);assert (a,b)==(x,y) and len(out.splitlines())==len(w)
 results.append({'oracle_decoded':a,'oracle_tree':b,'native_decoded':x,'native_tree':y,'full_unpruned':True})
(root/'ORACLE.json').write_text(json.dumps({'status':'PASS','cases':results},indent=2)+'\n')
print(json.dumps(results))
