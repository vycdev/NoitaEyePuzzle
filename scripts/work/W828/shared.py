"""Both shared-history filters, then the original per-ordinal test."""
import json
import subprocess
from collections import Counter
import time
import model as m
import gaps as g


def launch(data,start,end,limit,label,tool="shared"):
    files=[m.BULK/(label+str(i)+".log") for i in range(2)]
    inp=m.BULK/(label+".txt")
    inp.write_text(data)
    procs=[]
    for i,log in enumerate(files):
        with log.open("w") as out,inp.open() as src:
            procs.append(subprocess.Popen([m.BULK/tool,str(i),str(start),str(end),str(limit)],
                                          stdin=src,stdout=out))
    assert [p.wait() for p in procs]==[0,0]
    def parse(path):
        result=dict(cap=None,rows=[],summary=[])
        for line in path.read_text().splitlines():
            tag,*words=line.split()
            if tag=="cap":
                result["cap"]=int(words[0])
            elif tag=="row":
                result["rows"].append(list(map(int,words)))
            elif tag=="summary":
                result["summary"].append(list(map(int,words)))
            elif tag=="cpu":
                result["cpu"]=float(words[0])
            else:
                assert tag=="block"
        assert len(result["summary"])==25
        return result
    a,b=map(parse,files)
    if a["cap"]==b["cap"]:
        assert a["rows"]==b["rows"]
        for x,y in zip(a["summary"],b["summary"]):
            assert [x[i] for i in [0,2,3,5,6,9]]==[y[i] for i in [0,2,3,5,6,9]]
    return a,b


def controls():
    t0=time.process_time()
    # Read only this run's generated control packets, pre-mask checks and plans.
    src=(m.BULK/"control.txt").read_text().splitlines()
    size=int(src[0])
    plans=[list(map(int,s.split())) for s in src[1+10*size:]]
    assert size==len(plans)==288
    extra=[]
    for typ in range(4):
        for law in range(3):
            s,stride=9+typ,81+typ%2
            f=g.mask(s,stride,typ)
            # Unique first words are followed by private 33-event constant
            # rows. Necessary shared-prefix checks pass, full 1..32 fails.
            rows=[]
            for j in range(9):
                z=[j+1]*32+[0]+[11]*33
                rows.append(bytes(f[t if t<=32 else (t,t-1,t-33)[law]][v] for t,v in enumerate(z)))
            plans.append([size+len(extra),s,stride,typ,law,-1])
            extra.append((0,0,rows))
    data=str(size+len(extra))+"\n"+"\n".join(src[1:1+10*size])+"\n"
    data+=g.block(extra).split("\n",1)[1]
    data+="".join(" ".join(map(str,p[:-1]))+"\n" for p in plans)
    pair=launch(data,-1,-1,50,"sharedtest")
    orig=[int(line.split()[6]) for line in (m.BULK/"control0.log").read_text().splitlines()
          if line.startswith("case ")]
    counts=Counter()
    for j,row in enumerate(pair[0]["rows"]):
        shared,last=row[-2:]
        assert last>=0 and shared>=0
        if j>=size:
            assert (shared,last)==(1,0)
        elif plans[j][-1]==-1 or orig[j]:
            assert last==orig[j]
        if last:
            assert shared
        counts[f"{shared},{last}"]+=1
    assert sum(counts.values())==size+len(extra)
    return dict(counts=counts,cpu=[time.process_time()-t0,*(r["cpu"] for r in pair)])


def main():
    c=controls()
    print(c,flush=True)
    t0=time.process_time()
    old=json.loads((m.OUT/"wide.json").read_text())
    first=json.loads((m.OUT/"fixed.json").read_text())["start"]
    jobs,audit=g.all_traces()
    assert old["audit"]==audit
    plans=[v[:-1] for v in old["matched"]]
    data=g.block(jobs)
    paired=launch(data+"".join(" ".join(map(str,p))+"\n" for p in plans),-1,-1,30,"sharedprimary")
    assert len(paired[0]["rows"])==36 and all(v[-2:]==[0,0] for v in paired[0]["rows"])
    budget=325
    out=dict(controls=c,intervals=[])
    for lo,hi,label in [(first,g.LAST+1,"after"),(9,first,"before")]:
        if lo>=hi or budget<=3:
            continue
        a,b=launch(data,lo,hi,budget,label)
        for rep in (a,b):
            end=rep["cap"] or hi
            expected=(len(jobs) if lo==9 else 0)+24*sum(max(0,min(i+1,end)-max(lo,j)) for j,i,_ in jobs)
            assert sum(v[0] for v in rep["summary"])==expected
            print(label,lo,end,[sum(v[k] for v in rep["summary"]) for k in range(7)],rep["cpu"],flush=True)
        budget-=max(a["cpu"],b["cpu"])
        out["intervals"].append(dict(lo=lo,hi=hi,A=a,B=b))
        out["python"]=time.process_time()-t0
        m.save("shared.json",out)


if __name__=="__main__":
    main()
