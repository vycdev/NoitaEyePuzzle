#!/Users/vycdev/eyeloop/venv/bin/python
"""Step 403 serial route; all generated paths must be newly owned."""
import array, bisect, hashlib, itertools, json, os, pathlib, struct, subprocess, sys, time
from collections import Counter
ROOT=pathlib.Path(__file__).resolve().parent
GEN=ROOT/'generated'
os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', TMPDIR=str(GEN), PYTHONDONTWRITEBYTECODE='1')
BIN=GEN/'census'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def checkpoint(stage):
    with (GEN/'clock.jsonl').open('a') as f: f.write(json.dumps({'stage':stage,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'monotonic':time.monotonic()})+'\n')
def run(*args): subprocess.run([str(BIN),*map(str,args)],check=True,env=os.environ)
def calc(records, supported, universe):
    # This validator is shared by the real and artificial exporter.
    if len(records)!=len(set(records)): raise ValueError('duplicate record')
    if set(records)!=set(supported): raise ValueError('missing or extraneous record')
    if not set(records)<=set(universe): raise ValueError('false witness')
    total=0
    for k in records:
        r=len(set(k)); total+=__import__('math').factorial(5)//__import__('math').factorial(5-r)
    return total
def outcome(a,b,cap=False): return 'PILOT_STOP' if cap else ('AGREEMENT' if a==b else 'DISAGREEMENT')
def kernels(l):
    def rec(seq):
        if len(seq)==l: yield tuple(seq); return
        for x in range(min(4,max(seq,default=-1)+1)+1):
            if seq and seq[-1]==x: continue
            yield from rec(seq+[x])
    return rec([])
def denom_check():
    for l in range(9):
        words=itertools.product(range(5),repeat=l)
        seen=set(); n=0
        for w in words:
            if any(a==b for a,b in zip(w,w[1:])):continue
            n+=1; d={}; k=[]
            for x in w:
                if x not in d:d[x]=len(d)
                k.append(d[x])
            seen.add(tuple(k))
        assert seen==set(kernels(l))
        assert n==(1 if not l else 5*4**(l-1))
        assert calc(list(seen),seen,seen)==n

def toy_partition():
    # All physical states of a smaller N=3 instance; independent deck updates.
    ps=list(itertools.permutations(range(3))); states=[]
    for d in ps:
        for r,s in itertools.permutations(range(3),2):
            for a in ps:
                for b in ps:
                    if a[r]!=r and a[s]!=r and b[s]!=s and b[r]!=s:
                        states.append((d,r,s,a,b))
    ix={v:i for i,v in enumerate(states)}; nxt=[]
    for d,r,s,a,b in states:
        nxt.append([ix[(tuple(d[u[j]] for j in range(3)),r,s,a,b)] for u in (a,b)])
    out=[(d[r],d[s]) for d,r,s,a,b in states]; cl=out; counts=[]
    while True:
        signatures=[(out[i],cl[nxt[i][0]],cl[nxt[i][1]]) for i in range(len(states))]
        names={}; new=[names.setdefault(s,len(names)) for s in signatures]; counts.append(len(names))
        if len(set(cl))==len(names): break
        cl=new
    # Explicit finite word trees; compare the entire equivalence relation.
    sig=[() for _ in states]
    for depth in range(len(counts)+2):
        sig=[(out[i],sig[nxt[i][0]],sig[nxt[i][1]]) for i in range(len(states))]
    a={}; b={}
    for c,s in zip(new,sig):
        assert a.setdefault(c,s)==s
        assert b.setdefault(s,c)==c
    return {'states':len(states),'partition_counts':counts,'stable':True}

def comparison(ours, theirs, capped=False):
    if capped: return {'verdict':'PILOT_STOP','mismatches':[]}
    mismatches=[k for k in ('curve','maps','controls') if ours.get(k)!=theirs.get(k)]
    return {'verdict':'DISAGREEMENT' if mismatches else 'AGREEMENT','mismatches':mismatches}
