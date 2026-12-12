"""Small stand-alone reader certificate checker. Needs only the CSV and receipts."""
from collections import deque
import csv
import json
from pathlib import Path

OUT = Path('results/work/W539')


def saved(name):
    return json.loads((OUT/(name+'.json')).read_text())


def intervals(packet,words,fold):
    result = {}
    labels = set().union(*packet)
    assert len(labels)==83
    assert len(packet)==len(words)==9
    for p,(row,w) in enumerate(zip(packet,words)):
        # Sorting by signed last timestamp gives the entire known order,
        # with one tied block of zeroes for all unseen labels.
        stamp = dict.fromkeys(labels,0)
        for t,g in enumerate(row):
            a = stamp[g]
            ordered = sorted(stamp.values())
            l = ordered.index(a)
            h = l+ordered.count(a)-1
            if fold:
                sites = {min(i,82-i) for i in range(l,h+1)}
                l,h = min(sites),max(sites)
                assert len(sites)==h-l+1
            result[p,t] = [l,h,p,t,abs(a)-1]
            stamp[g] = (t+1)*(-1 if w[t%len(w)]=='F' else 1)
    return result


def check(packet,words,fold,cert,only_returns=False):
    domain = intervals(packet,words,fold)
    if only_returns:
        domain = {k:v for k,v in domain.items() if v[-1]>=0}
    forced = {l for l,h,p,t,a in domain.values() if a>=0}
    points = set(cert['points'])
    assert len(forced)==cert['returns'] and forced<=points
    assert len(points)==len(cert['witnesses'])==cert['complete']
    assert all(any(l<=s<=h for s in points) for l,h,*_ in domain.values())
    covered = set()
    for item in cert['witnesses']:
        l,h,p,t,a = item
        assert item==domain[p,t] and covered.isdisjoint(range(l,h+1))
        covered.update(range(l,h+1))


def odd_cycle(packet,w):
    # Return a short contradiction in XOR equations, indexed by panel and clock.
    edges = {}
    for (p,t),(r,_,_,_,a) in intervals(packet,[w]*9,False).items():
        if a<0 or r==41:
            continue
        d = min(r,82-r)
        for i,j in [(d,t+42),(t+42,d)]:
            edges.setdefault(i,[]).append((j,int(r>41),[p,t,r]))
    best = None
    for root in edges:
        paths = {(root,0):[]}
        queue = deque([(root,0)])
        while queue:
            node,value = queue.popleft()
            path = paths[node,value]
            if best and len(path)>=len(best):
                break
            if node==root and value==1:
                best = path
                break
            for other,bit,witness in edges[node]:
                child = other,value^bit
                if child not in paths:
                    paths[child] = path+[witness]
                    queue.append(child)
    assert best and sum(r>41 for p,t,r in best)%2==1
    for values in ([t for p,t,r in best],[min(r,82-r) for p,t,r in best]):
        assert all(values.count(v)%2==0 for v in set(values))
    return best


def audit_burst(arm):
    # A binary word modulo reflection is a composition into run lengths.
    # Count either only parts of sizes 1 and 2, or one part of size 3..5
    # at a permitted start and arbitrary 1/2 parts to its left and right.
    plain = [1,1]
    for _ in range(136):
        plain.append(plain[-1]+plain[-2])
    d = saved(f'burst{arm}{arm}')
    lo,hi = d['range']
    assert d['counts'] and d['counts']==saved(f'burst{arm}{1-arm}')['counts']
    for l,r,live,cut,total in d['counts']:
        n = r-l+1
        exact = plain[n]
        for size in (3,4,5):
            for start in range(max(l,lo),min(r-size+1,hi-size+3)+1):
                exact += plain[start-l]*plain[r+1-start-size]
        assert total==exact
    assert d['stop'] and d['counts'][d['stop']-1][2]==0
    print('one-error arm',arm,'verified through',d['stop'])


def main():
    names = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    rows = {name:[] for name in names}
    with open('data/derived/trigrams.csv') as f:
        for record in csv.DictReader(f):
            i = int(record['index'])
            if i:
                row = rows[record['message']]
                assert len(row)+1==i
                row.append(int(record['digits_base5'],5))
    packet = [rows[name] for name in names]
    assert sum(map(len,packet))==1027 and all(row[0]==66 for row in packet)
    count = 0
    for fold in (False,True):
        table = saved('fold')['certificates'] if fold else saved('screen')['data']
        assert len(table)==14
        for w,cert in table.items():
            check(packet,[w]*9,fold,cert)
            count += 1
        for menu in saved('private_folded' if fold else 'private')['data']:
            for key in ('returns','complete'):
                entry = menu[key]
                assert all(w in menu['words'] for w in entry['words'])
                assert entry['certificate']['complete']==entry['best']
                check(packet,entry['words'],fold,entry['certificate'],key=='returns')
                count += 1
    print(count,'saved lower and upper witnesses verified')
    cycles = {w:odd_cycle(packet,w) for w,d,j in saved('clock')['records'] if d==30}
    assert len(cycles)==13
    print('odd parity cycles',cycles)
    first = saved('runs0')
    second = saved('runs1')
    assert first['counts'] and first['counts']==second['counts']
    assert first['stop']==second['stop']
    print('run-limit trees agree, first empty depth',first['stop'])
    after = saved('suffix_runs0')
    assert after['counts']==saved('suffix_runs1')['counts'] and after['stop']==66
    for arm in [0,1]:
        audit_burst(arm)


if __name__=='__main__':
    main()
