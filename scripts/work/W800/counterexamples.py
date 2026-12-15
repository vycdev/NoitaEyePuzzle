"""Full, unprojected checks of delayed counterexamples. No witnesses on disk."""
from wide import *
from slot_check import checker
import ctypes

def verify(z,frame,blocked,score):
    assert not failures(z,blocked)
    # All panels have the same slots at reset. At every boundary of
    # their common prefix they therefore still agree on every card's
    # slot. Distinct slots cannot be identified there. The common
    # predecessor differs from every next read, even across branches.
    for p,q,n in w.TIES['opening_pairs']:
        assert z[p][:n+1-frame]==z[q][:n+1-frame] and z[p][n+1-frame]!=z[q][n+1-frame]
    seen={}
    full={}
    for p,row in enumerate(z):
        prefix=()
        prior=blocked
        for t,x in enumerate(row):
            c=t+frame
            assert prior==seen.setdefault(prefix,prior) and x!=prior
            full[p*160+c]=x
            prefix+=(x,)
            prior=x
    # The opening constraints end strictly before the first shifted
    # action. No equality is forced between the two action sets.
    assert all(full[i]==full[j] for i,j in PREFIX if i%160>=frame)
    assert max(max(i%160,j%160)+1 for i,j in PREFIX)<min(i%160 for i in LABELS)
    assert tied_run_ok(full,SPANS)
    a=join(full,EDGES,LABELS)
    b=relation(full,PAIRS)
    c=score(full)
    assert a==b and c==('joint conflict','universal conflict','compatible')[a]
    return c

def check_practice(score):
    sizes=list(map(len,w.inputs()))
    for lang,frame in it.product(['EN','FI'],(1,3)):
        r=rng('full_slots',lang,frame)
        seq,_=w.packet(lang,frame,sizes,r)
        z,_,_=w.internal(seq,lang,w.DECKS[83],frame,r)
        assert verify(z,frame,bar(w.DECKS[83],frame),score)=='compatible'

def full(route,rows,decks,aliases,inv,record,score):
    checks=Counter()
    for i,(stop,frame,d) in enumerate(aliases):
        if not record>>i&1:continue
        ranges=all_runs(frame)
        g=body(rows,frame)
        b=bar(decks[stop],frame)
        m,tr=solve(route,g,ranges,stop+d,inv,b,budget=2.)
        assert m['status']==1
        replay_delay(rows,decks,stop,frame,d,inv,tr,ranges,True)
        q=masks(stop+d,inv,len(tr))
        z=w.undo(decks[stop],frame,g,83,[q[s] for s in tr])
        checks[verify(z,frame,b,score)]+=1
    return checks

def main(route):
    dll=ctypes.CDLL(str(TMP/'slots.dylib'))
    dll.audit.argtypes=[C.c_int,C.POINTER(C.c_int),C.c_char_p,C.c_char_p]
    score=checker(LABELS,dll)
    check_practice(score)
    lib(route)
    data=packets()
    tic=time.process_time()
    null=Counter()
    prev=json.loads((OUT/('delay_'+route+'.json')).read_text())
    for (tag,rows,decks),rec in zip(data[:8],prev['packets']):
        assert tag==rec['tag']
        for h,inv,_,_,record in rec['copy_cases']:
            if record:null.update(full(route,rows,decks,phases(h,inv,0,4096),inv,record,score))
    assert sum(null.values())==sum(x['legal'] for x in prev['packets'][:8])
    cost=time.process_time()-tic
    assert cost<15
    print(route,'controls',null,cost,flush=True)
    tag,rows,decks=data[-1]
    chunks=json.loads((OUT/('wide_'+route+'.json')).read_text())['chunks']
    src=next(x for x in chunks if x['hits'][2])
    left,right=src['range']
    assert [left,right]==[8192,16384]
    tic=time.process_time()
    results=Counter()
    digest=hashlib.sha256()
    for h in range(left,right):
        for inv in [0,1]:
            aliases=phases(h,inv,0,END)
            v=one(route,rows,decks,(h,inv),aliases,4)
            digest.update(bytes(v))
            if v[2]:results.update(full(route,rows,decks,aliases,inv,v[2],score))
    assert digest.hexdigest()==src['sha256']
    assert sum(results.values())==src['hits'][2]
    cpu=time.process_time()-tic
    assert cpu<90
    print(route,'eyes',results,cpu,flush=True)
    dump('counterexamples_'+route+'.json',dict(practice=4,eyes=results,nulls=null,
         eyes_cpu=cpu,nulls_cpu=cost,range=[left,right]))

if __name__=='__main__':main(sys.argv[1])
