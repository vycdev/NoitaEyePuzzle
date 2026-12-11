"""Find minimal contradictory body sets, and check geometric causes."""
from flex import *
from screen import solve,polynomial


def subset(body):
    ids = [k for k,((i,s),(j,t)) in enumerate(coords) if i in body and j in body]
    used = sorted({p for k in ids for p in coords[k]})
    physical = {p:j for j,p in enumerate(used)}
    labels = {glyph[p] for p in used}
    stats = dict(pairs=len(ids),sites=len(used),labels=len(labels))
    for arm in arms:
        edges = {k:e for k,e in edges_for(glyph,arm).items() if k in ids}
        ok,gs,c = bfs(edges)
        col,bad = solve([(*e,k) for k,e in edges.items()])
        assert ok==bool(not bad)
        sums = 1
        for g in gs:
            n = sum(c[z][1] for z in g)
            sums = sums<<n | sums<<(len(g)-n)
        bal = bool(ok and sums>>41&1)
        assert bal==(ok and 41 in polynomial(col))
        stats[arm] = dict(sat=ok,balanced=bal)
    for arm,clock in [('free',False),('clock',True)]:
        r = analyze(ids,clock=clock)
        rows = occurrence_system(ids,clock=clock)
        basis = project_rows(rows,list(dependencies(rows)),glyph)
        units = possible(basis,labels)
        assert len(units)==r['dim']
        if r['balanced'] is None:
            r['ones'] = random_balance(units,labels)
            assert r['ones'] is not None
            r['balanced'] = True
        if r['balanced']:
            assert len(labels)-42<=len(r['ones'])<=41
            check_fixed(rows,r['ones'])
        else:
            assert census_small(units,labels)==0
        stats[arm] = dict(sat=True,balanced=r['balanced'],dim=r['dim'],largest=max(map(len,r['groups']),default=0))
    for arm in ('swap','parity'):
        eq = [(physical[coords[k][0]],physical[coords[k][1]],1 if arm=='swap' else int(rows_csv[k]['offset'])%2,k) for k in ids]
        col,bad = solve(eq,len(physical))
        if arm=='parity':
            assert not bad
            assert all((used[a][1]^used[b][1])%2==d for a,b,d,k in eq)
        else:
            # Bodies form triangles only where the registrations close physically.
            adj = defaultdict(set)
            for a,b,d,k in eq:
                adj[a].add(b)
                adj[b].add(a)
            triangles = sum(len(adj[a]&adj[b]) for a,b,d,k in eq)//3
            if triangles:
                assert bad
            stats['triangles'] = triangles
            stats['geometry'] = dict(sat=not bad)
    return stats


def main():
    report = {}
    minimal = defaultdict(list)
    for n in range(1,len(all_bodies)+1):
        for body in combinations(all_bodies,n):
            r = subset(body)
            code = ''.join(map(str,body))
            report[code] = r
            for arm in (*arms,'free','clock','geometry'):
                for key in ('sat','balanced'):
                    if r[arm].get(key,True):
                        continue
                    dest = minimal[arm+'_'+key]
                    if not any(set(x)<=set(code) for x in dest):
                        dest.append(code)
    print(dict(minimal))
    for k in ('012','4678','0124678'):
        print(k,report[k])
    (out/'bodies.json').write_text(json.dumps(dict(minimal=minimal,subsets=report),separators=(',',':'))+'\n')


if __name__=='__main__':
    rows_csv = rows
    main()
