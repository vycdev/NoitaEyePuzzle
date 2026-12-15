"""Read-only receipt audit from the CSV. This checks stored samples only.
Full branch recombination is performed during both proof traversals.
"""
import csv
from collections import Counter
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[3]
RESULTS=ROOT/'results/work/W792'
PANELS=('east1','west1','east2','west2','east3','west3','east4','west4','east5')
KEYS=('NOITA','SAMPO','LUMIKKI','SALAKIELI','KIRJOKANSI','TAIVAANNUPPI',
      'KORTITRIIMUJA','EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE')


def read(stem):
    return json.loads((RESULTS/(stem+'.json')).read_text())


def messages():
    rows={name:[] for name in PANELS}
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for record in csv.DictReader(f):
            row=rows[record['message']]
            assert len(row)==int(record['index'])
            row.append(int(record['digits_base5'],5))
    return list(rows.values())


def rebuild(cell, lines):
    deck,frame,lag,stop,fn=cell.split('-')
    p,state=2147483647,234899046
    cards=list(range(83))
    for k in range(int(stop[1:])):
        state=state*16807%p
        i=82-k
        if k<(9 if deck=='D9' else 82):
            q,r=divmod(state*i,p)
            x=q+int(r>p//2)
            cards[i],cards[x]=cards[x],cards[i]
    offset=1
    if frame=='F2':
        idx=cards.index(5)
        cards[0],cards[idx]=5,cards[0]
        offset=3
    d=[]
    for _ in range(max(map(len,lines))-offset):
        state=state*16807%p
        d.append((4*state+p)//(2*p) if fn=='R' else (3*state)//p)
    events=[]
    for line in lines:
        # Keep the moving tail on a ring, with a pointer to its first element.
        held=cards[0]
        slots=cards[1:]
        head=0
        y=[]
        for t,g in enumerate(line[offset:]):
            idx=slots.index(g)
            y.append((idx-head)%82)
            slots[idx],held=held,g
            head=(idx+1)%82
            if t>=2:
                s,o=y[-3:-1]
                if lag=='j1':
                    s,o=o,s
                events.append((y[-1],s,o,line[offset+t-1],t,d[t]))
    return events


def sample(row, order, ev, kind):
    if not row['closed']:
        return
    path,*terms=row['sample'].split()
    ids=[int(v) for v in terms]
    assert len(set(map(abs,ids)))==len(ids)==row['min_terms']
    assert path[0]=='0' and set(path)<={'0','1'}
    assert row['min_depth']<=len(path)<=row['depth']
    selectors=dict(zip(order,map(int,path)))
    coefficients=Counter()
    for i in ids:
        assert 1<=abs(i)<=len(ev)
        a,s,o,g,t,d=ev[abs(i)-1]
        sign=1 if i>0 else -1
        coefficients['tag',a]+=sign
        coefficients['table',selectors[s],o]-=sign
        coefficients['correction',g]-=sign
        if kind=='signed':
            coefficients['slope',g]+=d*sign
        else:
            coefficients['digit']+=d*sign
        if kind=='word':
            for m in range(1,13):
                coefficients['phase',m,t%m]+=sign
            for key in KEYS:
                coefficients['literal',key]+=ord(key[t%len(key)])*sign
    nonzero={key:v%3 for key,v in coefficients.items() if v%3}
    expected=('slope',row['anchor']) if kind=='signed' else 'digit'
    assert set(nonzero)=={expected}
    return nonzero[expected]


def check(rows, order, ev, kind):
    a,b=rows
    for c in rows:
        sample(c,order,ev,kind)
        if c['status']=='EMPTY':
            assert c['covered'] and not c['leaves'] and c['nodes']==2*c['closed']-1
    if any(c['status']=='TIME' for c in rows):
        return False
    for key in ('status','nodes','closed','leaves','paths','depth','min_depth','covered'):
        assert a[key]==b[key]
    return a['status']=='EMPTY'


def main(extended, words):
    lines=messages()
    packets={c['cell']:rebuild(c['cell'],lines) for c in read('eyes')['cases']}
    assert len(packets)==12
    closed=Counter()
    for c in read('eyes')['cases']:
        ev=packets[c['cell']]
        assert c['events']==len(ev) and sorted(c['order'])==list(range(82))
        assert check([c['explicit'],c['difference']],c['order'],ev,'main')
        closed['main']+=c['explicit']['closed']
    print('main',closed['main'])
    if extended:
        walks={}
        for name in ['signed','full']+(['word'] if words else []):
            z=[read(f'{name}_{b}') for b in (0,1)]
            print(name,'cpu',[round(k['cpu'],3) for k in z])
            paired=[{c['cell']:c for c in k['cases']} for k in z]
            assert paired[0].keys()==paired[1].keys()
            if name!='full':
                assert paired[0].keys()==packets.keys()
            for cell in paired[0]:
                a,b=(d[cell] for d in paired)
                kind='word' if name=='word' else 'signed'
                if name=='word':
                    order=a['order']
                    assert order==b['order']
                else:
                    order=next(c['order'] for c in read('orders')['cases'] if c['cell']==cell)
                    assert a['anchor']==b['anchor']
                assert sorted(order)==list(range(82))
                if name=='full':
                    assert walks[kind,cell]['status']=='UNKNOWN'
                ok=check([a,b],order,packets[cell],kind)
                walks[kind,cell]=a
                if ok:
                    closed[kind]+=a['closed']
                print(cell,kind,a['status'],a['closed'],a['depth'],a.get('anchor'))
        print('checked totals per traversal',closed)
    for path in RESULTS.iterdir():
        assert path.stat().st_size<2**20
    print('receipt bytes',sum(path.stat().st_size for path in RESULTS.iterdir()))


if __name__=='__main__':
    main('extended' in sys.argv,'words' in sys.argv)
