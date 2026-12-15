"""One class for each previous card, including unseen ranks and cards."""
from decision import *
import practice


def search(cases,budget):
    data=''.join(str(budget)+' '+wire(*case) for case in cases)
    run=subprocess.run([str(GEN/'cover')],input=data,text=True,stdout=subprocess.PIPE,check=True)
    lines=run.stdout.splitlines()
    assert len(lines)==len(cases)
    out=[]
    for case,line in zip(cases,lines):
        n,p,mode,q,L,ev=case
        low,peeled,groups,status,a,b,*rest=map(int,line.split())
        tables=None
        if status==1:
            pools=[x+(y<<64) for x,y in zip(rest[::2],rest[1::2])]
            assert len(pools)==n-L+1 and groups<=len(pools)
            tables=verify(case,pools)
        else:
            assert not rest
        out.append(([low,peeled,groups,status,a,b],tables))
    return out


def controls():
    start=cpu()
    g=rng('full')
    d=decks()
    stats=c.Counter()
    tiny=[]
    for i in range(500):
        n=3+i%3
        mode=g.randrange(2)
        ev=[(g.randrange(n),g.randrange(2),g.randrange(1,11)) for _ in range(i%13)]
        tiny.extend((n,11,mode,2,n+1-a,ev) for a in range(1,n+1))
    for (n,p,mode,q,L,ev),(res,tab) in zip(tiny,search(tiny,50000)):
        def works(book):
            for y,x,s in ev:
                m,o=book[x][y]
                if int((m-mode)*s/p+0.5*mode)!=o:
                    return False
            return True
        assert res[3]==int(any(map(works,practice.all_orders(n,n-L+1))))
        stats['tiny']+=1
        stats['positive']+=res[3]
        stats['negative_by_search']+=int(res[3]==0 and res[2]<=n-L+1)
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
            local,graph=graphs([case])[0]
            witness=[sum(1<<r for r in group) for group in orders[0]]
            for mask in witness:
                if pop(mask)>1:
                    assert all((mask^(1<<r))&~graph[pop(mask)][r]==0 for r in members(mask))
            verify(case,witness)
            res,tab=search([case],50000)[0]
            assert res[3]!=0 and res[2]<=len(alpha)
            if tab:
                replay_table(B,rule,mode,stop,tr,msgs,tab)
            stats['supplied']+=1
            stats['found']+=int(tab is not None)
    stats['cpu']=cpu()-start
    print(stats,flush=True)
    save('full_controls',stats)


def replay_table(B,rule,mode,stop,tr,msgs,tab):
    orders,where=tab
    st=w.start_of(*rule)
    for msg,row in zip(msgs,tr):
        out,ranks=emit(B,rule,mode,stop,msg[:st],[where[r] for r,x in row],orders)
        assert out==msg and ranks==[r for r,x in row]


def local_replay(ev,mode,answer):
    # Rebuild from integer ordinal thresholds by testing the next bin edge.
    ranks=[{} for _ in range(82)]
    for y,x,s in ev:
        ranks[y].setdefault(x%16,[]).append(s)
    def agrees(draws,m):
        pivot=draws[0]
        j,rem=divmod(pivot*(m-mode),P)
        j+=int(mode and 2*rem>P)
        return all((2*j-mode)*P<=2*s*(m-mode)<(2*j+2-mode)*P for s in draws)
    possible=[next((m for m in range(2,57) if all(agrees(ss,m) for ss in by_h.values() if len(ss)>1)),83)
              for by_h in ranks]
    for A,res in zip(c.WIDTHS,answer):
        assert sum(u>83-A for u in possible)==res[0]


def run():
    old_records=json.loads((OUT/'main.json').read_text())['packets']
    all_results={}
    for pid,d,msgs in packets():
        start=cpu()
        results={}
        for setting in MENU:
            i,rule,mode=setting
            base,stop=PAIRS[i]
            B=d[base]
            tr,ev=visits(B,rule,msgs,stop)
            key=label(setting)
            if ev is None:
                results[key]='barred'
                continue
            if pid=='eyes':
                local_replay(ev,mode,old_records[pid]['results'][key]['tests'][-1])
            cases=[(N,P,mode,83,83-A,ev) for A in c.WIDTHS]
            decisions=[]
            for res,tab in search(cases,50000):
                decisions.append(res)
                if tab:
                    replay_table(B,rule,mode,stop,tr,msgs,tab)
            results[key]=decisions
        all_results[pid]=dict(cpu=cpu()-start,results=results)
        print(pid,all_results[pid]['cpu'],[c.Counter(v[i][3] for v in results.values()
                                                if v!='barred') for i in range(3)],flush=True)
        save('full',dict(A=c.WIDTHS,fields=['local','peeled','greedy','status','nodes','reverse'],packets=all_results))


if __name__=='__main__':
    controls()
    run()
