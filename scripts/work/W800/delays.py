"""Follow-up 7. A delayed fresh shuffle held in shared blocks."""
from widths import *
import hashlib

def menu(N):
    by=defaultdict(list)
    for stop,frame,inv in CELLS:
        for d in range(N):
            by[stop+d-82*frame,inv].append((stop,frame,d))
    assert sum(map(len,by.values()))==12*N
    return dict(sorted(by.items()))

def replay_delay(rows,decks,stop,frame,d,inv,tr,spans,legal,truth=None):
    g=body(rows,frame)
    B=decks[stop]
    h=max(map(len,g))
    full=list(w.mask_rows(stop,d,83,inv,h))
    assert full==masks(stop+d,inv,h)
    q=[full[i] for i in tr]
    z=w.undo(B,frame,g,83,q)
    if truth is not None:assert z==truth
    if legal:assert not failures(z,bar(B,frame))
    wire=w.print_cards(B,frame,z,83,q)
    assert rows==[a[:frame]+b for a,b in zip(rows,wire)]
    assert positions.valid(positions.pairs(z,spans),set())
    assert not any(w.conflicts(z,0,spans))

def delayed_practice():
    rows=w.inputs()
    out=[]
    for lang,cell,k in it.product(['EN','FI'],CELLS,range(2)):
        stop,frame,inv=cell
        r=rng('delayed',lang,stop,frame,inv,k)
        B=w.DECKS[stop]
        d=(4095 if k else (0 if inv else r.randrange(1,4095)))
        texts,_=w.packet(lang,frame,list(map(len,rows)),r)
        z,num,_=w.internal(texts,lang,B,frame,r)
        h=max(map(len,z))
        tr,_=uneven(h,r)
        full=masks(stop+d,inv,h)
        g=w.print_cards(B,frame,z,83,[full[i] for i in tr])
        wire=[a[:frame]+b for a,b in zip(rows,g)]
        spans=all_runs(frame)
        for route in FAST:
            m,_=solve(route,g,spans,stop+d,inv,bar(B,frame),fixed=tr)
            assert m['status']==1
        replay_delay(wire,w.DECKS,stop,frame,d,inv,tr,spans,True,z)
        out.append([lang,*cell,d,num-1])
    return out

@functools.lru_cache(None)
def ranges(frame,late):
    return [x for x in all_runs(frame) if not late or min(x[1],x[3])+frame>=61]

def one(route,rows,decks,key,aliases,budget,heads=None):
    h,inv=key
    if route=='events':stop,frame,d=max(aliases,key=lambda r:r[1])
    else:stop,frame,d=min(aliases,key=lambda r:r[1])
    assert h+82*frame==stop+d
    g=body(rows,frame)
    out=[0,0,0]
    for j in range(2):
        spans=ranges(frame,j==0)
        data,tr=solve(route,g,spans,stop+d,inv,83,budget=budget)
        if data['status']==-1:raise TimeoutError
        if not tr:return out
        replay_delay(rows,decks,stop,frame,d,inv,tr,spans,False)
        out[j]=1
    # Go back to every real reset. Heads are aliases except for the first check.
    for i,(stop,frame,d) in enumerate(aliases):
        g=body(rows,frame)
        spans=ranges(frame,False)
        data,tr=solve(route,g,spans,stop+d,inv,bar(decks[stop],frame),budget=budget)
        if data['status']==-1:raise TimeoutError
        if tr:
            replay_delay(rows,decks,stop,frame,d,inv,tr,spans,True)
            out[2]|=1<<i
        if heads is not None:
            unbar=masks(stop+d,inv,max(map(len,g)))[0]
            vals={unbar.index(r[0]) for r in g}
            for tag,gr,D in heads:
                forbidden=bar(D[stop],frame) in vals
                if forbidden==(bar(decks[stop],frame) in vals):
                    valid=bool(tr)
                else:
                    check,alt=solve(route,g,spans,stop+d,inv,bar(D[stop],frame),budget=budget)
                    if check['status']==-1:raise TimeoutError
                    valid=bool(alt)
                    if alt:replay_delay(gr,D,stop,frame,d,inv,alt,spans,True)
                if valid:heads.passes[tag]+=1
    return out

class Heads(list):
    def __init__(self,x):
        super().__init__(x)
        self.passes=Counter()

def pilot(route):
    lib(route)
    full=menu(4096)
    tag,rows,decks=packets()[0]
    tic=time.process_time()
    keys=list(full)
    for i in range(128):
        j=2*((len(keys)//2-1)*i//127)
        for key in keys[j:j+2]:one(route,rows,decks,key,full[key],5)
    elapsed=time.process_time()-tic
    # Budget after charges elsewhere. Leave time for the rest of the checks.
    load_json=lambda n:json.loads((OUT/(n+'.json')).read_text())
    spent=sum(x['cpu'] for x in load_json('unit_'+route)[:-1])+load_json('widths_'+route)['cpu']
    spent+=sum(x.get('cpu',0) for x in load_json('breaks_'+route)['packets'][1:])
    if route=='forward':spent+=load_json('calibration_forward')['cpu']+load_json('count_forward')['cpu']+5
    remain=600-spent-elapsed-35
    proj=[(n,elapsed*len(menu(n))*8/256) for n in (4096,1024,256,64)]
    choose=next(n for n,v in proj if 1.25*v<=remain)
    print(route,elapsed,remain,proj,choose,flush=True)
    return dict(route=route,cpu=elapsed,available=remain,estimates=proj,choose=choose)

def run(route):
    lib(route)
    p=json.loads((OUT/'delay_pilot.json').read_text())
    n=min(x['choose'] for x in p['timing'])
    cap=next(x['available'] for x in p['timing'] if x['route']==route)
    data=packets()
    heads=Heads(data[8:16])
    out=[]
    for subset,size,limit in [(data[:8],n,cap),(data[-1:],4096,600)]:
        full=menu(size)
        tic=time.process_time()
        for tag,rows,decks in subset:
            start=time.process_time()
            result=[]
            late=copy=legal=0
            passes=[]
            for key,aliases in full.items():
                remaining=limit-(time.process_time()-tic)
                if remaining<.15:break
                try:
                    v=one(route,rows,decks,key,aliases,min(remaining,4),heads if tag=='eyes' else None)
                except TimeoutError:
                    break
                result.append(v)
                late+=v[0];copy+=v[1];legal+=bin(v[2]).count('1')
                if v[1]:passes.append([*key,*v])
            summary=dict(tag=tag,delays=size,original=12*size,distinct=len(full),finished=len(result),
                         late=late,copy=copy,legal=legal,cpu=time.process_time()-start,
                         sha256=hashlib.sha256(str(result).encode()).hexdigest(),copy_cases=passes)
            out.append(summary)
            print(route,tag,len(result),late,copy,legal,round(summary['cpu'],2),flush=True)
    dump('delay_'+route+'.json',dict(packets=out,heads={tag:heads.passes[tag] for tag,_,_ in heads}))

if __name__=='__main__':
    if sys.argv[1]=='pilot':
        checks=delayed_practice()
        timing=[pilot(r) for r in FAST]
        dump('delay_pilot.json',dict(practice=checks,timing=timing))
    else:run(sys.argv[1])
