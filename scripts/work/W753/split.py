"""Follow-up 3a. A shared delimiter resets all the word ordinals together."""
import itertools as it
import json
import random
import subprocess
import time
from collections import Counter

import frames as F
import separators as S


def direct():
    n=3
    # Length 4. 0 the only letter, 1..2 separators. Second event is
    # necessarily a letter in the constrained branch. k=3.
    texts=[(0,0,t,u) for t,u in it.product(range(n),repeat=2) if (t==0)!=(u==0)]
    allowed=set()
    for pair in it.product(texts,repeat=2):
        for x in it.permutations(range(n)):
            for b in range(n):
                allowed.add(tuple(bytes((x[ch]+(b if t==3 and text[2] else 0))%n
                                        for t,ch in enumerate(text)) for text in pair))
    for head in it.product(range(n),repeat=2):
        for left,right in it.product(it.product(range(n),repeat=2),repeat=2):
            rows=(bytes(head+left),bytes(head+right))
            yield (rows,n,1,2,3,1),int(rows in allowed)


def plants():
    rng=random.Random(753)
    for i, path in enumerate(F.BOOKS):
        source=F.K.normalize_text(path.read_text(),F.K.ALPHA[i])
        letters=F.K.ALPHA[i][:-1]
        q=4
        codes=rng.sample(range(82),len(letters)+q)
        b=rng.sample(range(82),75)
        for terminal in (True,False):
            rows=[]
            for j in range(9):
                offset=source.index(" ",rng.randrange(len(source)-150))+1
                text=("A " if terminal else "AB")+source[offset:offset+100]
                assert max(map(len,text.split()))<=32
                word=0
                row=[]
                for t,ch in enumerate(text):
                    if ch==" ":
                        index=len(letters)+(0 if t==1 else (word+j)%q)
                    else:
                        index=letters.index(ch)
                    row.append((codes[index]+b[word])%82)
                    word+=ch==" "
                rows.append(bytes(row))
            assert len({r[:2] for r in rows})==1
            yield terminal,(rows,82,len(letters),q,32,1)


def run(q, jobs, budgets):
    for proc,budget in zip(q,budgets):
        proc.stdin.write(S.line(jobs)+("" if budget is None else str(budget)+"\n"))
        proc.stdin.flush()
    info=[]
    for proc in q:
        *cells,clock=proc.stdout.readline().split()
        info.append([*map(int,cells),float(clock)])
    return info


def verify(routes, packets):
    def pair(extra):
        return [subprocess.Popen([F.BULK/"separators",str(i),*extra],text=True,
                                 stdin=subprocess.PIPE,stdout=subprocess.PIPE) for i in routes]
    checks=Counter()
    first=pair([])
    second=pair(["mandatory"])
    full=[2_000_000]*len(routes)
    free=[None]*len(routes)
    for job,expect in direct():
        obs=run(second,job,full)
        assert all(r[0]==expect for r in obs)
        checks["tiny_"+str(expect)]+=1
    for terminal,job in plants():
        packet,*opts=job
        if terminal:
            obs=run(first,([r[2:] for r in packet],*opts),free)
        else:
            obs=run(second,job,full)
        assert all(r[0]==1 for r in obs)
        checks["terminal" if terminal else "letters"]+=1
        assert all(r[0]==-1 and r[1]==0 for r in run(second,job,[0]*len(routes)))
    print(routes,checks,flush=True)
    outcomes={}
    for name,rows in packets.items():
        assert len({r[:2] for r in rows})==1
        one=run(first,([r[2:] for r in rows],82,36,4,32,1),free)
        left=[2_000_000-r[1] for r in one]
        two=run(second,(rows,82,36,4,32,1),left)
        combined=[x[1]+y[1] for x,y in zip(one,two)]
        times=[x[-1]+y[-1] for x,y in zip(one,two)]
        assert max(combined)<=2_000_000 and max(times)<1500
        ok=[x[0]==y[0]==0 for x,y in zip(one,two)]
        outcomes[name]=dict(suffix=one,letters=two,nodes=combined,proved=ok)
        print(name,combined,times,ok,flush=True)
        if max(times)>1450:
            break
    S.close(first)
    S.close(second)
    return dict(tests=checks,log=outcomes)


def main():
    start=time.process_time()
    data=json.loads((F.OUT/"separators.json").read_bytes())["log"]
    wires=F.eyes()
    packets={frame[0]:F.unmask(frame,wires) for frame in F.frames(max(map(len,wires))-1)
             if data[frame[0]]["4/shared"][0]<0}
    ab=verify([0,1],packets)
    F.save("split.json",dict(AB=ab,python_cpu=time.process_time()-start))
    remain={name:packets[name] for name,item in ab["log"].items() if not all(item["proved"])}
    c=verify([2],remain)
    for name,info in c["log"].items():
        assert info["nodes"][0]==ab["log"][name]["nodes"][0]
    F.save("split.json",dict(AB=ab,C=c,python_cpu=time.process_time()-start))


if __name__=="__main__":
    main()
