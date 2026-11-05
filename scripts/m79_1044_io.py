"""Task-owned packets, counters, source and null adapters. No import-time Eye I/O."""
from m79_1044_models import *
import ctypes as C
def packet(ct,q,n=83,a=27,word=None,cap=30):
    return dict(ct=ct,q=q,n=n,a=a,domains=[[v] for v in word] if word is not None else [list(range(a)),list(range(a)),[0],[0]],cap=cap)
def encode(p):
    z=[p['n'],p['a'],len(p['ct']),p['cap'],1000000,0,0,1044000000,0]
    for domain in p['domains']:z.extend([len(domain),*domain])
    z+=p['q']
    for c in p['ct']:z.extend([len(c),0,*c])
    return ' '.join(map(str,z))+'\n'
def tablepath(n=83,a=27,mutant=None):return G/f'tables/A4_N{n}_A{a}_{mutant or "normal"}.actions'
def batch(name,packets,engine='counts',brute=False,mutant=None):
    assert packets and len({(p['n'],p['a']) for p in packets})==1
    ip=G/f'inputs/{name}.in';op=G/f'outputs/{name}.jsonl'
    assert not ip.exists() and not op.exists(),name
    ip.write_text(''.join(encode(p) for p in packets));n,a=packets[0]['n'],packets[0]['a']
    cmd=[str(G/'counts'),str(tablepath(n,a,mutant))] if engine=='counts' else [str(G/'physical_checker'),'M61_A4','brute' if brute else 'root',str(tablepath(n,a,mutant)) if mutant else '-']
    before=resource.getrusage(resource.RUSAGE_CHILDREN);t=time.monotonic()
    with ip.open() as fi,op.open('w') as fo:subprocess.run(cmd,stdin=fi,stdout=fo,check=True,timeout=sum(p['cap'] for p in packets)+30)
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    out=[json.loads(line) for line in op.read_text().splitlines()];assert len(out)==len(packets)
    assert all(v['status']=='ROOT_CENSUS' for v in out)
    rec=dict(name=name,engine=engine,brute=brute,mutant=mutant,packets=len(packets),words=sum(v['words'] for v in out),input=pin(ip),output=pin(op),wall_seconds=time.monotonic()-t,cpu_seconds=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime)
    append(G/'CALLS1044.jsonl',rec);return out,rec

# Exact public source sampler, with all reads and caches redirected here.
OPEN=SHAPE;SOURCE_ALPH={'A27':ALPH};CACHE={}
_tree=ast.parse((ROOT/'scripts/hy1019_sourceplant.py').read_text())
_assign=[node for node in _tree.body if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ['TREE','TOPO','GROUPS'] for t in node.targets)]
exec(compile(ast.Module(body=_assign,type_ignores=[]),'source_constants1044','exec'),globals())
definitions(ROOT/'scripts/hy1019_sourceplant.py',['validate_framing','packet','provenance'],_source_ctx:=dict(globals()))
source_packet=_source_ctx['packet'];source_provenance=_source_ctx['provenance']
validate_framing=_source_ctx['validate_framing']
# Restore the numerical packet constructor: source functions have their own globals.
LENGTHS=L;OFF=[sum(L[:i]) for i in range(9)]
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
definitions(ROOT/'scripts/efrt959_nulls.py',['Hit','pattern','equivalent','independent_blocks','masks','certificate','arr','generate'],globals())
@functools.lru_cache(None)
def library(family='947'):
    lib=C.CDLL(str(G/'null947.dylib'))
    lib.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
    lib.discover881.argtypes=[C.c_void_p,C.c_void_p,C.c_int]
    return lib
def native_blocks(parent):
    hs=(Hit*4096)();n=library().discover881(arr(sum(parent,[])),hs,4096);assert 0<=n<4096
    return [{k:getattr(hs[i],k) for k in ['i','j','s','t','u','v','d','n','rich','literal']} for i in range(n)]
def null_packet(parent,seed,hits=None):
    hits=independent_blocks(parent) if hits is None else hits
    child,cert=generate(parent,seed,'947',hits)
    assert cert['label']=='NULL_CERTIFIED',cert
    return child,cert
