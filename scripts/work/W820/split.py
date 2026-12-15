"""Different order tables for every two-way split of the panels."""
from defer import *


def encode(p,n,L,mode,q,ev,widths=c.WIDTHS):
    values=[p,n,L,mode,q,len(ev),len(widths),*widths]
    return ' '.join(map(str,it.chain(values,it.chain.from_iterable(ev))))+'\n'


def scan(data):
    lines=subprocess.run([str(GEN/'split')],input=''.join(data),text=True,stdout=subprocess.PIPE,check=True).stdout.splitlines()
    assert len(lines)==len(data)
    for line in lines:
        v=list(map(int,line.split()))
        assert len(v)==255*3
        yield [v[k:k+3] for k in range(0,len(v),3)]


def split_events(tr,stop):
    stream=c.tape(c.step(stop),max(c.LENS))
    return [(y,x,stream[t],k) for k,row in enumerate(tr) for t,(y,x) in enumerate(row)]


def on_side(z,k):
    return (2*z>>k)&1


def checks():
    start=cpu()
    g=rng('split')
    stats=c.Counter()
    tiny=[]
    for i in range(30):
        ev=[(g.randrange(3),0,g.randrange(1,11),g.randrange(9)) for _ in range(i%13)]
        tiny.append((i%2,ev))
    for (mode,ev),out in zip(tiny,scan([encode(11,3,3,mode,1,ev,(1,2,3)) for mode,ev in tiny])):
        for z,limits in enumerate(out,1):
            def works(book):
                for y,x,s,panel in ev:
                    m,o=book[on_side(z,panel)][y]
                    if int((m-mode)*s/11+0.5*mode)!=o:return False
                return True
            for A,lo in enumerate(limits,1):
                truth=any(map(works,practice.all_orders(3,A)))
                assert not truth or lo<=A
                stats['tiny']+=1
                stats['positive']+=truth
    d=decks()
    for lang,(alpha,text) in enumerate(old.books()):
        for base,rule in c.RULES:
            for mode in range(2):
                B,st=d[base],w.start_of(*rule)
                stop=g.choice(c.STOPS[base])
                z=g.randrange(1,256)
                orders=practice.free(g,lang,32)
                msgs=[]
                for j,L in enumerate(c.LENS):
                    off=g.randrange(len(text)-L-1)
                    letters=[alpha.index(x) for x in text[off:off+L+1-st]]
                    ix=on_side(z,j)*16
                    msgs.append(emit(B,rule,mode,stop,[B[74+j],66,5][:st],letters,orders[ix:ix+16])[0])
                ev=split_events(trace(B,rule,msgs),stop)
                result=next(scan([encode(P,N,56,mode,16,ev)]))
                assert result[z-1][lang]<=len(alpha)
                masks=[sum(1<<y for y in row) for row in orders[0]]
                obs=[(y,x%16+16*on_side(z,k),s) for y,x,s,k in ev]
                verify((N,P,mode,32,56,obs),masks)
                stats['supplied']+=1
    stats['cpu']=cpu()-start
    print(stats,flush=True)
    save('split_checks',stats)


def run():
    output={}
    start_null=None
    for pid,d,msgs in packets():
        start=cpu()
        if pid!='eyes' and start_null is None:start_null=start
        jobs={}
        for i,rule,mode in MENU:
            base,stop=PAIRS[i]
            tr=trace(d[base],rule,msgs)
            if tr is not None:
                ev=split_events(tr,stop)
                jobs[label((i,rule,mode))]=encode(P,N,56,mode,16,ev)
        results={}
        for name,rows in zip(jobs,scan(jobs.values())):
            results[name]=[min(zip(vals,range(1,256))) for vals in zip(*rows)]
            if pid=='eyes':
                results[name]=rows
        mins=[min(v[0] for v in column) for column in zip(*results.values())] if pid!='eyes' else [
            min(row[j] for lines in results.values() for row in lines) for j in range(3)]
        output[pid]=dict(cpu=cpu()-start,results=results,minimum=mins)
        print(pid,round(cpu()-start,3),mins,flush=True)
        save('split',dict(A=c.WIDTHS,packets=output))
        if start_null is not None and cpu()-start_null>18:break


if __name__=='__main__':
    checks()
    run()
