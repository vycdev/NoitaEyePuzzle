"""Generate flanks directly, score a frozen likelihood rule."""
from screen525 import *
import audit,re
from collections import defaultdict
from bisect import bisect_right
from itertools import accumulate

def corpus():
    dev,test=audit.separate('FI')
    words=list(s.top(dev))
    pairs=list(s.top(w[j] for w in dev for j in audit.marked(w,'FI')))
    streams={}
    for arm in s.ARMS:
        v=[audit.reconstruct(w,arm,'FI',words,pairs) for w in test]
        offsets=[0]+list(accumulate(map(len,v[:-max(s.L)])))
        seq=''.join('S' if c.isdigit() else 'V' if c in 'AEIOUYÄÖ' else 'C' for c in ''.join(v))
        streams[arm]=(seq,offsets)
    return streams

def event(row,mask):
    out=[]
    for a,b in mask:
        for match in re.finditer('S+',row[a:b]):
            i=a+match.start()
            j=a+match.end()
            out.append((a,b,j-i,row[i-1] if i>a else '_',row[j] if j<b else '_'))
    return tuple(out)

def sample(arm,data,streams,N):
    r=rng('FI-mc'+arm,0)
    upper=10**8
    lower=-upper
    batch=[]
    rule=json.loads((OUT/'oracle.json').read_text())['AV'][arm]['lower']
    threshold=rule['threshold']
    def call(x):
        return x<threshold or (x==threshold and r.random()<rule['fraction'])
    for n,mask,info in zip(s.L,s.MASK,data):
        law={(t,tuple(map(tuple,k))):v if v!=None else lower for t,k,v in info[arm]}
        table={}
        for label in ('W',arm):
            seq,offsets=streams[label]
            grouped=defaultdict(list)
            for i,j in enumerate(offsets):
                if label=='R':
                    seqw,p=streams['W']
                    t=seqw[p[i]:p[i]+n].count('S')
                    grouped[t].append(seq[j:j+n])
                else:
                    v=seq[j:j+n]
                    t=v.count('S')
                    grouped[t].append(law.get((t,event(v,mask)),upper))
            table[label]=grouped
        ks=sorted(set(table['W'])&set(table[arm]))
        weights=list(accumulate(min(len(table['W'][t]),len(table[arm][t])) for t in ks))
        assert not any(upper in table['W'][t] for t in ks)
        batch.append((n,mask,table['W'],table[arm],ks,weights,law))
    yes=no=0
    for _ in range(N):
        a=b=0
        for n,mask,w,d,ks,weights,law in batch:
            t=ks[bisect_right(weights,r.randrange(weights[-1]))]
            a+=r.choice(w[t])
            y=r.choice(d[t])
            if arm=='R':
                v=list(y)
                for j in r.sample(range(n),t):v[j]='S'
                y=law.get((t,event(''.join(v),mask)),upper)
            assert y!=lower
            b+=y
        yes+=call(a)
        no+=call(b)
    print(arm,yes,no,flush=True)
    assert abs(yes/N-rule['value'])<.007 and no/N<=3/32+.007
    return [yes,no]

if __name__=='__main__':
    t=time.perf_counter()
    streams=corpus()
    data=json.loads(Path('generated/work_W525/bins.json').read_text())
    res={a:sample(a,data,streams,100000) for a in 'RD'}
    res['seconds']=time.perf_counter()-t
    (OUT/'sample.json').write_text(json.dumps(res)+'\n')
