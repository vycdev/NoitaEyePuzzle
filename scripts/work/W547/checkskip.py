"""Recheck omission negatives by source-index masks and binary constraints."""
from base import *
from replay import windows,parse
from free import joined
from time import perf_counter

def exact(x,y):
    # Source positions possible in a strictly increasing embedding.
    n=len(y)
    if len(set(x))<len(set(y)):return False
    options=[((1<<(len(x)-n+1))-1)<<i for i in range(n)]
    options[0]=1
    pools=defaultdict(int)
    for i,c in enumerate(x):pools[c]|=1<<i
    def visit(options):
        # Remove values without a predecessor/successor for every other cell.
        changed=True
        while changed:
            changed=False
            for i,mask in enumerate(options):
                remain=mask
                while remain:
                    q=remain&-remain
                    same=pools[x[q.bit_length()-1]]
                    for j,other in enumerate(options):
                        if j==i:continue
                        bounds=q-1 if j<i else -2*q
                        if not other&bounds&(same if y[i]==y[j] else ~same):
                            options[i]^=q
                            if not options[i]:return False
                            changed=True
                            break
                    remain^=q
        i=max(range(n),key=lambda j:options[j].bit_count() if hasattr(int,'bit_count') else bin(options[j]).count('1'))
        m=options[i]
        if not (m&(m-1)):return True
        child=options.copy()
        child[i]=m&-m
        options[i]^=child[i]
        return visit(child) or visit(options)
    return visit(options)

def main():
    start=perf_counter()
    g=rng('skip-check',1)
    for _ in range(500):
        n=g.randint(2,8)
        x=[g.randrange(4) for i in range(n+g.randrange(5))]
        y=[g.randrange(4) for i in range(n)]
        brute=any(ties([x[0]]+[x[i] for i in idx])==ties(y) for idx in combinations(range(1,len(x)),n-1))
        assert brute==exact(x,y)
    cases=list(windows())
    books2=[parse(),joined()]
    rows=json.loads((O/'recover.json').read_text())['rows']
    count=0
    for d in rows:
        z=d['z']
        p,j,shape,y=cases[d['w']]
        run=books2[z//4%2][LANG[z//8]][d['r']-1]
        tape=[word for line in run for word in (reversed(line) if z%4==2 else line)]
        words=tape[d['a']:d['a']+len(y)+26]
        for k in (1,2):
            x=[word[:1]+'_'+word[-k:] for word in words]
            feasible=exact(x,y)
            assert feasible==(d['exact'][k-1] is not None)
            count+=feasible
            if k==1:assert ties(y)<=ties([x[t] for t in d['path']])
    save('checkskip.json',dict(tiny=500,tests=len(rows)*2,hits=count,seconds=perf_counter()-start))
if __name__=='__main__':main()