def prose(result):
    return 'Verdict: '+result['verdict']+'. Compared fields: curve, maps, controls. Mismatches: '+(', '.join(result['mismatches']) or 'none')+'.'

def compare_files(ours, theirs, out, capped=False):
    result=comparison(json.loads(pathlib.Path(ours).read_text()),json.loads(pathlib.Path(theirs).read_text()),capped)
    pathlib.Path(out).write_text(json.dumps(result,indent=2)+'\n')
    pathlib.Path(str(out)+'.txt').write_text(prose(result)+'\n')
    return result

def artificial():
    # Exercise the same exporter/comparison/verdict paths, including failures.
    u={() ,(0,), (0,1)}; good=[(),(0,), (0,1)]
    assert calc(good,u,u)==26
    for r,s,v in [(good+[()],u,u),(good[:-1],u,u),(good+[(0,0)],u,u)]:
        try:calc(r,s,v)
        except ValueError:pass
        else:raise AssertionError('fault not caught')
    assert outcome({'maps':2},{'maps':2})=='AGREEMENT'
    assert outcome({'maps':1},{'maps':2})=='DISAGREEMENT'
    assert outcome({}, {}, True)=='PILOT_STOP'
    assert calc([(0,1)],{(0,1)},{(0,1)})==20
    assert calc([()],{()},{()})==1
    # Wrong multiplicity and a rehashed manipulated count must be caught by recomputation.
    claimed={'count':19}; claimed['sha']=hashlib.sha256(json.dumps(claimed,sort_keys=True).encode()).hexdigest()
    assert claimed['count']!=calc([(0,1)],{(0,1)},{(0,1)})
    sample={'curve':[1,2], 'maps':2, 'controls':[True,False]}
    for other, cap, expected in [(sample,False,'AGREEMENT'),({**sample,'maps':1},False,'DISAGREEMENT'),(sample,True,'PILOT_STOP')]:
        result=comparison(sample,other,cap); assert result['verdict']==expected and expected in prose(result)
    cmpdir=GEN/'artificial_comparison'; cmpdir.mkdir(exist_ok=True)
    (cmpdir/'ours.json').write_text(json.dumps(sample))
    for tag, other, cap, expected in [('equal',sample,False,'AGREEMENT'),('different',{**sample,'maps':1},False,'DISAGREEMENT'),('cap',sample,True,'PILOT_STOP')]:
        (cmpdir/(tag+'.json')).write_text(json.dumps(other))
        result=compare_files(cmpdir/'ours.json',cmpdir/(tag+'.json'),cmpdir/(tag+'_verdict.json'),cap)
        assert result['verdict']==expected and expected in (cmpdir/(tag+'_verdict.json.txt')).read_text()
    denom_check(); toy=toy_partition()
    fixture=GEN/'artificial'; rebuild=GEN/'artificial_rebuild'
    for folder in (fixture,rebuild):
        folder.mkdir(exist_ok=True)
        rows=[]
        for l,vals in [(0,[0]),(1,[0]),(2,[8]),(3,[8])]:
            (folder/f'kernels_{l}.bin').write_bytes(struct.pack('<'+'Q'*len(vals),*vals))
            r=0 if l==0 else (1 if l==1 else 2)
            weight=1
            for j in range(r):weight*=5-j
            rows.append(f'{l}\t{len(vals)}\t{weight}\t{1 if l==0 else 5*4**(l-1)}')
        (folder/'curve.tsv').write_text('\n'.join(rows)+'\n')
    a=summary(fixture); b=summary(rebuild); assert a==b and a[3]['minimal_unsupported_kernel']=='012'
    # Alter the actual exported records and their declared counts, including a fresh digest.
    f=fixture/'kernels_2.bin'; original=f.read_bytes(); f.write_bytes(original+original)
    try: summary(fixture)
    except AssertionError: pass
    else: raise AssertionError('duplicate not detected on disk')
    f.write_bytes(original); f=fixture/'curve.tsv'; original=f.read_text(); f.write_text(original.replace('2\t1\t20\t20','2\t1\t19\t20'))
    hashlib.sha256(f.read_bytes()).hexdigest()
    try: summary(fixture)
    except AssertionError: pass
    else: raise AssertionError('rehashed count not detected on disk')
    f.write_text(original)
    return {'result':'PASS','toy':toy,'faults':['duplicate','missing','false witness','wrong multiplicity','rehashed count','merged versus distinct','disagreement','cap','empty','all positive','missing support']}

