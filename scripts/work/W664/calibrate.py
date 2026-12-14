"""Recount all flexible paths and condition on complete searches on controls."""
import json
import subprocess
from collections import Counter, defaultdict
from time import monotonic
from weave import OUT, TEXT, panels, windows, draw, scramble, rng, route, ARMS, separate
from routes import bitpath
from variants import grade, batch


def scan(tracks,rows,detail=False):
    data=f'{len(rows)} {int(detail)} {tracks[0]} {tracks[1]}\n'
    data+=''.join(' '.join(map(str,w))+'\n' for n,s,w in rows)
    lines=subprocess.check_output(['generated/work_W664/count'],input=data,text=True).splitlines()
    assert len(lines)==len(rows)
    ans=[]
    for line in lines:
        raw=list(map(int,line.split()))
        assert len(raw)%3==0
        ans.append(list(zip(raw[::3],raw[1::3],raw[2::3])))
    return ans


def compare(tracks,rows,counts):
    for (n,s,w),line,d in zip(rows,counts,batch([(0,tracks,w) for n,s,w in rows])):
        assert {(c,t):v for c,t,v in line}=={k:v[0] for k,v in d.items() if k[1]>=4}


def classify(w,path):
    fi,en=separate(w,path)
    stream=iter(fi),iter(en)
    plain=tuple(map(iter,TEXT))
    by=defaultdict(list)
    for l in path:
        c=next(plain[l])
        by[c].append((l,next(stream[l])))
    assert len(set((x,r) for x,g in by.items() for l,r in g))==len(set(w))
    d={x:len({r for l,r in g}) for x,g in by.items()}
    distinct=[all(len({r for a,r in g if a==l})<=1 for g in by.values()) for l in range(2)]
    def cycles(reset):
        for x,g in by.items():
            seq=[r for l,r in g]
            idx=[sum(a==l for a,_ in g[:k]) if reset else k for k,(l,r) in enumerate(g)]
            if not any(all((seq[i]==seq[j])==(idx[i]%p==idx[j]%p) for i in range(len(seq)) for j in range(i))
                       for p in range(1,len(seq)+1)):
                return False
        return True
    return dict(continuous=cycles(False),restart=cycles(True),FI_single=distinct[0],
                EN_single=distinct[1],one_exception=sum(v>2 for v in d.values())<=1)


def plants():
    cases=[]
    for i in range(24):
        r=rng('link',i)
        path=list(route(*ARMS[i%8][:2]))
        if i>=4:
            r.shuffle(path)
        streams=list(map(iter,TEXT))
        names={}
        ctr=Counter()
        w=[]
        for l in path:
            c=next(streams[l])
            key=(l,c) if i%2 else c
            # One two-cycle, on a nonshared letter.
            token=c,ctr[key]%2 if c=='E' else 0
            ctr[key]+=1
            w.append(names.setdefault(token,len(names)))
        assert classify(w,path)['restart' if i%2 else 'continuous']
        assert grade(0,TEXT,w,path)==(2,10)
        # E appears three times. The final two equal and first different
        # disallow both cycle conventions.
        idx=[j for j,x in enumerate(w) if x in (names['E',0],names['E',1])]
        bad=w[:]
        bad[idx[2]]=bad[idx[1]]
        flags=classify(bad,path)
        assert not flags['continuous'] and not flags['restart']
        cases.append(('p',i,w))
    counts=scan(TEXT,cases)
    compare(TEXT,cases,counts)
    assert all(any(c==2 and t==10 for c,t,v in line) for line in counts)
    return len(cases)


def actual(rows):
    details=scan(TEXT,rows,True)
    prior=json.loads((OUT/'variants.json').read_text())['routes'][0]['groups']
    truth={(n,s,c,t):v for n,s,c,t,v,path in prior if t>=4}
    d=Counter()
    examples={}
    groups=Counter()
    for (n,s,w),line in zip(rows,details):
        assert len(set(p for c,t,p in line))==len(line)
        for c,t,p in line:
            path=bitpath(p,31)
            assert grade(0,TEXT,w,path)==(c,t)
            groups[n,s,c,t]+=1
            for key,ok in classify(w,path).items():
                d[key]+=int(ok)
                if ok:
                    examples.setdefault(key,[n,s,c,t,''.join(map(str,path))])
    assert groups==truth
    counts=scan(TEXT,rows)
    assert {(n,s,c,t):v for (n,s,w),line in zip(rows,counts) for c,t,v in line}==truth
    return d,examples,stats(rows,counts)


def stats(rows,counts):
    out=[]
    for cap in (3,5):
        h=[(n,s,t,v) for (n,s,w),line in zip(rows,counts) for c,t,v in line if c<=cap]
        out.extend([sum(v for n,s,t,v in h),len(set((n,s) for n,s,t,v in h)),
                    len(set(n for n,s,t,v in h)),max((t for n,s,t,v in h),default=0)])
    return out


def main():
    start=monotonic()
    p=panels()
    rows=list(windows(p))
    d,ex,obs=actual(rows)
    print(d,ex,obs,flush=True)
    controls=plants()
    print('plants',controls,monotonic()-start,flush=True)
    out=dict(controls=controls,actual=obs,variants=d,examples=ex)
    tails=[]
    for arm in ('N3','text3'):
        scores=[]
        tries=0
        for i in range(1,1000):
            r=rng(arm,i)
            if arm=='N3':
                v,k=draw(p,r)
                tries+=k
                sites=list(windows(v))
                tracks=TEXT
            else:
                sites=rows
                tracks=tuple(map(''.join,scramble(r)))
            counts=scan(tracks,sites)
            if i==1:
                compare(tracks,sites,counts)
            scores.append(stats(sites,counts))
            if i in (1,10,100,500,999):
                print(arm,i,monotonic()-start,flush=True)
        tails.extend((1+sum(x>=a for x in col))/1000 for col,a in zip(zip(*scores),obs))
        out[arm]=dict(scores=scores,draws=tries,median=[sorted(col)[499] for col in zip(*scores)])
    adj=[0]*16
    for j,i in enumerate(sorted(range(16),key=tails.__getitem__)):
        adj[i]=min(1,max(max(adj),tails[i]*(16-j)))
    out.update(raw=tails,holm=adj,seconds=monotonic()-start)
    print(out['N3']['median'],out['text3']['median'],tails,adj,out['seconds'])
    (OUT/'calibrate.json').write_text(json.dumps(out,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
