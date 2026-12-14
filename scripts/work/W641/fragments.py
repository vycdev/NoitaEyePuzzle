"""Counts and deterministic bounds for arbitrary local restarts."""
from time import monotonic
import json
import subprocess
from main import TMP, OUT, eyes, KEYS, books, ALPHABET, menu
from distance import PALETTES


def job(y,S):
    return " ".join(map(str,[len(y),len(S),*y,*S]))


def solve(jobs):
    s=subprocess.check_output([str(TMP/"fragments")],input="\n".join(jobs)+"\n",text=True)
    data=[list(map(int,row.split())) for row in s.splitlines()]
    assert len(data)==len(jobs)*2
    return list(zip(data[::2],data[1::2]))


def cover(row):
    # Farthest reach greedy is optimal because a subinterval remains legal.
    pos=0
    count=0
    while pos<len(row):
        pos+=row[pos]
        count+=1
    dp=[0]*(len(row)+1)
    for i in reversed(range(len(row))):
        dp[i]=1+min(dp[i+1:i+1+row[i]])
    assert dp[0]==count and pos==len(row)
    return count


def controls():
    jobs,idx=[],[]
    for lang,book in books():
        for i,k in enumerate(menu()):
            if i>=32 or not all(k[:2]):
                continue
            u,v,m=k
            p,q=82-i,i
            wire=[]
            for t,c in enumerate(book[i][:45]):
                x=ALPHABET.index(c)
                y=(x+(ord(u[(t+5)%len(u)])-64)*p+(ord(v[(t+9)%len(v)])-64)*q)%83
                wire.append(y)
                p,q=q,(x if m=="X" else y)
            jobs.append(job(wire,PALETTES[0]))
            idx.append(int(m=="Y"))
    for j,d in zip(idx,solve(jobs)):
        assert d[j]==list(range(45,0,-1))
    return len(jobs)


def main():
    start=monotonic()
    report=dict(plants=controls())
    rows=eyes()[2]
    for S in PALETTES:
        results=solve([job(y,S) for y in rows])
        combined=[list(map(max,a,b)) for a,b in results]
        data={}
        for m,table in zip(("X","Y","either"),([a for a,b in results],[b for a,b in results],combined)):
            data[m]=dict(lengths=table,maxima=list(map(max,table)),segments=list(map(cover,table)),
                        hits=[sum(n>=k for r in table for n in r) for k in (24,40,64)])
            print(len(S),m,data[m]["maxima"],data[m]["segments"],data[m]["hits"],flush=True)
        report[len(S)]=data
    report["seconds"]=monotonic()-start
    print(report["seconds"])
    (OUT/"fragments.json").write_text(json.dumps(report)+"\n")


if __name__=="__main__":
    main()
