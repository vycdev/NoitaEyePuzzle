"""W508. Run from repository root with python3 -B."""
import csv
import hashlib
import json
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path
from statistics import fmean as avg

sys.path.insert(0, str(Path('scripts').resolve()))
import corpus

OUT = Path('results/work/W508')
A = Path('results/eye_passage_context_atlas_20261029/ATLAS.json')
L = Path('results/rowlayout_1824_20261126/LAYOUT.json')
IDS = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
MODES = ['F','R','FR','RF']
EPS = 1e-12


def rng(arm, case=0):
    return random.Random(int.from_bytes(hashlib.sha256(
        f'W508|{arm}|{case}'.encode()).digest(), 'big'))


def save(name, value):
    (OUT / (name+'.json')).write_text(json.dumps(value, indent=1)+'\n')


def inputs():
    js = corpus.load()
    layout = json.loads(L.read_text())['messages']
    atlas = json.loads(A.read_text())
    assert len(atlas['rows']) == 18
    masks = {k:set() for k in IDS}
    for reg in atlas['rows']:
        for k, span in zip(reg['bodies'],reg['coordinates']):
            masks[k].update(range(*span))
    assert {k:len(v) for k,v in masks.items()} == atlas['overlap']['unique_endpoint_coverage']
    ranks = sorted(set(x for m in js.values() for x in m['values'][1:]))
    assert len(ranks)==83
    data, rows, info = {}, {}, {}
    with open('data/derived/trigrams.csv') as file:
        reader = csv.reader(file)
        next(reader)
        for p,(name,k) in enumerate(zip(corpus.NAMES,IDS)):
            m = js[name]
            cells = corpus.triangles(m['rows'])
            assert cells == m['trigrams']
            assert [c['value'] for c in cells] == m['values']
            assert m['values'][1] == 66
            assert len(cells)-1 == [98,102,117,101,136,123,118,119,113][p]
            for i,c in enumerate(cells):
                assert next(reader)==[name,str(i),str(c['row_pair']),c['type'],
                                      ''.join(map(str,c['digits'])),str(c['value'])]
            info[k]=[]
            for j,pair in enumerate(layout[name]['pairs']):
                a,b = pair['full_interval']
                assert pair['body_interval']==[max(0,a-1),b-1]
                assert list(range(a,b))==[c['index'] for c in cells if c['row_pair']==j]
                w=b-a
                groups=[[],[],[]]
                for i in range(w):
                    h = 3*(2*i+1)//(2*w)
                    rev = w-1-i
                    assert w-1-rev==i and 3*(2*rev+1)//(2*w)==2-h
                    t=a+i-1
                    if t>=24 and t not in masks[k]:
                        groups[h].append((p,t))
                        data[p,t]=ranks.index(cells[t+1]['value'])
                counts=list(map(len,groups))
                info[k].append(counts)
                if min(counts)>=3:
                    rows[p,j]=groups
        assert next(reader,None) is None
    return data, rows, info


def third_order(d,j):
    return (0,1,2) if MODES[d][j%len(MODES[d])]=='F' else (2,1,0)


def plant(data,rows,arm,i,ratio=8,fraction=.5):
    r=rng(arm,i)
    labels=r.sample(range(83),83)
    rare=labels[:21]
    pool=rare+labels[21:]*ratio
    force=set()
    for (p,j),g in rows.items():
        h=r.randrange(3) if 'random' in arm else third_order(i%4,j)[0]
        force.update(r.sample(g[h],math.ceil(len(g[h])*fraction)))
    x={}
    for p,t in sorted(data):
        while True:
            y=r.choice(rare if (p,t) in force else pool)
            if y!=x.get((p,t-1)):
                break
        x[p,t]=y
    assert all(x[a] in rare for a in force)
    return x


def scores(x):
    total=Counter(x.values())
    panels=[Counter(y for (q,t),y in x.items() if q==p) for p in range(9)]
    sizes=[len(x)-sum(c.values()) for c in panels]
    return {(p,t):math.log2((sizes[p]+83)/(1+total[y]-panels[p][y]))
            for (p,t),y in x.items()}


def profiles(rows,s):
    options=[]
    for (p,j),g in rows.items():
        seq=sum(g,[])
        reflected=dict(zip(seq,reversed(seq)))
        options.append([[avg(s[reflected[a] if flip else a] for a in part)
                         for part in g] for flip in range(2)])
    return options


def summarize(rows,values,d):
    panels={}
    for (p,j),v in zip(rows,values):
        panels.setdefault(p,[]).append([v[h] for h in third_order(d,j)])
    panel={IDS[p]:list(map(avg,zip(*vs))) for p,vs in panels.items()}
    parts=[list(map(avg,zip(*(panel[k] for k in keys if k in panel))))
           for keys in (IDS[:5],IDS[5:])]
    return dict(panel=panel,split=parts,delta=[a-c for a,b,c in parts],
                positive=sum(k in IDS[5:] and v[0]>v[2]+EPS for k,v in panel.items()),
                falling=[a>b+EPS and b>c+EPS for a,b,c in parts])


def design(rows):
    counts=Counter(p for p,j in rows)
    np=[sum((p>=5)==b for p in counts) for b in range(2)]
    return [(p>=5,j%2,counts[p]*np[p>=5]) for p,j in rows]


def fast(des,options):
    return [(split,par,[(a-c)/den for a,b,c in pair])
            for (split,par,den),pair in zip(des,options)]


def select(weights,mask):
    v=[0.,0.,0.,0.]
    for split,par,pair in weights:
        v[2*split+par]+=pair[mask&1]
        mask>>=1
    a,b,c,d=v
    train=(a+b,-a-b,a-b,b-a)
    cut=max(train)-EPS
    win=next(i for i,t in enumerate(train) if t>=cut)
    return win,(c+d,-c-d,c-d,d-c)[win]


def test(rows,x,arm,i=0,detail=False):
    opt=profiles(rows,scores(x))
    w=fast(design(rows),opt)
    win,obs=select(w,0)
    menu=[summarize(rows,[z[0] for z in opt],d) for d in range(4)]
    v=menu[win]
    assert abs(obs-v['delta'][1])<EPS
    assert v['delta'][0]>=max(m['delta'][0] for m in menu)-EPS
    r=rng(arm+'-flip',i)
    tail=0
    wins=[0]*4
    for _ in range(1999):
        j,t=select(w,r.getrandbits(len(w)))
        wins[j]+=1
        tail+=t>=obs-EPS
    pv=(tail+1)/2000
    call=all(v['falling']) and v['positive']>=3 and pv<=.05
    result=dict(win=MODES[win],delta=v['delta'],falling=v['falling'],
                positive=v['positive'],tail=tail,p=pv,call=call)
    if detail:
        result.update(menu=dict(zip(MODES,menu)),null_wins=wins,options=opt)
    return result


if __name__=='__main__':
    start=time.perf_counter()
    x,rows,info=inputs()
    print(len(x),list(rows),info)
    for arm in ('positive','random'):
        cases=[test(rows,plant(x,rows,arm,i),arm,i) for i in range(24)]
        save(arm,cases)
        print(arm,sum(v['call'] for v in cases),
              sum(v['call'] and v['win']==MODES[i%4] for i,v in enumerate(cases)))
    print('control seconds',time.perf_counter()-start)
    eye=test(rows,x,'eye',detail=True)
    save('screen',dict(geometry=info,n=len(x),retained=list(rows),eye=eye))
    print({k:v for k,v in eye.items() if k not in ('options','menu')})
    print(eye['menu'][eye['win']])
    print('total seconds',time.perf_counter()-start)
