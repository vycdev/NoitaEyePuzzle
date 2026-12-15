"""Reproduce solver input commitments without any W756 or solver-side Python imports."""
import csv
import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
OUT=Path('results/work/W790')
IDS=(6,7,12,13,20,21,22,23,38,39,46,47)
NAMES='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
ROUTES=['rows','segments']


def read(file):
    return json.loads((OUT/(file+'.json')).read_text())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def wires():
    by_name={name:{} for name in NAMES}
    with open('data/derived/trigrams.csv',newline='') as f:
        for record in csv.DictReader(f):
            digits=[int(x) for x in record['digits_base5']]
            val=25*digits[0]+5*digits[1]+digits[2]
            assert len(digits)==3 and max(digits)<5 and val==int(record['value'])
            target=by_name[record['message']]
            key=int(record['index'])
            assert key not in target
            target[key]=val
    seq=[[by_name[name][i] for i in range(len(by_name[name]))] for name in NAMES]
    assert sum(map(len,seq))==1036
    return seq


def draw(start,count,n):
    p=2**31-1
    state=start*pow(16807,count,p)%p
    # Compare distances to the two neighbouring integers.
    lo,rem=divmod(state*(n-1),p)
    return lo if rem<p-rem else lo+1


def setup(cid):
    deal=json.loads(Path('results/work/W671/deck.json').read_text())
    skip=9 if cid<20 else (82 if cid<38 else 83)
    B=list(range(83))
    for k in range(1,skip+1):
        m=83-k
        r=draw(234899046,k,m+1)
        if k<=82:
            assert r==deal['j'][k-1]
        B[m],B[r]=B[r],B[m]
    assert B[74:]==deal['c0_by_id']
    if skip>=82:
        assert B==deal['deck']
    start=234899046*pow(16807,skip,2**31-1)%(2**31-1)
    assert start=={9:1465118639,82:278659395,83:1914101305}[skip]
    rows=[]
    for a in range(31):
        # Trace the motion of the columns by recording the sequence of
        # transpositions. The orientation determines which order to follow.
        steps=[(82-k,draw(start,81*a+k,83-k)) for k in range(1,82)]
        if cid not in (12,13,46,47):
            steps.reverse()
        row=[-1]*82
        for x in range(30):
            pos=x if cid in (12,13,20,21) else (82*x)//30
            for i,j in steps:
                if pos==i: pos=j
                elif pos==j: pos=i
            assert row[pos]==-1
            row[pos]=x
        rows.append(row)
    tape=[draw(start,2512+t,30) for t in range(160)]
    return B,rows,tape


def packet(name,B,w):
    if name=='eyes':
        return B,w
    i=name[1:]
    if name[0]=='R':
        p=list(range(83))
        random.Random('790/body/'+i).shuffle(p)
        w=[[v[0]]+[p[a] for a in v[1:]] for v in w]
    else:
        head=B[:74]
        random.Random('790/head/'+i).shuffle(head)
        B=head+B[74:]
    return B,w


def trace(B,w,start):
    out=[]
    for seq in w:
        prev=B[0] if start==1 else seq[2]
        ys=[]
        for symbol in seq[start:]:
            available=list(B)
            available.remove(prev)
            if symbol not in available:
                assert not ys and start==1
                return None
            ys.append(available.index(symbol))
            prev=symbol
        out.append(ys)
    return out


def commitment(D,K,Y):
    s=[f'30 82 1 {len(Y)}']
    for line in D+[[len(K)]+K]+[[len(y)]+y for y in Y]+[[0]]:
        s.append(' '.join(map(str,line)))
    return sha(('\n'.join(s)+'\n').encode())


