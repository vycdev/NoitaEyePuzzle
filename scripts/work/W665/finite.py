"""Nontrivial finite controls for I and J."""
from collections import Counter
import subprocess
import time
from exchange import grams
import primary as p
from triples import size,trails
import memo


def main():
    before=time.process_time()
    texts,expected=[],[]
    summary={}
    for n in (24,32,40,48):
        counts=Counter()
        skipped=[]
        for i in range(64):
            r=p.rng(f'finite-{n}',i)
            x=''.join(r.choice('ABC') for _ in range(n))
            q=size(x,3)
            if q>1024:
                skipped.append(q)
                continue
            seen=set()
            sub=set(grams(x,n//4+1))
            for path in trails(grams(x,3)):
                y=''.join(w[0] for w in path)+x[-2:]
                assert sorted(grams(x,4))==sorted(grams(y,4))
                seen.add(y)
            assert len(seen)==q
            ok=any(4*sum(a!=b for a,b in zip(x,y))>=n and
                   sub.isdisjoint(grams(y,n//4+1)) for y in seen)
            status='Y' if ok else 'N'
            texts.append(x)
            expected.append(status)
            counts[status]+=1
            counts['walks']+=q
        summary[n]=dict(counts=counts,skipped=skipped)
        print(n,counts,len(skipped))
    assert 'Y' in expected and 'N' in expected
    for mode in '01':
        data=''.join(f'{len(x)} 0 {x}\n' for x in texts)
        res=subprocess.run([p.BULK/'paths',mode],input=data,stdout=subprocess.PIPE,
                           text=True,check=True)
        assert [line.split()[3].replace('B','N') for line in res.stdout.splitlines()]==expected
    assert [row[0] for row in memo.run(texts)]==expected
    p.save(p.OUT/'finite.json',summary)
    print('Python CPU',time.process_time()-before)


if __name__=='__main__':
    main()
