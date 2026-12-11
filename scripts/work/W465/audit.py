"""Audit controls and carrier addresses."""
from collections import Counter
import json
from itertools import combinations
from check_padding import feasible
from replay import edges,physical,NAMES
from power import plant,spaced
from screen import DATA,OUT,MENU,Q,source,menus,evaluate,check


def harder():
    counts = Counter()
    for setting in MENU:
        q,sp,a,d = setting
        b = plant(setting)
        s = source(Q[q],sp,d)
        for k,other in (("E2","E5"),("E5","E2")):
            x = b[k]
            unused = min(set(range(83))-set(x))
            def reject(y,pos):
                assert y[0]==66
                row = evaluate(dict(b,**{k:y}),setting)
                assert not row["score"] and row[k+"_first_miss"]==pos and row[other+"_hits"]==len(s)
            for i in range(1,len(s)):
                reject(x[:a+i]+[unused]+x[a+i:],i)
                counts["insertions"] += 1
            for u,v in combinations(sorted(set(x[a:a+len(s)])-{x[a]}),2):
                y = [{u:v,v:u}.get(t,t) for t in x]
                assert check(s,y[a:])[0] is not None
                reject(y,min(x.index(u),x.index(v))-a)
                counts["renamings"] += 1
    return dict(counts)


def power_check():
    data = json.loads((OUT/"power.json").read_text())
    def patterns(qs):
        out = {}
        for i,(q,sp,a,d) in enumerate(MENU):
            text = qs[q] if sp else qs[q].replace(" ","")
            types = [("#"+text)[j:j+2] for j in range(len(text))] if d else text
            out.setdefault((a,len(text),frozenset(edges(types))),[]).append(i)
        return out
    banks = {k:[patterns(qs) for qs in m] for k,m in (("printed",menus()),("slots",spaced()))}
    totals = Counter()
    for i,setting in enumerate(MENU):
        b = plant(setting)
        r = data["plants"][i]
        keys = set()
        for a in range(2):
            for n in (20,21,22,24,25):
                x,y,u,v = [b[k][a:a+n] for k in NAMES]
                if x==y and u==v and edges(x)==edges(u):
                    keys.add((a,n,frozenset(edges(x))))
        p = patterns(Q)
        assert sorted(j for k in keys for j in p.get(k,[]))==r["passing"]
        for key,bank in banks.items():
            hist = Counter(str(2*max((k[1] for k in keys if k in pat),default=0)) for pat in bank)
            assert dict(hist)==r["nulls"][key]["hist"]
        a = setting[2]
        x,y = r["wins"][a],r["wins"][1-a]
        totals["right" if x>y else "wrong" if x<y else "tie"] += 1
        totals["unique"] += int(len(r["best"])==1)
        for k in banks:
            if r["nulls"][k]["p"]<=.05:
                assert r["best"]==[i] and x>y
                totals[k] += 1
    return dict(totals)


def carriers():
    b = physical()
    m = json.loads((DATA/"messages.json").read_text())["messages"]
    def address(k,i):
        t = m["east"+k[1]]["trigrams"][i+1]
        rows = m["east"+k[1]]["rows"]
        digits = [rows[r][c] for r,c in t["coordinates"]]
        assert digits==t["digits"] and sum(v*5**(2-j) for j,v in enumerate(digits))==b[k][i]
        return [i,t["coordinates"],digits,b[k][i]]
    report = json.loads((OUT/"padding.json").read_text())
    addresses = {"conflict":{k:[address(k,i) for i in (5,9)] for k in NAMES}}
    for j,r in enumerate(report["rows"]):
        if r["cost"]==report["best"]:
            a = MENU[j][2]
            addresses[str(j)] = {k:[address(k,a+pos[h%2]) for pos in r["paths"][h//2]["path"]]
                                 for h,k in enumerate(NAMES)}
    for row in json.loads((OUT/"schedule.json").read_text())["fixed"]:
        for j,paths in row["hits"]:
            q,sp,a,d = MENU[j]
            s = source(Q[q],sp,d)
            for h,p in enumerate(paths):
                k,l = NAMES[2*h:2*h+2]
                z = [v for i,v in enumerate(b[k]) if a<=i<len(b[l]) and v==b[l][i]]
                assert feasible(s,z,z)==bool(p)
                if p:
                    assert p[0]==a and sorted(set(p))==p
                    assert [b[k][i] for i in p]==[b[l][i] for i in p]
                    assert edges([b[k][i] for i in p])==edges(s)
    return addresses


if __name__=="__main__":
    counts = harder()
    stats = power_check()
    print(counts,stats)
    (OUT/"audit.json").write_text(json.dumps(dict(counts=counts,power=stats,carriers=carriers()))+"\n")