def check_main(w,configs):
    unique=set()
    report={}
    for group in ('R','H','eyes'):
        pairs=Counter()
        seconds=[0.,0.]
        for name in ([group] if group=='eyes' else [group+str(i) for i in range(8)]):
            a,b=[read(name+'_'+route) for route in ROUTES]
            assert [r['id'] for r in a]==[r['id'] for r in b]==list(IDS)
            for i,rec in enumerate((a,b)):
                left=1800 if group=='eyes' else 30
                for j,v in enumerate(rec):
                    assert abs(v['limit']-left/(12-j))<1e-6
                    left-=v['sec']
                    seconds[i]+=v['sec']
                assert left>=0
            for r,s in zip(a,b):
                cid=r['id']
                B,D,K=configs[cid]
                B,obs=packet(name,B,w)
                Y=trace(B,obs,1+2*(cid%2))
                pairs[r['status']+'/'+s['status']]+=1
                if Y is None:
                    assert r['status']==s['status']=='FORBIDDEN'
                    continue
                key=commitment(D,K,Y)
                assert key==r['sha']==s['sha']
                unique.add(key)
                assert r['n']==s['n']==sum(map(len,Y))
                assert r['layers']==s['layers']==len({bytes(seq[:t]) for seq in Y for t in range(len(seq))})
                if group=='eyes':
                    assert r['status']==s['status']=='NO'
                    assert r['branches']+r['conflicts']==r['nodes']
                    assert s['conflicts']==s['branches']
                else:
                    assert not {'YES','NO'}.issubset({r['status'],s['status']})
        report[group]=dict(status=pairs,seconds=[round(v,6) for v in seconds])
    report['distinct']=len(unique)
    return report


def check_subsets(w,configs,label):
    a,b=[read(label+'_'+route) for route in ROUTES]
    assert len(a)==len(b)==(108 if label=='omit' else 12)
    summary=Counter()
    unknown=[]
    seen=set()
    for r,s in zip(a,b):
        cid=r['id']
        assert r['id']==s['id'] and not {'YES','NO'}.issubset({r['status'],s['status']})
        assert r['tag']==s['tag'] and r['tag'] not in seen
        seen.add(r['tag'])
        B,D,K=configs[cid]
        if label=='omit':
            omit=r['omit']
            assert 0<=omit<9
            assert r['tag']==str(cid)+'_'+'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()[omit]
            obs=w[:omit]+w[omit+1:]
        else:
            end=int(r['tag'].split('_c')[1])
            assert end==int(label[4:]) if label.startswith('fork') else end==64
            assert r['tag']==f'{cid}_c{end}'
            obs=[v[:end+1] for v in w]
        y=trace(B,obs,1+2*(cid%2))
        assert commitment(D,K,y)==r['sha']==s['sha']
        summary[r['status']+'/'+s['status']]+=1
        if not (r['status']==s['status']=='NO'): unknown.append(r['tag'])
    return dict(status=summary,unproved=unknown,
                seconds=[round(sum(x['sec'] for x in rec),6) for rec in (a,b)])


def main():
    for path,sig in read('run_sources').items():
        assert sha((HERE/path).read_bytes())==sig
    w=wires()
    configs={cid:setup(cid) for cid in IDS}
    report=check_main(w,configs)
    report['min_ordinary_support']={i:min(sum(x>=0 for x in col) for col in zip(*D[:-1]))
                                    for i,(B,D,K) in configs.items()}
    for name in sys.argv[1:]:
        report[name]=check_subsets(w,configs,name)
    labels=['eyes','prefix','omit','fork32','fork26','fork25']
    if all(name in report for name in labels):
        totals=[]
        for i,route in enumerate(ROUTES):
            cost=0.
            for j,label in enumerate(labels):
                group=read(label+'_'+route)
                if label=='eyes': cap=1800.
                elif label=='prefix': cap=240.
                elif label=='omit': cap=1790.-cost
                else: cap=(1799.-cost)/(len(labels)-j)
                spent=0.
                for k,r in enumerate(group):
                    share=(cap-spent)/(len(group)-k)
                    if label in ('omit','prefix'): share=min(cap-spent,3*share)
                    if r['status']!='SKIP':
                        assert abs(r['limit']-share)<1e-5
                        assert r['sec']<=share+.001
                    spent+=r['sec']
                assert spent<=cap+.001
                cost+=spent
            assert abs(cost+read('fork_budget_'+route)['left']-1799.)<.001
            totals.append(round(cost,6))
        report['eye_seconds_including_relaxations']=totals
    print(json.dumps(report,indent=2))
    (OUT/'audit.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    main()
