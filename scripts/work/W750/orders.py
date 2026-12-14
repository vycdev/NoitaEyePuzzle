"""Count all different W750 prescribed symmetric tables. Stream without disk dumps."""
from bisect import bisect_left
from fractions import Fraction as F
import hashlib
import json
import struct
import subprocess
import tempfile
from model import S, P, M, OUT, Budget, save, sha
from regions import parameters,decode,BIN,N


def sampler_key(a,cuts,up,down):
    # The sign word is monotone separately on each side of the midpoint x=p/2.
    # An increasing crossing joins its right interval, a decreasing one its left.
    i=bisect_left(cuts,a)
    if i==len(cuts) or cuts[i]!=a:
        return 2*i
    if a not in up:
        return 2*i
    if a not in down:
        return 2*i+2
    return 2*i+1


def word_groups():
    data=subprocess.run([BIN/'segment',str(N)],capture_output=True,check=True,text=True)
    by_t={}
    for line in data.stdout.splitlines():
        if line.startswith('w '):
            idx,t,l,h=map(int,line.split()[1:])
            a,k,hold,r,f,m,s=decode(idx)
            assert f==s==1 and a==m==30
            id=(k-30)*4+('zero','top','row','reflected').index(hold)
            by_t.setdefault(t,{})[id]=(l,h)
    limit=max(h-1 for v in by_t.values() for _,h in v.values())
    assert limit==10496
    inc,dec=set(),set()
    for i in range(30,limit):
        x=S*pow(M,-i,P)%P
        left,right=(82*x+P//2)//P,83*x//P
        if left!=right:
            c=F(2*P*max(left,right)-P-164*x,2*x-P)
            assert 0<c<1
            (inc if x*2>P else dec).add(c)
    cuts=sorted(inc|dec)
    def key(a): return sampler_key(a,cuts,inc,dec)
    words={}
    for t,a in enumerate(parameters()):
        z=key(a)
        if z in words:
            assert words[z][1]==by_t.get(t,{})
        else:
            words[z]=a,by_t.get(t,{})
    assert len(words)==1+len(cuts)+len(inc&dec)
    samples={}
    for item in json.loads((OUT/'witnesses.json').read_text())['recipes']:
        if item['id']>=240:
            continue
        _,k,pol,*_=decode(item['id'])
        id=(k-30)*4+('zero','top','row','reflected').index(pol)
        a=F(item['a'])
        tag=key(a),id
        assert words[tag[0]][1][id]==(item['range'][0],item['range'][1]+1)
        samples[tag]=item
    return words,samples,len(cuts)


def run():
    b=Budget()
    words,samples,cuts=word_groups()
    out=[hashlib.sha256() for _ in range(8)]
    binned=[0]*8
    raw_words=trips=checks=0
    with tempfile.TemporaryFile(dir=BIN) as src:
        for tag,(a,cases) in words.items():
            if not cases:
                continue
            raw_words+=1
            trips+=len(cases)
            src.write(f'{len(cases)} {a.numerator} {a.denominator}\n'.encode())
            for i,(l,h) in sorted(cases.items()):
                src.write(f'{i} {l} {h}\n'.encode())
        src.seek(0)
        print('cuts,words,active,groups',cuts,len(words),raw_words,trips,flush=True)
        with subprocess.Popen([BIN/'orders'],stdin=src,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as p:
            for tag,(a,cases) in words.items():
                for i,(l,h) in sorted(cases.items()):
                    k=30+i//4
                    stride=4+k*84
                    buf=p.stdout.read(stride*(h-l))
                    if len(buf)<stride*(h-l):
                        raise RuntimeError(p.stderr.read())
                    out[i].update(buf)
                    binned[i]+=h-l
                    item=samples.get((tag,i))
                    for d in range(l,h):
                        offset=(d-l)*stride
                        j,start,*steps=struct.unpack_from('<%dH'%(k+2),buf,offset)
                        assert start==d and j==i and sum(steps)+30==d and max(steps)<=4096
                        if item:
                            step,suf,order=item['starts'][d-l]
                            assert steps==[step]+item['suffixes'][suf]
                            rows=buf[offset+4+k*2:offset+stride]
                            assert sha(rows)==item['rank_sha256'][order]
                            checks+=1
                b.report()
            assert p.stdout.read()==b'' and p.wait()==0
            stats=p.stderr.read().decode().splitlines()
    per_id=[]
    for i,s in enumerate(stats[:-1]):
        j,total,count=map(int,s.split())
        assert i==j and binned[i]==total
        per_id.append([total,count,out[i].hexdigest()])
    names,tails,tables,edges,draws,mem,cpu=stats[-1].split()
    receipt=dict(cuts=cuts,words=len(words),active=raw_words,groups=trips,
        routes=sum(binned),cases=per_id,checks=checks,distinct_raw=sum(v[1] for v in per_id),
        distinct_ranked=int(tables),names=int(names),tails=int(tails),edges=int(edges),
        draws=int(draws),peak_rss=int(mem),native_cpu=float(cpu),time=b.report())
    print({k:v for k,v in receipt.items() if k!='cases'},flush=True)
    assert checks==5323
    save('orders',receipt)


if __name__=='__main__':
    run()
