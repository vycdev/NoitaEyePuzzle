"""Common free predecessor maps: verify any new layout by physical replay."""
from defer import *


def conflicts(n,ev,maps,mode,p=P):
    orders,where=maps
    out=[0]*n
    seen={}
    visits=[{} for _ in range(n)]
    for y,x,s in ev:
        j=where[y]
        slot=c.ordinal(s,len(orders[0][j]),mode,p)
        visits[x].setdefault(j,set()).add((y,slot))
        for kind,name,value in ((0,y,slot),(1,slot,y)):
            d=seen.setdefault((kind,j,name),{})
            for v,mask in d.items():
                if v!=value:out[x]|=mask
            d[value]=d.get(value,0)|(1<<x)
    for x,mask in enumerate(out):
        for t in members(mask):out[t]|=1<<x
    # Independent visit comparison, including the diagonal.
    for x in range(n):
        for t in range(x+1):
            d,e=visits[x],visits[t]
            bad=any((a==b)!=(i==k) for j in d.keys()&e.keys() for a,i in d[j] for b,k in e[j])
            assert (out[x]>>t)&1==bad and (x!=t or not bad)
    return out


def color(graphs,cap,iterations):
    def serialize(g):
        return f'{len(g)} {cap} {iterations} '+' '.join(f'{v%(1<<64)} {v>>64}' for v in g)+'\n'
    data=''.join(serialize(g) for g in graphs)
    lines=subprocess.run([str(GEN/'color')],input=data,text=True,stdout=subprocess.PIPE,check=True).stdout.splitlines()
    assert len(lines)==len(graphs)
    results=[]
    for g,line in zip(graphs,lines):
        clique,lo,hi,nodes,*colors=map(int,line.split())
        assert len(colors)==len(g) and 1<=clique<=lo<=hi==len(set(colors))==max(colors)+1
        assert all(colors[x]!=colors[y] for x,mask in enumerate(g) for y in members(mask))
        results.append(([clique,lo,hi,nodes,sum(map(pop,g))//2],colors))
    return results


def validate(group_names,ev,colors,B,rule,mode,stop,tr,msgs):
    q=max(colors)+1
    pools=[0]*(max(group_names.values())+1)
    for y,j in group_names.items():pools[j]|=1<<y
    compressed=[(r,colors[x],s) for r,x,s in ev]
    orders,where=verify((N,P,mode,q,56,compressed),pools)
    restored=[orders[z] for z in colors]
    replay_table(B,rule,mode,stop,tr,msgs,(restored,where))


def checks():
    start=cpu()
    g=rng('colors')
    stats=c.Counter()
    tiny=[]
    for n in range(2,6):
        for i in range(100):
            # Two letters: one has ranks 0,1. The other has 2,3.
            ev=[]
            for x in range(n):
                for pair in ((0,1),(2,3)):
                    group=g.sample(pair,2)
                    for z in range(g.randrange(3)):
                        s=g.randrange(1,11)
                        ev.append((group[int(s>5)],x,s))
            maps=verify((4,11,0,n,2,ev),[3,12])
            tiny.append(conflicts(n,ev,maps,0,11))
            def feasible(cols):
                a,b=set(),set()
                for y,x,s in ev:
                    j=y//2
                    o=int(s>5)
                    a.add((cols[x],j,o))
                    b.add((cols[x],j,o,y))
                # Test both directions.
                return len(a)==len(b)==len({(cols[x],y) for y,x,s in ev})
            truth=next(k for k in range(1,n+1) if any(feasible(v) for v in it.product(range(k),repeat=n)))
            stats['tiny']+=1
            stats['sum']+=truth
            tiny[-1]=(tiny[-1],truth)
    for (res,colors),(_,truth) in zip(color([g for g,t in tiny],100000,1000),tiny):
        assert res[1]==res[2]==truth
    d=decks()
    for lang,(alpha,text) in enumerate(old.books()):
        for base,rule in c.RULES:
            for mode in range(2):
                B,st=d[base],w.start_of(*rule)
                stop=g.choice(c.STOPS[base])
                q=g.choice(QS)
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
                graph=conflicts(83,ev,(table,names),mode)
                assert all(true_map[x]!=true_map[y] for x,row in enumerate(graph) for y in members(row))
                res,cols=color([graph],1000,1000)[0]
                assert res[1]<=q
                for candidate in (cols,true_map):
                    validate(names,ev,candidate,B,rule,mode,stop,tr,msgs)
                stats['supplied']+=1
                stats['at_most_supplied']+=res[2]<=q
    stats['cpu']=cpu()-start
    print(stats,flush=True)
    save('color_checks',stats)


def assess(pid,d,msgs):
    start=cpu()
    full=json.load((OUT/'full.json').open())['packets'][pid]['results']
    deferred_records=json.load((OUT/'defer.json').open())['packets'][pid]['results']
    edges=json.load((OUT/'edge1.json').open())['packets'][pid]['results']
    results={}
    for j,A in enumerate(c.WIDTHS):
        for setting in MENU:
            i,rule,mode=setting
            base,stop=PAIRS[i]
            B=d[base]
            key=label(setting)
            if full[key]=='barred':continue
            tr=trace(B,rule,msgs)
            ev=events(tr,stop)
            q=83
            case=(N,P,mode,q,83-A,ev)
            tabs={}
            if full[key][j][3]==1:
                tabs[q]=search([case],50000)[0][1]
            elif pid=='eyes' and deferred_records.get(key+'/'+str(A),[0]*5)[4]==1:
                tabs[q]=deferred([case])[0][1]
            if pid=='eyes':
                for z in (70,65,45):
                    code=f'{A}/{z}/{key}'
                    if code in edges and edges[code][0][1][4]==1:
                        tabs[z]=deferred([(N,P,mode,z,83-A,ev)],18,9,100000,100)[0][1]
            for z,tab in tabs.items():
                assert tab
                graph=conflicts(83,ev,tab,mode)
                cap,effort=(100000,30000) if pid=='eyes' else (2000,3000)
                res,cols=color([graph],cap,effort)[0]
                validate(tab[1],ev,cols,B,rule,mode,stop,tr,msgs)
                results[f'{A}/{z}/{key}']=res
            if tabs and pid!='eyes':break
    print(pid,round(cpu()-start,3),len(results),c.Counter(v[2] for v in results.values()),flush=True)
    return dict(cpu=cpu()-start,results=results)


if __name__=='__main__':
    checks()
    rec={}
    for pid,d,msgs in packets():
        rec[pid]=assess(pid,d,msgs)
        save('color',dict(fields=['clique','lower','upper','nodes','edges'],packets=rec))
