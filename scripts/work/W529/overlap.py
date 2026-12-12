import json
import math
import subprocess
import time
from test import ABC,OUT,MENU,walk,scatter
from replay import inputs,inverse
from routes import KEYS
from windows import training,counts
from bounds import ALLOWED

def check(row,grams):
    n = len(row)
    data = [str(len(grams))]
    for s in sorted(grams):
        data.append(' '.join(str(ABC.index(c)) for c in s))
    data.append(' '.join(str(ABC.index(c.upper()) if c.isalpha() else
                  29 if c in ALLOWED[54] else 30) for c in ABC))
    data += [' '.join(str(k[t%len(k)]%83) for t in range(135)) for k in KEYS]
    data.append(' '.join(map(str,[-2,n,*row])))
    raw = subprocess.check_output(['generated/work_W529/windows'],text=True,input='\n'.join(data)+'\n')
    assert raw.splitlines()[-1]=='0 0'
    results = []
    for line in raw.splitlines()[:-1]:
        d,b,inv,j,t,score = map(int,line.split())
        order = walk(n,d)
        if inv:
            route = inverse(n,d)[-b:]+inverse(n,d)[:-b]
            assert all((order[x]+b)%n==i for i,x in enumerate(route))
        else:
            route = [(x+b)%n for x in order]
        k = KEYS[j]
        s = ''.join(ABC[(row[route[i]]-k[i%len(k)])%83] for i in range(t,t+24))
        assert counts(s,grams)[0]==[score]
        clean = all(c in ALLOWED[54] for c in s)
        original = not inv and not b and any(step%n==d and k==tuple(map(ABC.index,key))
                         for a,(step,key) in MENU.items() if not a.endswith('R') and a[2]!='1')
        results.append([d,b,inv,j,t,score,s,clean,original])
    return results

def main():
    start = time.perf_counter()
    rows,_ = inputs()
    grams = training()
    a,b = len(rows[2]),len(rows[6])
    g = math.gcd(a,b)
    lcm = a*b//g
    out = {'E2':check(rows[2],grams),'E4':check(rows[6],grams)}
    assert max(x[5] for x in out['E2'])==18 and max(x[5] for x in out['E4'])==17
    for name in ['E2','E4']:
        print(name,len(out[name]),sum(x[-2] for x in out[name]),sum(x[-1] for x in out[name]))
    # Complete set of joint reductions of an arbitrary integer.
    projections = {(i%a,i%b) for i in range(lcm)}
    assert projections=={(i,j) for i in range(a) for j in range(b) if (i-j)%g==0}
    for clean in [False,True]:
        def setting(x):
            return {tuple(u[:4]) for u in out[x] if not clean or u[-2]}
        left,right = setting('E2'),setting('E4')
        pairs = sum(x[2:]==y[2:] and (x[0],y[0]) in projections and
                    (x[1],y[1]) in projections for x in left for y in right)
        out['clean' if clean else 'all'] = pairs
        print(clean,pairs)
    out['seconds'] = time.perf_counter()-start
    print(out['seconds'])
    (OUT/'overlap.json').write_text(json.dumps(out,ensure_ascii=False)+'\n')

if __name__=='__main__':
    main()
