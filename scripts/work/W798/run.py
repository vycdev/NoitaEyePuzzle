"""Run after practice.py. Keep counts only, compare results offset by offset."""
import json
import time
from collections import Counter
from common import (books,integer,OUT,save,messages,packets,menu,orders,remap,
                    screen,join,TIERS,rng,count,Cap)

def stats(out,n):
    h=Counter(out)
    # e in [0,n) means the last branch failed on read e+1,
    # n means no legal unused-reader completion, n+1 success.
    return [h[j] for j in range(n+2)]

def run():
    assert len(json.loads((OUT/'controls.json').read_text())['pairs'])==48
    rows,hashes=messages()
    fixed={}
    for a,(book,starts,meta) in books().items():
        fixed[a]=dict(book=meta,orders=orders(a),banks={name:count(m.s,a)
                      for name,m in menu(a).items() if name.endswith('.0')})
        aliases={(m.b,m.s,tuple(tuple(sorted(z)) for z in zip(m.x,m.y))) for m in menu(a).values()}
        assert len(aliases)==len(menu(a))
    cpu=[0.,0.]
    summary=dict(input=hashes,menu=fixed,packets={},cpu=cpu,completed=False)
    save('summary.json',summary)
    for tag,rr,head in packets(rows):
        counters=Counter()
        records=[]
        for a,(book,starts,meta) in books().items():
            used=starts if tag=='full' else starts[:1000]
            offsets=(integer*len(used))(*used)
            for name,m0 in menu(a).items():
                m=remap(m0,head)
                for frame in (1,3):
                    wire=tuple(rr[h][frame:frame+64] for h in (0,6))
                    assert all(len(w)==64 for w in wire)
                    spec=m.pack(wire)
                    counters['cells']+=1
                    counters['side_trials']+=2*len(used)
                    counters['pair_space']+=len(used)**2
                    seam=sum(rr[h][frame-1]==rr[h][frame] for h in (0,6))
                    counters['external_seam_equal']+=seam
                    for e in (0,1):
                        before=time.process_time()
                        val=[screen(spec,book,offsets,h,n,e) for h,n in enumerate(TIERS[0])]
                        lists=[[i for i,c in zip(used,v) if c==n+1]
                               for v,n in zip(val,TIERS[0])]
                        sets,trials,dropped=join(spec,wire,book,lists,e)
                        if not e:
                            check=(val,lists,sets,trials)
                            split=dropped
                        else:
                            assert check==(val,lists,sets,trials)
                        if tag=='restricted':
                            # A simultaneous renaming must commute with each move.
                            p=bytes(rng('joint/'+name).sample(range(83),83))
                            change=lambda data: bytes(p[c] for c in data)
                            new=m._replace(b=change(m.b)).pack(tuple(map(change,wire)))
                            for h,n in enumerate(TIERS[0]):
                                assert screen(new,book,offsets,h,n,e)==val[h]
                        cpu[e]+=time.process_time()-before
                        if cpu[e]>1500:
                            raise Cap('CPU')
                    counters['joins']+=trials
                    counters['split_reject']+=split
                    for h,n in enumerate(TIERS[0]):
                        counters[f'local{h}']+=len(lists[h])
                        key=f'longest{h}'
                        counters[key]=max(counters[key],min(n,max(val[h])))
                    for i,pairs in enumerate(sets):
                        counters[f'tier{i}']+=len(pairs)
                    records.append([a,name,frame,seam,*[stats(v,n) for v,n in zip(val,TIERS[0])],
                                    trials,split,*map(len,sets)])
        assert counters['cells']==216
        print(tag,dict(counters),cpu,flush=True)
        save(tag+'.json',records)
        summary['packets'][tag]=counters
        save('summary.json',summary)
    summary['completed']=True
    save('summary.json',summary)

if __name__=='__main__':
    run()
