"""Compare the standalone possible-reader lists and check a relaxation boundary."""
from base import *
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import frontier
import variable

def review():
    tiny=Model('',bytes(range(7)),bytes([1,2,3,4,5,6,0]),bytes(range(7)),())
    t=bytes([0,0,0])
    w=bytes([0,2,5])
    relaxed,exact,n=variable.oracle(tiny,t,w,2)
    assert relaxed and not exact
    assert variable.check(tiny,2,t,[0],w,[1.,1.])[0]==b'\1'
    reference=frontier.load('frontier')['packets']['full/word']['cells']
    witness=frontier.load('certificate')['reader_sets']
    rows,_=old.common.messages()
    count=0
    start=time.process_time()
    for a,(book,starts,_) in books().items():
        ix=frontier.Masks(a,book,starts,64)
        for m in menu()[0]:
            for f in (1,3):
                name=f'{a}/{m.name}/c{f}'
                data=[]
                for p,side in enumerate((0,6)):
                    best=C.create_string_buffer(83)
                    size=frontier.mod.frontier(ix.ptr,book,ix.off,len(ix.off),rows[side][f:f+64],
                                               m.b,m.s,m.q,83,a,*m.steps,64,0,best,10.)
                    assert size==reference[name][0]
                    for k in (61,62,64):
                        assert [i for i,v in enumerate(best.raw) if v>=k]==witness[name][p][str(k)]
                        count+=len(best.raw)
                    data.append(best.raw)
                assert sha(b''.join(data))==reference[name][3]
    results=dict(slot_checks=count,relaxed=relaxed,exact=exact,tiny_assignments=n,
                 cpu=time.process_time()-start)
    save('review',results)
    print(results)
if __name__=='__main__': review()
