"""Rejection with original English W773 N, retaining only rare repeat counts."""
import struct
import subprocess
import time,sys
import json
from shared import TMP,BASE,W,I,c,rng,seed,dump,digest,OUT,table
from controls import scores,rank,label

def prefix():
    text=bytes(W.TEXT['EN'][0])
    tree=bytes(W.SPRE[q,p] for p in range(9) for q in range(p))
    return b''.join(map(bytes,BASE))+struct.pack('<I',len(text))+text+tree

class Tape:
    def __init__(self,r,out):
        self.r=r
        self.out=out
    def randrange(self,n):
        j=self.r.randrange(n)
        self.out.extend(struct.pack('<II',n,j))
        return j
    def randint(self,i,j):
        assert (i,j)==(1,4)
        return self.randrange(4)+1

def test():
    tic=time.monotonic()
    out=bytearray(prefix())
    n=400
    for i in range(n):
        r=rng('natural','test',i)
        tx,_,_=W.plaintext(Tape(r,out),'EN','N')
        out.extend(b''.join(map(bytes,tx)))
        S=r.sample(I,83)
        bank=c.m.Banks(S,27)
        out.extend(bytes(S)+bank.total.to_bytes(16,'little'))
        for rank0 in (0,r.randrange(bank.total),bank.total-1):
            out.extend(rank0.to_bytes(16,'little')+bytes(bank.unrank(rank0)))
    subprocess.run([TMP/'natural','0','-1',str(n),'0','0'],input=out,check=True)
    dump('natural_test.json',dict(packets=n,banks=n,ranks=3*n,seconds=round(time.monotonic()-tic,3)))

def run(job,seconds):
    fixed=job=='fixed'
    path=TMP/('natural'+job+'.counts')
    log=TMP/('natural'+job+'.log')
    tic=time.monotonic()
    with path.open('wb') as f,log.open('wb') as g:
        subprocess.run([TMP/'natural',str(seed('natural',job)),str(int(fixed)),
            '100000' if fixed else '4000000',str(seconds),'500' if fixed else '1499'],
            input=prefix(),stdout=f,stderr=g,check=True)
    tag,*z=log.read_text().splitlines()[-1].split()
    assert tag=='end'
    a=list(map(int,z))
    result=dict(digest(path),seconds=round(time.monotonic()-tic,3),proposals=a[0],
        exact=a[1:5],band=a[5:9],seams=a[9:])
    print(job,result,flush=True)
    dump('natural'+job+'.json',result)

def assess(jobs):
    obs=max(json.loads((OUT/'eyes.json').read_text())['data']['eyes']['scores'])
    def collect(tags):
        v=[]
        limit=min(json.loads((OUT/('natural'+t+'.json')).read_text())['proposals'] for t in tags)
        for i,t in enumerate(tags):
            for j,cell,*u in struct.iter_unpack('<IB144H',(TMP/('natural'+t+'.counts')).read_bytes()):
                if j>=limit:break
                g=sum(u[2:36:6])
                assert 42<=g<=48
                s=scores(u)
                v.append((j,i,cell,g,s[2*(cell%2)],max(s)))
        return sorted(v)
    signed,fixed=collect(jobs),collect(['fixed'])
    rows=[]
    for exact in (True,False):
        for cell in range(4):
            a,b=[[r for r in v if r[2]==cell and (not exact or r[3]==45)] for v in (signed,fixed)]
            for k in (4,5):
                ref=sorted(x[k] for x in a[:999])
                own=[x[5] for x in a[999:1499]]
                alt=[x[5] for x in b[:500]]
                result=[label('EN',cell+4),int(exact),'split' if k==4 else 'max',len(a),len(b)]
                if len(ref)==999:
                    result+=[rank(ref,obs),ref[9],ref[499]]
                    for x in (own,alt):
                        result.append(sum(t<ref[9] for t in x) if len(x)==500 else 'UNKNOWN')
                else:result+=['UNKNOWN']*5
                print(result)
                rows.append(result)
    table('natural.tsv','law exact compare available fixed_available rank cut median own fixed'.split(),rows)
if __name__=='__main__':
    if sys.argv[1]=='test':test()
    elif sys.argv[1]=='assess':assess(sys.argv[2:])
    else:run(sys.argv[1],int(sys.argv[2]))
