"""Task-local adapter; serial calls, sealed outputs, read-only old engines."""
from cdrag985_common import *
REF = G/'reference'
REF.mkdir(exist_ok=True)
def build():
    clock('stage1_build_before')
    rows=[]
    for name,cmd in [
        ('drag985',['clang++','-O3','-Wno-unqualified-std-cast-call','-std=c++17','scripts/cdrag985_engine.cpp','-o',str(G/'drag985')]),
        ('ref972',['clang++','-O3','-std=c++17','-dynamiclib','scripts/fnc972_engine.cpp','-o',str(REF/'engine972.dylib')]),
        ('ref976',['clang++','-O3','-Wno-unqualified-std-cast-call','-std=c++17','scripts/fnrt976_engine.cpp','-o',str(REF/'engine')])]:
        t=time.monotonic();subprocess.run(cmd,check=True);charge(name,time.monotonic()-t)
        rows.append(dict(name=name,command=cmd,sha256=sha(cmd[-1])))
    seal=read(Path.home()/'code/NoitaEyePuzzle-lane3/results/fn_redteam_976_20261103/LADDER_FREEZE976.json')
    expected=seal['files']['results/fn_redteam_976_20261103/generated/engine']
    write(R/'BUILD.json',dict(builds=rows,compiler=subprocess.check_output(['clang++','--version'],text=True),ref976_expected=expected,ref976_matches=sha(REF/'engine')==expected))
    assert sha(REF/'engine')==expected
    clock('stage1_build_checkpoint')
def call(name,ct,crib,A,rule,shape=None,N=83,domain=None,canonical=True,cap=60,frontier=65536,maxhits=16,vocab=None,escape=True,truth=None,fixedword=None,allowed=None,fault=0,maxnodes=200000000):
    assert not (G/f'calls/{name}.jsonl').exists(), 'never overwrite a sealed call'
    if vocab is None:
        vocab=[[ALPH[A].index(c) for c in w] for w in (G/f'vocab/A{A}_32000.txt').read_text().splitlines()]
    if shape is None:shape=list(map(len,ct))
    args=[N,A,RULES.index(rule),len(ct),domain or A,int(canonical),cap,maxnodes,frontier,maxhits,int(escape),136,fault]
    args+=list(map(len,ct))
    for p in crib:args += [len(p)]+p
    args+=shape+sum(ct,[])+[int(allowed is not None)]
    if allowed is not None:args+=sum(allowed,[])
    args+=fixedword or [-1]*6
    args += [int(truth is not None)]
    if truth is not None:args+=sum(truth['plaintext'],[])+truth['word']+truth['q']
    args += [len(vocab)]
    for w in vocab:args += [len(w)]+w
    inp=G/f'calls/{name}.in';out=G/f'calls/{name}.jsonl'
    inp.write_text(' '.join(map(str,args))+'\n')
    t=time.monotonic();cpu0=resource.getrusage(resource.RUSAGE_CHILDREN)
    with inp.open() as fi,out.open('w') as fo:
        p=subprocess.run([str(G/'drag985')],stdin=fi,stdout=fo,stderr=subprocess.PIPE,text=True,timeout=cap+15)
    elapsed=time.monotonic()-t;cpu1=resource.getrusage(resource.RUSAGE_CHILDREN)
    charge(name,elapsed,cpu1.ru_utime+cpu1.ru_stime-cpu0.ru_utime-cpu0.ru_stime)
    rows=[json.loads(x) for x in out.read_text().splitlines()]
    assert p.returncode==0,(name,p.returncode,p.stderr)
    assert rows and rows[-1].get('summary'),(name,'native summary absent')
    summary=rows[-1];growth=[x for x in rows if x.get('growth')];hits=[x for x in rows if x.get('hit')]
    assert len(hits)==summary['hits']
    receipt=dict(name=name,input_sha256=sha(inp),output_sha256=sha(out),seconds=elapsed,native=summary,growth=growth,cap=cap,frontier_cap=frontier,shape=shape,rule=rule,A=A,N=N,crib_lengths=list(map(len,crib)),vocab_words=len(vocab),escape=escape,fault=fault,rc=p.returncode)
    # Seal before evaluation or a search outcome is used for the next stage.
    log(R/'CALLS.jsonl',receipt)
    return receipt,hits

CB=C.CFUNCTYPE(None,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int)
class Ref972:
    def __init__(self):
        self.lib=C.CDLL(str(REF/'engine972.dylib'))
        self.lib.search972.argtypes=[C.c_int,C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_double,C.c_uint64,C.c_int,CB,C.c_void_p,C.c_void_p]
    def run(self,ct,crib,A,rule,N=83,domain=None,canonical=True,allowed=None,cap=20):
        lens=list(map(len,ct));known=sum([x+[-1]*(n-len(x)) for x,n in zip(crib,lens)],[]);hits=[]
        def emit(w,q,p,n):
            flat=list(C.cast(p,C.POINTER(C.c_int))[:n]);at=0;pt=[]
            for m in lens:pt.append(flat[at:at+m]);at+=m
            hits.append(dict(word=list(C.cast(w,C.POINTER(C.c_int))[:6]),q=list(C.cast(q,C.POINTER(C.c_int))[:N]),plaintext=pt))
        st=(C.c_uint64*10)();depth=(C.c_int*len(ct))();cb=CB(emit);t=time.monotonic()
        self.lib.search972(N,A,RULES.index(rule),len(ct),ints(lens),ints(sum(ct,[])),ints(known),ints(sum(allowed,[])) if allowed else None,domain or A,int(canonical),cap,200000000,0,cb,st,depth)
        charge('reference972',time.monotonic()-t)
        return dict(exhaustive=not(st[6] or st[7]),nodes=int(st[0]),hits=len(hits)),hits

def ref976(name,ct,crib,A,rule,N=83,domains=None,fixed=None,cap=20):
    if domains is None:
        periods=[A]*6 if rule in ['T1','B2'] else [12]*6 if rule=='H2' else [3]*3+[4]*3 if rule=='H3' else [13]*6 if rule=='B3' else [16]*6
        domains=[list(range(n)) for n in periods]
    args=[N,A,RULES.index(rule),len(ct),cap,100000000,1,0]
    for d in domains:args += [len(d)]+d
    args += fixed or [-1]*N
    for row,p in zip(ct,crib):args += [len(row),len(p)]+row+p
    inp=G/f'controls/{name}_976.in';out=G/f'controls/{name}_976.jsonl';inp.write_text(' '.join(map(str,args))+'\n')
    t=time.monotonic()
    with inp.open() as fi,out.open('w') as fo:
        p=subprocess.run([str(REF/'engine')],stdin=fi,stdout=fo,stderr=subprocess.PIPE,text=True,timeout=cap+15)
    charge('reference976_'+name,time.monotonic()-t);assert p.returncode==0,p.stderr
    rows=[json.loads(x) for x in out.read_text().splitlines()];assert rows[-1].get('summary')
    hits=[dict(word=x['w'],q=x['q'],plaintext=x['text']) for x in rows[:-1]]
    return rows[-1],hits

def physical_api():
    # Read-only execution of 972's published finite specification, with a local
    # namespace in place of its common module (which owns old output paths).
    ns=dict(itertools=itertools,math=math)
    src=(ROOT/'scripts/fnc972_reference.py').read_text().replace('from fnc972_common import *','')
    exec(compile(src,'fnc972_reference_pinned','exec'),ns)
    return ns
if __name__=='__main__':build()
