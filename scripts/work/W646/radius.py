"""One displayed substitution plus one repair, unrestricted initial and FI29."""
from draws import *
import subprocess,sys,time
from collections import Counter

def analyze(c,pair):
    key=(*pair,c['key'][2])
    w=emit(c['plain'],key)
    counts=Counter(sum(w,[]))
    freq=[counts[i] for i in range(83)]
    assert min(freq)>=2
    z=running.ranks(w)
    rivals=[]
    for p in running.PAIRS:
        if p==pair:continue
        n=sum(max(running.restore(r,p))>28 for r in z)
        assert n==sum(max(r)>28 for r in audit.invert(w,(*p,0)))
        rivals.append(n)
    assert min(rivals)>=3
    lines=[' '.join(map(str,[*pair,29,len(row),*row,*x[1:],*freq])) for row,x in zip(w,c['plain'])]
    raw=subprocess.check_output([BULK/'radius','support'],text=True,input='\n'.join(lines)+'\n').splitlines()
    cpu=float(raw.pop())
    records=[]
    singles=[]
    it=iter(raw)
    for j,row in enumerate(w):
        body=[]
        while True:
            s=next(it)
            if s=='END':break
            entry=list(map(int,s.split()))
            i,v,d=entry[:3]
            if d>=0:singles.append((d,j,i,v,row[i]))
            body.append(entry)
        assert len(body)==sum(83-len(set(row[i-1:i+2])) for i in range(1,len(row)))
        records.append(body)
    assert next(it,None) is None
    peak=-1
    hist=Counter()
    for j,body in enumerate(records):
        cross={}
        for i,v,d,n,h,u,n2,other,t,y in body:
            k,r,s,worst=(j,i,u,h) if h>=other else (j,t,y,other)
            if d>=0:
                x=w[j][i]
                missing=x if freq[x]==2 else -1
                if missing not in cross:
                    cross[missing]=max((q for q in singles if q[1]!=j and q[4]!=missing),default=None)
                if cross[missing]:
                    damage,jj,ii,vv,_=cross[missing]
                    if d+damage>worst:
                        k,r,s,worst=jj,ii,vv,d+damage
            hist[str(worst)]+=1
            if worst>peak:
                peak=worst
                witness=j,i,v,k,r,s
    j,i,v,k,r,s=witness
    received=[row[:] for row in w]
    received[j][i]=v
    alt=[row[:] for row in received]
    alt[k][r]=s
    for target in (w,received,alt):
        packet_shape(target)
        plain=audit.invert(target,key)
        assert emit(plain,key)==target==audit.forward(plain,key)
    assert max(map(max,plain))<29 and hamming(c['plain'],plain)==peak
    assert hamming(w,received)==hamming(received,alt)==1
    newkey=(*pair,(key[2]+1)%29)
    change=audit.invert(alt,newkey)
    assert hamming(c['plain'],change)==peak+9 and emit(change,newkey)==alt
    return dict(pair=pair,cpu=cpu,hist=hist,peak=peak,witness=witness,
                min_frequency=min(freq),min_bad=min(rivals))

if __name__=='__main__':
    start=time.monotonic()
    part=int(sys.argv[1])
    cases=generate(sources()[0],'development',False)
    rows=[]
    for i,c in enumerate(cases):
        for pair in running.PAIRS[part::2]:
            r=analyze(c,pair)
            rows.append(dict(case=i,**r))
            if len(rows)%8==0:print(i,pair,len(rows),max(q['peak'] for q in rows),flush=True)
    write(OUT/f'radius{part}.json',dict(wall=time.monotonic()-start,rows=rows))
