"""Injective affine images of both W756 column rules. Full family alias audit."""
from collections import Counter,defaultdict
from time import process_time,monotonic
from math import prod
import json
import model as M
import offset as O
from model import L,I,B,D,rng
from decision import process,decide


def catalogue(A):
    seen=set()
    orbits=[]
    count=Counter()
    for a in list(range(1,82))+[0]:
        for crule in ('id','spread'):
            C=tuple(a*x%82 for x in B.colmap(crule,A))
            if len(set(C))!=A:
                count['degenerate']+=82
                continue
            reps,mirror=O.menu(82,C)
            assert mirror
            family={frozenset((v+b)%82 for v in C) for b in reps}
            assert len(family)==len(reps)
            if seen & family:
                assert family<=seen
            else:
                orbits.append((a,crule,C,len(reps)))
                seen.update(family)
                count['unit' if a%2 else 'nonunit']+=len(reps)
            count['valid']+=82
    # Second enumeration: all (b,a) at once without reflections,
    # orbit representatives or any assumptions about stabilizers.
    aliases=Counter()
    for b in range(82):
        for a in range(82):
            for rule in (range(A),[82*j//A for j in range(A)]):
                choices=frozenset((b+a*i)%82 for i in rule)
                if len(choices)==A:
                    aliases[choices]+=1
    assert set(aliases)==seen and sum(aliases.values())==count['valid']
    count['distinct']=len(seen)
    return orbits,dict(count,frequencies=Counter(aliases.values()))


def change(c,a,b):
    s=O.shift(c,b)
    s.C=[(a*v+b)%82 for v in c.C]
    s.Cinv={x:j for j,x in enumerate(s.C)}
    assert len(s.Cinv)==s.A
    s.D=[[s.Cinv.get(row[y],-1) for y in range(82)] for row in s.Qinv]
    return s


def screen(c,events,forbid,table,n,cache):
    # Both frames simultaneously. For every group the two different
    # bit layouts must give exactly the same set of allowed offsets.
    offsets,blocks=table
    masks=[0 if forbid else (1<<n)-1,(1<<n)-1]
    hist=[Counter(),Counter()]
    if forbid:
        hist[0]['forbidden']=n
    for i,g,ys in events:
        if not (masks[0]|masks[1]):
            break
        for j,f in enumerate((1,3)):
            if not masks[j] or i<f:
                continue
            limit=c.A+int(i==f)
            if (ys,limit) not in cache:
                x=O.mask(ys,limit,offsets)
                assert O.reference(ys,limit,blocks)==x
                cache[ys,limit]=x
            hit=cache[ys,limit]
            diff=masks[j]&~hit
            if diff:
                hist[j][str(i)]+=bin(diff).count('1')
                masks[j]&=hit
    assert all(sum(hist[j].values())+bin(masks[j]).count('1')==n for j in (0,1))
    return dict(period=n,reflection=True,first=hist,passed=[list(D.members(x)) for x in masks])


def controls(cats):
    results=[]
    for cid in range(48):
        c=L.Cell(cid)
        r=rng('affine',cid)
        a=r.choice([v for v in range(2,82) if v!=41 and (c.A!=30 or c.crule!='spread' or v%2)])
        b=r.randrange(82)
        s=change(c,a,b)
        k=[r.randrange(c.A) for _ in range(160)]
        H=[r.randrange(c.A) for _ in range(83)]
        reset=r.randrange(c.A+1)
        js=[[r.randrange(s.A) for _ in range(n+1-c.frame)] for n in M.lengths]
        wires=[M.emit(s,[B.C0[p],66,5][:c.frame],seq,reset,H,k) for p,seq in enumerate(js)]
        ys=[M.SD.y_sd(c.B,w,c.frame)[0] for w in wires]
        M.replay(s,wires,ys,reset,H,k,js)
        R,edges,ev=M.groups(s,wires,ys)
        f,rev=M.forward(s,wires)
        assert f==R and reset in R and edges=={e:D.bits(z) for e,z in rev.items()}
        answer=dict(enumerate(H))
        answer.update({83+t:-x%s.A for t,x in enumerate(k)})
        D.verify(c.A,rev,answer,None)
        matches=[]
        for aa,rule,C,n in cats[c.A]:
            for bb in range(n):
                if {(u+bb)%82 for u in C}==set(s.C):
                    matches.append((aa,rule,C,n,bb))
        assert len(matches)==1
        aa,rule,C,n,bb=matches[0]
        events=O.lists(c,wires)
        info=screen(c,events,any(w[1]==c.B[0] for w in wires),O.pack(82,C,c.Q,c.Qinv),n,{})
        assert bb in info['passed'][cid%2]
        results.append([cid,a,b,aa,rule,n,bb])
    assert any(a%2==0 for cid,a,*_ in results) and any(a>41 for cid,a,*_ in results)
    return results


def instance(c,a,b,packet):
    s=change(c,a,b)
    ys=[M.SD.y_sd(s.B,w,s.frame)[0] for w in packet]
    R,edges,ev=M.groups(s,packet,ys)
    f,reverse=M.forward(s,packet)
    assert R==f and R and all(edges.values()) and edges=={e:D.bits(z) for e,z in reverse.items()}
    body={(g,v+s.frame):x for (g,v),x in edges.items() if v+s.frame>=87}
    rev={(g,v+s.frame):x for (g,v),x in reverse.items() if v+s.frame>=87}
    early=[(g,v) for g,v in edges if v+s.frame<87]
    assert len(early)==len(set(v for g,v in early))
    complexity=prod(bin(edges[e]).count('1') for e,evs in ev.items()
                    if e[1]+s.frame>=87 and len({y for p,y in evs})>1)
    return (s,ys,R,edges,body,rev),complexity


def scan(proc,cats,packets,original,budget):
    t=process_time()
    schedule=[]
    report={name:dict(counts={},first=Counter(),survivors=[]) for name,w,d in packets}
    for base in range(0,48,4):
        prototype=L.Cell(base)
        items={}
        for name,w,d in packets:
            c=L.Cell(base,d)
            assert c.Q==prototype.Q
            items[name]=O.lists(c,w),any(v[1]==c.B[0] for v in w)
        for a,rule,C,n in cats[prototype.A]:
            cid=base+2*int(rule=='spread')
            table=O.pack(82,C,prototype.Q,prototype.Qinv)
            cache={}
            for name,w,d in packets:
                events,forbid=items[name]
                info=screen(prototype,events,forbid,table,n,cache)
                if a==1:
                    assert original[name]['cells'][str(cid)]==info
                group=report[name]
                summary=group['counts'].setdefault(str(base),Counter())
                kind='unit' if a%2 else 'even'
                summary[kind]+=2*n
                for hist in info['first']:
                    group['first'].update(hist)
                for b in sorted(set().union(*info['passed'])):
                    frames=[j for j in range(2) if b in info['passed'][j]]
                    summary[kind+'_local']+=len(frames)
                    if a==1:
                        [old]=[z for z in original[name]['survivors'] if z['ids']==[cid+j for j in frames] and z['offset']==b]
                        group['survivors'].append(dict(ids=old['ids'],F=old['F'],reuse=True))
                        continue
                    inst,weight=instance(L.Cell(cid+frames[0],d),a,b,w)
                    schedule.append((weight,name,cid,a,b,frames,w,d))
    print('local',len(schedule),process_time()-t,flush=True)
    sa=sb=0
    schedule.sort(key=lambda z:z[:5])
    for i,(weight,name,cid,a,b,frames,w,d) in enumerate(schedule):
        inputs=[instance(L.Cell(cid+j,d),a,b,w)[0] for j in frames]
        s,ys,R,edges,body,rev=inputs[0]
        assert all(x[4:]==inputs[0][4:] for x in inputs)
        common=process_time()-t
        limits=tuple(max(0,(budget-10-common-cost)/(len(schedule)-i)) for cost in (sa,sb))
        outcome,sol=decide(proc,s.A,body,rev,limits)
        sa+=outcome['a']
        sb+=outcome['b']
        if sol is not None:
            for x in inputs:
                O.extend(x,w,sol)
        row=dict(ids=[cid+j for j in frames],**outcome)
        if name=='eyes':
            # Only record menu indices of negative or unfinished decisions.
            if sol is None:
                row.update(step=a,offset=b)
            print(i,round(sa,2),round(sb,2),row,flush=True)
        report[name]['survivors'].append(row)
    for name,v in report.items():
        total=sum(c['unit']+c['even'] for c in v['counts'].values())
        assert total==sum(v['first'].values())+sum(len(z['ids']) for z in v['survivors'])
    common=process_time()-t
    assert max(sa,sb)+common<=budget
    return dict(common=common,search=sa,replay=sb,packets=report)


if __name__=='__main__':
    M.prepare()
    t,w=process_time(),monotonic()
    report={'menu':{}}
    cats={}
    for A in (27,30):
        cats[A],report['menu'][A]=catalogue(A)
    report['practice']=controls(cats)
    print(report['menu'],len(report['practice']),flush=True)
    packets=list(M.packets(M.prepare(True)))
    earlier=json.loads((M.OUT/'offset.json').read_text())
    with process('fast') as proc:
        for name,xx,budget in [('nulls',packets[:-1],200),('eyes',packets[-1:],900)]:
            report[name]=scan(proc,cats,xx,earlier[name]['packets'],budget)
            report.update(wall=monotonic()-w,python=process_time()-t)
            M.save('spacing',report)
            print(name,{k:v for k,v in report[name].items() if k!='packets'},flush=True)
