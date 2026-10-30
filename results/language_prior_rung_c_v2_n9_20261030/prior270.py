"""Exact probability of an annotated TC factor recipe (not class marginal)."""
import itertools,math
from fractions import Fraction as Q
C=Q(7836693,500000000)

def recipe_mass(key):
    n,a,m=key['n'],key['a'],key['m'];region=set(key['F']);f=len(region);g=n-f
    s=key['S'];k=sum(s[x] not in region for x in region)
    ws=Q(math.factorial(k),math.factorial(f)*math.factorial(g)*math.perm(max(f,g),k))*C**k*(1-C)**(min(f,g)-k)
    mass=ws/math.comb(n,a)/math.comb(n-a,f-a)
    pairs=list(itertools.combinations(range(n),2))
    def pairmass(pair):
        x,y=pair
        if (x in region)!=(y in region):return C/n*(Q(1,f)+Q(1,g))
        return (1-C)*Q(2,n*(f-1 if x in region else g-1))
    weights={pair:pairmass(pair) for pair in pairs}
    # Enumerate only one action's pair recipes to obtain its rejection normalizer.
    # No joint action tuple, source or shuffle enumeration occurs here.
    normals=[Q(0) for _ in range(a)]
    for ps in itertools.product(pairs,repeat=m):
        u=s.copy();w=Q(1)
        for x,y in ps:u[x],u[y]=u[y],u[x];w*=weights[x,y]
        for letter,r in enumerate(key['read']):
            if r not in [u[x] for x in key['read']]:normals[letter]+=w
    for letter,ps in enumerate(key['pairs']):
        w=Q(1)
        for pair in ps:w*=weights[tuple(sorted(pair))]
        mass*=w/normals[letter]
    return mass

def score(key,text,p):
    from common import history
    history()
    from source_probability import probability
    mass=recipe_mass(key)*probability(p,text)
    return dict(exact=str(mass),log_score=math.log(mass.numerator)-math.log(mass.denominator) if mass else None,
        interpretation='Annotated F,S,ordered unordered-endpoint pair recipe times marginalized source likelihood; physical factor recipes and plaintext classes are not summed.')
