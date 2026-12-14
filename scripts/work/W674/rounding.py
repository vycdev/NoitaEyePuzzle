"""Count differing index choices exactly, across the full legal state domain."""
import csv, json, struct, time
from sources import R
from positions import P,TARGET,ref

def f(x):
    return struct.unpack('=f',struct.pack('=f',x))[0]
C=ref.SCALE
def nearest(i,s):
    return (i*s+P//2)//P
def by_half(i,s):
    return (2*i*s+P)//(2*P)
ADAPTERS={
    'integer':nearest,
    'port_inclusive':lambda i,s:int((i+1)*(s/P)),
    'scaled_inclusive':lambda i,s:int((i+1)*(s*C)),
    'next_nearest':lambda i,s:int(.5+i*(s/P)),
    'scaled_nearest':lambda i,s:int(.5+i*(s*C)),
    'wasm_zero_nearest':lambda i,s:int(.5+i*f(s/P)),
    'rand_nearest':lambda i,s:int(.5+i*f(s*C)),
    'randomf_nearest':lambda i,s:int(.5+f(i*f(s*C))),
    'next_f32_even':lambda i,s:round(f(i*(s/P))),
    'two_bins':lambda i,s:(1+int(2*i*(s/P)))//2,
    'two_bins_scaled':lambda i,s:(1+int(2*i*(s*C)))//2,
}
def boundaries(fun,i):
    edges=[]
    for j in range(1,i+1):
        a,b=1,P-1
        while b-a>1:
            c=(a+b)//2
            if fun(i,c)<j:a=c
            else:b=c
        assert fun(i,b)==j and fun(i,b-1)==j-1
        edges.append(b)
    return edges

def analytic(i,kind):
    return [(P*j+i)//(i+1) if kind=='inclusive' else (P*(2*j-1)+2*i-1)//(2*i)
            for j in range(1,i+1)]
def compare(candidate,i,expected):
    intervals=sorted({1,P,*candidate,*expected})
    total=0;witness=None
    a=b=0
    for start,stop in zip(intervals,intervals[1:]):
        if a<i and candidate[a]==start:a+=1
        if b<i and expected[b]==start:b+=1
        if a!=b:
            total+=stop-start
            if witness is None:witness=[i,start,a,b]
    assert total==sum(abs(x-y) for x,y in zip(candidate,expected))
    return total,witness
def replay(fun):
    s=TARGET; deck=list(range(83));indices=[];states=[]
    for i in range(82,0,-1):
        s=(16807*s)%P
        states.append(s)
        j=fun(i,s)
        indices.append(j)
        deck[i],deck[j]=deck[j],deck[i]
    assert s==278659395
    return indices,deck

def inverse_replay():
    # Compute states by Schrage decomposition, derive the necessary j from
    # final slots using a label->position map and the untouched part.
    s=TARGET; js=[]
    for i in reversed(range(1,83)):
        q,r=divmod(s,127773)
        s=16807*r-2836*q
        if s<=0:s+=P
        js.append(by_half(i,s))
    positions=list(range(83))
    for k,j in enumerate(js):
        i=82-k
        positions=[j if v==i else i if v==j else v for v in positions]
    assert s==278659395
    return js,[positions.index(i) for i in range(83)]
def main():
    t0=time.monotonic()
    with open('data/derived/trigrams.csv') as file:
        labels={r['message']:int(r['value']) for r in csv.DictReader(file) if r['index']=='0'}
    target=[labels[side+str(k)] for k in range(1,6) for side in ('east','west') if side+str(k) in labels]
    base,deck=replay(nearest)
    assert deck[74:]==target and inverse_replay()==(base,deck)
    assert replay(ADAPTERS['port_inclusive'])[1][74:]!=target
    result={}
    for name,fun in ADAPTERS.items():
        js,d=replay(fun)
        s=278659395
        restored=d.copy()
        for i in range(1,83):
            j=fun(i,s)
            restored[i],restored[j]=restored[j],restored[i]
            s=(s*pow(16807,-1,P))%P
        assert s==TARGET and restored==list(range(83))
        stats={'deck_equal':d==deck,'posted_tail':d[74:],'all_swaps':js==base,
               'posted_disagreements':sum(x!=y for x,y in zip(js,base))}
        for kind in ('nearest','inclusive'):
            count=[];w=None
            for i in range(1,83):
                expected=analytic(i,kind)
                for j,edge in enumerate(expected):
                    check=(lambda i,s:((i+1)*s)//P) if kind=='inclusive' else by_half
                    assert check(i,edge-1)==j and check(i,edge)==j+1
                n,example=compare(boundaries(fun,i),i,expected)
                w=w or example
                count.append(n)
            stats[kind]=dict(total=sum(count),by_width=count,witness=w)
        result[name]=stats
        print(name,stats['nearest']['total'],stats['inclusive']['total'],stats['posted_disagreements'],stats['posted_tail'])
    assert result['integer']['nearest']['total']==result['port_inclusive']['inclusive']['total']==0
    assert result['two_bins']['nearest']['total']==result['next_nearest']['nearest']['total']==0
    illegal=[]
    s=TARGET
    for n in range(83,1,-1):
        s=s*16807%P
        if int((n+1)*(s*C))==0:illegal.append(n)
    out=dict(legal_pairs=82*(P-1),adapters=result,one_arg_zero_n=illegal,seconds=time.monotonic()-t0)
    (R/'rounding.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__':main()
