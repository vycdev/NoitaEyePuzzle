"""W776 payloads: eye lines (E1 W1 E2 W2 E3 W3 E4 W4 E5) in Record's stdin format,
relabelled nulls (batch 47 header: one random bijection on every body glyph from c1 on,
c0 kept; Random(7760001)), W745N family-b deal seeds (Random(7450002))."""
import csv, json, math, random, sys
from pathlib import Path
NAMES='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
P=2147483647
def deal(seed):
    s=seed; d=list(range(83)); moves=[]
    for a in range(82,0,-1):
        s=(16807*s)%P; b=(a*s+(P-1)//2)//P
        d[a],d[b]=d[b],d[a]; moves.append((a,b))
    return d,moves
def turn_order(moves):
    perm=list(range(83))
    for a,b in moves:
        if b: perm[a],perm[b]=perm[b],perm[a]
    seen=[0]*83; L=1
    for x in range(83):
        if not seen[x]:
            c=0; y=x
            while not seen[y]: seen[y]=1; y=perm[y]; c+=1
            L=L*c//math.gcd(L,c)
    return L
def eye(root):
    data=json.loads((root/'messages.json').read_text())['messages']
    v={k:[] for k in NAMES}
    with (root/'trigrams.csv').open() as f:
        for x in csv.DictReader(f):
            row=v[x['message']]; assert len(row)==int(x['index'])
            row.append(int(x['digits_base5'],5)); assert row[-1]==int(x['value'])
    w=[v[k] for k in NAMES]
    assert w==[data[k]['values'] for k in NAMES]
    d,_=deal(234899046)
    assert [x[0] for x in w]==d[74:] and sum(map(len,w))==1036
    return w
def deal_seeds(n):
    rng=random.Random(7450002); out=[]
    while len(out)<n:
        s=rng.randrange(1,P); T=turn_order(deal(s)[1])
        if T%32==0 or T<8: continue
        out.append((s,T))
    return out
def relabel(w,k):
    rng=random.Random(7760001)
    for _ in range(k+1):
        perm=list(range(83)); rng.shuffle(perm)
    return [[x[0]]+[perm[y] for y in x[1:]] for x in w]
def fmt(w): return ''.join(' '.join(map(str,[len(x),*x]))+'\n' for x in w)
if __name__=='__main__':
    root=Path(sys.argv[2]) if len(sys.argv)>2 else Path('data')
    kind=sys.argv[1]
    w=eye(root)
    if kind=='eye': sys.stdout.write(fmt(w))
    elif kind.startswith('relabel'): sys.stdout.write(fmt(relabel(w,int(kind[7:]))))
    elif kind=='seeds': print('\n'.join('%d %d'%x for x in deal_seeds(8)))
