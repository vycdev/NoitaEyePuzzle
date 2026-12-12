import time
import json
import statistics
from match import *


def screens(rows,hit):
    i,s,j,t,n=hit
    a,b=rows[i][s:s+n],rows[j][t:t+n]
    return n-len(set(a)),sum(x==y for x,y in zip(a,b))


def summary(hits):
    covered=set()
    pairs=Counter()
    for i,s,j,t,n in hits:
        pairs[PANELS[i]+"/"+PANELS[j]]+=1
        for a,b in [(i,s),(j,t)]:
            covered.update((a,k) for k in range(b,b+n))
    return dict(n=len(hits),density=len(hits)/1027,cells=len(covered),
                lengths=Counter(h[-1] for h in hits),by_pair=pairs)


def score(hits):
    pairs=Counter((i,j) for i,s,j,t,n in hits)
    return [len(hits),len(hits)-max(pairs.values(),default=0)]


def tails(obs,ref):
    results=[]
    for x,group in zip(obs,zip(*ref)):
        k=sum(y>=x for y in group)
        results.append(dict(observed=x,mean=statistics.mean(group),median=statistics.median(group),
                            q95=sorted(group)[int(.95*(len(group)+1))-1],maximum=max(group),
                            ge=k,p=(1+k)/(1+len(group)),distribution=Counter(group)))
    order=sorted(range(len(results)),key=lambda i:results[i]["p"])
    last=0
    for j,i in enumerate(order):
        last=max(last,min(1,(len(order)-j)*results[i]["p"]))
        results[i]["holm"]=last
    return results


def census(rows,raw,split):
    cs=cuts(rows)
    within=[h for h in raw if h[0]==h[2]]
    cross=[h for h in raw if h[0]!=h[2]]
    reject=[h for h in cross if min(h[1],h[3])>=cs[h[0],h[2]]]
    result={}
    for w in [30,150]:
        starts=[max(0,len(row)-w+1) for row in rows]
        result[w]=dict(within=sum(n*(n-1)//2 for n in starts),
                       cross=sum(starts[i]*starts[j] for i,j in cs),
                       split=sum(max(0,starts[i]-c)*max(0,starts[j]-c) for (i,j),c in cs.items()))
    groups={}
    for name,hits in dict(within=within,cross=cross,total=raw,split=split,reject=reject).items():
        groups[name]={}
        for mask in range(4):
            keep=[]
            for h in hits:
                r,l=screens(rows,h)
                if (mask&1 and r<3) or (mask&2 and l*4>h[-1]):
                    continue
                keep.append(h)
            groups[name][["all","repeat","literal","both"][mask]]=summary(keep)
    return dict(opportunities=result,groups=groups,
                lengths=list(map(len,rows)),prefix=[[i,j,c] for (i,j),c in cs.items()],
                raw=[[*h,*screens(rows,h)] for h in raw],
                split=[[*h,*screens(rows,h)] for h in split])


def main():
    start=time.monotonic()
    rep=Replay()
    checks=qualify(rep)
    rows=load_corpus()
    raw,split=rep.check(rows)
    assert max(map(len,rows))<150 and rep.check(rows,150)==([],[])
    eye=census(rows,raw,split)
    ref=[]
    for k in range(999):
        packet=draw(rows,"N",k)
        full,hits=rep.check(packet)
        ref.append(score(hits)+[len(full),sum(h[0]==h[2] for h in full),
                                sum(v>24 for v in cuts(packet).values())])
    rep.close()
    tests=tails(score(split),ref)
    result=dict(checks=checks,eye=eye,tests=tests,
                reference_columns=["split","deleted","all","within","lcp_gt24"],
                reference=ref,seconds=time.monotonic()-start)
    (OUT/"primary.json").write_text(json.dumps(result,sort_keys=True)+"\n")
    print(checks,tests,eye["lengths"],eye["opportunities"],result["seconds"])
    for k,v in eye["groups"].items():
        print(k,[(a["n"],a["cells"]) for a in v.values()],v["all"])
    print(eye["split"])
    print("lcp continuation",Counter(r[-1] for r in ref))


if __name__=="__main__":
    main()
