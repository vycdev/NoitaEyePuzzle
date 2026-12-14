"""Directed phase bounds using independently impossible common suffixes."""
from collections import Counter
import itertools as it
import json
import time
import frames as F
import floor as D
import directed as G


def diff(pair):
    return next((i for i,(a,b) in enumerate(zip(*pair)) if a!=b),None)


def compare(work,jobs):
    obs=[]
    for i in range(0,len(jobs),48):
        part,times=G.run(work,jobs[i:i+48])
        obs.extend(part)
    return obs,times


def certify(jobs,label):
    queries=[]
    for rows,n,a,k,g,_ in jobs:
        f=diff(rows)
        assert f is not None
        queries.append(([r[f:] for r in rows],n,a,k,None))
    return D.compare(queries,label,"suffix")


def controls():
    samples=[ex for ex in G.tests() if diff(ex[0]) is not None]
    cert,st=certify(samples,"sync_controls")
    active=[ex for ex,proof in zip(samples,cert) if proof[0]==0]
    worker=G.open_pair("sync")
    obs,ct=compare(worker,active)
    G.close(worker)
    for result,job in zip(obs,active):
        assert result[0]==job[-1]
    return dict(n=len(active),positive=sum(job[-1] for job in active),
                prefix=sum(diff(job[0])>0 for job in active),suffix=st,cpu=ct)


if __name__=="__main__":
    start=time.process_time()
    checks=controls()
    print(checks,flush=True)
    pk=D.packets()
    original=json.loads((F.OUT/"directed.json").read_bytes())
    bounds={int(a):data for a,data in original["bounds"].items()}
    links=list(it.permutations(range(9),2))
    identifiers=[]
    jobs=[]
    # One certificate works for either ordering and all smaller alphabets.
    for name,p in pk.items():
        for i,j in it.combinations(range(9),2):
            rows=[p[i],p[j]]
            if not diff(rows):
                continue
            if all(bounds[37][name][links.index(o)]==4 for o in [(i,j),(j,i)]):
                continue
            jobs.append((rows,82,37,32,1,None))
            identifiers.append((name,i,j))
    cert,ct=certify(jobs,"sync_suffix")
    eligible={(name,i,j) for (name,i,j),record in zip(identifiers,cert) if record[0]==0}
    print("suffixes",len(eligible),len(cert),ct,flush=True)
    worker=G.open_pair("sync")
    matched=[]
    for gap,name,a,indices,vals,_ in original["log"]:
        for j,r in zip(indices,vals):
            i,h=links[j]
            if r[0]>=0 and (name,min(i,h),max(i,h)) in eligible:
                matched.append(([pk[name][i],pk[name][h]],82,a,32,gap,r[0]))
    mt=[]
    if matched:
        ok,mt=compare(worker,matched)
        assert all(v[0]==job[-1] for v,job in zip(ok,matched))
    log=[]
    halted=False
    for gap in (1,2,3):
        for name,rows in pk.items():
            previous={}
            for a in (37,30,27):
                jobs=[]
                indices=[]
                for j,(i,h) in enumerate(links):
                    if (name,min(i,h),max(i,h)) not in eligible or bounds[a][name][j]!=gap:
                        continue
                    if previous.get(j)==0:
                        bounds[a][name][j]=gap+1
                    else:
                        jobs.append(([rows[i],rows[h]],82,a,32,gap,None))
                        indices.append(j)
                if not jobs:
                    continue
                observations,times=compare(worker,jobs)
                for j,record in zip(indices,observations):
                    previous[j]=record[0]
                    if record[0]==0:
                        bounds[a][name][j]+=1
                print(gap,name,a,len(jobs),Counter(o[0] for o in observations),times,flush=True)
                log.append([gap,name,a,indices,observations,times])
                if max(times)+max(ct)>1420:
                    halted=True
                    break
            if halted:
                break
        if halted:
            break
    G.close(worker)
    tours={}
    for a,data in bounds.items():
        tours[a]={}
        for name,values in data.items():
            matrix=[[0]*9 for _ in range(9)]
            for (i,j),v in zip(links,values):
                matrix[i][j]=v
            tours[a][name]=G.tour(matrix)
        print(a,Counter(tours[a].values()),flush=True)
    F.save("sync.json",dict(controls=checks,certified=list(zip(identifiers,cert)),
                             cert_cpu=ct,matched=len(matched),matched_cpu=mt,
                             log=log,bounds=bounds,tours=tours,stopped=halted,
                             python_cpu=time.process_time()-start))
