"""Sorted-size relaxation for every slot modulus. Return the best bound
among the settings, plus all settings not settled by the bound."""
from defer import *


def all_moduli(cases,widths):
    data=''.join(f'{len(widths)} '+wire(*case)+' '.join(map(str,widths))+'\n' for case in cases)
    run=subprocess.run([str(GEN/'moduli')],input=data,text=True,stdout=subprocess.PIPE,check=True)
    lines=run.stdout.splitlines()
    assert len(lines)==len(cases)
    out=[]
    for case,line in zip(cases,lines):
        v=list(map(int,line.split()))
        assert len(v)==case[3]*len(widths)
        out.append([v[j:j+len(widths)] for j in range(0,len(v),len(widths))])
    return out


def checks():
    start=cpu()
    g=rng('moduli')
    stats=c.Counter()
    tiny=[]
    for subset in range(1<<12):
        tiny.append((3,11,subset%2,4,3,[list(it.product(range(3),(0,3),(2,9)))[i] for i in members(subset)]))
    for (n,p,mode,Q,L,ev),bounds in zip(tiny,all_moduli(tiny,(1,2,3))):
        for q,row in enumerate(bounds,1):
            # Two observed classes at most. Enumerate both orders, tying if equal.
            def works(book):
                for y,x,s in ev:
                    m,o=book[int(x%q!=0)][y]
                    if int((m-mode)*s/p+0.5*mode)!=o:return False
                return True
            for A,lo in enumerate(row,1):
                truth=any(map(works,practice.all_orders(n,A)))
                assert not truth or lo<=A
                stats['tiny']+=1
                stats['truth']+=truth
                stats['rejected']+=lo>A
    d=decks()
    for lang,(alpha,text) in enumerate(old.books()):
        for i,rule,mode in MENU:
            base,stop=PAIRS[i]
            B,st=d[base],w.start_of(*rule)
            q=g.randrange(3,83)
            orders=practice.free(g,lang,q)
            msgs=[]
            for j,L in enumerate(c.LENS):
                off=g.randrange(len(text)-L-1)
                letters=[alpha.index(x) for x in text[off:off+L+1-st]]
                msgs.append(emit(B,rule,mode,stop,[B[74+j],66,5][:st],letters,orders)[0])
            tr,ev=visits(B,rule,msgs,stop)
            values=all_moduli([(N,P,mode,83,56,ev)],c.WIDTHS)[0]
            witness=[sum(1<<r for r in group) for group in orders[0]]
            for v in {*range(q,84,q),83}:
                assert values[v-1][lang]<=len(alpha)
                tab=verify((N,P,mode,v,56,ev),witness)
                replay_table(B,rule,mode,stop,tr,msgs,tab)
                stats['implications']+=1
            stats['supplied']+=1
    stats['cpu']=cpu()-start
    print(stats,flush=True)
    save('moduli_controls',stats)


def screen():
    out={}
    for pid,d,msgs in packets():
        start=cpu()
        active=[]
        cases=[]
        for i,rule,mode in MENU:
            base,stop=PAIRS[i]
            B=d[base]
            tr=trace(B,rule,msgs)
            if tr is None:continue
            ev=events(tr,stop)
            active.append(label((i,rule,mode)))
            cases.append((N,P,mode,83,56,ev))
        v=all_moduli(cases,c.WIDTHS)
        minima=[[min(r[t][j] for r in v) for j in range(3)] for t in range(83)]
        # Keep per-setting lower bounds for the Eyes, comparisons summarized.
        eligible=[[ [i for i,r in enumerate(v) if r[t][j]<=A] for j,A in enumerate(c.WIDTHS)] for t in range(83)]
        out[pid]=dict(cpu=cpu()-start,names=active,minima=minima,eligible=eligible)
        if pid=='eyes':out[pid]['bounds']=v
        print(pid,out[pid]['cpu'],[(next((t+1 for t,r in enumerate(eligible) if r[j]),None),
                                   sum(len(r[j]) for r in eligible)) for j in range(3)],flush=True)
    save('moduli',dict(A=c.WIDTHS,packets=out))


if __name__=='__main__':
    checks()
    screen()
