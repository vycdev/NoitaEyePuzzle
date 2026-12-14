"""Arbitrary two successor functions. No inverse restrictions."""
from excess import *

def allows(rows,u,tape,delay,explicit=False):
    for start in u:
        rules=[[],[]]
        allowed=True
        for seq in rows:
            x=start
            prior=None
            for y,b in zip(seq,tape):
                if y not in u:continue
                if delay and prior is None:
                    if y!=start:allowed=False;break
                else:rules[prior if delay else b].append((u.index(x),y))
                x=y
                prior=b
            if not allowed:break
        if not allowed:continue
        ok=all(len(set(row))==len(dict(row)) for row in rules)
        if explicit:
            assert ok==all(any(all(f[x]==y for x,y in row) for f in itertools.product(u,repeat=len(u))) for row in rules)
        if ok:return True
    return False

def full(rng,delay):
    for alphabet,text in ctl.books():
        a=len(alphabet)
        for i in range(12):
            order=rng.sample(range(82),82)
            book=[order[j::a] for j in range(a)]
            if i%2:book=[order[:83-a]]+[[x] for x in order[83-a:]]
            init=[rng.choice(g) for g in book]
            tab=[[{v:rng.choice(g) for v in g} for b in range(2)] for g in book]
            assert any(len(set(t.values()))<len(t) for pair in tab for t in pair)
            tape=[rng.randrange(2) for _ in range(136)]
            rows=[]
            for n in c.LENS:
                off=rng.randrange(len(text)-n)
                cur=init[:];row=[]
                for b,x in zip(tape,text[off:off+n]):
                    j=alphabet.index(x)
                    y=cur[j]
                    cur[j]=tab[j][b][cur[j]]
                    row.append(y if delay else cur[j])
                rows.append(row)
            yield task(82,rows,1,[(u,z,tape) for u,z in zip(book,init)])

def controls(prog):
    rng=Random(747)
    tiny=[]
    stats=Counter()
    for j in range(100):
        n=4 if j<40 else 6
        rows=[[rng.randrange(n) for _ in range(j%6)] for i in range(1+j%4)]
        tiny.append((rows,n,task(n,rows,n)))
    delay=prog=='after'
    for (rows,n,spec),v in zip(tiny,stream([s for r,n,s in tiny],prog)):
        row,active=decode(v)
        cases=set()
        actual=0
        for tape in itertools.product(range(2),repeat=len(rows[0])):
            keep={0}
            for m in range(2,n+1):
                for u in itertools.combinations(range(n),m):
                    if allows(rows,u,tape,delay,n==4):
                        cases.add(mask(u))
                        if m>=3:actual=max(actual,m-2);keep.add(mask(u))
            if any(not x&y and x and y for x,y in itertools.combinations(keep,2)):actual=max(actual,2)
        assert sorted(cases)==sorted(row[7:]) and best(active,CAP)[0]==actual
        stats['tiny']+=1
        stats['legal']+=len(cases)
        stats['positive']+=actual>0
    tasks=list(full(rng,delay))
    assert all(v[0]=='0' for v in stream(tasks,prog))
    stats['books']=len(tasks)
    return stats

def run():
    t=time.monotonic()
    out=dict(controls={p:controls(p) for p in ['before','after']},cells={})
    out['ctl_s']=time.monotonic()-t
    print(out,flush=True)
    for prog in ['before','after']:
        for k,rows in inputs().items():
            v=stream([task(82,rows,56)],prog)[0]
            if v[0]=='CAP':rec=dict(cap=True,nodes=int(v[1]),us=int(v[2]))
            else:
                row,active=decode(v)
                nodes,prunes,leaves,starts,cases,vol,us,*pools=row
                assert vol==sum(math.comb(82,m) for m in range(2,57))
                assert all(bits(u)>2 for u,q in active)
                x=best(active,CAP-nodes)
                variants=[(u,()) for u in pools if bits(u)>2]
                y=best(variants,min(50000,CAP-nodes-x[1])) if len(variants)<=35 else None
                rec=dict(cap=False,nodes=nodes,prunes=prunes,leaves=leaves,starts=starts,
                         cases=cases,volume=vol,us=us,legal=Counter(map(bits,pools)),options=len(active),
                         shared=x,private=y)
            print(k,prog,rec.get('legal'),rec.get('shared'),rec['nodes'],flush=True)
            out['cells'][prog+'_'+k]=rec
            out['seconds']=time.monotonic()-t
            save('functions',out)
if __name__=='__main__':run()
