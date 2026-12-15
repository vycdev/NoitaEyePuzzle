"""Close any restricted-menu time slices. Verify completed prefixes before resuming."""
from lengths import *

def allbins(rows,pos):
    cell=(83,1,1)
    project(rows,w.DECKS,cell,pos,name='lengths')
    fn=lib('lengths').menus
    fn.argtypes=[C.c_int,C.c_double,C.c_void_p,C.c_void_p]
    out=(C.c_uint64*(2*K))()
    assert fn(0,5,None,out)==0
    return unpack_counts(out)

def run():
    t=time.process_time()
    rows=inputs()
    targets={d['result']['pos']:d['result'] for d in json.loads((OUT/'lengths.json').read_text())['packets'][-1]['cases']}
    partial=json.loads((OUT/'restricted.json').read_text())['results']
    results=[]
    for item in partial:
        pos=item['pos']
        counts=allbins(rows,pos)
        assert digest(counts)==targets[pos]['hash']
        start=item['end_exclusive']
        assert digest(counts[:start])==item['hash']
        if start==K:
            end=K
        else:
            end,tail=direct(rows,(83,1,1),pos,460-(time.process_time()-t),start,K)
            assert counts[start:end]==tail[start:end]
        results.append(dict(pos=pos,start=start,end=end,hash=digest(counts[:end])))
        print(pos,start,end,round(time.process_time()-t,3),flush=True)
        save('finish',dict(results=results,cpu=time.process_time()-t))

if __name__=='__main__':run()
