"""One fixed soft repeat score on four disjoint panel pairs, no supplied copies."""
from extra import *
H=ct.CDLL(str(TMP/'short.dylib'))
H.short_score.argtypes=[ct.c_char_p]*3+[ct.c_void_p,ct.c_int]
PAIRS=list(combinations(range(9),2))
ALTS=bytes(PAIRS.index(u) for e in ALL for u in e)

# DP for each omitted vertex, then union the common subproblems.
def matching_steps():
    levels={}
    def add(mask):
        if not mask or mask in levels:return
        p=(mask&-mask).bit_length()-1
        moves=[(PAIRS.index((p,q)),mask^(1<<p)^(1<<q)) for q in range(p+1,9) if mask>>q&1]
        levels[mask]=moves
        for _,m in moves:add(m)
    for i in range(9):add(511^(1<<i))
    return sorted(levels.items())
STEPS=matching_steps()

def score(rows,first=50,inspect=False):
    if rows is None:return -1
    w=ct.create_string_buffer(36)
    best=H.short_score(b''.join(rows),SIZES,ALTS,w,first)
    values=w.raw
    state=[0]*512
    for m,choices in STEPS:
        state[m]=max(values[i]+state[other] for i,other in choices)
    assert best==max(state[511^(1<<i)] for i in range(9))
    if inspect:
        for i,(p,q) in enumerate(PAIRS):
            assert values[i]==max(rep(rows,p,a,q,b) for a in range(first,L[p]-32)
                for b in range(first,L[q]-32) if a!=b)
        return best,list(values)
    return best

def rep(rows,p,a,q,b):
    x=rows[p][a-1:a+33]
    y=rows[q][b-1:b+33]
    assert len(x)==len(y)==34
    return 34-len(set(zip(x,y)))

def short_sample(lang,law,i,batch='W819-short'):
    r,tx,key,size=from_key(lang,law,i,batch)
    once,twice=([t.copy() for t in tx] for _ in range(2))
    order=r.sample(range(9),8)
    plants=[]
    for p,q in zip(order[::2],order[1::2]):
        n=r.randint(25,34)
        while True:
            a,b=(r.randrange(50,L[u]-n+2) for u in (p,q))
            if a!=b:break
        x=tx[p][a-1:a+n-1]
        for j,rows in zip(r.sample(range(n),2),(once,twice)):
            x[j]=(x[j]+r.randrange(1,size))%size
            rows[q][b-1:b+n-1]=x
        plants.append((p,a,q,b,n))
        for expected,rows in enumerate((once,twice),1):
            assert sum(rows[p][a+t-1]!=rows[q][b+t-1] for t in range(n))==expected
    z=[C.encode(law,key,rows,i<5) for rows in (once,twice,tx)]
    return z,plants,r.randrange(1,M)

def trial(lang,law,i,batch='W819-short',metric=score):
    z,plants,foreign=short_sample(lang,law,i,batch)
    t=i%4
    detected=[]
    data=[]
    for j in (0,1,2):
        if j<2:
            sufficient=0
            for p,a,q,b,n in plants:
                low=max(50-a,50-b,n-34)
                high=min(0,L[p]-a-33,L[q]-b-33)
                vals=[rep(z[j],p,a+k,q,b+k) for k in range(low,high+1)]
                sufficient+=bool(vals) and max(vals)>=2
            detected.append(sufficient)
        for state in ((BASE,foreign) if j<2 else (BASE,)):
            g=convert(z[j],D,state,MENU[t])
            values=[metric(convert(g,D,BASE,s,True)) for s in MENU]
            data.append(values)
    return [t,*detected,*data]

def summarize_short(rows):
    result=[]
    for j in range(2):
        wins=Counter()
        for row in rows:
            t=row[0]
            vals=row[3+2*j]
            wins['atleast3']+=row[1+j]>=3
            wins['truth13']+=vals[t]>=13
            win=vals[t]==max(vals) and vals.count(vals[t])==1
            wins['unique']+=win
            wins['power']+=win and vals[t]>=13 and row[1+j]>=3
            wins['foreign']+=max(row[4+2*j])>=13
            wins['none']+=max(row[-1])>=13
        result.append(wins)
    return result

def run():
    t=time.perf_counter()
    meta={}
    for lang,law in C.CELLS:
        vals=[trial(lang,law,i) for i in range(500)]
        name=lang+'-'+law
        save('short-'+name+'.json',vals)
        meta[name]=summarize_short(vals)
        print(name,meta[name],time.perf_counter()-t,flush=True)
    wire=[bytes(x[1:]) for x in I.E]
    obs=[score(convert(wire,D,BASE,s,True),inspect=True) for s in MENU]
    m=max(v for v,w in obs)
    meta['eye']=dict(printed=score(wire,inspect=True),settings=obs,maximum=m)
    print(meta['eye'],flush=True)
    for tag in ('head','stream'):
        hist=Counter()
        for i in range(1999):
            r=rng('short',tag,i)
            d,state=(bytes(r.sample(D[:74],74))+D[74:],BASE) if tag=='head' else (D,r.randrange(1,M))
            hist[max(score(convert(wire,d,state,s,True)) for s in MENU)]+=1
        tail=1+sum(v for k,v in hist.items() if k>=m)
        meta[tag]=dict(hist=hist,tail=tail,p=tail/2000)
        print(tag,meta[tag],time.perf_counter()-t,flush=True)
    meta['seconds']=time.perf_counter()-t
    save('short.json',meta)

if __name__=='__main__':run()
