"""Recompute all fresh residuals with W619 index shuffles and direct membership."""
from check import rebuild,w,lit,TMP,OUT,CELLS
import ctypes as C,time,sys,json,struct
from collections import Counter

lib=C.CDLL(str(TMP/'recount.so'))
p=C.POINTER(C.c_int)
lib.recount.argtypes=[C.c_char_p,p,p]
lib.recount.restype=None
edges=(C.c_int*429)(*[x for x,y in w.edges])
out=(C.c_int*3403)()

def verify(tag,books,n=256):
    tic=time.monotonic()
    for i,line in enumerate((TMP/(tag+'.jsonl')).open()):
        key,vec=json.loads(line)
        s,raw=rebuild(tag,i,books)
        assert s==key
        for z,wire in zip('ABCDE',raw):
            words=(C.c_uint32*8)(*struct.unpack('>8I',w.seed(tag+'-M'+z,i).to_bytes(32,'big')))
            buf=C.create_string_buffer(199*1027)
            w.lib.regenerate(words,wire,w.geometry,buf)
            lib.recount(wire+buf.raw,edges,out)
            assert list(out)==vec[z][1]
            counts=Counter()
            offset=0
            for spans,length in zip(w.SPANS,w.L):
                for a,b in spans: counts.update(wire[offset+a:offset+b])
                offset+=length
            assert list(map(counts.__getitem__,range(83)))==vec[z][0]
        if i%64==63: print(tag,i+1,time.monotonic()-tic,flush=True)
    assert i==n-1
    (OUT/('check-'+tag+'.json')).write_text(json.dumps(dict(seconds=time.monotonic()-tic,
        packets=n*5,graphs=n*1000,verifiedResiduals=n*5*3403))+'\n')

if __name__=='__main__':
    for lang in sys.argv[1:]:
        books=w.corpus(lang),lit.dictionary(lang)
        for tag in CELLS:
            if tag.startswith(lang): verify('fresh-'+tag,books)
