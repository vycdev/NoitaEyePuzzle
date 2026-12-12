"""Necessary ordered single-letter and joint capacity constraints."""
from itertools import combinations, product
from collections import Counter
import json
from time import monotonic
from bounds import physical, source, OUT

LIMIT = 10_000_000

def domains(s,y,c,cap=3):
    positions = [i for i,t in enumerate(s) if t==c]
    census = Counter(y)
    slack = len(y)-len(s)
    for n in range(1,cap+1):
        for subset in combinations(sorted(census),n):
            if sum(census[g] for g in subset)<len(positions):
                continue
            shift = 0
            for i in positions:
                while shift<=slack and y[i+shift] not in subset:
                    shift+=1
                if shift>slack:
                    break
            else:
                yield subset


def joint(s,y,letters,pools):
    nodes = 0
    def visit(assign,used):
        nonlocal nodes
        nodes+=1
        if nodes>LIMIT:
            raise TimeoutError
        if len(assign)==len(letters):
            return True
        c = letters[len(assign)]
        for subset in pools[c]:
            if used.intersection(subset):
                continue
            a = dict(assign)
            a[c] = subset
            gap = 0
            for i,t in enumerate(s):
                if t in a:
                    while i+gap<len(y) and y[i+gap] not in a[t]:
                        gap+=1
                    if gap>len(y)-len(s):
                        break
            else:
                if visit(a,used.union(subset)):
                    return True
        return False
    try:
        return visit({},set()),nodes
    except TimeoutError:
        return None,nodes


def backward(s,y,letters,cap=3):
    """Enumerate used sites from right to left, without subset enumeration."""
    indices = [i for i in reversed(range(len(s))) if s[i] in letters]
    nodes = 0
    def visit(j,slack,seen):
        nonlocal nodes
        nodes+=1
        if nodes>LIMIT:
            raise TimeoutError
        if j==len(indices):
            return True
        i = indices[j]
        c = s[i]
        for d in range(slack,-1,-1):
            g = y[i+d]
            if g in seen:
                if seen[g]==c and visit(j+1,d,seen):
                    return True
            elif list(seen.values()).count(c)<cap:
                seen[g] = c
                if visit(j+1,d,seen):
                    return True
                del seen[g]
        return False
    try:
        return visit(0,len(y)-len(s),{}),nodes
    except TimeoutError:
        return None,nodes


def tiny():
    n = 0
    for s in product('AB',repeat=4):
        for y in product(range(2),repeat=6):
            order = sorted(set(s))
            pools = {c:list(domains(s,y,c,1)) for c in order}
            possible = any(all((s[i]==s[j])==(y[idx[i]]==y[idx[j]])
                               for i in range(4) for j in range(i)) for idx in combinations(range(6),4))
            assert possible==joint(s,y,order,pools)[0]==backward(s,y,order,1)[0]
            n+=1
    return n


def main():
    start = monotonic()
    report = dict(tiny=tiny(),cases={})
    _,s = source()
    order = sorted(set(s),key=lambda c:(-s.count(c),c))
    report['order'] = ''.join(order)
    for cap in (1,2,3):
        y = []
        for i,c in enumerate(s):
            if i%7==3:
                y.append(99)
            y.append(3*(ord(c)-65)+i%cap)
        for t in order:
            assert next(domains(s,y,t,cap),None)
        assert backward(s,y,order,cap)[0]
    for k,p in physical()[0].items():
        for label,y in [('forward',p),('backward',p[::-1])]:
            # For <=3 occurrences each can always be given a separate glyph
            # in the single-letter projection, so defer these pools until needed.
            pools = {c:list(domains(s,y,c)) for c in order if s.count(c)>3}
            failed = [c for c in order if c in pools and not pools[c]]
            record = dict(sizes={c:len(a) for c,a in pools.items()},steps=[])
            if failed:
                group = failed[0]
                a,n = False,0
            else:
                for r in range(2,len(order)+1):
                    group = ''.join(order[:r])
                    if group[-1] not in pools:
                        pools[group[-1]]=list(domains(s,y,group[-1]))
                    a,n = joint(s,y,group,pools)
                    record['steps'].append([group,a,n])
                    if not a:
                        break
            b,m = backward(s,y,group)
            assert a==b or None in (a,b)
            record.update(group=group,primary=a,check=b,nodes=m)
            print(k,label,failed,group,a,b,m,flush=True)
            report['cases'][k+' '+label] = record
    report['seconds'] = monotonic()-start
    print(report['seconds'])
    (OUT/'subsequence.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    main()
