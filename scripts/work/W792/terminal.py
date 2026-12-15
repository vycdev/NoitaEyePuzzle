"""Single occurrence sensitivity on practice data. Each final letter has two other tags."""
from collections import Counter
import json
import sys

from common import EXES, OUT, cpu, event_list, frames, order_for, physical, run, write
from practice import english, planted
from flat import make


def cases(deck,y,cards,j,ev,book,d):
    classes,tags,profiles=book
    old_order=order_for(ev)
    pred=Counter(row[-1] for row in ev)
    usage=Counter(r for z in y for r in z)
    for panel,z in enumerate(y):
        last=z[-1]
        g=cards[panel][-2]
        assert pred[g]>=2
        for sign in (1,-1):
            tag=(tags[last]+sign)%3
            new=next(r for r,x in enumerate(classes) if x==classes[last] and tags[r]==tag)
            zz,cc=y[:],cards[:]
            zz[panel]=z[:-1]+[new]
            cc[panel]=physical(deck,zz[panel])
            assert cc[panel][:-1]==cards[panel][:-1] and cc[panel][-1]!=cards[panel][-1]
            assert frames.inverse(deck,cc[panel],1)==(zz[panel],None)
            alt=event_list(zz,cc,j)
            diffs=[(a,b) for a,b in zip(ev,alt) if a!=b]
            assert len(diffs)==1
            old,changed=diffs[0]
            assert old[0]==changed[0] and old[2:]==changed[2:] and (tags[changed[1]]-tags[old[1]])%3==sign%3
            # Reconstruct the required G directly under the original book.
            values=Counter((tags[a]-d[t]-profiles[classes[o]][1+profiles[classes[s]][0]])%3
                           for t,a,s,o,h in alt if h==g)
            assert len(values)==2 and min(values.values())==1
            seen={r for e in alt for r in e[1:4]}
            # The final rank cannot select any later event. Preserve all original
            # selector priorities, and update the list of tag-only ranks.
            order=[r for r in old_order if r in seen]+sorted(seen-set(old_order))
            info=dict(panel=panel,sign=sign,old_visits=usage[last],new_visits=usage[new],predecessor_visits=pred[g])
            yield info,(deck,zz,cc,j),alt,order


def read(stem):
    return json.loads((OUT/(stem+'.json')).read_text())


def walk(b):
    start=cpu()
    bases,books=frames.decks(),english()
    costs={i:max(w['total_cpu'] for w in c['walks']) for i,c in enumerate(read('flat')['cases'])}
    for kind,order,limit in [('natural',range(36),74.),('flat',sorted(costs,key=costs.get),534.)]:
        receipts=[]
        for i in order:
            if kind=='natural':
                desc,packet,ev,d,book=planted(i,books,bases)
                seed=desc['seed']
            else:
                packet,ev,d,_,_,book=make(i,bases)
                seed=792980+i
            trials=[]
            for info,variant,alt,seq in cases(*packet,ev,book,d):
                left=limit-(cpu()-start)
                if left<0.2:
                    result=dict(status='UNRUN')
                else:
                    # At most 0.84 of this allowance to native elimination and
                    # 0.15 to grouping, plus a small reserve for launching.
                    result=run(EXES[b],alt,d,82,seq,min(10.,left),variant)
                trials.append(dict(**info,**result))
            receipts.append(dict(seed=seed,trials=trials))
            print(kind,seed,dict(Counter(x['status'] for x in trials)),round(cpu()-start,3),flush=True)
            write(f'terminal_{kind}_{b}.json',dict(cumulative_cpu=cpu()-start,cases=receipts))


def check():
    for kind,count in [('natural',36),('flat',12)]:
        a,b=[read(f'terminal_{kind}_{i}') for i in range(2)]
        assert len(a['cases'])==len(b['cases'])==count
        outcomes=Counter()
        features=Counter()
        for x,y in zip(a['cases'],b['cases']):
            assert x['seed']==y['seed'] and len(x['trials'])==len(y['trials'])==18
            for u,v in zip(x['trials'],y['trials']):
                for key in ('panel','sign','old_visits','new_visits','predecessor_visits'):
                    assert u[key]==v[key]
                if all(t['status'] in ('EMPTY','FEASIBLE') for t in (u,v)):
                    for key in ('status','nodes','closed','leaves','paths','depth','covered'):
                        assert u[key]==v[key]
                    if u['status']=='EMPTY':
                        assert u['covered'] and u['nodes']==2*(u['closed']+u['leaves'])-1
                    else:
                        assert u['verified_predecessors']==v['verified_predecessors']==83
                    answer=u['status']
                else:
                    answer='UNKNOWN'
                outcomes[answer]+=1
                features[answer,u['new_visits']==0,u['old_visits']==1]+=1
        print(kind,a['cumulative_cpu'],b['cumulative_cpu'],outcomes,features)


if __name__=='__main__':
    if sys.argv[1]=='check':
        check()
    else:
        walk(int(sys.argv[1]))
