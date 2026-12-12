"""Find the exact lowest paired edit cost by separating at a physical join."""
import json
from time import perf_counter
from itertools import product,combinations
from collections import Counter
import subprocess
from scan import WORDS,OUT,ROOT,rng,plant,spans,code
from replay import raw,spelling,pairset


def profile_bound(t,x):
    a = sorted(Counter(t).values(),reverse=True)
    b = Counter()
    best = len(t)
    for k,c in enumerate(x,1):
        b[c] += 1
        score = max(len(t),k)-sum(min(i,j) for i,j in zip(a,sorted(b.values(),reverse=True)))
        best = min(best,score)
        if k>=len(t)+best:
            break
    return best


def score(t,x,pos,fixed):
    p,q = -1,-1
    total = 0
    for i,j in pos:
        assert i>p and j>q
        total += max(i-p-1,j-q-1)
        p,q = i,j
    return total+max(len(t)-1-p,len(x)-1-q if fixed else 0)


def brute(t,x,fixed):
    best = max(len(t),len(x))
    for k in range(1,min(len(t),len(x))+1):
        for a in combinations(range(len(t)),k):
            p = pairset([t[i] for i in a])
            for b in combinations(range(len(x)),k):
                if p==pairset([x[j] for j in b]):
                    best = min(best,score(t,x,zip(a,b),fixed))
    return best


def main():
    start = perf_counter()
    proc = subprocess.Popen([str(ROOT/'generated/work_W577/edit')],stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE,text=True)
    def solve(t,x,lim,fixed=False):
        x = x if fixed else x[:len(t)+lim]
        print(lim,int(fixed),len(t),*code(t),len(x),*x,file=proc.stdin,flush=True)
        d,nodes,*coords = map(int,proc.stdout.readline().split())
        a,b = coords[::2],coords[1::2]
        if d<=lim:
            assert a and pairset([t[i] for i in a])==pairset([x[i] for i in b])
            assert score(t,x,zip(a,b),fixed)==d and d>=profile_bound(t,x)
        else:
            assert not a
        return d,nodes,coords
    gen = rng('alignment',0)
    for case in range(500):
        t,x = [[gen.randrange(4) for _ in range(gen.randrange(1,8))] for _ in range(2)]
        for fixed in (0,1):
            d = brute(t,x,fixed)
            assert solve(t,x,8,fixed)[0]==d
            if d:
                assert solve(t,x,d-1,fixed)[0]==d
    y = raw()
    for r in range(24):
        key,pos,neg,_ = plant(y,r)
        for packet,loss in ((pos,0),(neg,1)):
            assert sum(solve(t,packet[j][i:i+len(t)],1,True)[0] for j,i,t in spans(key))==loss
    print('checks',perf_counter()-start,flush=True)
    spans_at = {}
    tasks = []
    layouts = Counter()
    for m in (1,0):
        for j,x in enumerate(y):
            for k in range(2,len(x)+1):
                targets = [(j,k),(j,k+1)] if k<len(x) else [(j+1,1)]
                for h,i in targets:
                    if h>=9 or i>=len(y[h]):
                        continue
                    for a,b in product(range(2),repeat=2):
                        left = m,a,j,k,-1
                        right = m,b,h,i,1
                        for z in [left,right]:
                            if z in spans_at:
                                continue
                            _,s,f,l,step = z
                            t = spelling(WORDS,m,s)[::step]
                            wire = y[f][1:l][::-1] if step<0 else y[f][l:]
                            spans_at[z] = dict(t=t,x=wire,lo=profile_bound(t,wire),hi=None)
                        lb = spans_at[left]['lo']+spans_at[right]['lo']
                        g = i-k if j==h else 2
                        tasks.append((lb,left,right,g))
                        layouts[g] += 1
    print('menu',len(tasks),len(spans_at),min(tasks),perf_counter()-start,flush=True)
    # A finite incumbent improves only when both sides attain a smaller sum.
    # Solve low bounds first, avoiding repeated work across nearby splits.
    best = 45
    witness = None
    attempts = Counter()
    nodes = Counter()
    ranked = sorted(tasks)
    examined = 0
    for lb,left,right,g in ranked:
        if lb>=best:
            break
        if perf_counter()-start>1160:
            break
        examined += 1
        if examined%2000==0:
            print(examined,lb,best,perf_counter()-start,flush=True)
        pair = [spans_at[left],spans_at[right]]
        if sum(z['lo'] for z in pair)>=best:
            continue
        for z,other in (pair,pair[::-1]):
            if z['hi'] is not None:
                continue
            limit = min(len(z['t'])-1,best-1-other['lo'])
            if limit<z['lo']:
                break
            # Cheap failure at a small radius may make the other side trivial.
            cap = min(limit,z['lo']+1)
            d,count,coords = solve(z['t'],z['x'],cap)
            attempts[cap]+=1;nodes[cap]+=count
            z['lo']=d
            if d<=cap:
                z.update(hi=d,coords=coords)
        while sum(z['lo'] for z in pair)<best:
            undecided = [z for z in pair if z['hi'] is None]
            if not undecided:
                best = sum(z['hi'] for z in pair)
                witness = [left,right,g,[z['hi'] for z in pair],[z['coords'] for z in pair]]
                print('new',best,left,right,perf_counter()-start,flush=True)
                break
            z = min(undecided,key=lambda v:v['lo'])
            cap = z['lo']
            d,count,coords = solve(z['t'],z['x'],cap)
            attempts[cap]+=1;nodes[cap]+=count
            z['lo']=d
            if d<=cap:
                z.update(hi=d,coords=coords)
    overall = min(spans_at[l]['lo']+spans_at[r]['lo'] for _,l,r,g in tasks)
    proc.stdin.close()
    assert proc.wait()==0
    rollup = dict(layouts=layouts,total=len(tasks),processed=examined,attempts=attempts,
                  nodes=nodes,upper=best,lower=overall,witness=witness,seconds=perf_counter()-start)
    print(rollup)
    (OUT/'edit.json').write_text(json.dumps(rollup,indent=1)+'\n')

if __name__=='__main__':
    main()
