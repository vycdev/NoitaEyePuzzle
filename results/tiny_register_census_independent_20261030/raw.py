import itertools,math

def unrestricted(n,y,a):
 rows=list(itertools.permutations(range(y),a));total=0
 for bank in itertools.product(rows,repeat=n):
  v=1
  for row in bank:
   for c in row:v*=sum(c not in dest for dest in bank)
  total+=v
 return total

def observable(n,a):
 ds=[p for p in itertools.permutations(range(n)) if all(p[i]!=i for i in range(n))]
 return sum(all(len({v[s] for v in cols})==a for s in range(n)) for cols in itertools.product(ds,repeat=a))
