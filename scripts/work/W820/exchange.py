from collections import Counter
from color import *


def exchange(ev,mode,where,cls,q,cap,seed,audit=False):
    ev=sorted(set(ev))
    args=[q,len(ev),mode,cap,int(audit),seed]+[where[r] for r in range(N)]+cls
    data=' '.join(map(str,it.chain(args,it.chain.from_iterable(ev))))+'\n'
    result=subprocess.run([str(GEN/'exchange')],input=data,text=True,stdout=subprocess.PIPE,check=True)
    steps,best,*out=map(int,result.stdout.split())
    if best:
        assert not out
        return [q,steps,best],None
    assert len(out)==165
    ranks,cols=out[:82],out[82:]
    assert Counter(ranks)==Counter(where.values()) and max(cols)<q
    sizes=Counter(ranks)
    # Independent ordinal equations on all observed cells.
    used,chosen={},{}
    for y,x,s in ev:
        j=ranks[y]
        o=c.ordinal(s,sizes[j],mode)
        assert used.setdefault((cols[x],j,o),y)==y and chosen.setdefault((cols[x],j,y),o)==o
    return [q,steps,best],(dict(enumerate(ranks)),cols)


def checks():
    start=cpu()
    g=rng('exchanges')
    stats=Counter()
    d=decks()
    for lang,(alpha,text) in enumerate(old.books()):
        for base,rule in c.RULES:
            for mode in range(2):
                B,st=d[base],w.start_of(*rule)
                stop=g.choice(c.STOPS[base])
                q=g.choice((8,16))
                true_map=[g.randrange(q) for _ in range(83)]
                orders=practice.free(g,lang,q)
                table=[orders[z] for z in true_map]
                msgs=[]
                for j,L in enumerate(c.LENS):
                    off=g.randrange(len(text)-L-1)
                    letters=[alpha.index(x) for x in text[off:off+L+1-st]]
                    msgs.append(emit(B,rule,mode,stop,[B[74+j],66,5][:st],letters,table)[0])
                tr=trace(B,rule,msgs)
                ev=events(tr,stop)
                names={y:j for j,row in enumerate(table[0]) for y in row}
                res,solution=exchange(ev,mode,names,true_map,q,1,820,True)
                assert res[1:]==[0,0]
                validate(solution[0],ev,solution[1],B,rule,mode,stop,tr,msgs)
                stats['supplied']+=1
                cls=true_map[:]
                for i in g.sample(range(83),5):cls[i]=(cls[i]+1)%q
                for _ in range(3):
                    a,z=g.sample(range(82),2)
                    names[a],names[z]=names[z],names[a]
                res,solution=exchange(ev,mode,names,cls,q,500,g.randrange(2**32),True)
                if solution:
                    validate(solution[0],ev,solution[1],B,rule,mode,stop,tr,msgs)
                    stats['repaired']+=1
                stats['steps']+=res[1]
    stats['cpu']=cpu()-start
    print(stats,flush=True)
    save('exchange_checks',stats)


def assess(pid,d,msgs,seconds):
    start=cpu()
    full=json.load((OUT/'full.json').open())['packets'][pid]['results']
    records=json.load((OUT/'color.json').open())['packets'][pid]['results']
    lookup={label(s):s for s in MENU}
    output={}
    g=rng('change/'+pid)
    for code,prior in sorted(records.items(),key=lambda x:x[1][2]):
        if cpu()-start>seconds:break
        a,z,key=code.split('/')
        A,j=int(a),c.WIDTHS.index(int(a))
        i,rule,mode=lookup[key]
        base,stop=PAIRS[i]
        B=d[base]
        tr=trace(B,rule,msgs)
        ev=events(tr,stop)
        case=(N,P,mode,int(z),83-A,ev)
        if z!='83':
            tab=deferred([case],18,9,100000,100)[0][1]
        elif full[key][j][3]==1:
            tab=search([case],50000)[0][1]
        else:
            tab=deferred([case])[0][1]
        assert tab is not None
        graph=conflicts(83,ev,tab,mode)
        init= color([graph],2000,3000)[0][1]
        output[code]=[]
        def try_it(q,cap):
            seed=g.randrange(2**32)
            startcols=[h%q for h in init]
            res,solution=exchange(ev,mode,tab[1],startcols,q,cap,seed)
            if solution:validate(solution[0],ev,solution[1],B,rule,mode,stop,tr,msgs)
            output[code].append([seed,*res])
            return bool(solution)
        if pid=='eyes':
            ok=try_it(16,40000)
            if ok:
                for q in (14,12,8):
                    if not try_it(q,20000):break
            print(code,output[code],round(cpu()-start,3),flush=True)
        else:try_it(16,6000)
    return dict(cpu=cpu()-start,results=output)


if __name__=='__main__':
    checks()
    rec={}
    null=None
    for pid,d,msgs in packets():
        if pid!='eyes' and null is None:null=cpu()
        if null is not None and cpu()-null>24:break
        rec[pid]=assess(pid,d,msgs,190 if pid=='eyes' else 1.4)
        print(pid,rec[pid]['cpu'],len(rec[pid]['results']),flush=True)
        save('exchange',dict(fields=['seed','q','steps','residual'],packets=rec))
