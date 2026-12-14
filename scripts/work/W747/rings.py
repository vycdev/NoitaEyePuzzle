"""Exact private three-shift rings after the neighbor tests."""
from degree import *

def inspect(rows,u,k):
    # Assign 0 to the least member, then allow any common origin.
    edge=set()
    first=set()
    for r in rows:
        path=[y for y in r if y in u]
        if path:first.add(path[0])
        edge.update(zip(path,path[1:]))
    m=len(u)
    private=shared=0
    def allowed(d):
        return (0 not in d or k==2) and len(d-{0})<=k
    for v in itertools.permutations(range(1,m)):
        pos=dict(zip(u,(0,)+v))
        d={(pos[y]-pos[x])%m for x,y in edge}
        if allowed(d):
            private+=m
            shared+=sum(allowed(d|{(pos[y]-b)%m for y in first}) for b in range(m))
    return private,shared

def physical(rows,u,k):
    # Enumerate literal circular arrays. Rotate after each output, record
    # every displacement separately from each reset's first step.
    m=len(u)
    spans=[[x for x in r if x in u] for r in rows]
    private=shared=0
    for ring in itertools.permutations(u):
        needed=opening=0
        for seq in spans:
            deck=ring
            for i,y in enumerate(seq):
                j=deck.index(y)
                if i:needed |= 1<<j
                else:opening |= 1<<j
                deck=deck[j:]+deck[:j]
        for j,h in enumerate((needed,needed|opening)):
            ok=(not h&1 and bits(h)<=3) if k==3 else bits(h>>1)<=2
            if j:shared+=ok
            else:private+=ok
    return private,shared

def stats(rows,k,groups):
    seen=[[],[]]
    count=0
    checks=[0,0]
    for g in groups:
        u=[x for x in range(82) if g&1<<x]
        count+=math.factorial(len(u))
        if count>CAP:return dict(capped=True)
        a=inspect(rows,u,k)
        assert a==physical(rows,u,k)
        for j,n in enumerate(a):
            if n:seen[j].append(g)
            checks[j]+=n
    sums=[sum(bits(g)-1 for g in cls) for cls in seen]
    return dict(capped=False,orders=count,legal_orders=checks,bounds=sums,
                sizes=[Counter(map(bits,cls)) for cls in seen])

def control():
    rng=Random(747)
    tiny=Counter()
    for i in range(40):
        n=6
        k=2+i%2
        rows=[[rng.randrange(n) for _ in range(i%12)] for j in range(3)]
        for m in range(2,7):
            for u in itertools.combinations(range(n),m):
                a=inspect(rows,u,k)
                assert a==physical(rows,u,k)
                tiny['tested']+=1
                tiny['shared']+=a[1]>0
                tiny['more_when_free']+=a[0]>a[1]
    full=Counter()
    for alphabet,text in ctl.books():
        for k in [2,3]:
            for m in (5,6,7):
                book=rng.sample(range(82),82)
                ring=book[:m]
                steps=rng.sample(range(1,m),k)+([0] if k==2 else [])
                for private in [False,True]:
                    rows=[]
                    for n in c.LENS:
                        off=rng.randrange(len(text)-n)
                        x=rng.randrange(m) if private else 0
                        row=[]
                        for letter in text[off:off+n]:
                            if letter=='A':
                                x=(x+rng.choice(steps))%m
                                row.append(ring[x])
                            else:row.append(book[alphabet.index(letter)+m-1])
                        rows.append(row)
                    a=inspect(rows,sorted(ring),k)
                    assert physical(rows,sorted(ring),k)==a and a[0]>0 and (private or a[1]>0)
                    full['plants']+=1
    return dict(tiny=tiny,full=full)

def run():
    t=time.monotonic()
    out=dict(controls=control(),cells={})
    out['ctl_s']=time.monotonic()-t
    print(out,flush=True)
    ref=json.loads((OUT/'degree.json').read_text())['cells']
    packets=inputs()
    for tr in sorted(ref):
        rows=packets[tr[:-1]]
        k=2 if tr[-1]=='H' else 3
        if ref[tr]['cap']:
            print('not reproduced',tr,flush=True)
            out['cells'][tr]=dict(capped=True)
            continue
        v=stream([task(82,k,5,56,rows)],'degree')[0]
        nodes,prev,nxt,empty,vol,us,*groups=map(int,v)
        assert nodes==ref[tr]['nodes'] and vol==ref[tr]['volume']
        assert Counter(map(bits,groups))=={int(x):n for x,n in ref[tr]['counts'].items()}
        rec=stats(rows,k,groups)
        rec['enumeration_us']=us
        print(tr,rec,flush=True)
        out['cells'][tr]=rec
        out['seconds']=time.monotonic()-t
        save('rings',out)
if __name__=='__main__':run()
