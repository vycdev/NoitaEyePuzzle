from split import *


def growth(seq=(0,)):
    if len(seq)==9:
        yield seq
        return
    for v in range(max(seq)+2):
        yield from growth(seq+(v,))


PARTS=list(growth())
COUNT=[max(seq)+1 for seq in PARTS]
assert [COUNT.count(i) for i in range(1,10)]==[1,255,3025,7770,6951,2646,462,36,1]


def lower(data):
    lines=subprocess.run([str(GEN/'families')],input=''.join(data),text=True,stdout=subprocess.PIPE,check=True).stdout.splitlines()
    assert len(lines)==len(data)
    for line in lines:
        v=list(map(int,line.split()))
        assert len(v)==len(PARTS)
        yield v


def checks():
    start=cpu()
    g=rng('families')
    stats=c.Counter()
    d=decks()
    for lang,(alpha,text) in enumerate(old.books()):
        for base,rule in c.RULES:
            for mode in range(2):
                B,st=d[base],w.start_of(*rule)
                stop=g.choice(c.STOPS[base])
                index=g.randrange(len(PARTS))
                split=PARTS[index]
                orders=practice.free(g,lang,16*COUNT[index])
                msgs=[]
                for j,L in enumerate(c.LENS):
                    off=g.randrange(len(text)-L-1)
                    letters=[alpha.index(x) for x in text[off:off+L+1-st]]
                    ix=split[j]*16
                    msgs.append(emit(B,rule,mode,stop,[B[74+j],66,5][:st],letters,orders[ix:ix+16])[0])
                ev=split_events(trace(B,rule,msgs),stop)
                result=next(lower([encode(P,N,56,mode,16,ev)]))
                assert result[index]<=len(alpha)
                masks=[sum(1<<y for y in row) for row in orders[0]]
                obs=[(y,x%16+16*split[k],s) for y,x,s,k in ev]
                verify((N,P,mode,len(orders),56,obs),masks)
                stats['supplied']+=1
    stats['cpu']=cpu()-start
    print(stats,flush=True)
    save('families_checks',stats)


def datasets(d,msgs):
    out={}
    for i,rule,mode in MENU:
        base,stop=PAIRS[i]
        tr=trace(d[base],rule,msgs)
        if tr is not None:out[label((i,rule,mode))]=encode(P,N,56,mode,16,split_events(tr,stop))
    return out


def all_bounds(d,msgs):
    jobs=datasets(d,msgs)
    return dict(zip(jobs,lower(jobs.values())))


def run():
    output={}
    start_null=None
    for pid,d,msgs in packets():
        start=cpu()
        if pid!='eyes' and start_null is None:start_null=start
        jobs=all_bounds(d,msgs)
        hist=[c.Counter() for _ in range(9)]
        for label,values in jobs.items():
            for n,v in zip(COUNT,values):hist[n-1][v]+=1
        output[pid]=dict(cpu=cpu()-start,hist=hist)
        mins=[min(h) for h in hist]
        assert all(x>=y for x,y in zip(mins,mins[1:]))
        if pid=='eyes':
            paired=json.load((OUT/'split.json').open())['packets']['eyes']['results']
            for key,results in jobs.items():
                for partition,v in zip(PARTS,results):
                    if max(partition)==1:
                        mask=sum(v<<i for i,v in enumerate(partition))//2
                        assert paired[key][mask-1][0]==v
            for A in c.WIDTHS:print(A,[sum(v for k,v in h.items() if k<=A) for h in hist])
        print(pid,round(cpu()-start,3),mins,flush=True)
        save('families',dict(packets=output))
        if start_null is not None and cpu()-start_null>18:break


if __name__=='__main__':
    checks()
    run()
