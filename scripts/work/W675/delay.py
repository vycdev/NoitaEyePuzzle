"""Equivalent shifted test on fixed-slot before-read. No letter assignment."""
from collections import Counter
import itertools
import time
import screen as s
import replay as r
from width import wide

def shifted(qs,move,d,ct):
    # Of the 83 fixed slots only this one can give the required first read.
    slot=d.index(ct[0])
    options=[[] for _ in s.I]
    for i,q in enumerate(qs):
        options[q[slot]].append(i)
    queue=[(s.inverse(bytes(d)),0)]
    visited=full=0
    before_cost=1
    best=1
    for j,c in enumerate(ct[1:]):
        nxt=[]
        for pos,mask in queue:
            visited+=1
            if visited>100000:
                raise RuntimeError('shifted cap')
            # Every such prefix produces one state per legal next action
            # in the unshifted before-read walk, including dead ends.
            before_cost+=30 if bin(mask).count("1")==30 else 83
            for i in options[pos[c]]:
                candidate=mask | (1<<i)
                if bin(candidate).count("1")<=30:
                    nxt.append((pos.translate(move[i]),candidate))
        queue=nxt
        if not queue:
            break
        best=j+2
    full=len(queue)
    return dict(slot=slot,nodes=visited,before_nodes=before_cost,full=full,best=best)

def main():
    start=time.perf_counter()
    data,_=r.inputs()
    totals=Counter()
    overflow=[]
    for label,_,qs,_ in wide(True):
        move=[s.inverse(q)+bytes(173) for q in qs]
        for (dk,deck),f,(name,obs) in itertools.product([('D',r.D),('I',r.X)],s.FRAMES,zip(s.NAMES,data)):
            d,ct=r.reset(deck,f,obs)
            row=shifted(qs,move,d,ct)
            if row['before_nodes']>100000:
                overflow.append(dict(label=label,deck=dk,frame=f,panel=name,**row))
            totals['checks']+=1
            totals['other_slot_impossible']+=82
            totals['unshifted_capped']+=row['before_nodes']>100000
            totals['shifted_nodes']+=row['nodes']
            totals['max_nodes']=max(row['nodes'],totals['max_nodes'])
            totals['best']=max(row['best'],totals['best'])
            totals['full']+=row['full']
    print(totals)
    s.save('delay',dict(totals=totals,overflow=overflow,seconds=time.perf_counter()-start))

if __name__=='__main__':
    main()
