"""Count-matched sensitivity of the primary decision."""
from collections import Counter
import json,time,subprocess,io
from replay import construct
from signs import OUT,base,menu,wordmap,null,PairIndex,scan


def packet(buf,xs):
    for x in xs:
        print(len(x),*x,file=buf)


def corrupt(y,t,m):
    for c in dict.fromkeys(t[m:]):
        if c not in t[:m]:
            continue
        slots = [j+1 for j in range(m,len(t)) if t[j]==c]
        for v in sorted(set(y[len(t)+1:])-set(y[1:len(t)+1])):
            swap = [j for j in range(len(t)+1,len(y)) if y[j]==v][:len(slots)]
            if len(swap)!=len(slots):
                continue
            z = list(y)
            for i,j in zip(slots,swap):
                z[i],z[j]=z[j],z[i]
            if base.legal(z):
                return tuple(z)
    raise RuntimeError


def main():
    start = time.monotonic()
    xs = base.inputs()
    table = []
    buf = io.StringIO()
    for i in range(1000):
        for _,t,_ in menu(wordmap(i) if i else None):
            print(t,file=buf)
    for key,t,spans in menu():
        m = spans[-1][0]
        for p,x in enumerate(xs):
            y = construct(t,x,True)
            if not y:
                continue
            ys = xs.copy()
            ys[p]=y
            n = len(table)
            loc = [base.names[p],1]
            assert base.legal(y) and Counter(y)==Counter(x)
            idx = PairIndex(ys)
            hits = [[k,u] for k,s,_ in menu() for u in idx.starts(s,len(s))]
            assert [key,loc] in hits
            z = corrupt(y,t,m)
            assert Counter(z)==Counter(x)
            ys[p]=z
            row = scan(ys,key,t,spans)
            assert loc in row['train'] and loc not in row['hits'] and loc in [v[0] for v in row['cross']]
            ys[p]=y
            table.append(dict(id=key,panel=loc[0],bound=len(row['bound']),hits=hits))
            print(n,file=buf)
            packet(buf,ys)
            for i in range(1,1000):
                packet(buf,null(ys,i))
    assert len(table)==38
    print('packets',time.monotonic()-start,flush=True)
    raw = subprocess.check_output(['generated/work_W601/power'],input=buf.getvalue(),text=True)
    for line in raw.splitlines():
        i,h,*scores = map(int,line.split())
        r = table[i]
        assert len(r['hits'])==h and len(scores)==1998
        r['N']=dict(Counter(scores[::2]))
        r['text']=dict(Counter(scores[1::2]))
        r['beats_both']=max(scores)<h
        r['call']=r['beats_both'] and r['bound']>=4
    print(Counter((z['bound'],z['call'],z['beats_both'],len(z['hits'])) for z in table))
    print(sum(z['call'] for z in table),sum(z['beats_both'] for z in table))
    (OUT/'power.json').write_text(json.dumps(table))
    print('total',time.monotonic()-start)


if __name__=='__main__':
    main()
