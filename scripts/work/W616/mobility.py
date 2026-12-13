from screen import *

def alltrails(seq):
    adj=defaultdict(Counter)
    for a,b in zip(seq,seq[1:]):adj[a][b]+=1
    def visit(path):
        if len(path)==len(seq):
            assert path[-1]==seq[-1]
            yield path
            return
        D=adj[path[-1]]
        for x in D:
            if D[x]:
                D[x]-=1
                yield from visit(path+[x])
                D[x]+=1
    yield from visit(seq[:1])

def forced(seq):
    adj=defaultdict(list)
    for a,b in zip(seq,seq[1:]):adj[a].append(b)
    k=1
    for a,b in zip(seq,seq[1:]):
        if len(set(adj[a]))>1:break
        adj[a].remove(b)
        k+=1
    return k

def main():
    start=time.monotonic()
    p=base.load()
    observed=json.loads((out/'screen.json').read_text())
    sam=[(i,a,b,EulerSampler(v[a:b])) for i,v in enumerate(p) for a,b in base.runs[i]]
    changed=Counter()
    for k in range(999):
        r=rng('Euler',k)
        for i,a,b,s in sam:
            q=s.draw(r)
            changed.update((i,t) for t in range(a,b-2) if q[t-a:t-a+3]!=p[i][t:t+3])
    report=[]
    for i,a,b,s in sam:
        seq=p[i][a:b]
        fixed=set(range(a,a+forced(seq)))|set(range(b-forced(seq[::-1]),b))
        possible={t for t in range(a,b-2) if changed[i,t]}
        unsure={t for t in range(a,b-2) if not {t,t+1,t+2}<=fixed}-possible
        assert all(not {t,t+1,t+2}<=fixed for t in possible)
        mode='forced'
        if len(seq)<70 or unsure:
            mode='exhausted'
            assert len(seq)<90
            count=0
            exact=set()
            for v in alltrails(seq):
                count+=1
                exact.update(t for t in range(a,b-2) if v[t-a:t-a+3]!=p[i][t:t+3])
            assert possible<=exact
            possible=exact
            mode+=f' {count}'
        report.append(dict(panel=names[i],a=a,b=b,mode=mode,possible=sorted(possible)))
    totals=[]
    for i in I:
        V={t for row in report if row['panel']==names[i] for t in row['possible']}
        assert sum(changed[i,t] for t in T[i])==round(999*observed['mobility'][i][2][2])
        for t in T[i]:
            totals.append([i,t,len(set(p[i][t:t+3]))==3,t in V,changed[i,t]])
    for ok in (False,True):
        A=[x for x in totals if not ok or x[2]]
        print(len(A),sum(x[3] for x in A),sum(x[4] for x in A)/999)
    print([(x['panel'],x['mode']) for x in report],time.monotonic()-start)
    save('mobility',dict(rows=totals,runs=report))

if __name__=='__main__':main()
