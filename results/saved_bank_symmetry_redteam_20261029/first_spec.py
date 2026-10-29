"""First, provisional specification implementation; producer constants unresolved."""
def cyclic_map(a,b):
    assert len(a)==len(b) and len(set(a))==len(a) and len(set(b))==len(b)
    return dict(zip(a,b))
def bank(raw,previous,n):
    return [v for v in raw if v != previous][:n]
def encode(raw,previous,n,letter):
    return bank(raw,previous,n)[letter]
def decode(raw,previous,n,face):
    return bank(raw,previous,n).index(face)
def step_s01(queue,request):
    mask={x for q in queue if q is not None for x in (q,(q-1)%8,(q+1)%8)}
    grant=None if request in mask else request
    return (queue+[grant])[-3:]
def step_s02(position,direction,letter,space):
    direction = -direction if space else direction
    return (position+direction*(letter+1))%83,direction
def step_chart(history,letter,phase,increment):
    return (history+[letter])[-2:],(phase+increment)%83
def runs(a,b,cut_a,cut_b,minimum=24):
    for d in range(-len(a)+1,len(b)):
        lo=max(cut_a,cut_b-d,0,-d); hi=min(len(a),len(b)-d)
        i=lo
        while i<hi:
            if a[i]!=b[i+d]: i+=1; continue
            j=i+1
            while j<hi and a[j]==b[j+d]: j+=1
            if j-i>=minimum: yield d,i,j-i
            i=j
def streaming(xs,ys):
    f={}; r={}
    for i,(x,y) in enumerate(zip(xs,ys)):
        if (x in f and f[x]!=y) or (y in r and r[y]!=x): return i
        f[x]=y; r[y]=x
    return None
def kernel(xs,ys):
    for i in range(len(xs)):
        for j in range(i):
            if (xs[i]==xs[j]) != (ys[i]==ys[j]): return i
    return None
