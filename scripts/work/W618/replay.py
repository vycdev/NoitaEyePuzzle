from test import *

def replay():
    t=time.monotonic()
    runs=books()
    chart,qs=base.eyes()
    cache={}
    with (B/'pairs').open('w') as f:
        for q in qs: print(len(q),*q,file=f)
        for l in range(2):
            for a in range(5):
                for run in runs[50*l:50*l+50]:
                    x=tokens(stream(run,a))
                    print(len(x),*(cache.setdefault(z,len(cache)) for z in x),file=f)
    with (B/'pairs').open() as f:
        data=subprocess.check_output([B/'replay'],stdin=f,text=True).splitlines()
    assert len(data)==90
    with (O/'scan.csv').open() as f: rows=list(csv.DictReader(f))[:90]
    for row,line in zip(rows,data):
        r,s,*hist=map(int,line.split())
        k=max(i for i,v in enumerate(hist) if v)
        assert [sum(hist),hist[-1],k,hist[k],r,s]==list(map(int,list(row.values())[4:]))
        l=['EN','FI'].index(row['lang'])
        a=laws.index(row['law'])
        q=qs[base.names.index(row['panel'])]
        run=runs[50*l+r-1]
        x=tokens(stream(run,a))[s:s+len(q)]
        assert first(x)[:k]==first(q)[:k]
        i,j=pairs(x,q)
        assert i==k
        lineid=[(u+1,v) for u,st in enumerate(run) for v in indices(st,a)]
        row.update(hist=hist,source_line_col=lineid[s],conflict=[j,i],
                   repeated='source' if j is not None and x[j]==x[i] else 'wire')
    print(time.monotonic()-t)
    (O/'replay.json').write_text(json.dumps(rows)+'\n')

if __name__=='__main__': replay()
