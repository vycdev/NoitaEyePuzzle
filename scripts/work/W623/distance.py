from windows import *
from collections import Counter,defaultdict
from struct import pack
from bisect import bisect_right


def optimum(items):
    # Maximize savings relative to nine default-cost windows on one side,
    # relaxing matching and ignoring any unlisted windows' interval conflicts.
    end=[]
    dp=[[0]*10]
    for (n,i),gain in sorted(items.items()):
        index=bisect_right(end,(n,i))
        dp.append([0]+[max(dp[-1][j],gain+dp[index][j-1]) for j in range(1,10)])
        end.append((n,i+98))
    return dp[-1][-1]


def bounds(hits,index,width):
    default=3 if width==24 else 5
    groups=defaultdict(lambda:[{},{}])
    hist=Counter()
    for p,q,j,l,d in hits:
        a,n,i,h=index[j]
        b,m,z,k=index[l]
        hist[d]+=1
        left,right=groups[p,q,a,b,h,k]
        left[n,i]=max(left.get((n,i),0),default-d)
        right[m,z]=max(right.get((m,z),0),default-d)
    best=9*default
    survivors=[]
    for group,(left,right) in groups.items():
        limit=9*default-min(optimum(left),optimum(right))
        best=min(best,limit)
        if limit<=(20 if width==24 else 40):
            survivors.append((group,limit))
    return dict(hist=dict(hist),groups=len(groups),lower=best,unresolved=len(survivors),
                examples=survivors[:20])


def main():
    start=time.process_time()
    index=[]
    rows=bytearray()
    for name,r in bands(sources()[0]):
        for n,s in r.items():
            for i in range(len(s)-97):
                index.append((name,n,i,s[i]))
                rows.extend(s[i+1:i+98])
    data=pack('i',len(index))+rows
    results={}
    for width in (24,97):
        prev=None
        timing=[]
        for stride in (0,1):
            charts=bytearray()
            if stride:
                for a,b in KEYS:
                    for t in range(1,width+1):
                        grid=audit.chart(a,b,t%41)
                        charts.extend(grid.index(c) for c in range(29))
            proc=subprocess.Popen([BULK/'distance',str(width),str(stride)],
                        stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='latin1')
            raw,_=proc.communicate((charts+data).decode('latin1'))
            assert proc.returncode==0
            lines=raw.splitlines()
            print(width,stride,lines[-1],flush=True)
            if lines[-1].startswith('CAP'):
                results[str(width)]=dict(cap=lines[-1])
                break
            hits=sorted(tuple(map(int,l.split()[1:])) for l in lines if l.startswith('H'))
            assert len(hits)==int(lines[-1].split()[3])
            if prev is not None:assert prev==hits
            prev=hits
            timing.append([l for l in lines if l.startswith('D')])
        else:
            report=bounds(prev,index,width)
            print(report,flush=True)
            results[str(width)]=dict(timing=timing,commit=digest(dumps(prev)),report=report,
                                     examples=prev[:10])
    write(OUT/'distance.json',dict(cpu=time.process_time()-start,starts=len(index),results=results))


if __name__=='__main__':main()
