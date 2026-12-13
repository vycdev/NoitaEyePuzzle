"""Schedule the hardest development openings across the nine legal lengths."""
from draws import *
import subprocess, time, itertools, bisect

def schedule(starts,books,order):
    pools=[[v for v in starts if v%1000000+n<=len(books[v//1000000])] for n in LENGTHS]
    # Minimum attainable ending offset suffices for future placements.
    dp={0:(-1,[])}
    for mask in range(511):
        if mask not in dp:continue
        pos,path=dp[mask]
        for j in order:
            if mask>>j&1:continue
            i=bisect.bisect_left(pools[j],pos)
            if i==len(pools[j]):continue
            v=pools[j][i]
            end=v+LENGTHS[j]
            m=mask|(1<<j)
            if m not in dp or dp[m][0]>end:
                dp[m]=end,path+[(j,*divmod(v,1000000))]
    if 511 in dp:return sorted(dp[511][1])

def test(row,book,k,mode):
    a,b,h,*starts=row
    for v in starts:
        r,s=divmod(v,1000000)
        x=book[r][s:s+1+k]
        assert x[0]==h
        y=audit.scan(audit.scan(x[1:],*running.PAIRS[a],False),*running.PAIRS[b],True)
        assert max(y)<29 and (mode=='valid' or bytes(y)==x[1:])
    for trial,order in enumerate(itertools.islice(itertools.permutations(range(9)),64)):
        places=schedule(starts,book,order)
        if not places:return None
        text=[list(book[r][s:s+LENGTHS[j]]) for j,r,s in places]
        for j,r,s in places:
            assert text[j][0]==h and len(text[j])==LENGTHS[j]
            for i,t,u in places[:j]:assert r!=t or u+LENGTHS[i]<=s or s+LENGTHS[j]<=u
        key=(*running.PAIRS[a],h)
        wire=emit(text,key)
        if samples.full(wire):
            packet_shape(wire)
            assert audit.forward(text,key)==wire
            alt=audit.invert(wire,(*running.PAIRS[b],h))
            assert audit.forward(alt,(*running.PAIRS[b],h))==wire
            t=min(next((i-1 for i in range(1,len(x)) if
                (x[i]!=y[i] if mode=='equal' else y[i]>=29)),len(x)-1) for x,y in zip(text,alt))
            assert t==k
            return dict(a=a,b=b,h=h,places=places,trial=trial)
    return 'support-unknown'

def main():
    start=time.process_time()
    books=sources()[0]
    bands=list(itertools.product(['EN','FI'],DEVELOPMENT))
    feed=[]
    for l,band in bands:
        feed.append(str(len(band)))
        for r in band:
            row=books[l][r]
            feed.append(' '.join(map(str,[r,len(row),*row])))
    lines=subprocess.check_output([str(BULK/'joint')],input='\n'.join(feed),text=True).splitlines()
    native=float(lines.pop())
    it=iter(lines)
    data=[]
    for l,band in bands:
        result={}
        for mode in ['equal','valid']:
            hist=list(map(int,next(it).split()))
            k,n=map(int,next(it).split())
            witness=None
            tested=0
            for _ in range(n):
                row=list(map(int,next(it).split()))
                if not isinstance(witness,dict):
                    tested+=1
                    witness=test(row,books[l],k,mode)
            print(l,band.start,mode,k,n,tested,witness,flush=True)
            result[mode]=dict(hist=hist,k=k,n=n,tested=tested,witness=witness)
        data.append(result)
    old=read(OUT/'windows.json')['data']
    for i,lang in enumerate(['EN','FI']):
        for k in ['valid','equal']:
            assert list(map(sum,zip(data[2*i][k]['hist'],data[2*i+1][k]['hist'])))==old[lang][k]
    write(OUT/'joint.json',dict(records=data,cpu=[time.process_time()-start,native]))
if __name__=='__main__':main()
