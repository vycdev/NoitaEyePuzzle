"""Specificity of the one post hoc displacement witness. Compare complete menus."""
from common import *
from assign import Limit
from complete import decide
from rotate import paired,shift
from null import randomize
from capacity import certificate
import itertools
import random


def extend(st,wires,d,i,j):
    src,_,_=source(st.lang)
    gs=[w[st.start:st.start+64] for w in wires]
    p,q=[packet(st,g,True) for g in gs]
    lim=Limit();result=[]
    for da,db in [(1,0),(0,1),(1,1)]:
        for extra in range(45):
            a=24+extra*da;b=20+extra*db
            if max(a,b)>64:break
            comb=p.head(a).pair(shift(q.head(b),d))
            s=src[i:i+a]+src[j:j+b]
            z,book=decide(comb,s,lim)
            if z!=4:
                proof=certificate(comb,s) if z==3 else None
                result.append(dict(direction=[da,db],at=[a,b],code=z,proof=proof))
                break
            forward(st,book,s[:a],gs[0][:a])
            forward(st,book[d:]+book[:d],s[a:],gs[1][:b])
    return result


def main():
    recheck='--proof' in sys.argv
    if recheck:
        from partition import refute
        ref=json.loads((OUT/'rotation_null.json').read_text())['nulls']
        assert len(ref)==39
        supplement=[]
    before=time.process_time()
    wires,_=inputs()
    rng=random.Random(742)
    controls=json.loads((OUT/'null.json').read_text())['packets']
    target=json.loads((OUT/'rotate.json').read_text())['cells']
    config=list(settings())
    cases=[]
    for st,r in zip(config,target):
        for d,i,j,trail in r['survivors']:
            cases.append(extend(st,wires,d,i,j))
    print(cases,flush=True)
    for rep in range(1,40):
        order=list(range(74));rng.shuffle(order)
        assert controls[rep]['order_sha']==digest(bytes(order))
        if recheck and not ref[rep-1]['unknown']:continue
        decks={k:randomize(b,order) for k,b in W.decks().items()}
        stats=dict(packet=rep,confirmed=0,unsat=0,unknown=0,nodes=0,joins=0,most_joins=0,
                   most_nodes=0)
        for st in config:
            lim=Limit(before+1500)
            st.B=decks[st.deck]
            src,idx,_=source(st.lang)
            gs=[w[st.start:st.start+t] for w,t in zip(wires,(24,20))]
            ps=[packet(st,g) for g in gs]
            local=[]
            for p in ps:
                code=screen(p,src,idx,True,remaining=lim.deadline-time.process_time())[0]
                local.append(array.array('i',(i for i,z in zip(idx,code) if z==3)))
            pairs=paired(src,local,ps,0,lim)
            stats['joins']+=len(pairs)
            stats['most_joins']=max(stats['most_joins'],len(pairs))
            for d,items in itertools.groupby(pairs,key=lambda v:v[0]):
                group=list(items)
                p=ps[0].pair(shift(ps[1],d))
                raw=b''.join(src[i:i+24]+src[j:j+20] for _,i,j in group)
                indices=array.array('i',range(0,len(raw),44))
                code=screen(p,raw,indices,False,remaining=lim.deadline-time.process_time())[0]
                assert 0 not in code
                for a,z in enumerate(code):
                    if z!=3:continue
                    s=raw[44*a:44*a+44]
                    z,book=decide(p,s,lim)
                    if book:
                        forward(st,book,s[:24],gs[0])
                        forward(st,book[d:]+book[:d],s[24:],gs[1])
                        stats['confirmed']+=1
                    elif certificate(p,s):
                        stats['unsat']+=1
                    else:
                        stats['unknown']+=1
                        if recheck:
                            covered,remaining=refute(p,s)
                            supplement.append(dict(packet=rep,cell=label(st),intervals=covered,left=len(remaining)))
            stats['nodes']+=lim.nodes
            stats['most_nodes']=max(stats['most_nodes'],lim.nodes)
        stats['cpu_to_date']=time.process_time()-before
        cases.append(stats)
        print(rep,stats['confirmed'],stats['unknown'],round(stats['cpu_to_date'],2),flush=True)
        if recheck:
            assert all(v==ref[rep-1][k] for k,v in stats.items() if k!='cpu_to_date')
        else:
            save('rotation_null.json',dict(extension=cases[0],nulls=cases[1:],cpu=stats['cpu_to_date']))
    if recheck:
        assert len(supplement)==sum(v['unknown'] for v in ref)
        save('rotation_proof.json',dict(extra=supplement,cpu=time.process_time()-before))


if __name__=='__main__':main()