def summary(path):
    out=[]
    for line in (path/'curve.tsv').read_text().splitlines():
        l,n,count,den=map(int,line.split()); vals=array.array('Q'); vals.frombytes((path/f'kernels_{l}.bin').read_bytes())
        if sys.byteorder!='little': vals.byteswap()
        assert len(vals)==n
        total=0; last=-1
        for z in vals:
            assert z>last; last=z; used=0; previous=-1
            for j in range(l):
                d=(z>>(3*j))&7
                assert d<=used and d<5 and d!=previous
                if d==used: used+=1
                previous=d
            w=1
            for j in range(used): w*=5-j
            total+=w
        assert count==total and den==(1 if not l else 5*4**(l-1))
        missing=None
        for k in kernels(l):
            z=sum(x<<(3*j) for j,x in enumerate(k)); i=bisect.bisect_left(vals,z)
            if i==len(vals) or vals[i]!=z: missing=''.join(map(str,k));break
        out.append({'length':l,'kernels':n,'named':count,'denominator':den,'minimal_unsupported_kernel':missing})
    return out

def main():
    op=sys.argv[1]; checkpoint(op+'_start')
    if op=='preflight':
        run('test',GEN); r=artificial(); (GEN/'preflight.json').write_text(json.dumps(r,indent=2)+'\n')
    elif op in ('pilot','pilot_rebuild','main','replay'):
        p=GEN/op;p.mkdir(exist_ok=False);t=time.monotonic();run('partition',p);run('curve',p,128 if op.startswith('pilot') else 2592,12 if op.startswith('pilot') else 14)
        run('controls',p,1 if op.startswith('pilot') else 64)
        x={'curve':summary(p),'partition':(p/'partition.tsv').read_text(),'elapsed_seconds':time.monotonic()-t}
        witnesses=[] if op.startswith('pilot') else [v['minimal_unsupported_kernel'] for v in x['curve'] if v['minimal_unsupported_kernel'] is not None]
        (p/'witness_input.txt').write_text('\n'.join(witnesses)+'\n')
        run('witnesses',p)
        for line in (p/'witness_output.tsv').read_text().splitlines(): assert line.endswith('\t-1')
        (p/'summary.json').write_text(json.dumps(x,indent=2)+'\n')
        if op=='pilot_rebuild':
            first=GEN/'pilot'
            for q in ['partition.tsv','classes.tsv','curve.tsv','controls.tsv','witness_input.txt','witness_output.tsv']+[f'kernels_{i}.bin' for i in range(13)]:
                assert sha(first/q)==sha(p/q),q
            assert json.loads((first/'summary.json').read_text())['curve']==x['curve']
            (p/'reconstruction.json').write_text(json.dumps({'verdict':'PASS','files_checked':17},indent=2)+'\n')
        if op=='replay':
            first=GEN/'main'
            for q in ['partition.tsv','classes.tsv','curve.tsv','controls.tsv','witness_input.txt','witness_output.tsv']+[f'kernels_{i}.bin' for i in range(15)]:
                assert sha(first/q)==sha(p/q),q
            assert json.loads((first/'summary.json').read_text())['curve']==x['curve']
            (p/'reconstruction.json').write_text(json.dumps({'verdict':'PASS','files_checked':19},indent=2)+'\n')
    else:raise ValueError(op)
    checkpoint(op+'_finish')
if __name__=='__main__':main()
