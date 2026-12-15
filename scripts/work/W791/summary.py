"""Audit the compact count receipts. No new trials, no text scoring."""
from collections import Counter
import csv
import json
from common import RESULT

def read(name):
    return json.loads((RESULT/(name+'.json')).read_text())

def lines(name):
    data=(RESULT/(name+'.txt')).read_text().splitlines()
    return [s.split() for s in data if s.startswith(('eye ','G','H'))]

def run():
    data=list(csv.DictReader((RESULT/'cells.csv').open()))
    assert len(data)==len({(r['packet'],r['frame'],r['reverse'],r['a'],r['b']) for r in data})==17*664
    packets=['G'+str(k) for k in range(8)]+['H'+str(k) for k in range(8)]+['eye']
    lit={x:read('literal_'+x) for x in packets}
    panel=read('panel')
    supp=read('support')
    for prefix in ('G','H','eye'):
        names=[q for q in packets if q.startswith(prefix)]
        rows=[r for r in data if r['packet'] in names]
        assert len(rows)==len(names)*664
        assert all(r['per12_t']==r['full_t'] and 0<=int(r['full_t'])<=int(r['switch12_t'])<12 for r in rows)
        print(prefix,'permanent, switch, switch later',Counter(r['full_t'] for r in rows),
              Counter(r['switch12_t'] for r in rows),sum(r['full_t']!=r['switch12_t'] for r in rows))
        print('splits',*[sum(int(r[a+'_'+b]) for r in rows) for a in ('full','per12','switch12') for b in ('pos','gather')])
        ll=[z for q in names for z in lit[q]['stats']]
        assert all(not lit[q]['readings'] and not any(sum(r['whole']) for r in lit[q]['stats']) for q in names)
        assert all(sum(i*n for i,n in ((int(i),n) for i,n in z['stop'].items()))==z['legal'] for z in ll)
        print('literal tried, complete, legal, first, longest, cpu',*[sum(z[k] for z in ll)
                for k in ('tried','complete','legal','first')],max(z['longest'] for z in ll),sum(lit[q]['cpu'] for q in names))
        counts=sum((Counter(item) for q in names for item in panel['total'][q]),Counter())
        print('panel',counts)
        assert counts['forced']+counts['closed']==5976*len(names)
        for q in names:
            assert len(supp['packets'][q])==4
            for z in supp['packets'][q]:
                assert int(z['open'])==0 and min(map(int,z['bound']))>37 and sum(z['bound'].values())==6889
    for doc in ['free','sparse','joint','local','hit','path','extra','index']:
        rr=lines(doc)
        assert len({tuple(u[:3]) for u in rr})==68
        if doc=='index':
            assert len(rr)==11288
            assert all((u[5]=='2' or u[9]=='2' or u[5]==u[9])for u in rr)
            print(doc,Counter((u[0][0],u[3],u[5] if u[5]=='2' else u[9]) for u in rr))
            continue
        if doc=='local':
            print(doc,Counter((u[0][0],u[5]=='-1') for u in rr if u[5]!='-1' or u[3]=='4'))
            continue
        key=4 if doc in ('joint','path','free') else 3
        print(doc,Counter((u[0][0],u[key-1] if key==4 else '',u[key]) for u in rr),round(sum(float(u[-1]) for u in rr),3))
    # Follow-ups 12 and 13 are a subset of the wide index test.
    indexed={tuple(r[:5]):r for r in lines('index')}
    matched={tuple(r[:5]):r for r in lines('match')}
    exact={tuple(r[:5]):r for r in lines('inject')}
    assert len(indexed)==11288 and indexed.keys()==matched.keys()
    assert exact.keys()=={k for k,v in matched.items() if v[5]=='0'}
    assert all(v[5]!='0' or int(v[6])+1==int(v[7]) for v in exact.values())
    for k,q in exact.items():
        a=indexed[k]
        if q[5]=='1': assert a[5]!='0' or a[9]=='2'
    print('matched',Counter((k[0][0],v[5]) for k,v in matched.items()))
    print('persistent',Counter((k[0][0],k[3],v[5]) for k,v in exact.items()))
    print('inject CPU',sum(float(r[-1]) for r in exact.values()))
    finite=[s.split() for s in (RESULT/'finite.txt').read_text().splitlines()]
    assert all(int(r[2])==sum(map(int,r[3:6])) for r in finite)
    assert sum(int(r[8]) for r in finite)>0
    assert all(u[3]=='0' and int(u[4])+1==int(u[5]) for u in lines('extra') if u[0]=='eye')
    assert all(u[4]=='0' and int(u[5])+1==int(u[6]) for u in lines('joint') if u[0]=='eye')
    print('X4 median and counts by direction and marking')
    z=read('checks')
    for lang in (0,1):
        for rev in (0,1):
            for odd in (0,1):
                cells=[r for r in z['edits'] if r[:3]==[lang,rev,odd]]
                print(lang,rev,odd,[r[5] for r in cells])
                assert len(cells)==4 and all(k==m and c==0 for *_,k,m,h,c in cells)
    print('all checks passed')
if __name__=='__main__':
    run()
