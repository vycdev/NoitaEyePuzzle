from binary import stream
from run import *

PROG='long' if 'long' in sys.argv else 'arcs' if 'arcs' in sys.argv else 'choice'

def task(n,s,k,kind,rows,lo,hi,queries=()):
    return f'{n} {s} {k} {kind} {len(rows)} {lo} {hi} {len(queries)} '+c.pack(rows)+' '+c.pack(queries)+'\n'

def options(s,k,kind,t,m):
    def draw(i,r):
        return c.ordinal(s*pow(c.G,i,c.P)%c.P,m,r)
    if kind==1:return draw(t+1,0),draw(t+1,1)
    j=2*t+1 if kind==2 else t+1
    return draw(j,k),draw(j+1,k)

def accept(u,rows,s,k,kind):
    for row in rows:
        cur=0
        for t,y in enumerate(row):
            if y not in u:continue
            nxt=u.index(y)
            if (nxt-cur)%len(u) not in options(s,k,kind,t,len(u)):return False
            cur=nxt
    return True

def cases():
    for kind in (1,2,3):
        for d,r,s,k in menu():
            if kind!=1 or k==0:yield kind,d,r,s,k

def controls():
    rng=Random(747)
    tiny=[]
    stat=Counter()
    for i in range(150):
        n=6
        s=rng.randrange(1,c.P)
        k=i%2
        kind=i%3+1
        rows=[[rng.randrange(n) for _ in range(i%13)] for _ in range(i%4+1)]
        group={mask(u) for m in range(2,7) for u in itertools.permutations(range(6),m)
               if accept(u,rows,s,k,kind)}
        tiny.append((task(n,s,k,kind,rows,2,6),group))
    for (spec,group),v in zip(tiny,stream([s for s,g in tiny],PROG)):
        assert v[4]=='0' and sorted(group)==sorted(map(int,v[7:]))
        stat['tiny']+=1
        stat['yes']+=len(group)
        stat['no']+=(1<<6)-7-len(group)
    full=[]
    for alphabet,text in ctl.books():
        a=len(alphabet)
        for i,(kind,deck,rule,s,k) in enumerate(cases()):
            perm=rng.sample(range(82),82)
            m=rng.randint(2,83-a)
            book=[perm[:m]]+[perm[m+b::a-1] for b in range(a-1)]
            rows=[]
            for n in c.LENS:
                off=rng.randrange(len(text)-n)
                curs=[0]*a
                row=[]
                for t,x in enumerate(text[off:off+n]):
                    y=alphabet.index(x)
                    g=book[y]
                    delta=rng.choice(options(s,k,kind,t,len(g)))
                    curs[y]=(curs[y]+delta)%len(g)
                    row.append(g[curs[y]])
                rows.append(row)
            assert all(accept(g,rows,s,k,kind) for g in book)
            full.append(task(82,s,k,kind,rows,2,1,book))
            stat['events']+=sum(map(len,rows))
            stat['paths']+=len(book)
    assert all(t[0]=='0' for t in stream(full,PROG))
    stat['books']=len(full)
    return stat

def run():
    t=time.monotonic()
    out=dict(controls=controls(),cells={})
    out['ctl_s']=time.monotonic()-t
    print(out,flush=True)
    data=inputs()
    done=set()
    for kind,d,r,s,k in cases():
        key=str(kind)+'_'+tag(d,r,s,k)
        if PROG=='long':
            old=json.loads((OUT/'arcs.json').read_text())['cells'].get(key)
            if not old or (not old['cap'] and kind in done):continue
            if not old['cap']:done.add(kind)
        rows=data[c.name(d,r)]
        v=stream([task(82,s,k,kind,rows,2,56)],PROG)[0]
        if v[0]=='CAP':
            rec=dict(cap=True,nodes=int(v[1]),us=int(v[2]))
            if len(v)>3:rec['unfinished']=int(v[3])
        else:
            nodes,proofs,leaves,budget,uncertain,vol,us,*pools=map(int,v)
            assert vol==sum(math.comb(82,m) for m in range(2,57))
            if not uncertain:
                assert all(any(accept(g,rows,s,k,kind) for g in itertools.permutations([i for i in range(82) if p&1<<i]))
                           for p in pools)
            full=0
            for u in pools:full|=u
            # One bound charges all distinct shareable ranks. A second
            # charges savings once for every pool, ignoring overlaps.
            rec=dict(cap=False,nodes=nodes,proofs=proofs,leaves=leaves,budget=budget,uncertain=uncertain,
                     volume=vol,us=us,union=bits(full),savings=sum(bits(g)-1 for g in pools),
                     sizes=Counter(map(bits,pools)))
            if min(rec['union']-1,rec['savings'])>=45:
                rec['covers']=[covers(82,a,[p for p in pools if bits(p)<=83-a],(CAP-nodes)//3) for a in c.WIDTHS]
        key=str(kind)+'_'+tag(d,r,s,k)
        if PROG=='long' and not old['cap']:
            assert not rec['cap'] and {int(x):n for x,n in old['sizes'].items()}==rec['sizes'] and old['union']==rec['union']
        out['cells'][key]=rec
        print(key,rec['nodes'],rec.get('sizes'),rec.get('uncertain'),rec.get('union'),rec['us'],flush=True)
        out['seconds']=time.monotonic()-t
        save(PROG,out)
        if sum(v['us'] for v in out['cells'].values())>1650e6:break
if __name__=='__main__':run()
