"""One panel can be arbitrarily wrong. Test the other eight."""
from time import process_time,monotonic
from collections import Counter
import json
import model as M
import practice
import offset
from decision import process,decide


def build(c,sub):
    ys=[M.SD.y_sd(c.B,w,c.frame)[0] for w in sub]
    R,edges,_=M.groups(c,sub,ys)
    f,reverse=M.forward(c,sub)
    assert R==f and edges=={e:M.D.bits(q) for e,q in reverse.items()}
    if not R or not all(edges.values()):
        return None
    data={(g,v+c.frame):x for (g,v),x in edges.items() if v+c.frame>=87}
    rev={(g,v+c.frame):x for (g,v),x in reverse.items() if v+c.frame>=87}
    early=[v for g,v in edges if v+c.frame<87]
    assert len(early)==len(set(early))
    return c,ys,R,edges,data,rev


def controls():
    checked=0
    for cid in M.IDS:
        c,w,js,r,H,k=practice.plant(cid,'free','omit')
        for p in range(9):
            sub=w[:p]+w[p+1:]
            row=build(c,sub)
            assert row and r in row[2]
            sol=dict(enumerate(H))
            sol.update({83+t+c.frame:-x%30 for t,x in enumerate(k)})
            M.D.verify(30,row[-1],sol,None)
            offset.extend(row,sub,sol)
            checked+=1
    return checked


def run(proc,packets,robust,limits):
    start=process_time()
    outcomes=[]
    todo=[]
    for name,w,d in packets:
        for record in robust[name]:
            cid=record['cid']
            cells=[M.L.Cell(cid+j,d) for j in range(2)]
            c=cells[0]
            assert c.Q==cells[1].Q and c.B==cells[1].B and c.C==cells[1].C
            # Recheck the small contradictions in actual deck lists,
            # including all original candidate panels.
            for i,g,ps in record['cores']:
                assert all(w[p][i-1]==g for p in ps)
                targets={w[p][i] for p in ps}
                deck=[z for z in c.B if z!=g]
                assert all(not targets<={deck[row[x]] for x in c.C} for row in c.Q[:30])
            for p in range(9):
                if any(p not in ps for i,g,ps in record['cores']):
                    outcomes.append(dict(packet=name,ids=[cid,cid+1],omit=p,F='core'))
                    continue
                sub=w[:p]+w[p+1:]
                checks=[]
                for cell in cells:
                    row=build(cell,sub)
                    if row is None:
                        outcomes.append(dict(packet=name,ids=[cell.cid],omit=p,F='edge'))
                    else:
                        checks.append(row)
                if checks:
                    assert all(x[4:]==checks[0][4:] for x in checks)
                    todo.append((name,p,sub,checks))
    print('precheck',len(todo),process_time()-start,flush=True)
    a=b=0
    for i,(name,p,sub,checks) in enumerate(todo):
        remaining=len(todo)-i
        cost=process_time()-start
        time_left=tuple(max(0,(x-cost-y)/remaining) for x,y in zip(limits,(a,b)))
        if min(time_left)<0.02:
            status,sol=dict(F='UNKNOWN',a=0,b=0),None
        else:
            status,sol=decide(proc,30,*checks[0][4:],time_left)
        if sol is not None:
            for x in checks:
                offset.extend(x,sub,sol)
        a+=status['a']
        b+=status['b']
        outcomes.append(dict(packet=name,ids=[x[0].cid for x in checks],omit=p,**status))
        if name=='eyes':
            print(outcomes[-1],flush=True)
    counts=Counter(z['F'] for z in outcomes for cid in z['ids'])
    assert sum(counts.values())==len(packets)*108
    print(counts,a,b,process_time()-start,flush=True)
    return dict(cases=outcomes,counts=counts,common=process_time()-start,search=a,replay=b)


if __name__=='__main__':
    M.prepare()
    t,w=process_time(),monotonic()
    report={'practice':controls()}
    data=list(M.packets(M.prepare(True)))
    robust=json.loads((M.OUT/'robust.json').read_text())['packets']
    with process('anchor') as proc:
        report['nulls']=run(proc,data[:-1],robust,(10,10))
        M.save('omit',report)
        previous=json.loads((M.OUT/'finish.json').read_text())['eyes']
        limits=tuple(1198-previous['common']-previous[key] for key in ('search','replay'))
        report['eyes']=run(proc,data[-1:],robust,limits)
        report.update(python=process_time()-t,wall=monotonic()-w)
        M.save('omit',report)
