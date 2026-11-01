"""Owned B: integer q-adic rank and cylinder cross-products. Imports no A."""
from math import gcd
import meter818 as meter

def frac(x,y):
    g=gcd(x,y); return [x//g,y//g]
def expand(rank,width):
    s=[]
    for _ in range(width): s.insert(0,rank%82); rank//=82
    assert rank==0
    return s
def choose(P,Q):
    scale=1; length=0
    while True:
        rank=(P*scale+Q-1)//Q
        if (rank+1)*Q<=(P+1)*scale: return expand(rank,length),rank,scale
        scale=82*scale; length+=1
        if scale.bit_length()>2048 or Q.bit_length()>2048: raise ArithmeticError('retained arithmetic guard')
def prefix(P,Q):
    scale=82; ans=[]
    while True:
        lo=P*scale//Q; hi=((P+1)*scale-1)//Q
        if lo!=hi: return ans
        ans.append(lo%82); scale*=82
def naming(name):
    if name=='identity': return list(range(83))
    if name=='affine17': return [(17*x+9)%83 for x in range(83)]
    if name=='reverse': return list(range(82,-1,-1))
    raise ValueError('name')
def map_digits(ds,name,previous=82):
    table=naming(name); wire=[]
    for digit in ds:
        allowed=[x for x in range(83) if x!=previous]
        previous=allowed[digit]; meter.emit(); wire.append(table[previous])
    return wire,previous
def stream(source,a,name='identity',p=82,trace=None):
    P=0; Q=1; sent=[]; table=naming(name)
    for x in source:
        if type(x) is not int or not 0<=x<a: raise ValueError('source')
        P=P*(a+1)+x; Q=Q*(a+1); pref=prefix(P,Q)
        if trace is not None: trace.append({'L':frac(P,Q),'U':frac(P+1,Q),'pre':pref})
        assert pref[:len(sent)]==sent
        for d in pref[len(sent):]:
            allowed=[c for c in range(83) if c!=p]; p=allowed[d]
            meter.emit(); yield table[p]
        sent=pref
    P=P*(a+1)+a; Q*=a+1; ds=choose(P,Q)[0]
    for d in ds[len(sent):]:
        allowed=[c for c in range(83) if c!=p]; p=allowed[d]
        meter.emit(); yield table[p]
def decode_one(wire,a,name='identity',p=82):
    table=naming(name); rank=0; scale=1; P=0; Q=1; word=[]; ds=[]
    for i,c in enumerate(wire):
        if type(c) is not int or c not in table: raise ValueError('range')
        raw=table.index(c); allowed=[x for x in range(83) if x!=p]
        if raw not in allowed: raise ValueError('double')
        digit=allowed.index(raw); p=raw; ds.append(digit)
        rank=rank*82+digit; scale*=82
        while True:
            # Relative child rank of the left endpoint; excluded right uses <=.
            child=((rank*Q-P*scale)*(a+1))//scale
            if child<0 or child>a: break
            newP=P*(a+1)+child; newQ=Q*(a+1)
            if (rank+1)*newQ>(newP+1)*scale: break
            P,Q=newP,newQ
            if child==a:
                if choose(P,Q)[0]!=ds: raise ValueError('noncanonical')
                return word,i+1,p
            word.append(child)
            if len(word)>128: raise ValueError('source guard')
    raise ValueError('incomplete')
def encode(word,a,name='identity',p=82):
    P=0; Q=1; trace=[]
    for x in word:
        if type(x) is not int or not 0<=x<a: raise ValueError('source')
        P=P*(a+1)+x; Q*=a+1
        trace.append({'L':frac(P,Q),'U':frac(P+1,Q),'pre':prefix(P,Q)})
    P=P*(a+1)+a; Q*=a+1
    ds,k,N=choose(P,Q); wire=list(stream(iter(word),a,name,p))
    end=naming(name).index(wire[-1]) if wire else p
    recovered,used,end2=decode_one(wire,a,name,p)
    R=0; S=1
    for x in recovered+[a]: R=R*(a+1)+x; S*=a+1
    replay,_=map_digits(choose(R,S)[0],name,p)
    L=frac(P,Q); U=frac(P+1,Q); pre=trace[-1]['pre'] if trace else []
    bits=max([N.bit_length(),k.bit_length()]+[x.bit_length() for z in [L,U] for x in z]+[
        z.bit_length() for t in trace for v in ('L','U') for z in t[v]])
    checks=[]
    if recovered!=list(word): checks.append('inverse_source')
    if used!=len(wire): checks.append('trailing')
    if replay!=wire: checks.append('replay')
    if end!=end2: checks.append('end')
    return {'a':a,'source':list(word),'name':name,'seed':naming(name)[p],
            'trace':trace,'L':L,'U':U,'digits':ds,'k':k,'N':N,'labels':wire,
            'pre':pre,'decoded':recovered,'used':used,'replay':replay,
            'end':naming(name)[end],'bits':bits,'checks':checks,
            'cost':{'m':len(ds),'q_power':Q,'scale':N,'source_symbols':len(word),
                    'pre_labels':len(pre),'eof_labels':len(ds)-len(pre)}}
