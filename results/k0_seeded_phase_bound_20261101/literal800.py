"""Literal word stream and physical entry swaps; no phase/set implementation."""
import hashlib,json
def native_word(s):
    s=(s+0x6D2B79F5)&0xffffffff
    t=((s^(s>>15))*(1|s))&0xffffffff
    t=((t+(((t^(t>>7))*(61|t))&0xffffffff))^t)&0xffffffff
    return s,(t^(t>>14))&0xffffffff
def initial(trial):
    raw=json.dumps([271000000,'core8',trial],separators=(',',':')).encode()
    return int.from_bytes(hashlib.sha256(raw).digest()[:4],'little')
def word(s,w):
    m=(1<<w)-1;s=(s+5)&m
    t=((s^(s>>max(1,w//2)))*(s|1))&m
    t=((t+((t^(t>>max(1,w//3)))*(3|t)))^t)&m
    return s,(t^(t>>max(1,w//2)))&m
def valid(f):
    n=len(f['S']);R=f['read'];F=f['WF'];N=f['WN']
    if sorted(f['S'])!=list(range(n)) or len(set(R))!=len(R) or not set(R)<=set(range(n)):raise ValueError('INVALID_FRAME')
    if len(F)<2 or len(N)<2 or len(set(F+N))!=len(F+N) or not set(F+N)<=set(range(n)):raise ValueError('INVALID_POOLS')
def proposal(s,w,f,alignment=24):
    valid(f);T=list(range(len(f['S'])));pairs=[];B=1<<w
    for _ in range(8):
        s,u=word(s,w);x=(f['WF']+f['WN'])[(u*len(f['WF']+f['WN']))//B]
        s,u=word(s,w);cross=((u*100)//B)/100<.20
        same=f['WF'] if x in f['WF'] else f['WN'];other=f['WN'] if x in f['WF'] else f['WF']
        ys=[y for y in (other if cross else same) if y!=x]
        s,u=word(s,w);y=ys[(u*len(ys))//B]
        T[x],T[y]=T[y],T[x];pairs.append([x,y])
    # Alignment mutant is a real extra/missing stream call, never a padded swap.
    if alignment==25:s,_=word(s,w)
    elif alignment==23:s=(s-5)%B
    U=[f['S'][p] for p in T]
    accepted=[all(U[p]!=r for p in f['read']) for r in f['read']]
    return s,accepted,pairs
def run(s,w,f,C,reset=False,alignment=24):
    start=s;hits=[]
    for a in range(len(f['read'])):
        letter_start=s
        for j in range(C):
            if reset:s=letter_start
            s,ok,_=proposal(s,w,f,alignment)
            if ok[a]:hits.append(j);break
        else:return dict(success=False,state=s,hits=hits,failed_letter=a)
    return dict(success=True,state=s,hits=hits,failed_letter=None)
