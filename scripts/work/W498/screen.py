"""Run from repository root with python3 -B scripts/work/W498/screen.py."""
import csv
import hashlib
import itertools
import json
import random
import time
from collections import Counter
from pathlib import Path

OUT = Path('results/work/W498')
NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
LATE = dict(E4=67,W4=70,E5=68)
DIR = 'URDL'
IDS = {5:'U',10:'R',15:'D',20:'L'}
ORDERS = [''.join(o) for o in itertools.permutations(DIR)]
FACT, IDEA = 'ULDR','URDL'
ENDS = ('intro','return','stream')


def read():
    data = json.loads(Path('data/derived/messages.json').read_text())
    assert data['orientation_labels'] == ['center','up','right','down','left']
    result = {}
    with open('data/derived/trigrams.csv') as f:
        rows = csv.DictReader(f)
        for name in NAMES:
            key = {'E':'east','W':'west'}[name[0]] + name[1]
            m = data['messages'][key]
            values, used = [], set()
            for r in range(0,len(m['rows']),2):
                top,bot = m['rows'][r:r+2]
                for i in range((len(top)+len(bot))//3):
                    a,b = (r,r+1) if i%2==0 else (r+1,r)
                    x = 3*(i//2)+2*(i%2)
                    coords = [[a,x],[a,3*(i//2)+1],[b,x]]
                    used.update(map(tuple,coords))
                    digs = [m['rows'][y][x] for y,x in coords]
                    ds = ''.join(map(str,digs))
                    v = int(ds,5)
                    tri = dict(index=len(values),row_pair=r//2,type=('up','down')[i%2],
                               coordinates=coords,digits=digs,value=v)
                    assert tri == m['trigrams'][len(values)]
                    assert list(next(rows).values()) == [key,str(len(values)),str(r//2),tri['type'],ds,str(v)]
                    assert IDS.get(v) == (DIR[digs[1]-1] if digs[0]==digs[2]==0 and digs[1] else None)
                    values.append(v)
            assert len(used)==sum(map(len,m['rows']))==3*len(values)
            assert values==m['values'] and values[1]==66
            assert all(x!=y for x,y in zip(values,values[1:]))
            result[name] = values[1:]
        assert next(rows,None) is None
    assert sorted(set().union(*result.values()))==list(range(83))
    assert sum(map(len,result.values()))==1027
    return result


def signature(xs):
    table = {}
    return [table.setdefault(x,len(table)) for x in xs], table


def samples(packet):
    late = {k:packet[k][a:] for k,a in LATE.items()}
    for cut in (0,24):
        frame = {k:v[cut:] for k,v in packet.items()}
        for mode in ('literal','local','project'):
            group = {}
            for k,v in frame.items():
                if mode=='project' and k not in late:
                    continue
                labels = ({n:n for n in IDS} if mode=='literal' else
                          signature(late[k] if mode=='project' else v)[1])
                group[k] = (cut,v,labels)
            yield mode+str(cut),group
    yield 'late',{k:(LATE[k],v,signature(v)[1]) for k,v in late.items()}


def events(start,xs,labels):
    return [(i,IDS[labels[x]]) for i,x in enumerate(xs,start) if labels.get(x) in IDS]


def evaluate(ev):
    counts = Counter()
    intro,ret,stream = [],[],[]
    for i,d in ev:
        counts[d] += 1
        stream.append(d)
        if counts[d]==1:
            intro.append(d)
        if counts[d]==2:
            ret.append(d)
    return tuple(map(''.join,(intro,ret,stream)))


def perfect(s):
    if len(s)<4 or len(set(s[:4]))<4 or s[4:]!=s[:-4]:
        return None
    return s[:4]


def compatible(s,o,weak=False):
    if len(set(s))==4:
        return perfect(s)==o
    return o.startswith(s) and (weak or (len(s)==3 and o[3]=='R'))


def violations(s,o):
    return sum(o[(o.index(a)+1)%4]!=b for a,b in zip(s,s[1:]))


def controls():
    for o in ORDERS:
        for i,j in itertools.combinations(range(4),2):
            for block in (0,1):
                s = list(o*3)
                assert evaluate(list(enumerate(s)))==(o,o,o*3)
                u,v = i+4*block,j+4*block
                s[u],s[v] = s[v],s[u]
                z = evaluate(list(enumerate(s)))
                assert perfect(z[block])!=o and perfect(z[1-block])==o and perfect(z[2]) is None
                assert not compatible(z[block],o) and violations(z[2],o)>0
                assert compatible(o[:3],o)==(o[-1]=='R')
                # A local introduction cannot be permuted. Allocate all 21 IDs,
                # then choose the four second visits in arbitrary order.
                xs = list(range(21))+[5*(1+DIR.index(d)) for d in o]
                assert evaluate(events(0,xs,signature(xs)[1]))[:2]==(IDEA,o)
    print('24 cycles, 288 swaps pass')


def score(packet,details=None):
    scores = {}
    for sample,group in samples(packet):
        seq = []
        for k,args in group.items():
            ev = events(*args)
            row = evaluate(ev)
            seq.append(row)
            if details is not None:
                details.setdefault(sample,{})[k] = dict(
                    labels={IDS[i]:x for x,i in args[2].items() if i in IDS},
                    clocks={d:[i for i,t in ev if t==d] for d in DIR},
                    seq=row,wrong=[violations(row[2],o) for o in (FACT,IDEA)])
        for end,ss in zip(ENDS,zip(*seq)):
            cnt = Counter(map(perfect,ss))
            full = [cnt[o] for o in ORDERS]
            key = sample+'/'+end
            scores[key] = [cnt[FACT],cnt[IDEA],max(full)]
            if details is not None:
                details[key] = dict(counts=full,complete=sum(len(set(s))==4 for s in ss),
                    compatible=[sum(compatible(s,o) for s in ss) for o in ORDERS],
                    prefix=[sum(compatible(s,o,True) for s in ss) for o in ORDERS],
                    violations=[sum(violations(s,o) for s in ss) for o in ORDERS])
    return scores


def rng(arm,i):
    seed = hashlib.sha256(f'W498|{arm}|{i}'.encode()).digest()
    return random.Random(int.from_bytes(seed,'big'))


def shuffle(packet,r,cut=24):
    out = {}
    for k,v in packet.items():
        tail = v[cut:]
        while True:
            r.shuffle(tail)
            if all(a!=b for a,b in zip([v[cut-1]]+tail,tail)):
                break
        out[k] = v[:cut]+tail
        assert Counter(out[k])==Counter(v)
    return out


def holm(p):
    ordered = sorted(p,key=p.get)
    running = 0
    adj = {}
    for i,k in enumerate(ordered):
        running = max(running,(len(p)-i)*p[k])
        adj[k] = min(1,running)
    return adj


def source(packet):
    sig = {k:signature(packet[k][a:])[0] for k,a in LATE.items()}
    assert next(i for i,(a,b) in enumerate(zip(sig['E4'],sig['W4'])) if a!=b)==34
    assert sig['E4'][34]==10 and sig['W4'][34]==27
    assert [packet[k][a+11] for k,a in list(LATE.items())[:2]]==[67,73]
    s = sig['E4'][:35]
    assert [[i for i,v in enumerate(s) if v==c][:2] for c in IDS]==[[5,9],[11,34],[16,29],[22,26]]
    return sig


def main():
    start = time.monotonic()
    controls()
    packet = read()
    details = dict(signature=source(packet),orders=ORDERS)
    obs = score(packet,details)
    hist = {k:[Counter() for _ in range(3)] for k in obs}
    for i in range(999):
        for k,line in score(shuffle(packet,rng('N',i))).items():
            for h,n in zip(hist[k],line):
                h[n]+=1
    p = {}
    for k,line in obs.items():
        for j,(n,h) in enumerate(zip(line,hist[k])):
            p[k+'/'+(FACT,IDEA,'best')[j]]=(1+sum(v for x,v in h.items() if x>=n))/1000
    adj = holm(p)
    for k,line in obs.items():
        print(k,details[k]['complete'],line,max(details[k]['compatible']),max(details[k]['prefix']),
              [v for a,v in p.items() if a.startswith(k+'/')])
    print('minimum adjusted',min(adj.values()),'time',time.monotonic()-start)
    (OUT/'screen.json').write_text(json.dumps(dict(details=details,obs=obs,hist=hist,p=p,holm=adj),indent=1)+'\n')


if __name__=='__main__':
    main()
