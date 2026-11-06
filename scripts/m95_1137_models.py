"""Small puzzle transducers, no stored deck and no fitted source names.

The first round reads a chart with its last output removed. Feedback changes
the chart rank, not a deck grammar. The second round reads context-dependent
nonzero increments. Naming is one shared affine permutation of F83.
"""
from m95_1137_common import *
PERSONAS=['magnetotactic bacterial chain-fracture microscopist','radiolarian skeleton-lattice curator','cryoconite granule microstratigraphy technician','saccadic corollary-discharge physiologist','bacteriophage capsid-portal motor biophysicist']
MODELS=['CT_CHORD','CT_CARRY','CT_RUNSTACK','VOICE_LATCH','VOICE_SERVICE','TRIGRAM_COMPASS','WALK_REFRACT','WALK_REVERSAL','DELETED_CLOCK','DELETED_TRIANGLE','PAIR_POLY','PAIR_TRIANGLE','ALT_VOICES','WORD_VOICE','TWO_STEP','RANK_RECENCY']
ROUND2=['PAIR_INVOLUTION','EUCLID_READER','DIGRAPH_WEAVE','CONTEXT_SLOPE','COCHAIN_POLY','COCHAIN_TRIANGLE','LAG_DIFFERENCE','RUN_EDGE']
NEW=set(MODELS[:8]+ROUND2[:4])
@lru_cache(None)
def chart(b,k,n=83):
    if b==0:return tuple(range(n))
    p=list(range(n));random.Random(113700000+10000*n+100*b+k).shuffle(p);return tuple(p)
def initial(n=83,A=27):
    # last site, source predecessors, phase, voices, latch, direction,
    # source order, last-two emitted named glyphs, run length, boundary shift
    return (n-1,-1,-1,0,0,0,0,1,tuple(range(A)),0,0,0,0)
