from full import *


def deferred(cases,rows=20,maxm=10,limit=500000,trials=256,prog='defer'):
    data=''.join(f'{rows} {maxm} {limit} {trials} '+wire(*case) for case in cases)
    run=subprocess.run([str(GEN/prog)],input=data,text=True,stdout=subprocess.PIPE,check=True)
    lines=run.stdout.splitlines()
    assert len(lines)==len(cases)
    out=[]
    for case,line in zip(cases,lines):
        values=list(map(int,line.split()))
        result=values[:8]
        tab=None
        if result[4]==1:
            pools=[x+(y<<64) for x,y in zip(values[8::2],values[9::2])]
            assert len(pools)==case[0]+1-case[4]
            tab=verify(case,pools)
        else:
            assert len(values)==8
        out.append((result,tab))
    return out


def checks(prog='defer'):
    start=cpu()
    g=rng(prog)
    stats=c.Counter()
    tiny=[]
    for i in range(500):
        n=3+i%3
        mode=g.randrange(2)
        ev=[(g.randrange(n),g.randrange(2),g.randrange(1,11)) for _ in range(i%13)]
        tiny.extend((n,11,mode,2,n+1-a,ev) for a in range(1,n+1))
    for (n,p,mode,q,L,ev),(res,tab) in zip(tiny,deferred(tiny,maxm=200 if prog in ('price','steady','whole') else 10,trials=200 if prog in ('price','steady','whole') else 16,prog=prog)):
        def works(book):
            for y,x,s in ev:
                m,o=book[x][y]
                if int((m-mode)*s/p+0.5*mode)!=o:
                    return False
            return True
        truth=int(any(map(works,practice.all_orders(n,n-L+1))))
        assert res[4] in (-1,truth)
        stats['tiny']+=1
        stats['truth']+=truth
        stats[str(res[4])]+=1
    d=decks()
    for lang,(alpha,text) in enumerate(old.books()):
        for i,rule,mode in MENU:
            base,stop=PAIRS[i]
            B,st=d[base],w.start_of(*rule)
            orders=practice.free(g,lang,83)
            msgs=[]
            for j,L in enumerate(c.LENS):
                off=g.randrange(len(text)-L-1)
                letters=[alpha.index(x) for x in text[off:off+L+1-st]]
                msgs.append(emit(B,rule,mode,stop,[B[74+j],66,5][:st],letters,orders)[0])
            tr,ev=visits(B,rule,msgs,stop)
            case=(N,P,mode,83,83-len(alpha),ev)
            res,tab=deferred([case],maxm=12 if prog in ('steady','whole') else 70 if prog=='price' else 10,prog=prog)[0]
            assert res[4]!=0
            if tab:
                replay_table(B,rule,mode,stop,tr,msgs,tab)
            stats['supplied']+=1
            stats['found']+=int(tab is not None)
    stats['cpu']=cpu()-start
    print(stats,flush=True)
    save(prog+'_controls',stats)


def apply():
    current=json.load((OUT/'full.json').open())['packets']
    output={}
    for pid,d,msgs in packets():
        start=cpu()
        kept={}
        for setting in MENU:
            key=label(setting)
            old_rec=current[pid]['results'][key]
            if old_rec=='barred':continue
            i,rule,mode=setting
            base,stop=PAIRS[i]
            B=d[base]
            tr=trace(B,rule,msgs)
            ev=events(tr,stop)
            tasks={A:(N,P,mode,83,83-A,ev) for A,v in zip(c.WIDTHS,old_rec) if v[3]==-1}
            if not tasks:continue
            options={} if pid=='eyes' else dict(limit=100000,trials=60)
            for A,(res,tab) in zip(tasks,deferred(tasks.values(),**options)):
                kept[f'{key}/{A}']=res
                if tab:replay_table(B,rule,mode,stop,tr,msgs,tab)
        output[pid]=dict(cpu=cpu()-start,results=kept)
        print(pid,output[pid]['cpu'],c.Counter(v[4] for v in kept.values()),flush=True)
        save('defer',dict(fields=['forced','size_max','restricted','upper','status','first','second','trials'],packets=output))


if __name__=='__main__':
    checks()
    apply()
