"""Revisit only incomplete affine tests with a different anchor."""
import json
from time import process_time,monotonic
from collections import Counter
import model as M
import practice,repeated,spacing
from model import L,D,I,IDS
from decision import decide,process


def controls(proc):
    small=practice.tiny(proc)
    pos=[]
    for cid in IDS:
        for mode in ('literal','supplied','free'):
            c,w,js,r,H,k=repeated.build(cid,mode)
            pos.append(repeated.evaluate(proc,c,w,(js,r,H,k)))
    verse=practice.practice(proc,['anchor'],limit=5)
    return dict(small=small,repeat=pos,verse=verse)


def reconstruct(packet,decks,cats,summary):
    # Replay the schedule for the first null packet. No new cells.
    tasks=[]
    for base in range(0,48,4):
        c=L.Cell(base,decks)
        events=spacing.O.lists(c,packet)
        forbidden=any(w[1]==c.B[0] for w in packet)
        for a,rule,C,n in cats[c.A]:
            if a==1:
                continue
            cid=base+2*int(rule=='spread')
            table=spacing.O.pack(82,C,c.Q,c.Qinv)
            info=spacing.screen(c,events,forbidden,table,n,{})
            for b in sorted(set().union(*info['passed'])):
                ids=[cid+j for j in range(2) if b in info['passed'][j]]
                _,weight=spacing.instance(L.Cell(ids[0],decks),a,b,packet)
                tasks.append((weight,cid,a,b,ids))
    tasks.sort()
    earlier=[s for s in summary if not s.get('reuse')]
    assert [q[4] for q in tasks]==[r['ids'] for r in earlier]
    return [dict(step=a,offset=b,ids=ids,position=i) for i,(_,cid,a,b,ids) in enumerate(tasks)
            if earlier[i]['F']=='UNKNOWN']


def attempt(proc,packet,decks,cases,start,budget):
    a=b=0
    outcomes=[]
    for j,item in enumerate(cases):
        step,offset=item['step'],item['offset']
        sets=[spacing.instance(L.Cell(cid,decks),step,offset,packet)[0] for cid in item['ids']]
        c,ys,R,edges,body,rev=sets[0]
        assert all(x[4:]==sets[0][4:] for x in sets)
        common=process_time()-start
        limits=tuple(max(0,(budget-common-used)/(len(cases)-j)) for used in (a,b))
        if min(limits)<=0:
            break
        status,sol=decide(proc,c.A,body,rev,limits)
        if sol is not None:
            for x in sets:
                spacing.O.extend(x,packet,sol)
        a+=status['a']
        b+=status['b']
        outcomes.append(dict(ids=item['ids'],position=item.get('position',j),**status))
        print(j,outcomes[-1],flush=True)
    return dict(cases=outcomes,search=a,replay=b,common=process_time()-start)


if __name__=='__main__':
    M.prepare()
    t,w=process_time(),monotonic()
    report={}
    with process('anchor') as proc:
        report['controls']=controls(proc)
        M.save('finish',report)
        previous=json.loads((M.OUT/'spacing.json').read_text())
        packets=list(M.packets(M.prepare(True)))
        null=packets[0]
        assert null[0]=='R0'
        begin=process_time()
        cats={A:spacing.catalogue(A)[0] for A in (27,30)}
        cases=reconstruct(null[1],null[2],cats,previous['nulls']['packets']['R0']['survivors'])
        report['nulls']=attempt(proc,null[1],null[2],cases,begin,27)
        print('nulls',report['nulls']['common'],flush=True)
        M.save('finish',report)
        cases=[s for s in previous['eyes']['packets']['eyes']['survivors'] if s['F']=='UNKNOWN']
        # Previous charges rounded upwards on both routes, including
        # input loads and compact certificate checks.
        budget=1465-155-previous['eyes']['common']-previous['eyes']['search']
        report['eyes']=attempt(proc,packets[-1][1],packets[-1][2],cases,process_time(),budget)
        report.update(wall=monotonic()-w,python=process_time()-t)
        M.save('finish',report)
