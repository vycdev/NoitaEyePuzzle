"""Owned A: Fraction endpoints and online point-common prefixes."""
from fractions import Fraction as F
import meter818 as meter

def ceil(x): return -(-x.numerator//x.denominator)
def packed(x): return [x.numerator,x.denominator]
def digits(k,m):
    out=[0]*m
    for j in range(m-1,-1,-1): k,out[j]=divmod(k,82)
    assert k==0
    return out

def canonical(L,U):
    N=1; m=0
    while True:
        k=ceil(L*N)
        if F(k+1,N)<=U: return digits(k,m),k,N
        N*=82; m+=1
        if max(N.bit_length(),L.denominator.bit_length(),U.denominator.bit_length())>2048:
            raise ArithmeticError('retained arithmetic guard')

def common(L,U):
    N=82; out=[]
    while (L*N).__floor__()==ceil(U*N)-1:
        out.append((L*N).__floor__()%82); N*=82
    return out

def rename(c,name):
    if name=='identity': return c
    if name=='affine17': return (17*c+9)%83
    if name=='reverse': return 82-c
    raise ValueError('name')

def labels(ds,name,p=82):
    out=[]
    for d in ds:
        c=d+(d>=p); meter.emit(); out.append(rename(c,name)); p=c
    return out,p

def stream(source,a,name='identity',p=82,trace=None):
    L=F(0); U=F(1); emitted=[]
    for s in source:
        if type(s) is not int or not 0<=s<a: raise ValueError('source')
        width=(U-L)/(a+1); L,U=L+s*width,L+(s+1)*width
        pref=common(L,U)
        assert pref[:len(emitted)]==emitted
        if trace is not None: trace.append({'L':packed(L),'U':packed(U),'pre':pref})
        for d in pref[len(emitted):]:
            c=d+(d>=p); p=c
            meter.emit(); yield rename(c,name)
        emitted=pref
    width=(U-L)/(a+1); L,U=L+a*width,U
    ds,_,_=canonical(L,U)
    assert ds[:len(emitted)]==emitted
    for d in ds[len(emitted):]:
        c=d+(d>=p); p=c
        meter.emit(); yield rename(c,name)

def decode_one(seq,a,name='identity',p=82):
    inv={rename(c,name):c for c in range(83)}
    L=F(0); U=F(1); k=0; N=1; ds=[]; word=[]; used=0
    it=iter(seq)
    while True:
        try: wire=next(it)
        except StopIteration: raise ValueError('incomplete')
        if type(wire) is not int or wire not in inv: raise ValueError('range')
        c=inv[wire]
        if c==p: raise ValueError('double')
        d=c-(c>p); p=c; ds.append(d); used+=1; k=k*82+d; N*=82
        J0,J1=F(k,N),F(k+1,N)
        while True:
            width=(U-L)/(a+1)
            s=((J0-L)/width).__floor__()
            if not 0<=s<=a or J1>L+(s+1)*width: break
            L,U=L+s*width,L+(s+1)*width
            if s==a:
                if ds!=canonical(L,U)[0]: raise ValueError('noncanonical')
                return word,used,p
            word.append(s)
            if len(word)>128: raise ValueError('source guard')

def encode(word,a,name='identity',p=82):
    trace=[]; wire=list(stream(iter(word),a,name,p,trace))
    L=F(0); U=F(1)
    for s in list(word)+[a]:
        z=(U-L)/(a+1); L,U=L+s*z,L+(s+1)*z
    ds,k,N=canonical(L,U); pre=trace[-1]['pre'] if trace else []
    decoded,used,end=decode_one(wire,a,name,p)
    # Replay independently invokes the causal iterator, not a copied field.
    replay=list(stream(iter(decoded),a,name,p))
    checks=[]
    if decoded!=list(word): checks.append('inverse_source')
    if used!=len(wire): checks.append('trailing')
    if replay!=wire: checks.append('replay')
    bits=max([N.bit_length(),k.bit_length(),L.numerator.bit_length(),L.denominator.bit_length(),
              U.numerator.bit_length(),U.denominator.bit_length()]+[
              z.bit_length() for t in trace for v in ('L','U') for z in t[v]])
    return {'a':a,'source':list(word),'name':name,'seed':rename(p,name),
            'trace':trace,'L':packed(L),'U':packed(U),'digits':ds,'k':k,'N':N,
            'labels':wire,'pre':pre,'decoded':decoded,'used':used,'replay':replay,
            'end':rename(end,name),'bits':bits,'checks':checks,
            'cost':{'m':len(ds),'q_power':(a+1)**(len(word)+1),'scale':N,
                    'source_symbols':len(word),'pre_labels':len(pre),'eof_labels':len(ds)-len(pre)}}
