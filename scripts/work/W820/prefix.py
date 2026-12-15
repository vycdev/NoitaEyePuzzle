"""Refinement from the observed opening equivalence relations."""
from families import *


def cuts(msgs):
    rows={}
    previous=None
    for n in range(26):
        names={}
        parts=[]
        for msg in msgs:
            key=tuple(msg[1:n+1])
            parts.append(names.setdefault(key,len(names)))
        if parts!=previous:rows[str(n)]=parts
        previous=parts
    assert list(rows)==['0','3','6','10','21','25']
    rows['triples']=[i//3 for i in range(9)]
    return rows


def solve_split(data,part,A):
    B,rule,mode,stop,tr,msgs=data
    ev=split_events(tr,stop)
    return (N,P,mode,16*(max(part)+1),83-A,[(r,x%16+16*part[k],s) for r,x,s,k in ev])


def confirm(data,part,tab):
    B,rule,mode,stop,tr,msgs=data
    orders,where=tab
    st=w.start_of(*rule)
    for k,(msg,row) in enumerate(zip(msgs,tr)):
        off=16*part[k]
        letters=[where[r] for r,x in row]
        out,ranks=emit(B,rule,mode,stop,msg[:st],letters,orders[off:off+16])
        assert out==msg and ranks==[r for r,x in row]


def controls(splits):
    start=cpu()
    g=rng('prefix')
    d=decks()
    stats=c.Counter()
    for lang,(alpha,text) in enumerate(old.books()):
        for base,rule in c.RULES:
            for mode in range(2):
                B,st=d[base],w.start_of(*rule)
                stop=g.choice(c.STOPS[base])
                part=g.choice(list(splits.values()))
                orders=practice.free(g,lang,16*(max(part)+1))
                msgs=[]
                for j,L in enumerate(c.LENS):
                    off=g.randrange(len(text)-L-1)
                    letters=[alpha.index(x) for x in text[off:off+L+1-st]]
                    ix=part[j]*16
                    msgs.append(emit(B,rule,mode,stop,[B[74+j],66,5][:st],letters,orders[ix:ix+16])[0])
                data=B,rule,mode,stop,trace(B,rule,msgs),msgs
                case=solve_split(data,part,len(alpha))
                masks=[sum(1<<y for y in row) for row in orders[0]]
                confirm(data,part,verify(case,masks))
                res,tab=deferred([case],12,6,50000,20,prog='wide_defer')[0]
                assert res[4]!=0
                if tab:confirm(data,part,tab)
                stats['supplied']+=1
                stats['wide']+=len(orders)>83
    stats['cpu']=cpu()-start
    print(stats,flush=True)
    save('prefix_controls',stats)


def inspect(pid,d,msgs,parts):
    start=cpu()
    rows={}
    @lru_cache(None)
    def data(i,rule,mode):
        base,stop=PAIRS[i]
        B=d[base]
        return B,rule,mode,stop,trace(B,rule,msgs),msgs
    options=[('wide_defer',16,9,100000,100)]
    if pid=='eyes':options.extend([('wide_joint',22,15,1000000,400),('wide_whole',4,300,8000000,40)])
    for name,part in parts.items():
        stats={}
        for A in c.WIDTHS:
            verdict=-1
            targets=[conf for conf in MENU if data(*conf)[4] is not None]
            unknown=targets[:]
            seen=c.Counter()
            success=None
            for prog,*params in options:
                if not unknown:break
                todo=unknown
                unknown=[]
                batch=6 if pid=='eyes' else 12
                for pos in range(0,len(todo),batch):
                    piece=todo[pos:pos+batch]
                    cases=[solve_split(data(*conf),part,A) for conf in piece]
                    for conf,(res,tab) in zip(piece,deferred(cases,*params,prog=prog)):
                        if tab:
                            confirm(data(*conf),part,tab)
                            success=label(conf)
                        elif res[4]==0:seen[prog]+=1
                        else:unknown.append(conf)
                    if success:break
                if success:break
            if success:verdict=1
            elif not unknown:
                assert sum(seen.values())==len(targets)
                verdict=0
            stats[A]=[verdict,len(targets),dict(seen),success]
        rows[name]=stats
    print(pid,round(cpu()-start,3),[[v[0] for v in m.values()] for m in rows.values()],flush=True)
    return dict(cpu=cpu()-start,results=rows)


if __name__=='__main__':
    parts=cuts(eyes())
    controls(parts)
    output={}
    comp=None
    for pid,d,msgs in packets():
        if pid!='eyes' and comp is None:comp=cpu()
        output[pid]=inspect(pid,d,msgs,parts)
        save('prefix',dict(partitions=parts,packets=output))
        if comp is not None and cpu()-comp>21:break
