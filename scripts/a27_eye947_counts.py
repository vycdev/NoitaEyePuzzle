"""Independent exact stars-and-bars rank counts for the947 collector/runner.
Stable sorting requires a strict rise when adjacent column indices descend.
Subtract cumulative descents: six values become nondecreasing on[0,A-1-D].
Supplied values are fixed anchors; each intervening weakly increasing interval
has binomial(delta+k,k) fillings. This does not call native search/count code.
"""
import itertools,functools,math,collections
ROUTES=list(itertools.permutations(range(6)))
@functools.lru_cache(None)
def route_number(r,fixed,A):
 route=ROUTES[r];desc=0;anchors=[(-1,0)]
 for d,j in enumerate(route):
  if d and route[d-1]>j:desc+=1
  if fixed[j]>=0:anchors.append((d,fixed[j]-desc))
 M=A-1-desc;anchors.append((6,M));answer=1
 if M<0:return 0
 for (i,a),(j,b)in zip(anchors,anchors[1:]):
  if a<0 or b<a or b>M:return 0
  k=j-i-1;answer*=math.comb(b-a+k,k)
 return answer

def countwords(labels,fixed,A=27):
 counts=collections.Counter(int(row[0])for row in labels)
 return sum(n*route_number(r,tuple(fixed),A)for r,n in counts.items())
