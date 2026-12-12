"""Audit depth moments by root-to-leaf extension on the reversed original graph."""
from screen import *


def inverse(matrix):
    n = len(matrix)
    a = [r+[int(i==j) for j in range(n)] for i,r in enumerate(matrix)]
    d = 1
    for i in range(n):
        pivot = a[i][i]
        assert pivot>0
        for j in range(n):
            if i==j: continue
            row = [(pivot*v-a[j][i]*w)//d for v,w in zip(a[j],a[i])]
            a[j] = row
        d = pivot
    adj = [r[n:] for r in a]
    for i,row in enumerate(matrix):
        for j,col in enumerate(zip(*adj)):
            assert sum(v*w for v,w in zip(row,col))==d*int(i==j)
    return d,adj


def graph(x):
    verts = sorted(set(x)-{x[-1]})+[x[-1]]
    n = len(verts)-1
    incoming = [Counter() for _ in verts]
    lap = [[0]*n for _ in range(n)]
    for u,v in zip(x,x[1:]):
        i,j = verts.index(u),verts.index(v)
        if i<n:
            incoming[j][i]+=1
            lap[i][i]+=1
            if j<n:
                lap[i][j]-=1
    return n,incoming,lap,verts


def census(x,cap=2000000):
    n,inc,_,_ = graph(x)
    count = 0
    def walk(v,seen):
        nonlocal count
        for u in inc[v]:
            if u not in seen:
                count+=1
                if count>cap:raise OverflowError()
                seen.add(u)
                walk(u,seen)
                seen.remove(u)
    try:walk(n,{n})
    except OverflowError:return None
    return count


def moment(x):
    n,inc,lap,verts = graph(x)
    det,adj = inverse(lap)
    paths = [Counter() for _ in range(n)]
    called = 0
    def extend(v,free,d,a,length,mult):
        nonlocal called
        for u,k in inc[v].items():
            if u not in free:continue
            i = free.index(u)
            # Deleting row and column i, the new determinant is adj[i,i].
            q = a[i][i]
            assert q>0
            paths[u][length+1]+=mult*k*q
            called+=1
            rest = free[:i]+free[i+1:]
            if not any(w in rest for w in inc[u]):continue
            # Integer Schur update for the adjugate of the remaining minor.
            pivot = a[i][:i]+a[i][i+1:]
            sub = []
            for row in a[:i]+a[i+1:]:
                val = row[i]
                sub.append([(q*b-val*c)//d for b,c in zip(row[:i]+row[i+1:],pivot)])
            extend(u,rest,q,sub,length+1,mult*k)
    extend(n,list(range(n)),det,adj,0,1)
    assert all(sum(a.values())==det for a in paths)
    total = sum(v*j for a in paths for j,v in a.items())
    return dict(paths=called,count=det,moment=total,mean=total/det,
                fixed=sum(len(a)==1 for a in paths),
                vertices={verts[i]:[min(a),max(a),sum(j*v for j,v in a.items())] for i,a in enumerate(paths)})


def verify():
    a = json.loads((OUT/'paths.json').read_text())['panels']
    for src in ('small','large'):
        b = json.loads((OUT/(src+'.json')).read_text())['rows']
        for name,row in b.items():
            if name not in a:
                print(name,'UNKNOWN path cap')
                continue
            assert a[name]['moment']==sum(int(i)*v for i,v in row['hist'].items())
            print(name,a[name]['mean'],a[name]['fixed'])


def main():
    start = time.monotonic()
    checks = json.loads((OUT/'controls.json').read_text())['tiny']
    for check in checks:
        x = list(map(int,check['walk']))
        a = moment(x)
        assert a['moment']==sum(int(j)*v for j,v in check['trees'].items())
        assert a['paths']==census(x)
    counts = json.loads((OUT/'minimum.json').read_text())['packet']
    wire = eyes()
    sizes = {k:census(b[24:]) for k,b in zip(BODY_NAMES,wire)}
    print(sizes,flush=True)
    panels = {}
    for k,b in zip(BODY_NAMES,wire):
        if sizes[k] is None:continue
        row = moment(b[24:])
        assert row['count']==counts[k]['trees'] and row['paths']==sizes[k]
        print(k,row['mean'],row['fixed'],time.monotonic()-start,flush=True)
        panels[k]=row
        (OUT/'paths.json').write_text(json.dumps(dict(panels=panels,sizes=sizes,seconds=time.monotonic()-start))+'\n')

if __name__=='__main__':
    if len(sys.argv)>1: verify()
    else: main()
