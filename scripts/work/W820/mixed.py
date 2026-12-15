from full import *
from orbit import schedule,coarse
import subprocess


def limit_cpu():
    resource.setrlimit(resource.RLIMIT_CPU,(400,400))


def run(z,rev,p=P,g=c.G,first=None,limit=None,n=N,bound=37,maximum=56):
    first=first or (1 if rev else c.S)
    limit=limit or p-1
    data=f'{p} {g} {first} {limit} {n} {bound} {maximum} {len(z)}\n'
    for key,table in z.items():
        data+=key+' '
        for rank in table:
            multiple=[row for row in rank if len(row)>1]
            data+=str(len(multiple))+' '+c.pack(multiple)+' '
        data+='\n'
    direction='reverse' if rev else 'forward'
    res=subprocess.run([str(GEN/'mixed'),direction],input=data,text=True,stdout=subprocess.PIPE,
                       preexec_fn=limit_cpu,check=True)
    head,*lines=res.stdout.splitlines()
    num,total,sq,pages,cost=head.split()
    assert int(num)==limit and int(pages)==(limit+65535)//65536
    if limit==p-1:
        assert int(total)==p*(p-1)//2 and int(sq)==p*(p-1)*(2*p-1)//6%2**64
    traces={k:list(map(int,v)) for k,*v in (line.split() for line in lines)}
    assert list(traces)==list(z)
    return dict(cpu=float(cost),covered=limit,total=int(total),sq=int(sq),traces=traces)


def decision(table,draw,p,n,bound):
    if coarse(table,draw,p)>=bound:return None
    caps=[]
    for rank in table:
        def valid(ts,m):
            possible=set(range(m))
            for t in ts:
                possible&={c.ordinal(draw[t],m,f,p) for f in (0,1)}
            return bool(possible)
        caps.append(max(m for m in range(1,n+1) if all(valid(ts,m) for ts in rank)))
    rest=sorted(caps)
    count=0
    while rest:
        rest=rest[rest[0]:]
        count+=1
    return count


def controls():
    start=cpu()
    g=rng('mixed')
    stats=c.Counter()
    for p,u in ((5,2),(11,2),(17,3),(31,3),(67,2),(257,3)):
        schedules={}
        for i in range(12):
            tr=[[(g.randrange(5),g.randrange(17)) for _ in range(1+2*i)] for j in range(4)]
            schedules[str(i)]=schedule(tr,5,q=i+1)
        result=[run(schedules,d,p=p,g=u,first=2 if d else 1,n=5,maximum=5,bound=3) for d in (False,True)]
        assert result[0]['traces']==result[1]['traces']
        for k,z in schedules.items():
            decisions=[decision(z,c.tape(s,30,p,u),p,5,3) for s in c.tape(1,p-1,p,u)]
            keep=[v for v in decisions if v is not None]
            expect=[len(keep),min(keep,default=100),sum(v<=3 for v in keep)]
            assert result[0]['traces'][k]==expect
            stats['tiny']+=len(decisions)
            stats['second_stage']+=len(keep)
    d=decks()
    for lang,(alpha,text) in enumerate(old.books()):
        for base,rule in c.RULES:
            for j in range(2):
                q=g.randrange(9,17)
                B,st=d[base],w.start_of(*rule)
                orders=practice.free(g,lang,q)
                s=g.randrange(1,P)
                draw=c.tape(c.step(s),max(c.LENS))
                msgs=[]
                for k,L in enumerate(c.LENS):
                    off=g.randrange(len(text)-L-1)
                    head=[B[74+k],66,5][:st]
                    rank=[]
                    for t,z in enumerate(text[off:off+L+1-st]):
                        prev=head[-1] if t or st==3 else B[0]
                        group=orders[B.index(prev)%q][alpha.index(z)]
                        y=group[c.ordinal(draw[t],len(group),g.randrange(2))]
                        rank.append(y)
                        if rule[0]=='SD':
                            head.append([r for r in B if r!=prev][y])
                        else:
                            head=w.enc_machine(B,rank,rule[1],head[:st])
                    msgs.append(head)
                tr=trace(B,rule,msgs)
                table=schedule(tr,q=q)
                direct=decision(table,draw,P,56,len(alpha))
                assert direct and direct<=len(alpha)
                for rev in (False,True):
                    res=run({'p':table},rev,first=draw[0],limit=1,bound=len(alpha))
                    assert res['traces']['p']==[1,direct,1]
                stats['supplied']+=1
    stats['cpu']=cpu()-start
    print(stats,flush=True)
    save('mixed_controls',stats)


def input_rows(d,msgs,rev):
    rows={}
    for base,rule in c.RULES:
        B=d[base]
        if rev:
            raw=alternate(B,rule,msgs,1)
            if raw is None:continue
            itev=iter(raw)
            tr=[[(y,x) for y,x,s in it.islice(itev,len(row)-w.start_of(*rule))] for row in msgs]
        else:
            tr=trace(B,rule,msgs)
            if tr is None:continue
        rows[c.name(base,rule)]=tr
    return rows


def sweep(direction):
    rev=direction=='reverse'
    pid,d,msgs=next(packets())
    rows=input_rows(d,msgs,rev)
    out={}
    elapsed=0
    for q in reversed(range(9,17)):
        z={k:schedule(r,q=q,rev=rev) for k,r in rows.items()}
        result=run(z,rev)
        elapsed+=result['cpu']
        if q==16:
            oldrec=json.load((OUT/'orbit_forward_eyes.json').open())['traces']
            for k,(passed,lo,miss) in result['traces'].items():
                assert passed==sum(oldrec[k]['histogram'][:37])
        out[q]=result
        print(q,elapsed,sum(v[0] for v in result['traces'].values()),
              min(v[1] for v in result['traces'].values()),sum(v[2] for v in result['traces'].values()),flush=True)
        save('mixed_'+direction,out)
        if elapsed+result['cpu']*1.25>1430:break


def window():
    start=cpu()
    out={}
    for pid,d,msgs in packets():
        if pid=='eyes':continue
        rows=input_rows(d,msgs,False)
        z={f'{q}/{k}':schedule(r,q=q) for k,r in rows.items() for q in range(9,17)}
        a=run(z,False,limit=65536)
        end=c.S*pow(c.G,65535,P)%P
        h=run(z,True,first=end,limit=65536)
        assert a['traces']==h['traces']
        out[pid]=a
    save('mixed_windows',dict(cpu=cpu()-start,packets=out))


if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='controls':controls()
    elif mode=='window':window()
    else:sweep(mode)
