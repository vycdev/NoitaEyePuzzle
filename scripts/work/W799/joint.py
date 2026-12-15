"""Follow-up 8. Simultaneous consistency on three timelines, no atlas ties."""
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
from ctypes import c_int,create_string_buffer
import json
import time
from base import CELLS,L,CUTS,OUT,w780_function,alignment,save
from flexible import lib
from placement import PAIRS,bounds
from unrestricted import OPTIONS,moving,all_tests,ARMS,compile_scan

connect=w780_function('epochs.py','connect',L=L,defaultdict=defaultdict)
distance=w780_function('closure.py','distance')
forest=w780_function('closure.py','forest')


def joint(rows,loc,cuts):
    """Treat common emissions at a column as one latent card label.
    The moving template can be taken to start at index 0, even when the
    second panel joins only at index 8. Its label map at entry is free.
    """
    events=[]
    unequal=[]
    for j in range(51):
        common=[]
        different=None
        for role,(p,c) in enumerate(loc):
            if (role==1 and j<8) or (role==2 and j>=43):
                continue
            t=cuts[role]
            u=role,int(t>=0 and t<j),rows[p][c+j]
            if j==t:
                different=u
            else:
                common.append(u)
        assert common
        events.append(common)
        if different is not None:
            events.append([different])
            unequal.append((common[0],different))
    comp=connect(events,1)
    assert comp==connect(events,2)
    if any(comp[x]==comp[y] for x,y in unequal):
        return 'equal_at_change'
    charts=defaultdict(dict)
    for (role,part,x),z in comp.items():
        if charts[role,part].setdefault(z,x)!=x:
            return 'inconsistent_labels'
    for role in range(3):
        before,after=charts[role,0],charts[role,1]
        f={before[z]:after[z] for z in before.keys() & after.keys()}
        cost=distance(f)
        assert cost==forest(f)
        if cost>2:
            return 'swap_bound'
    return 'pass'


def patterns(rows,loc):
    # Rebuild the three tables at each retained location and unpack
    # marked patterns explicitly. Only value 2 passes the pair swap bound.
    maps={}
    for i,j in PAIRS:
        p,a=loc[i]
        q,b=loc[j]
        m,n=len(OPTIONS[i]),len(OPTIONS[j])
        result=create_string_buffer(m*n)
        lib.pairs(bytes(rows[p][a:a+51]),bytes(rows[q][b:b+51]),*bounds(i,j),
                  (c_int*m)(*OPTIONS[i]),m,(c_int*n)(*OPTIONS[j]),n,result)
        data=result.raw
        maps[i,j]={u:{v for v,flag in zip(OPTIONS[j],data[k*n:k*n+n]) if flag==2}
                   for k,u in enumerate(OPTIONS[i])}
    for x,seconds in maps[0,1].items():
        for y in sorted(seconds):
            for z in sorted(maps[0,2][x] & maps[1,2][y]):
                yield x,y,z


def evaluate(cell):
    lang,act=cell
    for i in range(100):
        assert joint(*moving(lang,act,i,'moving'))=='pass'
    results={}
    for arm in ARMS:
        cnt=Counter()
        for i in range(12):
            ct,loc,cuts=moving(lang,act,i,arm)
            strong=all_tests(ct,False)[1]
            cnt['pair_pass']+=bool(strong)
            def any_pass():
                for placement,counts in strong.items():
                    tried=0
                    for cut in patterns(ct,placement):
                        tried+=1
                        if joint(ct,placement,cut)=='pass':
                            return True
                    assert tried==sum(counts)
                return False
            cnt['joint_pass']+=any_pass()
        results[arm]=cnt
        print(cell,arm,cnt,flush=True)
    return lang+str(act),results


if __name__=='__main__':
    t=time.monotonic()
    compile_scan()
    with ProcessPoolExecutor(max_workers=2) as pool:
        stats=dict(pool.map(evaluate,CELLS))
    strong=all_tests(L.EYES,True)[1]
    reference=json.loads((OUT/'anywhere.json').read_text())['eye'][1]['all']
    assert len(strong)==reference['placements']==52
    expected=((6,57),(7,60),(8,58))
    counts=defaultdict(Counter)
    details=[]
    hypothesis=None
    for loc,goal in strong.items():
        result=Counter()
        cases=Counter()
        witness=None
        for cuts in patterns(L.EYES,loc):
            cases[sum(v>=0 for v in cuts)]+=1
            state=joint(L.EYES,loc,cuts)
            result[state]+=1
            if state=='pass' and witness is None:
                witness=cuts
            if loc==expected and cuts==CUTS:
                hypothesis=state
        assert [cases[k] for k in range(4)]==goal
        counts[alignment(dict(loc))].update(result)
        details.append(dict(location=loc,counts=result,first=witness))
    assert hypothesis is not None and sum(sum(v.values()) for v in counts.values())==24309
    print('eye',counts,'specified',hypothesis)
    save('joint',dict(cells=stats,placements=details,by_alignment=sorted(counts.items()),
                      specified=hypothesis,seconds=round(time.monotonic()-t,3)))
