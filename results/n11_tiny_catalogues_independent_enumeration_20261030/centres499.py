"""Reference ambient canonical-centre calculation; intended for small fixtures."""
from fractions import Fraction
from itertools import permutations,product

def canonical(x):
 names={};return tuple(names.setdefault(v,len(names)) for v in x)
def distance(x,y,a):
 return min(sum(i!=p[j] for i,j in zip(x,y)) for p in permutations(range(a)))
def all_centres(weights,a,radius):
 if not weights:return {},[]
 length=len(next(iter(weights)))
 ambient={canonical(x) for x in product(range(a),repeat=length)}
 balls={x:sum((v for y,v in weights.items() if distance(x,y,a)<=radius),Fraction()) for x in ambient}
 maximum=max(balls.values());return balls,sorted(x for x,v in balls.items() if v==maximum)
if __name__=='__main__':
 weights={(0,0,0,0):Fraction(1,2),(0,0,1,1):Fraction(1,2)}
 balls,centres=all_centres(weights,2,1)
 assert len(centres)==4 and all(x not in weights for x in centres)
 assert all(balls[x]==1 for x in centres)
 assert distance((0,0,1,1),(1,1,0,0),2)==0
 assert canonical((2,2,0,1))==(0,0,1,2)
 assert all_centres({},2,1)==({},[])
 print('PASS ambient centres',centres,'mass',balls[centres[0]])
