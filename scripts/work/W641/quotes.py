"""Check placement incompatibilities under arbitrary title clocks."""
from itertools import product
from time import monotonic
import json
import subprocess
from main import ALPHABET, KEYS, OUT, TMP, eyes, transform, menu

QUOTES = ["There is no good that can",
          "Sublime that which is the lowest, and make that which is the highest, the lowest"]


def trial(sw,x,y):
    return " ".join(map(str,[sw,len(x),*x,*y]))


def solve(jobs):
    s=subprocess.check_output([str(TMP/"quotes")],input="\n".join(jobs)+"\n",text=True)
    results=[list(map(int,r.split())) for r in s.splitlines()]
    assert len(results)==len(jobs)
    return results


def offsets(sw):
    u,v=KEYS[0][::-1 if sw else 1]
    return [[{((ALPHABET.index(a)+1)*p+(ALPHABET.index(b)+1)*q)%83
              for a,b in product(set(u),set(v))} for q in range(83)] for p in range(83)]


def recount(x,y,table,X):
    h=x if X else y
    pack=[0,0,0]
    count=0
    for i in range(2,len(x)):
        wrong=(y[i]-x[i])%83 not in table[h[i-2]][h[i-1]]
        count+=wrong
        pack.append(max(pack[-1],pack[-3]+wrong))
    return [count,pack[-1]]


def tiny():
    jobs,expected=[],[]
    for sw in (0,1):
        tab=offsets(sw)
        for x,y in [([0]*3,[1]*3),([13,15,2],[5,4,7]),([20,22,44],[22,4,44])]:
            jobs.append(trial(sw,x,y))
            expected.append(min(sum(a!=b for a,b in zip(z,x)) for z in product(range(83),repeat=3)
                if (y[2]-z[2])%83 in tab[z[0]][z[1]]))
    assert [r[0] for r in solve(jobs)]==expected
    checks=0
    for k in list(menu())[:32]:
        if not all(k[:2]):
            continue
        for quote in QUOTES:
            x=list(map(ALPHABET.index,quote.upper()))
            y=transform(x,k,False)[0]
            r=solve([trial(int(k[0]!=KEYS[0][0] and k[0][::-1]!=KEYS[0][0]),x,y)])[0]
            assert (r[0:3]==[0]*3 if k[2]=="X" else r[3:]==[0]*2)
            checks+=1
    return len(jobs),checks


def main():
    start=monotonic()
    checks=tiny()
    packet=eyes()[2]
    summary=[]
    for sw in (0,1):
        table=offsets(sw)
        for qi,quote in enumerate(QUOTES):
            for text in dict.fromkeys(quote.upper().replace(" ",space).replace(",",comma)
                                      for space,comma in product((" ",""),(",",""))):
                x=list(map(ALPHABET.index,text))
                cases=[(i,j,y[j:j+len(x)]) for i,y in enumerate(packet) for j in range(len(y)-len(x)+1)]
                rows=solve([trial(sw,x,y) for _,_,y in cases])
                for (_,_,y),r in zip(cases,rows):
                    assert r[1:]==recount(x,y,table,True)+recount(x,y,table,False)
                aligned=next(row for (i,j,y),row in zip(cases,rows)
                             if (i,j)==((6,0) if qi==0 else (0,len(packet[0])-len(x))))
                summary.append(dict(swap=sw,quote=qi,n=len(x),cases=len(rows),
                     aligned=aligned,minima=list(map(min,zip(*rows)))))
                print(summary[-1],flush=True)
    report=dict(checks=checks,summary=summary,seconds=monotonic()-start)
    print(report["seconds"])
    (OUT/"quotes.json").write_text(json.dumps(report)+"\n")


if __name__=="__main__":
    main()
