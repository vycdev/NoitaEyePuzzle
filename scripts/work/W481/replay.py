"""Different geometry, reversed indexing, complement of histogram intersection."""
import json, csv, time, math
from pathlib import Path
import screen as sc


def inputs():
    layout = json.loads(Path('results/rowlayout_1824_20261126/LAYOUT.json').read_text())
    with open('data/derived/trigrams.csv') as fp:
        rows = list(csv.DictReader(fp))
    atlas = json.loads(sc.A.read_text())['rows']
    X,lines,windows = [],[],[]
    chart = sorted({int(x['digits_base5'],5) for x in rows if int(x['index'])})
    for n in sc.NAMES:
        key = ('east' if n[0]=='E' else 'west')+n[1]
        X.append([chart.index(int(x['digits_base5'],5)) for x in rows
                  if x['message']==key and int(x['index'])])
        lines.append(sorted((a,b) for pair in layout['messages'][key]['pairs']
                         for a,b in [pair['body_interval']] if a>23 and b-a>7))
        windows.append(sorted({tuple(r['coordinates'][j]) for r in atlas for j in (0,1)
                        if r['bodies'][j]==n and r['coordinates'][j][0]>23
                        and r['coordinates'][j][1]-r['coordinates'][j][0]>=8}))
    return X,[lines,windows],chart


def reverse(X,groups):
    table = []
    sizes = [0]*3
    for i,body in enumerate(X):
        x = body[::-1]
        y = sum(X[:i]+X[i+1:],[])
        n,m = len(x),len(y)
        loops = n-24
        c = [x.count(v) for v in range(83)]
        d = [y.count(v) for v in range(83)]
        cost = [-math.log((k+1)/(m+83)) for k in d]
        inds = [set(),set(),set()]
        for a,b in groups[i]:
            low,high = n-b,n-a
            inds[0].add(high-1)
            inds[1].add(low)
            mid = (low+high+1)//2
            inds[2].update((mid-1,mid))
        for j,g in enumerate(inds):
            sizes[j] += len(g)
        def distance(g):
            cc = c.copy()
            for v in g:
                cc[v] -= 1
            L = n-len(g)
            return 1-sum(min(a*m,b*L) for a,b in zip(cc,d))/(L*m)
        base = distance([])
        phases = []
        for s in range(loops):
            h,t,mid = [[x[(j-s)%loops] for j in g] for g in inds]
            phases.append([sum(cost[v] for v in z) for z in (h,t,mid)]+
                          [base,distance(h),distance(t)])
        table.append(phases)
    return table,sizes


def check(X,sets,S,result):
    trials = []
    for name,g in zip(sc.F,sets):
        target = result[name]
        T,k = reverse(X,g)
        assert k==target['counts']
        def stat(s):
            cols = list(zip(*(T[i][j] for i,j in enumerate(s))))
            h,t,m,b,u,v = [math.fsum(c)/n for c,n in zip(cols,k+[9]*3)]
            return [t-h,u-v,t-m,h-m,b-v,b-u,h,t,m,b,u,v]
        z = stat(S[0])
        assert max(abs(a-b) for a,b in zip(z,target['stat'])) < 1e-12
        if 'panels' in target:
            for t,p in zip(T,target['panels']):
                assert all(abs(a-b)<1e-12 for a,b in zip(t[0],p))
        stats = list(map(stat,S))
        for j in range(2):
            h = len(S)-sum(s[j]<z[j]-1e-12 for s in stats)
            assert h==target['hits'][j]
            trials.append((h/len(S),name,j))
    adj = {n:[] for n in sc.F}
    for p,n,j in trials:
        q = min(1,max(u*sum(w>=u for w,_,_ in trials) for u,_,_ in trials if u<=p))
        assert q==result[n]['holm'][j]
        adj[n].append(q)
    for n in sc.F:
        z = result[n]['stat']
        assert result[n]['call']==(max(adj[n])<=.05 and z[0]>0 and z[1]>0 and z[2]>0 and z[4]>0)


def main():
    start = time.perf_counter()
    d = json.loads((sc.OUT/'screen.json').read_text())
    X,sets,chart = inputs()
    assert chart==d['chart'] and [X,sets,chart]==list(sc.load())
    check(X,sets,sc.shifts(X,sc.rng('eye')),d['eye'])
    assert len(d['controls'])==96
    for i,(f,k,tag,Z,sites,S) in enumerate(sc.packets(X,sets)):
        rec = d['controls'][i]
        assert (f,k,tag)==(rec['family'],rec['k'],rec['tag'])
        assert sites==list(map(tuple,rec['sites']))
        assert all(a!=b for x in Z for a,b in zip(x,x[1:]))
        check(Z,sets,S,rec['result'])
    assert i==95
    print('97 packets OK',time.perf_counter()-start)

if __name__=='__main__':
    main()
