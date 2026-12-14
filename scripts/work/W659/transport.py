"""Fixed-graph replication on W635's separate 256-key cohort."""
from sim import *
from audit import validate
import verify_fresh

def regenerate(lang):
    tic=time.monotonic()
    pins={Path(v['path']).name:v for v in load(OLD/'manifest.json')['bulk']}
    fresh.OUT=verify_fresh.OUT=TMP
    book=t.verse.book(lang)
    dct=lit.dictionary(lang)
    for cell in CELLS:
        if not cell.startswith(lang): continue
        tag='fresh-'+cell
        fresh.generate(tag,book,dct)
        path=TMP/(tag+'.jsonl')
        v=load(TMP/(tag+'.json'))
        assert v['data']==load(OLD/(tag+'.json'))['data']
        sha=hashlib.sha256(path.read_bytes()).hexdigest()
        assert sha==pins[path.name]['sha256']
        verify_fresh.verify(tag,(check.w.corpus(lang),dct))
        save('regen-'+tag,dict(seconds=v['seconds'],elapsed=time.monotonic()-tic,
             vectors=sha,bytes=path.stat().st_size,verify=load(TMP/('check-'+tag+'.json'))))

def matrices(tag):
    g=t.rng('flip-'+tag+'-E',0)
    words=[g.getrandbits(256) for _ in range(9999)]
    buf=(C.c_uint64*(4*len(words)))(*((b>>k)&(2**64-1) for b in words for k in (0,64,128,192)))
    return flips(tag),buf

def score_all(tag,d,data,small,big,lib):
    a=[[],[]]
    verify=[[],[]]
    for i,(key,c,r,e,order,pool) in enumerate(data):
        lab=labels(key,tag,i,d,'transport')
        matches=placebo.fast(order,lab),blind(pool,lab)
        if d<2:
            assert [list(p) for p in matches[0]]==main.match(lab,c,r)
            assert [list(p) for p in matches[1]]==fresh.blind(lab,c,r)
        for j,lst in enumerate(matches):
            deltas=[e[p]-e[q] for p,q in lst]
            if d<2: verify[j].append(deltas)
            a[j].append(sum(deltas)*(M//(len(lst) or 1)))
    out=[]
    for j,x in enumerate(a):
        tails=[]
        for i in range(0,256,64):
            block=x[i:i+64]
            if sum(map(abs,block))>=2**63:
                from math import gcd
                factor=gcd(*block)
                block=[v//factor for v in block]
            assert sum(map(abs,block))<2**63
            tails.append(native.tail(small,X(*block)))
        tails.append(lib.pooled(big,(C.c_int64*256)(*x)))
        if d<2:
            assert tails[-1]==stats635.sign(tag+'-E',verify[j])['ge']
            for i in range(4):
                assert tails[i]==stats635.sign(tag+'-E',verify[j][64*i:64*i+64])['ge']
        out.extend(tails)
    return out

native=lib
def run_transport(n=10000):
    tic=time.monotonic()
    other=C.CDLL(str(TMP/'pooled.so'))
    other.pooled.argtypes=native.tail.argtypes
    other.pooled.restype=C.c_int
    report={}
    families=[[[] for _ in range(n)] for _ in range(10)]
    for tag in CELLS:
        start=time.monotonic()
        small,big=matrices(tag)
        data=[]
        for key,v in graphs('fresh-'+tag):
            c,r=v['D']
            order=placebo.preferences(c,r)
            assert order==placebo.checkorder(c,r)
            data.append((key,c,r,v['E'][1],order,list(edges(c,r))))
        assert len(data)==256
        h=hashlib.sha256()
        for d in range(n):
            row=score_all(tag,d,data,small,big,other)
            h.update(str(row).encode())
            for col,ge in zip(families,row):
                col[d].append(ge)
        report[tag]=dict(seconds=time.monotonic()-start,digest=h.hexdigest())
        print(tag,report[tag],flush=True)
    for j,col in enumerate(families):
        mask=decide(col)
        assert all(bool(m)==(min(v)<62) for m,v in zip(mask,col))
        info=summarize(mask,10)
        validate(info['k'],n,info['interval'],10)
        name=METHODS[j//5]+'-'+str(j%5)
        report[name]=info
        print(name,info,flush=True)
    report['seconds']=time.monotonic()-tic
    save('transport',report)

if __name__=='__main__':
    if len(sys.argv)==2: regenerate(sys.argv[1])
    else: run_transport()
