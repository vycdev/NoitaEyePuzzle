"""Fast compiled-library regression after a clean W602 build. No new Eye tests."""
from common import *
from main import permute
from near import priorities,lib
from strict import costs,tiny
from verify import get
import trim
import ordered
import anylength
import anycheck
import partial
import skip

def run():
    # Normalization, both primary scanners and the main synthetic unit checks.
    head,eye,_=eyes()
    assert tiny()==get('strict')['tiny']
    assert ordered.tiny()==get('ordered')['tiny']
    assert anylength.small()==get('anylength')['positive']
    anycheck.positive()
    assert skip.tiny()==get('skip2')['tiny']
    partial.tiny()
    rand=rng('trim',0)
    for i in range(50):
        runs=[[rand.choice(['AA','AB','BA','CDE','CED','EFFD','DFEF','A','B']) for _ in range(10)] for _ in range(2)]
        z=bytes(rand.randrange(3) for _ in range(16))
        assert trim.runone(runs,z,i%2)==trim.brute(runs,z,i%2)
    print('tiny tests agree',flush=True)
    # Exact replay for the base and selected null draws with updated builds.
    books=[Book(verse(l)) for l in BOOKS]
    base=[b.windows() for b in books]
    packets=[eye]+[permute(eye,head,rng('N',i)) for i in (0,99,198)]
    baseline=get('nearcheck')
    audit=c.CDLL(str(TMP/'nearcheck.dylib'))
    audit.auditnear.restype=None
    for r in (-1,0,99,198):
        pr=priorities(books,r) if r>=0 else [None,None]
        total=[0]*4
        for p,w in enumerate(W):
            wires=b''.join(z[p] for z in packets)
            lib.setbank(len(packets),w,wires)
            for h,b in enumerate(books):
                for a in range(2):
                    windows=base[h][3][9*a+p]
                    data=ints([x for i,j,f in windows for x in (i,j)])
                    out=ints([0]*len(packets))
                    other=ints([0]*len(packets))
                    tags=ints(b.keys[a]);lens=ints(b.lengths)
                    lib.minima(b.n,lens,tags,pr[h],len(windows),data,out)
                    audit.auditnear(b.n,w,len(packets),wires,tags,lens,len(windows),data,pr[h],other)
                    assert out[:]==other[:]
                    if r<0:assert out[:]==[baseline['obs'][k][2*h+a][p] for k in (0,1,100,199)]
                    total[2*h+a]+=out[0]
        if r>=0:assert total==baseline['sums'][r]
        print('distance replay',r,total,flush=True)
    # Extra cross-check on high-multiplicity bags and distorted copies.
    rand=rng('layers',0)
    for _ in range(400):
        f=rand.randrange(2,7)
        l=rand.randrange(1,9)
        z=bytes(rand.randrange(5) for i in range(f*l))
        labels=ints([0]*f)
        sizes=ints([l]*f)
        window=ints([0,f])
        out=ints([0])
        alt=ints([0])
        lib.setbank(1,len(z),z)
        lib.minima(f,sizes,labels,None,1,window,out)
        audit.auditnear(f,len(z),1,z,labels,sizes,1,window,None,alt)
        assert out[0]==alt[0]==costs([z[i:i+l] for i in range(0,len(z),l)])[0]
    print('400 layer checks passed')
if __name__=='__main__':run()
