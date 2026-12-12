"""Generate exact word-damage cases, check both independent conflict tables."""
from itertools import combinations, product, combinations_with_replacement
from collections import Counter
import json
import subprocess
import time
from bounds import physical, source, OUT, ROOT

def tiny():
    for s in product('AB',repeat=4):
        for y in product(range(2),repeat=6):
            expected = False
            for a,b,c in combinations_with_replacement(range(3),3):
                z = [y[a],y[1+b],y[2+b],y[3+c]]
                if all(z[i]!=z[j] or s[i]==s[j] for i in range(4) for j in range(i)):
                    expected = True
            yield [s[0],s[1]+s[2],s[3]],1,y,(expected,False)
    for n in (7,8,9):
        x = 'ABCDEFGHI'[:n]
        for gap in (0,1,63,64,70):
            y = list(range(n))+[30]*gap+list(range(n))
            yield [x,x],1,y,(True,n>=8)


def main():
    words,s = source()
    cut = words.index('SECRETS')+1
    cases = []
    def add(w,c,y):
        cases.append(' '.join(map(str,[len(cases),c,len(w),len(y),*y,*w])))
    expected = []
    for w,c,y,truth in tiny():
        add(w,c,y)
        expected.append(truth)
    labels = []
    for d in range(3):
        for k,p in physical()[0].items():
            for way,y in [('forward',p),('backward',p[::-1])]:
                for deleted in combinations(range(len(words)),d):
                    w = [v for i,v in enumerate(words) if i not in deleted]
                    add(w,cut-sum(i<cut for i in deleted),y)
                    labels.append((k,way,deleted))
    payload = '\n'.join(cases)+'\n'
    results = []
    for method in ('0','1'):
        t = time.monotonic()
        out = subprocess.run([ROOT/'generated/work_W475/damage',method],input=payload,
                             text=True,capture_output=True,timeout=900,check=True)
        elapsed = time.monotonic()-t
        rows = [list(map(int,row.split())) for row in out.stdout.splitlines()]
        assert [r[0] for r in rows]==list(range(len(cases)))
        assert [tuple(r[1:3]) for r in rows[:len(expected)]]==expected
        rows = rows[len(expected):]
        ans = [(k,way,d,b) for (k,way,d),(_,a,b,n) in zip(labels,rows) if a]
        assert all(d for k,way,d,b in ans)
        totals = [sum(r[3] for r,(_,_,omit) in zip(rows,labels) if len(omit)==d) for d in range(3)]
        print(method,elapsed,totals,len(ans),Counter((len(d),k,b) for k,way,d,b in ans),flush=True)
        results.append(dict(seconds=elapsed,nodes=totals,compatible=ans))
    assert results[0]['compatible']==results[1].pop('compatible')
    report = dict(controls=len(expected),sizes=Counter(len(z[2]) for z in labels),methods=results)
    (OUT/'damage.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    main()
