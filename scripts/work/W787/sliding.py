"""Follow-up 3. Source starts and body intervals with no word or header anchor."""
from common import *
from w787 import packets
from distance import allwords
import resource

lib=C.CDLL(str(TMP/'windows.dylib'))
for fn in (lib.triples,lib.interiors):
    fn.argtypes=[C.c_char_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p]
    fn.restype=C.c_uint64


def count(method,book,sets):
    lengths=np.array(list(map(len,sets)),dtype=np.int32)
    assert sum(max(0,int(n)-63) for n in lengths)<=512
    a=np.concatenate(sets,axis=0)
    assert a.dtype==np.uint8 and a.flags.c_contiguous and a.shape==(sum(lengths),82)
    out=np.zeros(len(lengths),np.uint64)
    work=getattr(lib,method)(book,len(book),lengths.ctypes.data,len(sets),
                             a.ctypes.data,out.ctypes.data)
    return list(map(int,out)),work


def direct(book,sets):
    result=[]
    for panel in sets:
        hits=0
        for j in range(len(book)-63):
            x=np.frombuffer(book[j:j+64],np.uint8)
            for i in range(len(panel)-63):
                if all(panel[i:i+64][x==c].all(axis=0).any() for c in set(book[j:j+64])):
                    hits+=1
        result.append(hits)
    return result


def controls(data):
    r=rng('sliding')
    checked=hits=0
    for i in range(24):
        book=bytes(r.choices(range(8),k=64+r.randrange(38)))
        sets=[]
        for n in [63,64,65,68,73]:
            a=np.zeros((n,82),np.uint8)
            for row in a:
                row[r.sample(range(82),r.choice((35,71,79)))]=1
            if n>63 and i%3==0:
                a[:,:]=1
            sets.append(a)
        gold=direct(book,sets)
        for method in ('triples','interiors'):
            assert count(method,book,sets)[0]==gold
        checked+=(len(book)-63)*sum(max(len(a)-63,0) for a in sets)
        hits+=sum(gold)
    embedded=0
    for book,idx,classes in data.values():
        for i,c in enumerate(CELLS):
            m=classes[i%9]
            cols=r.sample(range(82),len(m))
            tape=bytes(r.choices(range(2),k=113))
            text=book[104:217]
            w=physical(c,c.frame(0),text,m,cols,tape)
            tab=allwords(c,w)
            for offset in (0,15,16,49):
                # Full source alignment is uniquely specified by construction
                # for replay, but the relaxation may allow more.
                sample=text[offset:offset+64]
                expected=direct(sample,[tab[0]])
                assert expected[0]>0
                for j,method in enumerate(('triples','interiors')):
                    assert count(method,sample,[tab[j]])[0]==expected
                embedded+=1
    return dict(short_pairs=checked,short_hits=hits,embedded=embedded)


def main(method):
    other=int(method=='interiors')
    resource.setrlimit(resource.RLIMIT_CPU,(590,590))
    start=time.perf_counter()
    data=books()
    check=controls(data)
    texts={}
    for lang,(book,_,classes) in data.items():
        texts[lang]=book
        texts[lang+'-compact']=book.replace(bytes([len(classes[0])-1]),b'')
    print(method,check,flush=True)
    records={}
    totals={}
    for tag,W,cells in packets():
        hist={}
        extra=0
        for c in cells:
            if c.start!=1:
                continue
            assert all(w[1]!=c.B[0] for w in W)
            sets=[allwords(c,w)[other] for w in W]
            for lang,b in texts.items():
                key=f'{c.stop}/{c.direction}/{lang}'
                hist[key],work=count(method,b,sets)
                extra+=work
        records[tag]=hist
        totals[tag]=extra
        print(method,tag,round(time.process_time(),2),extra,sum(map(sum,hist.values())),flush=True)
    save(method,dict(tests=check,packets=records,full_rechecks=totals,
                     windows=[len(w)-64 for w in W],starts={k:len(b)-63 for k,b in texts.items()},
                     cpu_s=time.process_time(),wall_s=time.perf_counter()-start))


if __name__=='__main__':
    main(sys.argv[1])
