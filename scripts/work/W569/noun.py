"""Find the minimum per-word allowance for the isolated noun pair."""
import json
import subprocess
import time
from itertools import combinations
from collections import defaultdict
from log import OUT, data, pattern, rng

WORD='LANGUAGE'


def valid(job,k,idx):
    v,l,g,r,same=job
    assert len(idx)==16 and idx==sorted(set(idx))
    assert idx[0]>=l and idx[8]-idx[7]>g and idx[-1]+r<len(v)
    assert max(idx[7]-idx[0],idx[15]-idx[8])-7==k
    target=WORD+(WORD if same else WORD.lower())
    assert pattern(target)==pattern([v[i] for i in idx])


def direct(jobs):
    buf=''.join(' '.join(map(str,[len(v),l,g,r,same,*v]))+'\n' for v,l,g,r,same in jobs)
    q=subprocess.run(['generated/work_W569/noun'],input=buf,text=True,capture_output=True,check=True)
    parsed=[]
    for job,line in zip(jobs,q.stdout.splitlines()):
        k,count,dt,*idx=line.split()
        ans=[int(k),int(count),float(dt),list(map(int,idx))]
        if 0<=ans[0]<=80:
            valid(job,ans[0],ans[3])
        parsed.append(ans)
    assert len(parsed)==len(jobs)
    return parsed


def anchors(job,k,start):
    if k<0:
        return None
    v,l,g,r,same=job
    stop=len(v)-r
    positions=defaultdict(list)
    for i,x in enumerate(v):
        positions[x].append(i)
    groups=defaultdict(list)
    # Anchor A,G,A,G. Leave one slot each for N and U.
    for a in range(l+1,stop-6):
        for c in positions[v[a]]:
            if not a+4<=c<=a+4+k:
                continue
            for b in range(a+2,c-1):
                if v[b]!=v[a]:
                    for d in positions[v[b]]:
                        if c<d<=a+k+5 and d+1<stop:
                            groups[v[a],v[b]].append((a,b,c,d))
    def fill(rows,used,word=0,cell=0):
        if time.monotonic()-start>300:
            raise TimeoutError
        if word==2:
            return rows[0]+rows[1]
        if cell==4:
            if same:
                return rows[0]+rows[1]
            return fill(rows,used,word+1,0)
        z=(0,7,2,4)[cell]
        def options(j):
            p,a,_,b,_,c,d,_=rows[j]
            if z==0:
                # The last possible L of each rank dominates an earlier L.
                return {v[i]:i for i in range(max(l,d-k-6),a)}
            if z==7:
                return {v[i]:i for i in reversed(range(d+1,min(stop,p+8+k)))}
            if z==2:
                return {v[i]:i for i in range(a+1,b)}
            return {v[i]:i for i in range(b+1,c)}
        choices=options(word)
        other=options(1) if same else {}
        for label,i in choices.items():
            if label in used or (same and label not in other):
                continue
            rows[word][z]=i
            if same:
                rows[1][z]=other[label]
            if (same and z==7) or (word==1 and z==0):
                if rows[1][0]-rows[0][7]<=g:
                    continue
            a=fill(rows,used|{label},word,cell+1)
            if a:
                return a
    for key,first in groups.items():
        others=[key] if same else [q for q in groups if not set(q)&set(key)]
        for a,b,c,d in first:
            for q in others:
                for e,f,h,i in groups[q]:
                    if e-d<g+3:
                        continue
                    idx=fill([[None,a,None,b,None,c,d,None],[None,e,None,f,None,h,i,None]],set(key+q))
                    if idx:
                        return idx
    return None


def checks():
    jobs=[]
    truth=[]
    for j in range(120):
        r=rng('noun',j)
        same=j%2
        t=WORD+(WORD if same else WORD.lower())
        abc=r.sample(range(60),len(set(t)))
        v=[abc[x] for x in pattern_dense(t)]
        if j%3==0:
            v[5]=61
        for z in range(j%5):
            v.insert(r.randrange(len(v)+1),62+z)
        job=v,0,0,0,same
        best=min((max(p[7]-p[0],p[15]-p[8])-7 for p in combinations(range(len(v)),16)
                  if pattern([v[i] for i in p])==pattern(t)),default=81)
        start=time.monotonic()
        assert anchors(job,best-1,start) is None
        if best<81:
            valid(job,best,anchors(job,best,start))
        jobs.append(job)
        truth.append(best)
    assert truth==[x[0] for x in direct(jobs)]


def pattern_dense(t):
    idx={}
    return [idx.setdefault(x,len(idx)) for x in t]


if __name__=='__main__':
    checks()
    v=sum([w[1:] for w in data()],[])
    out={}
    for same in (0,1):
        for gap in (85,118):
            job=v,21,gap,5,same
            row,=direct([job])
            print(same,gap,row,flush=True)
            k=row[0]
            key=f'{same}-{gap}'
            out[key]={'direct':row}
            if k>=0:
                start=time.monotonic()
                try:
                    assert anchors(job,k-1,start) is None
                    if k<=80:
                        ids=anchors(job,k,start)
                        valid(job,k,ids)
                        out[key]['anchor']=ids
                    out[key]['seconds']=time.monotonic()-start
                except TimeoutError:
                    out[key]['timeout']=True
            (OUT/'noun.json').write_text(json.dumps(out,indent=2)+'\n')
