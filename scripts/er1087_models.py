"""Independent literal gear/port definitions from the frozen prose recipes."""
from er1087_common import *
def table(model,n=83,A=27):
    rows=[]
    for s in range(n):
        if model in ['CARILLON','VAULT']:
            def value(d):
                y=(s+d)%n
                if model=='CARILLON':return (d*d+(s//9+1)*d+3*(s%9)*(d%3))%n
                return (d*(1+s%9)+5*(y//9)**2+3*(y%9)**2)%n
            steps=[1]+sorted(range(2,n),key=lambda d:(value(d),d))[:A-1]
        else:
            if model.startswith('K'):z=s//int(model[1:])
            elif model=='CYL7':z=s//7
            elif model=='MATRIX9':z=3*(s%9)+(s//9)%3
            elif model=='TERNARY':
                z=0;t=s
                while t:z+=t%3;t//=3
            elif model=='LENSREV':
                z=0;t=s
                for _ in range(5):z=3*z+t%3;t//=3
            else:raise ValueError(model)
            units=[u for u in range(1,n) if math.gcd(u,n)==1]
            h=units[(z%A)%len(units)]
            steps=[(a+1)*pow(h,-1,n)%n for a in range(A)]
        rows.append([(s+d)%n for d in steps])
    return rows
def encrypt(T,q,pt,sigma,fault=0):
    out=[];state=q
    for b,row in enumerate(pt):
        if b==0 or fault!=2:state=q
        r=[]
        for a in row:
            previous=state;state=T[state][a]
            r.append(sigma[previous if fault==1 else state])
        if fault==3:r[-1]=(r[-1]+1)%len(T)
        out.append(r)
    return out
def packet(T,ct):
    return f'{len(T)} {len(T[0])}\n'+'\n'.join(' '.join(map(str,r)) for r in T)+'\n'+str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r)) for r in ct)+'\n'
def solve(T,ct,label,cap=300):
    clock('before_census',label=label,cap_seconds=cap)
    ip=G/f'inputs/{label}.txt';op=G/f'outputs/{label}.json';ip.write_text(packet(T,ct));start=time.monotonic()
    try:
        with op.open('w') as f:
            p=numerical([str(G/'census'),str(cap)],input=ip.read_text(),text=True,stdout=f,stderr=subprocess.PIPE,timeout=cap+5)
        assert p.returncode==0,p.stderr
        obj=read(op)
    except subprocess.TimeoutExpired:
        obj=dict(status='REPLAY_CAPPED',witnesses=[],external_cap=True);write(op,obj)
    call=dict(label=label,input=pin(ip),output=pin(op),status=obj['status'],classes=len(obj['witnesses']),seconds=time.monotonic()-start)
    with (G/'calls.jsonl').open('a') as f:f.write(canon(call)+'\n')
    print('CENSUS',label,obj['status'],len(obj['witnesses']),round(call['seconds'],3),flush=True)
    return obj,call
def split(flat,lengths):
    out=[];offset=0
    for n in lengths:out.append(flat[offset:offset+n]);offset+=n
    assert offset==len(flat)
    return out
def recount(T,ct,obj):
    for w in obj['witnesses']:
        sigma=[0]*len(T)
        for g,s in enumerate(w['inverse']):sigma[s]=g
        assert sorted(sigma)==list(range(len(T)))
        assert encrypt(T,w['q'],split(w['flat'],list(map(len,ct))),sigma)==ct
    return sum(map(len,ct))*len(obj['witnesses'])
