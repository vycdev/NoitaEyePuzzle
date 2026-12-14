"""Numerical sensitivity of fixed positive witnesses. No parameter fitting."""
from collections import Counter, defaultdict
from fractions import Fraction as F
import json
from struct import pack, unpack

from base import A, P, S, OUT, Budget, save

MODES = ('exact','double','single','promoted')


def single(x):
    return unpack('!f',pack('!f',x))[0]


def rounded(frac,width):
    """Integer nearest-even rounding, finite normals in our range."""
    if not frac:
        return frac
    n,d = frac.numerator,frac.denominator
    e = n.bit_length()-d.bit_length()
    if (n<<max(-e,0)) < (d<<max(e,0)):
        e -= 1
    step = F(2)**(e-width+1)
    z = frac/step
    q,r = divmod(z.numerator,z.denominator)
    if 2*r>z.denominator or (2*r==z.denominator and q%2):
        q += 1
    return q*step


def independent(x,coeff,bias):
    u = F(x,P)
    output = [int(u*coeff+bias)]
    for frac_width,op in [(53,53),(24,24),(24,53)]:
        prod = rounded(rounded(u,frac_width)*rounded(coeff,op),op)
        output.append(int(rounded(prod+rounded(bias,op),op)))
    return tuple(output)


def paths(d,i,j,xs,check_all,b):
    num = 82*d+i
    scale = num/d
    off = j/d
    scale32 = single(scale)
    off32 = single(off)
    out = [[] for _ in MODES]
    margins = []
    validated = 0
    for x in xs:
        exact,residue = divmod(num*x+j*P,d*P)
        margins.append(min(residue,d*P-residue))
        r = x/P
        q = single(r)
        bins = (exact,int(scale*r+off),int(single(single(scale32*q)+off32)),int(scale*q+off))
        if check_all or len(set(bins))>1:
            assert bins == independent(x,F(num,d),F(j,d))
            validated += 1
        for seq,value in zip(out,bins):
            seq.append(value)
    b.check()
    return out,margins,validated


def build(stream,skip):
    source = iter(reversed(stream))
    data = []
    lengths = []
    for h in reversed(skip):
        seen = {h}
        for d in range(1,4097):
            j = next(source,None)
            if j is None:
                return 'late',lengths,data
            if j not in seen:
                data.append(j)
                seen.add(j)
                if len(seen)==82:
                    data.extend(set(range(83))-seen)
                    lengths.append(d)
                    break
        else:
            raise TimeoutError('row cap')
    return ('exact' if sum(lengths)==len(stream) else 'early'),lengths,data


def run():
    b = Budget()
    grid = json.loads((OUT/'grid_check.json').read_text())
    free = json.loads((OUT/'simple.json').read_text())['records'][-1]
    cases = defaultdict(list)
    for u,v,d,i,j,_,_,_,pred in grid['rows']:
        cases[d,i,j].append(([u,v],pred,[(u+k*v)%83 for k in range(82)]))
    rows = free['backwards']
    assert free['triple']==[4,0,1]
    cases[4,0,1].append((['free'],rows[-1]['predecessor'],[r['hold'] for r in rows]))
    xs = [S*pow(A,-k,P)%P for k in range(40000)]
    index = {x:i for i,x in enumerate(xs)}
    records = []
    validated = 0
    counts = {mode:Counter() for mode in MODES[1:]}
    for (d,i,j),group in sorted(cases.items()):
        length = max(index[pred] for _,pred,skip in group)
        sequences,margins,checked = paths(d,i,j,xs[:length],d in (4,7,11),b)
        validated += checked
        for holds,pred,skip in group:
            size = index[pred]
            control = sequences[0][:size]
            exact,lens,order = build(control,skip)
            assert exact=='exact'
            changes = {}
            for mode,seq in zip(MODES[1:],sequences[1:]):
                digits = seq[:size]
                diffs = [k for k,(q,r) in enumerate(zip(digits,control)) if q!=r]
                when,parts,actual = build(digits,skip)
                if when=='exact':
                    status = ('order_change' if actual!=order else
                              'internal_shift' if parts!=lens else 'identical')
                else:
                    status = when
                changes[mode]=[status,diffs]
                counts[mode][status]+=1
            records.append(dict(hold=holds,grid=[d,i,j],seed=pred,draws=size,
                            margin=str(F(min(margins[:size]),d*P)),results=changes))
    save('precision',dict(counts=counts,settings=len(cases),checked=validated,
                          rows=records,resources=b.report()))
    print(counts,len(cases),validated,b.report())


if __name__ == '__main__':
    run()
