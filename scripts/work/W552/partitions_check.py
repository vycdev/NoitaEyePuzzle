"""Recompute the aggregate, then test every pooled frequency using integer arithmetic."""
import json
import time
from functools import lru_cache
from test_screen import L, OUT, eye
from rare import by_runs


def inventories(w):
    occupancy = [w.count(x) for x in set(w)]
    amounts = [occupancy.count(k) for k in range(1,max(occupancy)+1)]
    compatible = {w.count(x)*w.count(y)*100+w.count(x)+w.count(y) for x,y in zip(w,w[1:])}
    weight,pairs2,_ = by_runs(w)
    observed = amounts+[-len(w),-weight,-(pairs2//2)]
    # Accumulate counts in one multiplicity at a time.
    menus = [[] for _ in range(6)]
    def walk(k,left,part):
        if k<=len(amounts):
            for i in range(1+min(left,amounts[k-1])):
                walk(k+1,left-i,part+[i])
            return
        d = sum(part)
        f = sum(k*i for k,i in enumerate(part,1))
        item = part+[-f,0,0]
        menus[d].append(item)
        if d==2:
            square_sum = sum(k*k*i for k,i in enumerate(part,1))
            if 50*(f*f-square_sum)+f in compatible:
                weight = part[0] if not sum(part[2:]) else 0
                menus[1].append(part+[-f,-weight,-int(part[0]==2)])
    walk(1,5,[])
    return observed,menus


def verify(wires,price):
    target = []
    tabs = []
    for w in wires:
        obs,menus = inventories(w)
        x = price[len(target):len(target)+len(obs)]
        target.extend(obs)
        def value(item):
            return sum(a*b for a,b in zip(x,item))
        table = []
        for cap in range(1,6):
            choices = menus[0]+[z for z in menus[1] if cap==1 or sum(z[:-3])<=1]
            for k in range(2,cap+1):
                choices.extend(menus[k])
            best = {}
            for item in choices:
                f = -item[-3]
                best[f] = max(best.get(f,-10**15),value(item))
            table.append(best)
        tabs.append(table)
    assert len(price)==len(target) and min(price)>=0

    @lru_cache(None)
    def suffix(j,remaining,caps):
        if j==9:
            return 0 if remaining==0 else -10**15
        return max(v+suffix(j+1,remaining-f,caps) for f,v in tabs[j][caps[j]].items() if f<=remaining)

    vals = []
    for p in range(1,1028):
        caps = tuple(sum(n*p>3081*r for r in (1,2,3,4)) for n in L)
        if sum(max(tabs[j][b]) for j,b in enumerate(caps))<p:
            vals.append(None)
            continue
        v = suffix(0,p,caps)
        vals.append(None if v< -10**14 else v)
    total = sum(a*b for a,b in zip(price,target))
    upper = max(v for v in vals if v is not None)
    return dict(total=total,upper=upper,target=target,minimum=(total+upper-1)//upper,
                feasible=sum(x is not None for x in vals),values=vals)


def main():
    before = time.perf_counter()
    saved = json.loads((OUT/'partitions.json').read_text())
    out = verify(eye(),saved['coeff'])
    assert out['target']==saved['target']
    print(out['minimum'],out['total'],out['upper'])
    out['seconds'] = time.perf_counter()-before
    (OUT/'partitions_check.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
