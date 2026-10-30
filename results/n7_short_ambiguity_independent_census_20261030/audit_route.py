"""Independent physical-census reduction and exact global-alignment grading.

Source probability is shared with 518; TC coefficients are the specified
197/270 equations. Test-only N5 uses explicit synthetic integer masses.
"""
from fractions import Fraction
from itertools import permutations
import math

def tc_mass(state,n=7):
    if n!=7:raise ValueError('TC prior specified only for N7')
    k,nf,ng=state;f=3;g=4;nx=k-nf-ng;c=Fraction(7836693,500000000)
    if k<0 or k>3 or nf<0 or ng<0 or nf+ng>3:raise ValueError('invalid coefficient')
    ws=Fraction(math.factorial(k),math.factorial(f)*math.factorial(g)*math.perm(max(f,g),k))*c**k*(1-c)**(min(f,g)-k)
    wf=Fraction(2,n*(f-1))*(1-c);wg=Fraction(2,n*(g-1))*(1-c)
    wx=c*Fraction(1,n)*(Fraction(1,f)+Fraction(1,g));z=1-f*wx
    return ws*Fraction(1,g)**(3-k)*(wf/z)**nf*(wg/z)**ng*(wx/z)**nx/math.comb(n,3)

def keymass(counts,coefficient=tc_mass):
    return sum((coefficient(state)*n for state,n in counts.items()),Fraction(0))

def canonical(text):
    m={};return tuple(m.setdefault(a,len(m)) for a in text)

def distance(x,y):
    if len(x)!=len(y):raise ValueError('length')
    return min(sum(a!=p[b] for a,b in zip(x,y)) for p in permutations(range(3)))

def reduce_classes(classes,likelihood,coefficient=tc_mass):
    result={}
    for text,counts in classes.items():
        t=canonical(text)
        if t!=text or t in result:raise ValueError('noncanonical or duplicate class')
        mass=keymass(counts,coefficient); source=Fraction(likelihood(text))
        if mass<=0 or source<0:raise ValueError('invalid mass')
        result[t]=(mass,source,mass*source)
    return result

def grade(reduced,truth):
    truth=canonical(truth)
    if not reduced:return {'empty':True}
    if truth not in reduced:raise ValueError('truth missing from complete class set')
    maximum=max(x[2] for x in reduced.values());top=sorted(t for t,v in reduced.items() if v[2]==maximum)
    chosen=top[0];on_top=truth in top
    return {'empty':False,'selected':chosen,'maximum':maximum,'width':len(top),'correct':chosen==truth,
        'strict_miss':not on_top,'tie_miss':on_top and chosen!=truth,'truth_top_tie':on_top and len(top)>1,
        'material':on_top and any(50*distance(t,truth)>len(truth) for t in top),
        'distances':tuple(distance(t,truth) for t in top)}

def compare(expected,actual):
    # Compare identities, entire class sets and every integer coefficient; a
    # rehashed omitted class or changed coefficient cannot pass this check.
    if set(expected)!=set(actual):raise ValueError('identity mismatch')
    for ident in sorted(expected):
        a,b=expected[ident],actual[ident]
        if set(a)!=set(b):raise ValueError(f'class-set mismatch {ident}')
        for c in sorted(a):
            if a[c]!=b[c]:raise ValueError(f'coefficient mismatch {ident} {c}')

def historical_adapter(obj):
    # Step 518/525 catalogue classes carry flat plaintext, integer coefficient
    # dict with decimal state k*100+nf*10+ng, and rational class_mass.
    out={}
    for row in obj['classes']:
        t=tuple(row['plaintext']); counts={}
        for state,v in row['coefficients'].items():
            z=int(state);counts[(z//100,z%100//10,z%10)]=int(v)
        if t in out:raise ValueError('duplicate historical class')
        if keymass(counts)!=Fraction(row['class_mass']):raise ValueError('historical mass mismatch')
        out[t]=counts
    return out

def report(g):
    if g['empty']:return 'empty fibre'
    return (f"width={g['width']}; correct={g['correct']}; strict_miss={g['strict_miss']}; "
            f"tie_miss={g['tie_miss']}; truth_top_tie={g['truth_top_tie']}; material={g['material']}")

def validated_record(identity,reduced,truth,record):
    expected=grade(reduced,truth)
    if record.get('identity')!=identity:raise ValueError('identity mismatch')
    if record.get('grade')!=expected:raise ValueError('grade mismatch')
    if record.get('report')!=report(expected):raise ValueError('numerical report mismatch')
    return True
