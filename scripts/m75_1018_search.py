"""Exact task-owned puzzle search I/O; no source/answer access in native children."""
from m75_1018_common import *
from m75_1018_physical import encrypt,decode
IDS={'BASE':0,'COPY':1,'RELAC':2,'ANCHOR8':3,'ORDER12':4,'AFFINE6':5,'SCATTER':6}
def prior(q,proposal):
    N=len(q)
    if proposal=='ANCHOR8':return q[:min(8,N)]==list(range(min(8,N)))
    if proposal=='ORDER12':return q[:min(12,N)]==sorted(q[:min(12,N)])
    if proposal=='AFFINE6':return any(all(q[y]==(a*y+b)%N for y in range(min(6,N)))for a in range(1,N)if math.gcd(a,N)==1 for b in range(N))
    return True
def sig(h):return(tuple(h['w']),tuple(h['q']),tuple(map(tuple,h['text'])))
def predicate(h,proposal,ties):
    return prior(h['q'],proposal)and(proposal not in ['COPY','SCATTER']or all(h['text'][b][t]==h['text'][c][u]for b,t,c,u in ties))
def run(name,ct,known,A,proposal='BASE',N=83,cap=300,mode=0,fault=0,table=None,rt=28,ties=(),limit=10000,deadline=12000):
    check(cap,deadline);ds=[list(range(A)),list(range(A)),[0],[0]]
    data=[N,A,len(ct),A,cap,limit,mode,fault,-1,rt]
    for d in ds:data +=[len(d),*d]
    data +=[-1]*N
    for c,k in zip(ct,known):data +=[len(c),len(k),*c,*k]
    if proposal!='BASE':data +=[IDS[proposal],len(ties),*sum((list(x)for x in ties),[])]
    ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert not ip.exists()and not op.exists(),name
    ip.write_text(' '.join(map(str,data))+'\n');before=time.monotonic()
    with ip.open()as fi,op.open('w')as fo:
        subprocess.run([str(G/('baseline_relation'if proposal=='BASE'else'engine')),str(table or G/'tables'/f'{A}_M61_A4.actions')],stdin=fi,stdout=fo,check=True,timeout=cap+20)
    raw=[json.loads(s)for s in op.read_text().splitlines()];summary=raw[-1];hs=raw[:-1];assert all('q'in h for h in hs)and len(hs)==summary['hits']
    summary.update(name=name,A=A,N=N,proposal=proposal,cap=cap,fault=fault,mode=mode,rt=rt,wall_seconds=time.monotonic()-before,input_sha256=sha(ip),output_sha256=sha(op))
    append(G/'CALLS1018.jsonl',summary)
    if N==83 and not fault:
        for h in hs:
            assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct and decode('M61_A4',h['w'],h['q'],ct,A)==h['text']
            assert all(a<0 or a==h['text'][b][t]for b,row in enumerate(known)for t,a in enumerate(row))
            assert predicate(h,proposal,ties)
    return summary,hs
def reduced_actions(N=6,A=2):
    rs=[3*a for a in range(A)];out={};buf=bytearray()
    for u in range(A):
        for v in range(A):
            oldread=[2*((a+v)%A)for a in range(A)];H=[None]*N
            for p,r in zip(rs,oldread):H[p]=r
            rest=iter(p for p in range(N)if p not in oldread)
            for p in range(N):
                if H[p]is None:H[p]=next(rest)
            inv=[H.index(p)for p in range(N)];rows=[]
            for a in range(A):
                b=(a+v)%A
                if b==0:old=[(p+1)%N for p in range(N)]
                else:
                    bank=list(range(0,2*A,2));P=list(range(N))
                    for group in [bank,[p for p in range(N)if p not in bank]]:
                        shift=(b+u)%len(group)if group==bank else(3*b+u)%len(group)
                        for i,p in enumerate(group):P[p]=group[(i+shift)%len(group)]
                    old=[P[(p+1)%N]for p in range(N)]
                row=[inv[old[H[p]]]for p in range(N)];assert sorted(row)==list(range(N));rows.append(row);buf.extend(row)
            out[u,v,0,0]=rows
    path=G/'tables/reduced.actions';path.write_bytes(buf);return out,path
def red_encode(w,q,pt,actions):
    N=len(q);out=[]
    for text in pt:
        d=[q.index(p)for p in range(N)];body=[]
        for a in text:body.append(d[3*a]);d=[d[p]for p in actions[tuple(w)][a]]
        out.append(body)
    return out
def oracle(ct,known,actions):
    N=6;A=2;hits=set()
    for w,rows in actions.items():
        inverse=[[P.index(p)for p in range(N)]for P in rows]
        for q in itertools.permutations(range(N)):
            texts=[];valid=True
            for b,cipher in enumerate(ct):
                positions=list(q);text=[]
                for t,y in enumerate(cipher):
                    p=positions[y]
                    if p%3 or p//3>=A:valid=False;break
                    a=p//3
                    if t<len(known[b])and known[b][t]>=0 and a!=known[b][t]:valid=False;break
                    text.append(a);positions=[inverse[a][p]for p in positions]
                if not valid:break
                texts.append(tuple(text))
            if valid:hits.add((w,q,tuple(texts)))
    return hits
