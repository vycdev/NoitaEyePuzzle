"""Check the repeating decisions by direct cyclic enumeration."""
from timing import *
from trade import validate

def direct(wire,decks,cell,top,save_paths=False,budget=2):
    stop,frame,inv=cell
    g=c.body(wire,frame)
    h=max(map(len,g))
    spans=runs(frame,2)
    fn=lib('rotate').cycles
    i=C.c_int
    p=C.c_char_p
    fn.argtypes=[p,p,i,p,i,i,i,i,i,C.c_double,C.c_void_p,C.c_void_p]
    out=(C.c_uint64*(top+2))()
    cap=1000 if save_paths else 0
    buf=C.create_string_buffer(1+cap*(h+1))
    found=fn(bytes(map(len,g)),w.flat(g),len(spans),w.flat(spans),stop,inv,bar(wire,decks[stop],frame),
             top,cap,budget,buf,out)
    if found<0:return None,[]
    a=buf.raw
    paths=[(a[t],a[t+1:t+1+h]) for t in range(0,(h+1)*found,h+1)]
    assert len(set(paths))==found
    return dict(counts={p:n for p,n in enumerate(out[:-1]) if n},nodes=out[-1]),paths

def cover(z,frame):
    # All eleven odd runs. Form the graph on the transitive mixed
    # groups independently, without using the four-track reduction.
    ix={i:j for j,G in enumerate(locations(frame)[0]) for i in G}
    conflicts=set()
    for p,a,q,b,m in runs(frame,1):
        for i,k in it.combinations(range(m),2):
            if (z[p][a+i]==z[p][a+k])!=(z[q][b+i]==z[q][b+k]):
                assert (a-b)%2
                conflicts.add(tuple(sorted((ix[p*N+a+i],ix[p*N+a+k]))))
    @lru_cache(None)
    def visit(E):
        if not E:return ()
        i,j=E[0]
        return min(((x,)+visit(tuple(pair for pair in E if x not in pair)) for x in (i,j)),key=len)
    return visit(tuple(sorted(conflicts)))

def replay_all(wire,cell,paths,ref):
    scores=defaultdict(list)
    for p,tr in paths:
        c.check_path(tr,max(map(len,wire))-cell[1])
        assert rhythm.bits(tr)[:-p]==rhythm.bits(tr)[p:]
        groups=cover(undo(wire,cell,tr),cell[1])
        assert validate(wire,w.DECKS,cell,list(tr),groups)
        scores[p].append(len(groups))
    assert {str(p):[len(v),min(v),v.count(min(v))] for p,v in scores.items()}==ref['periods']
    hist=Counter(it.chain.from_iterable(scores.values()))
    assert {str(k):v for k,v in hist.items()}==ref['hist']
    return {p:Counter(v) for p,v in scores.items()}

def run():
    rows=inputs()
    records=[]
    aliases={}
    t=time.process_time()
    lib('rotate')
    data=json.loads((OUT/'trade.json').read_text())
    for d,(tag,wire,decks) in zip(data['packets'],list(controls(rows))+[('eyes',rows,w.DECKS)]):
        assert tag==d['tag']
        tic=time.process_time()
        cases=[]
        for item in d['cases']:
            cell=tuple(item['cell'])
            key=(item['source'],cell)
            if key not in aliases:
                ans,paths=direct(wire,decks,cell,(max(map(len,wire))-cell[1])//2,tag=='eyes',30 if tag=='eyes' else 1)
                if ans is not None:
                    assert {str(k):v for k,v in ans['counts'].items()}=={k:v[0] for k,v in item['value']['periods'].items()}
                    if paths:
                        ans['costs']=replay_all(wire,cell,paths,item['value'])
                aliases[key]=ans
            cases.append(dict(cell=cell,check=aliases[key]))
        records.append(dict(tag=tag,cases=cases,cpu=time.process_time()-tic))
        print(tag,sum(x['check'] is not None for x in cases),len(cases),round(time.process_time()-tic,3),flush=True)
        save('rotate',dict(packets=records,cpu=time.process_time()-t))
if __name__=='__main__':run()
