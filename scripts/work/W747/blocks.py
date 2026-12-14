from run import *

def task(n,s,k,rows,lo,hi,h0,h1,arm,queries=()):
    return f'{n} {s} {k} {len(rows)} {lo} {hi} {h0} {h1} {arm} {len(queries)} '+c.pack(rows)+' '+' '.join(map(str,itertools.chain(*queries)))+'\n'

def bulk(specs):
    p=subprocess.run([str(GEN/'blocks')],input=''.join(specs),text=True,check=True,
                     stdout=subprocess.PIPE,preexec_fn=child)
    return [v.split() for v in p.stdout.splitlines()]

def stride(s,k,h,j,m,t):
    return c.ordinal(s*pow(c.G,h*t+j,c.P)%c.P,m,k)

def check(u,s,k,h,j,rows):
    for row in rows:
        cur=0
        for t,y in enumerate(row):
            if y in u:
                cur=(cur+stride(s,k,h,j,len(u),t))%len(u)
                if u[cur]!=y:return False
    return True

def controls(delayed=False):
    rng=Random(747)
    tiny=[]
    stat=Counter()
    for i in range(120):
        n=6
        s=rng.randrange(1,c.P)
        k=i%2
        h=rng.randint(1,83)
        j=rng.randint(h+1,84) if delayed else rng.randint(1,h)
        rows=[[rng.randrange(n) for _ in range(i%15)] for _ in range(i%5+1)]
        group={mask(u) for m in range(2,7) for u in itertools.permutations(range(6),m)
               if check(u,s,k,h,j,rows)}
        tiny.append((task(n,s,k,rows,2,6,h,h,j+2),group))
    for (spec,group),v in zip(tiny,bulk([s for s,g in tiny])):
        assert v[1:3]==['1','0'] and sorted(group)==sorted(map(int,v[8:]))
        stat['tiny']+=1
        stat['yes']+=len(group)
        stat['no']+=(1<<6)-7-len(group)
    full=[]
    for alphabet,text in ctl.books():
        a=len(alphabet)
        for i in range(83):
            h=i+1
            j=rng.randint(h+1,84) if delayed else [1,h,rng.randint(1,h)][i%3]
            d,r,s,k=list(menu())[i%36]
            perm=rng.sample(range(82),82)
            m=rng.randint(5,83-a)
            book=[perm[:m]]+[perm[m+b::a-1] for b in range(a-1)]
            choices=[(h,j,book[0])]
            for g in book[1:]:
                v=rng.randint(1,83)
                choices.append((v,rng.randint(1,83 if delayed else v),g))
            queries=[[v,b,len(g),*g] for v,b,g in choices]
            rows=[]
            for n in c.LENS:
                off=rng.randrange(len(text)-n)
                curs=[0]*a
                row=[]
                for t,x in enumerate(text[off:off+n]):
                    y=alphabet.index(x)
                    v,b,g=choices[y]
                    curs[y]=(curs[y]+stride(s,k,v,b,len(g),t))%len(g)
                    row.append(g[curs[y]])
                rows.append(row)
            full.append(task(82,s,k,rows,5,56,1,0,1,queries))
            stat['events']+=sum(map(len,rows))
            stat['paths']+=len(queries)
    ans=bulk(full)
    assert len(full)==len(ans) and all(t[0]=='Q' for t in ans)
    stat['books']=len(full)
    return stat

def cpu():
    u=resource.getrusage(resource.RUSAGE_CHILDREN)
    return u.ru_utime+u.ru_stime+time.process_time()

def run():
    t=time.monotonic()
    out=dict(controls=controls(),batches=[])
    out['ctl_s']=time.monotonic()-t
    print(out,flush=True)
    data=inputs()
    union={tr:set() for tr in data}
    elapsed=0
    count=0
    # h=1..83 at both ends, then interior choices by increasing h.
    plan=[(1,1,3),(1,4,12),(1,13,35),(1,36,59),(1,60,83)]
    plan+=[(2,j,min(83,j+2)) for j in range(3,84,3)]
    for arm,a,b in plan:
        calls=sum((1+(h>1) if arm==1 else h-2) for h in range(a,b+1))*36
        if count and cpu()+1.15*calls*elapsed/count>1780:break
        specs=[task(82,s,k,data[c.name(d,r)],5,56,a,b,arm) for d,r,s,k in menu()]
        lines=iter(bulk(specs))
        stats={}
        for item in menu():
            rows=[]
            pools=set()
            for h in range(a,b+1):
                x=list(map(int,next(lines)))
                assert x[0]==h and x[1]+x[2]==(1+(h>1) if arm==1 else h-2)
                rows.append(x[:8])
                pools.update(x[8:])
            sums=list(map(sum,zip(*rows)))
            stats[tag(*item)]=sums[1:4]+[max(x[4] for x in rows)]+sums[5:]+[len(pools)]
            union[c.name(*item[:2])].update(pools)
            elapsed+=sums[7]/1e6
        assert not list(lines)
        count+=calls
        out['batches'].append(dict(arm=arm,first=a,last=b,cells=stats))
        out.update(seconds=time.monotonic()-t,cpu=cpu(),cells=count,
                   union={k:dict(counts=Counter(map(bits,p)),bound=sum(bits(u)-1 for u in p)) for k,p in union.items()})
        print(arm,a,b,count,round(elapsed,3),round(cpu(),3),sum(map(len,union.values())),flush=True)
        save('blocks',out)

if __name__=='__main__':run()
