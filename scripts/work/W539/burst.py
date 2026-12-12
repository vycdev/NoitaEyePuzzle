"""One mistaken insertion can only create triple starts in a three-clock window."""
from collections import Counter
import os
import subprocess
import sys
from screen import OUT, demands, eyes, it, json, plant, time


def index(state,lo):
    left,right,a,b = state
    return left+2*right+4*(0 if a is None else 1+3*(a-lo)+b-a)


def step(states,l,r,j,lo,hi):
    dest = Counter()
    for (left,right,a,b),n in states.items():
        if j>r:
            dest[left,False,a,b] += n
            if not right:
                dest[left or l==r,True,a,b] += n
            else:
                x = j-2
                if lo<=x<=hi and (a is None or x-a<=2):
                    dest[left,True,x if a is None else a,x] += n
        else:
            dest[False,right,a,b] += n
            if not left:
                dest[True,right or l==r,a,b] += n
            elif lo<=j<=hi and (b is None or b-j<=2):
                dest[True,right,j,j if b is None else b] += n
    return +dest


def run(x,order,lo,hi,k,rev):
    data = [rev,len(order),k,len(x),lo,hi,*order]
    for row in x:
        data.extend([len(row),*row])
    timeout = 2410
    if len(order)>14 and 'W539_STOP' in os.environ:
        now = int(subprocess.check_output(['date','-u','+%s']))
        timeout = min(timeout,int(os.environ['W539_STOP'])-now)
        if timeout<=0:
            return None
    try:
        proc = subprocess.run(['generated/work_W539/burst'],input=' '.join(map(str,data))+'\n',
                              text=True,capture_output=True,check=True,timeout=timeout)
    except subprocess.TimeoutExpired:
        return None
    if proc.stdout.strip()=='TIMEOUT':
        return None
    counts = []
    live = all_states = Counter({(False,False,None,None):1})
    for i,line in enumerate(proc.stdout.splitlines()):
        l,r,n,*cuts = map(int,line.split())
        assert sorted(order[:i+1])==list(range(l,r+1))
        left = Counter()
        for state,v in live.items():
            cut = cuts[index(state,lo)]
            assert 0<=cut<=v
            if v>cut:
                left[state] = v-cut
        assert sum(left.values())==n==sum(live.values())-sum(cuts)
        counts.append([l,r,n,sum(cuts),sum(all_states.values())])
        if i+1<len(order):
            live = step(left,l,r,order[i+1],lo,hi)
            all_states = step(all_states,l,r,order[i+1],lo,hi)
    assert len(counts)==len(order)
    return counts


def controls(rev):
    packet,_ = plant(27,'FFBB',1)
    order = [22,23,21,24,20,19,25,26,18,17,27,28,29,30]
    y = [r[17:32] for r in packet]
    scores = []
    for w in it.product('FB',repeat=14):
        triples = [i+17 for i in range(12) if w[i]==w[i+1]==w[i+2]]
        if triples and (triples[0]<19 or triples[-1]>26 or triples[-1]-triples[0]>2):
            continue
        scores.append(len({a for a,b,i,t,j in demands(y,w) if j>=0}))
    for k in sorted(set(scores)):
        *_,live,cuts,total = run(packet,order,19,26,k,rev)[-1]
        assert total*2==len(scores)
        assert live*2==sum(v<=k for v in scores)
    return len(scores),min(scores),max(scores)


if __name__=='__main__':
    arm,rev = map(int,sys.argv[1:])
    start = time.perf_counter()
    pos = controls(rev)
    print(arm,rev,pos,flush=True)
    lo,hi = [(45,67),(31,46)][arm]
    name = 'suffix_order' if arm else 'order'
    order = json.loads((OUT/(name+'.json')).read_text())['order']
    t = time.perf_counter()
    counts = run(eyes(),order,lo,hi,30,rev)
    elapsed = time.perf_counter()-t
    stop = next((i for i,row in enumerate(counts or [],1) if not row[2]),None)
    print(arm,rev,elapsed,stop,counts[60:stop] if counts else None,flush=True)
    (OUT/f'burst{arm}{rev}.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,
        search=elapsed,controls=pos,range=[lo,hi],stop=stop,counts=counts))+'\n')
