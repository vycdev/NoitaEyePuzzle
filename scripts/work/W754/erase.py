"""Follow-up 3. Prove a substitution lower bound by deleting pairs of equations."""
from inputs import *

def tiny(w,z,d,k):
    # Directly enumerate all possible deletions. For two letters, within
    # every surviving context the value on each letter must be constant.
    # All contexts using both letters must then have the same difference.
    for edits in itertools.combinations(range(len(w)),k):
        cells={}
        for i,c in enumerate(w):
            if i in edits or i-d in edits:continue
            h=w[i-d] if i>=d else 2
            if cells.setdefault((h,c),z[i])!=z[i]:break
        else:
            diffs={(cells[j,1]-cells[j,0])%82 for j in range(3) if (j,0) in cells and (j,1) in cells}
            if len(diffs)<=1:return 0
    return 1

def controls(src):
    cases=[]
    def add(a,w,z,d,k,ans):
        cases.append(line([a,d,len(w),k,*w,*z,ans]))
    for w in itertools.product(range(2),repeat=6):
        for z in itertools.product((0,41),repeat=6):
            for d,k in itertools.product((1,2,3),(0,1,2)):
                add(2,w,z,d,k,tiny(w,z,d,k))
    rng=random.Random(754)
    for _ in range(2000):
        w=rng.choices(range(2),k=10)
        z=rng.choices(range(82),k=10)
        d,k=rng.randint(1,4),rng.randint(0,4)
        add(2,w,z,d,k,tiny(w,z,d,k))
    for a,text,off in src:
        for d in range(1,5):
            for j in range(4):
                pos=rng.choice(off)
                w=text[pos:pos+80]
                x=rng.sample(range(82),a)
                h=rng.choices([0,5,81],k=a+1)
                add(a,w,model(w,x,h,d),d,0,0)
                changed=bytearray(w)
                for i in [0,79]:
                    changed[i]=(changed[i]+1)%a
                add(a,w,model(changed,x,h,d),d,2,0)
                # Independent repeated context violations on a constant
                # source: 15 distinct nonzero errors needing more than 7 edits.
                add(a,bytes(80),bytes(range(80)),d,7,1)
    inp=line([len(cases)])+''.join(cases)
    log,rc=run_native([G/'erase','C'],inp)
    assert rc==0
    print(log)
    return dict(cases=len(cases),log=log,input_sha256=sha(inp.encode()))

def main(k):
    src=list(books().values())
    control=controls(src)
    tr={tag+':'+p:row for tag,q in targets().items() for p,row in zip(('E1','E4'),q)}
    data=line([len(tr)])+''.join(line(v) for v in tr.values())
    data+=''.join(lang+' '+bookbuf(b) for lang,b in zip(('EN','FI'),src))
    start=time.perf_counter()
    log,rc=run_native([G/'erase',str(k)],data)
    elapsed=time.perf_counter()-start
    print(log[-200:]);assert not rc
    out={}
    for ln in log.splitlines():
        lang,d,checks,nodes,maxnodes,cpu,*c=ln.split()
        counts=np.array(c,dtype='i8').reshape(-1,5)
        assert len(counts)==36 and int(checks)==counts.sum()
        assert np.all(counts.sum(axis=1)==len(src[lang=='FI'][2]))
        out[lang+d]=dict(counts=counts.tolist(),sum=counts.sum(axis=0).tolist(),
                       nodes=int(nodes),maxnodes=int(maxnodes),cumulative_cpu=float(cpu))
        print(lang,d,nodes,maxnodes,cpu,counts.sum(axis=0))
    assert len(out)==8
    save(f'erase{k}',dict(budget=k,input_sha256=sha(data.encode()),traces=list(tr),wall_s=elapsed,
        outcomes=['first','alternative','individual','erasure_pass','cap'],controls=control,results=out))
if __name__=='__main__':main(int(sys.argv[1]))
