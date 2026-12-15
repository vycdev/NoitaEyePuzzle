"""Measure slot consistency after the one permitted interruption."""
from breaks import *
import signal

def profiles():
    info=json.loads((OUT/'breaks_events.json').read_text())
    other=json.loads((OUT/'breaks_forward.json').read_text())
    sets=list(catalogue().items())
    work=[]
    for p,r in zip(info['packets'],other['packets']):
        if 'alias' in p:continue
        for k,((m,u),(m2,u2)) in enumerate(zip(p['results'],r['results'])):
            assert not (u or u2) and m==m2
            if m:
                ranges,ids=sets[k]
                kind,i=ids[0]
                edges=EDGES[:i]+EDGES[i+1:] if kind=='pair' else [e for e in EDGES if i not in e]
                for cell_id in range(len(CELLS)):
                    if m>>cell_id&1:work.append((p['tag'],k,cell_id,ranges,edges))
    return work

def cases(profile,data):
    tag,k,idx,spans,edges=profile
    rows,decks=data[tag]
    cell=CELLS[idx]
    stop,frame,inv=cell
    g=body(rows,frame)
    ranges=[(p,a-frame,q,b-frame,n) for p,a,q,b,n in spans]
    assert len(edges)<246
    m=[]
    for route in FAST:
        result,ans=solve(route,g,ranges,stop,inv,bar(decks[stop],frame),count=True)
        assert ans and result['ways']
        d=replay(rows,decks,cell,ans,ranges=ranges)
        assert not d['failed'] and not d['bars']
        m.append(result['ways'])
    assert m[0]==m[1]
    return dict(tag=tag,group=k,cell=idx,ways=m[0]),ranges

class Expired(Exception):pass

def halt(*args):
    raise Expired

def evaluate_all(profile,rec,ranges,data):
    tag,k,idx,spans,edges=profile
    rows,decks=data[tag]
    cell=CELLS[idx]
    groups=components(edges)
    pairs=set(close(groups))
    implied_spans=implied(edges)
    seen=set()
    counts=Counter()
    weights=Counter()
    for tr,weight in projections(rows,decks,cell,spans=ranges):
        assert tr not in seen and len(tr)==72
        seen.add(tr)
        z=internal_region(rows,cell,tr)
        s=outcome(z,edges,groups,pairs,implied_spans)
        assert s!='run conflict'
        counts[s]+=1
        weights[s]+=weight
    assert sum(weights.values())==rec['ways']
    rec.update(states=counts,multiplicities=weights)

def practice(work):
    rows=w.inputs()
    for lang in ('EN','FI'):
        r=rng('surviving_geometry',lang)
        seq,_=w.packet(lang,1,list(map(len,rows)),r)
        z,_,_=w.internal(seq,lang,w.DECKS[82],1,r)
        pts={p*160+t+1:y for p,row in enumerate(z) for t,y in enumerate(row)}
        for e in {tuple(item[-1]) for item in work}:
            labels=components(e)
            assert outcome(pts,e,labels,set(close(labels)),implied(e))=='compatible'

if __name__=='__main__':
    data={name:(r,d) for name,r,d in packets()}
    work=profiles()
    practice(work)
    signal.signal(signal.SIGPROF,halt)
    runs=[]
    for eye,cap in [(True,180),(False,100)]:
        tic=time.process_time()
        todo=[p for p in work if (p[0]=='eyes')==eye]
        rec=[cases(p,data) for p in todo]
        print('eyes' if eye else 'nulls',[(x['group'],x['cell'],x['ways']) for x,_ in rec],flush=True)
        for profile,(obj,ranges) in zip(todo,rec):
            left=cap-(time.process_time()-tic)
            if left<.5:break
            signal.setitimer(signal.ITIMER_PROF,left)
            try:evaluate_all(profile,obj,ranges,data)
            except Expired:break
            finally:signal.setitimer(signal.ITIMER_PROF,0)
            print(obj['tag'],obj['group'],obj['cell'],obj['states'],round(time.process_time()-tic,2),flush=True)
        runs.append(dict(eye=eye,cpu=time.process_time()-tic,records=[x for x,_ in rec]))
    dump('after_break.json',runs)
