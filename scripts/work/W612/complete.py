"""Complete packings to exactly 27 anonymous pools by joining compatible pieces."""
from packing import *

def complete(chosen,stock,arm,tries=200):
    used=set(chain(*chosen))
    blocks=[tuple(r) for r in chosen]+[(x,) for x in range(83) if x not in used]
    for i in range(tries):
        g=rng(arm,i)
        left=blocks.copy()
        while len(left)>27:
            g.shuffle(left)
            left.sort(key=len)
            for x,y in combinations(left,2):
                r=tuple(sorted(x+y))
                if len(r)<=5 and (not stock or ok(r)):
                    left.remove(x);left.remove(y);left.append(r)
                    break
            else:break
        if len(left)==27:
            return dict(cover=left,cuts=stocks(B,left) if stock else None,trial=i)

if __name__=='__main__':
    start=time.monotonic()
    out=[]
    for i,(r,c) in enumerate(zip(json.loads((OUT/'packing.json').read_text()),C+[list(chain(*C))]),1):
        solutions={}
        for arm in ['size','stock']:
            if not r[arm]:continue
            w=complete(r[arm]['chosen'],arm=='stock',arm+str(i))
            if w:
                w['matches']=len(c)-len(mismatches(w['cover'],[c])[0])
                assert w['matches']==r[arm]['packed']+len(r['pair']['same'])
            solutions[arm]=w
            print(i,arm,w and (w['matches'],w['trial']),flush=True)
        out.append(solutions)
        save('complete',out)
    print(time.monotonic()-start)
