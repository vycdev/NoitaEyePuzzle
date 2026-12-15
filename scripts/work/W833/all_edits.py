"""Exhaustive paired fork controls, two native processes at most."""
from model import *
sys.path.insert(0,str(HERE))
from controls import fork
from concurrent.futures import ThreadPoolExecutor
import subprocess
import decision as D

def packet(lang,k,source):
    text,alpha,_=source
    r=rng(f'edits/{lang}/{k}')
    sets=list(product(CELLS,KEYS,'JS'))
    r.shuffle(sets)
    labels=[]
    cases=[]
    for i in range(2000):
        cell,key,mode=sets[i%len(sets)]
        law=lang+mode
        book=chart(law,key)
        j=r.randrange(len(text)-79)
        a=text[j:j+80]
        b=a[:20]+''.join(r.choice(alpha.replace(c,'')) for c in a[20:20+k])+a[20+k:]
        pa,pb=([book[c] for c in row] for row in (a,b))
        za,zb=(forward(p,*matrices(key)) for p in (pa,pb))
        ma,mb=(wire(cell,cell.deck,z,[cell.deck[74],66,5][:cell.h])[cell.h:] for z in (za,zb))
        observed=fork(ma,mb)
        reader='SD' if cell.rule[0]=='SD' else cell.rule[1][-2:]
        labels.append((reader,mode,key))
        B=cell.deck[:]
        prev=B[0] if cell.h==1 else 5
        if reader!='SD':
            slot=B.index(prev)
            B[0],B[slot]=B[slot],B[0]
        record=[('SD','U0','U1').index(reader),list(STOP).index(cell.stop)*2+cell.flip,
                k,len(alpha),prev,observed]+B+ma[:66]+za[:66]+pa[:66]
        record+=list(LAWS[law])+[0]*(30-len(alpha))+pb[20:24]
        record+=[ord(c)%82 for c in (key*6)[:6]]+list(invert(matrices(key)[0]))
        assert len(record)==331
        cases.append(bytes(record))
    return labels,cases

def run(tag,blob):
    t=time.perf_counter()
    raw=subprocess.check_output([G/'all_edits',tag],input=blob)
    return np.frombuffer(raw,'=i4').reshape(-1,2,42),time.perf_counter()-t

def stats(out):
    counts=out.sum(axis=0,dtype='i8')
    x=counts.sum(axis=0)
    return dict(n=len(out),total=int(counts.sum()),ranks_gone=int(counts[1].sum()),
                printed40=int(x[1:41].sum()),quick=int(x[1:5].sum()),
                transient40=int(counts[0,1:41].sum()),transient4=int(counts[0,1:5].sum()),
                hidden40=int(counts[1,41]),hist=counts.tolist())

def paired(lang,k,src,expect,pool):
    labels,cases=packet(lang,k,src)
    header=bytes(np.array([clocks(stop)[flip][:66] for stop in STOP for flip in range(2)],'u1'))
    tally=[]; runtime=np.zeros(2)
    size=2000 if k<4 else 100
    for i in range(0,len(cases),size):
        blob=header+b''.join(cases[i:i+size])
        (a,ta),(b,tb)=[t.result() for t in [pool.submit(run,tag,blob) for tag in ('A','B')]]
        assert a.shape==(size,2,42) and np.array_equal(a,b)
        assert np.all(a.sum(axis=(1,2))==(len(src[1])-1)**k)
        tally.append(a)
        runtime+=[ta,tb]
        if k==4: print(lang,k,i+size,runtime,flush=True)
    allcases=np.concatenate(tally)
    result={'all':stats(allcases)}
    for j in (0,1):
        for label in sorted({p[j] for p in labels}):
            result[label]=stats(allcases[[i for i,p in enumerate(labels) if p[j]==label]])
    for tag,v in result.items():
        assert v['ranks_gone']==expect[tag]['vanish'] and v['total']==expect[tag]['total']
    print(lang,k,runtime,{q:v for q,v in result['all'].items() if q!='hist'},flush=True)
    return dict(seconds=runtime.tolist(),cases=result,agreement_sha=sha(allcases.tobytes()))

if __name__=='__main__':
    start=time.perf_counter()
    src=S.sources()
    check=json.loads((R/'forks.json').read_bytes())['stats']
    trials={}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for k in range(1,5):
            for lang in LANGS:
                trials[lang+str(k)]=paired(lang,k,src[lang],check[lang][str(k)],pool)
                save('all_edits.json',dict(trials=trials,child_s=D.child(),**timed(start)))