@lru_cache(None)
def context_order(model,k,b,c,n=83):
    M=n-1;items=list(range(M))
    if model=='PAIR_INVOLUTION':
        # Context-dependent stable order of quadratic residues, with all ties
        # explicitly broken. This is a chart, never a mutable glyph deck.
        items.sort(key=lambda x:(((x+1)*(x+1)+(b+1)*(x+1)+(c+1)*(x%3)+k)%n,x))
    elif model=='EUCLID_READER':
        alive=items[:];items=[];j=(c+1)%M;stride=2+(b+1+k)%max(1,M-1)
        while alive:
            j=(j+stride-1)%len(alive);items.append(alive.pop(j))
    elif model=='DIGRAPH_WEAVE':
        width=2+(b+1)%max(1,min(11,M-1));items.sort(key=lambda x:(x%width,x//width));shift=(c+1+k)%M;items=items[shift:]+items[:shift]
    return tuple(items)
def multiplier(k,M):
    units=[u for u in range(1,M) if math.gcd(u,M)==1]
    return units[k%len(units)]
def rank_offset(model,k,s,t,n=83,A=27,u=1,v=0):
    q,b,c,h,v0,v1,j,d,order,g1,g2,run,align=s;M=n-1
    if model=='CT_CHORD':z=(g1*(g1+1)//2+g1*g2+k*t)%M
    elif model=='CT_CARRY':z=h
    elif model=='CT_RUNSTACK':z=((g1-g2)**2+(g1+1)*(1 if g1>g2 else -1)+k*t)%M
    elif model in ['VOICE_LATCH','VOICE_SERVICE','ALT_VOICES','WORD_VOICE']:z=(v0,v1)[j]
    elif model=='TRIGRAM_COMPASS':z=((b+1)*(c+1)+(b-c)**2+t)%M
    elif model in ['WALK_REFRACT','WALK_REVERSAL']:z=h
    elif model=='DELETED_CLOCK':z=t
    elif model=='DELETED_TRIANGLE':z=t*(t+1)//2
    elif model=='PAIR_POLY':z=(b+1)**2+k*(b+1)
    elif model=='PAIR_TRIANGLE':z=(b+1)*(b+2)//2+k*((b+1)%3)
    elif model=='TWO_STEP':z=(b+1)+k*(c+1)**2
    elif model=='RANK_RECENCY':z=(b+1)*(b+2)
    else:z=0
    return int(z)%M
def emit(model,k,s,a,t,bod=0,n=83,A=27,u=1,v=0,switch=49):
    q,b,c,h,v0,v1,j,d,order,g1,g2,run,align=s;M=n-1;mul=multiplier(k,M)
    if model in ROUND2:
        if model in ['PAIR_INVOLUTION','EUCLID_READER','DIGRAPH_WEAVE']:
            r=context_order(model,k,b,c,n)[(mul*a)%M]
        elif model=='CONTEXT_SLOPE':r=(multiplier((b+1+k)%4,M)*a+(b+1)*(c+2))%M
        elif model=='COCHAIN_POLY':r=(mul*a+(b+1)**2+k*(b+1))%M
        elif model=='COCHAIN_TRIANGLE':r=(mul*a+(b+1)*(b+2)//2+k*((b+1)%3))%M
        elif model=='LAG_DIFFERENCE':r=(mul*(a+b-c))%M
        elif model=='RUN_EDGE':r=(mul*a+(b+1)*(1+min(4,run)))%M
        z=(q+1+r)%n
        C=chart(bod,k,n) if t>=switch else tuple(range(n))
        physical=(C[z]+align)%n if t>=switch else z
        return physical,z
    shift=rank_offset(model,k,s,t,n,A,u,v)
    aa=order.index(a) if model=='RANK_RECENCY' else a
    r=(mul*aa+shift)%M
    C=chart(bod,k,n) if t>=switch else tuple(range(n))
    live=[x for x in C if x!=q]
    return live[r],live[r]
def advance(model,k,s,a,physical,z,g,t,bod=0,n=83,A=27,switch=49):
    q,b,c,h,v0,v1,j,d,order,g1,g2,run,align=s;M=n-1
    if model=='CT_CARRY':h=(h+g+1)%M
    elif model in ['VOICE_LATCH','VOICE_SERVICE','ALT_VOICES','WORD_VOICE']:
        vv=[v0,v1];vv[j]=(vv[j]+1+(a+1)**2+(b+1))%M;v0,v1=vv
        if model=='VOICE_LATCH':j^=int(a==A-1)
        elif model=='VOICE_SERVICE':j=(int(a in [0,4,8,14,20])+int(a!=b))%2
        elif model=='ALT_VOICES':j^=1
        else:j^=int(a==A-1 or (b==A-1))
    elif model=='WALK_REFRACT':h=(h+1+(a+1)**2+k*int(a in [0,4,8,14,20]))%M
    elif model=='WALK_REVERSAL':
        if b>=0 and a<b:d=-d
        h=(h+d*(a+1))%M
    nr=run+1 if a==b else 1
    oo=[a]+[x for x in order if x!=a]
    if model in ROUND2 and t==switch-1:
        # Fix the last prefix site under the new body chart. This proves no
        # double at the switch without guessing the next source letter.
        align=(physical-chart(bod,k,n)[z])%n
    return (z if model in ROUND2 else physical,a,b,h,v0,v1,j,d,tuple(oo),g,g1,nr,align)
def encode(model,key,text,n=83,A=27,switch=49,trace=False):
    k,u,v=key;out=[];states=[]
    for bod,row in enumerate(text):
        s=initial(n,A);rr=[];ss=[s]
        for t,a in enumerate(row):
            physical,z=emit(model,k,s,a,t,bod,n,A,u,v,switch);g=(u*physical+v)%n
            rr.append(g);s=advance(model,k,s,a,physical,z,g,t,bod,n,A,switch);ss.append(s)
        out.append(rr);states.append(ss)
    return (out,states) if trace else out
def decode(model,key,ct,n=83,A=27,switch=49):
    k,u,v=key;inv=pow(u,-1,n);text=[]
    for bod,row in enumerate(ct):
        s=initial(n,A);rr=[]
        for t,g in enumerate(row):
            physical=(inv*(g-v))%n;opts=[]
            for a in range(A):
                p,z=emit(model,k,s,a,t,bod,n,A,u,v,switch)
                if p==physical:opts.append((a,z))
            if not opts:return None
            assert len(opts)==1,'Noninjective source chart'
            a,z=opts[0];rr.append(a);s=advance(model,k,s,a,physical,z,g,t,bod,n,A,switch)
        text.append(rr)
    return text
def keys(n=83):return ([k,u,v] for k in range(4) for u in range(1,n) if math.gcd(u,n)==1 for v in range(n))
