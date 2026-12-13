"""Audit relaxed Levenshtein bounds without producing corrected messages."""
import json
import subprocess
import time
from collections import Counter
from screen import BULK, GOOD, LENGTHS, MENU, OUT, book, encode, physical


def run(cases):
    raw=[' '.join(map(str,(*k[:4],int(k[-1]=='P'),len(w),*w))) for k,w in cases]
    output=subprocess.check_output([BULK/'gaps'],input='\n'.join(raw)+'\n',text=True)
    records=[list(map(int,l.split())) for l in output.splitlines()]
    assert len(records)==len(raw) and all(len(r)==16 for r in records)
    return records


def brute(k,w):
    a,b,c,d,mode=k
    def loss(span,t):
        best=len(span)
        for register in range(83):
            p=register
            miss=0
            for j,y in enumerate(span,t):
                x=(p+pow((y-a-c*j)*pow(b,-1,83),pow(d,-1,82),83))%83
                miss+=x not in GOOD
                p=x if mode=='P' else y
            best=min(best,miss)
        return best
    return [loss(w,0)]+[min(loss(w[:i],0)+loss(w[i+consume:],i+produce)
                            for i in range(len(w)+1-consume))
                        for consume,produce in [(1,0),(1,1),(0,1)]]


def controls():
    small=[(k,bytes((i*17+31*j)%83 for i in range(8))) for j,k in enumerate(MENU)]
    assert [r[:4] for r in run(small)]==[brute(k,w) for k,w in small]
    cases=[]
    for lang in ['EN','FI']:
        rows=list(book(lang))
        for i,k in enumerate(MENU):
            w=encode(rows[i][:LENGTHS[i%9]-1],k)
            j=[0,len(w)//2,len(w)-1][i%3]
            v=bytes([(w[j]+7)%83])
            cases.extend([(k,w),(k,w[:j]+v+w[j:]),(k,w[:j]+v+w[j+1:]),
                          (k,w[:j]+w[j+1:]),(k,v+w[1:j+1]+v+w[j+1:-1])])
    for i,r in enumerate(run(cases)):
        assert r[[0,1,2,3,12][i%5]]==0
    return len(cases)+len(small)


def main():
    start=time.monotonic()
    report={'controls':controls()}
    eyes=physical()[0]
    values=run((k,w) for k in MENU for w in eyes)
    report['exact_budget_outsiders']=values
    for f in 'PC':
        out=[]
        for budget in range(4):
            minima=[]
            counts=Counter()
            for j,k in enumerate(MENU):
                if k[-1]!=f:
                    continue
                excess=[]
                for i,w in enumerate(eyes):
                    r=values[9*j+i]
                    excess.append(min(r[e*e+e+shift]-(len(w)+shift)//10
                                      for e in range(budget+1) for shift in range(-e,e+1)))
                counts[sum(x<=0 for x in excess)]+=1
                minima.append(excess)
            out.append(dict(viable_histogram=counts,min_excess=list(map(min,zip(*minima)))))
        report[f]=out
        print(f,out)
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (OUT/'gaps.json').write_text(json.dumps(report)+'\n')


if __name__=='__main__':
    main()
