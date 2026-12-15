"""Fresh replication at k=3 and 4 and descriptive comparison of both window changes."""
import time,subprocess,sys,io,struct,csv,math,hashlib
from pathlib import Path
from shared import TMP,BASE,W,rng,seed,c,I,dump,table,OUT,ind,digest
from controls import rank,label
import json

windows=[(25,24),(25,12),(51,24),(51,12)]
den=math.lcm(*(1027-9*(start-1+d) for start,limit in windows for d in range(2,limit+1,2)))
units=[[den//(1027-9*(start-1+d)) for d in range(2,25,2)] for start in [25,51]]

def draw(out,phase,lang,i):
    rand=rng('fresh',phase,lang,i)
    tx,_,_=W.plaintext(rand,lang,'N')
    A=len(W.TEXT[lang][1])
    while True:
        S=rand.sample(I,83)
        bank=c.m.Banks(S,A)
        if bank.total:break
    R=bank.draw(rand)
    tab=set(R)
    inv=c.m.H.inv(S)
    out.write(b''.join(map(bytes,tx))+bytes(S)+bytes(R+[83]*(83-A)))
    rejected=0
    for q in (50,100):
        on=[rand.randrange(100)<q for _ in R]
        out.write(bytes(on))
        for k in (3,4):
            for r,active in zip(R,on):
                if not active:continue
                while True:
                    pair=rand.sample(I,2*k)
                    edge={pair[j]:pair[j^1] for j in range(len(pair))}
                    if all(edge.get(x,x) not in tab for x in (S[r],inv[r])):break
                    rejected+=1
                out.write(bytes(pair))
    return rejected

def score(v,m):
    early=late=0
    for j in range(12):
        i=144+m*72+6*j
        a,b,d,h,g,x=v[i:i+6]
        early+=(x+d)*den-(a+h)*(b+g)*units[0][j]
        late+=x*den-h*g*units[1][j]
        if j<6:
            u=m*36+j*6
            assert v[u+1:u+4]==(h,g,x)
        if j==5:small,short=early,late
    return (early,small,late,short)

def target():
    panels={p:[] for p in W.KEYS}
    with open('data/derived/trigrams.csv') as f:
        for x in csv.DictReader(f):
            panels[x['message']].append(int(x['digits_base5'],5))
    ans=[]
    for start,limit in windows:
        values=[]
        for B in (ind.rounded(0,9),ind.rounded(0,82)):
            for positive in (set(B[::2]),set(B[:41])):
                s=0
                for d in range(2,limit+1,2):
                    N=H=G=J=0
                    for r in panels.values():
                        for j in range(start,len(r)-d):
                            same=r[j]==r[j+d]
                            ok=2*sum(g in positive for g in r[j:j+d])==d
                            N+=1;G+=same;H+=ok;J+=same and ok
                    assert den%N==0
                    s+=(N*J-H*G)*(den//N)
                values.append(s)
        ans.append(values)
    for i,filename in [(0,'wide'),(3,'eyes')]:
        v=json.loads((OUT/(filename+'.json')).read_text())
        e=v['data']['eyes']
        if i==0:assert [sum(q)*den for q in e['parts']]==[x*v['den'] for x in ans[i]]
        else:assert [s*den for s in e['scores']]==[x*18243322852036555 for x in ans[i]]
    return ans

def sample(lang):
    info={}
    for phase,n,target_n in [('ref',21000,19999),('own',2200,2000),('fixed',2200,2000)]:
        start=time.monotonic()
        path=TMP/('fresh'+phase+lang+'.tsv')
        counts=[0]*16
        seams=[0]*16
        rejected=0
        h=hashlib.sha256()
        with path.open('w') as f:
            for i in range(0,n,1000):
                batch=min(n-i,1000)
                data=io.BytesIO()
                data.write(b''.join(map(bytes,BASE)))
                data.write((' '.join(map(str,counts))+'\n').encode())
                for j in range(i,i+batch):
                    rejected+=draw(data,phase,lang,j)
                h.update(data.getvalue())
                p=subprocess.run([TMP/'fresh',str(27 if lang=='EN' else 30),str(batch),str(target_n),
                    str(int(phase=='fixed')),str(seed('fresh',phase,lang,i))],
                    input=data.getvalue(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
                if p.returncode:raise RuntimeError(p.stderr)
                z=list(map(int,p.stderr.split()))
                for row in struct.iter_unpack('<B432H',p.stdout):
                    cell=row[0]
                    idx=cell%2*2+counts[cell]//2%2
                    v=row[1:]
                    result=score(v,idx) if phase=='ref' else list(map(max,zip(*(score(v,m) for m in range(4)))))
                    print(cell,*result,file=f)
                    counts[cell]+=1
                assert counts==z[:16]
                seams=[x+y for x,y in zip(seams,z[16:])]
                if i%5000==0:
                    print(lang,phase,i+batch,min(counts),round(time.monotonic()-start,3),flush=True)
        assert counts==[target_n]*16
        info[phase]=dict(digest(path),seconds=round(time.monotonic()-start,3),seams=seams,
            rejected=rejected,input_blocks=h.hexdigest())
        print(phase,lang,info[phase],flush=True)
    dump('fresh'+lang+'.json',info)

def assess(lang):
    obs=target()
    data={}
    for phase in ('ref','own','fixed'):
        values=[[[] for _ in windows] for _ in range(16)]
        with (TMP/('fresh'+phase+lang+'.tsv')).open() as f:
            for line in f:
                cell,*v=map(int,line.split())
                for a,x in zip(values[cell],v):a.append(x)
        data[phase]=values
    detail=[]
    for k in (3,4):
        for j,(start,limit) in enumerate(windows):
            for i in range(8):
                idx=(k-3)*8+i
                r=sorted(data['ref'][idx][j])
                assert len(r)==19999
                low=rank(r,max(obs[j]))
                a,b=[sum(t<r[199] for t in data[phase][idx][j]) for phase in ('own','fixed')]
                detail.append([k,start,limit,label(lang,i),low,a,b,int(a<=40 and b>=1800),r[199],r[9999]])
    table('fresh'+lang+'.tsv','k start limit law rank own fixed power cut median'.split(),detail)
    dump('fresh_target'+lang+'.json',dict(den=den,windows=windows,scores=obs))

if __name__=='__main__':
    lang=sys.argv[1]
    if len(sys.argv)==2:sample(lang)
    assess(lang)
