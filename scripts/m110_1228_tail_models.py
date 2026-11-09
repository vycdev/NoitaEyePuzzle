"""Prospective non-copy repairs: global fields, length beats and physical seams.

Parameters are public mechanical hypotheses, never fitted glyph names. None is
a window chart or a copied-cell release. Parameter extensions earn no new-idea
quota credit beyond the original twelve designs.
"""
from m110_1228_sources import *
MODELS={}
def proposal(i):
    family=('FIELD','BEATTY','ROW_STITCH','END_DISTANCE','LENGTH_REMAINDER','ROW_TURN')[i%6]
    n=i//6+1
    d=dict(name=f'TAIL{i:03d}_{family}_{n}',family=family,parameter=n,kind='TAIL',index=100+i,route='a',
           atlas_index=(10,2,10,2,10,2)[i%6],keys=list(range(16)),mechanical_count=16,naming_count=math.factorial(83),
           paid_mechanical_bits=4,paid_naming_bits=math.lgamma(84)/math.log(2),non_copy=True,new=False,
           mechanism='Public '+family+' framing repair, parameter '+str(n),
           repair='Relaxes the over-specific field/clock premise behind EMPTY_INVERSE_NAME, while retaining fullS3source equalities and every physical admission check. No source cell or isomorph window is released.',
           nearest='1228 '+('FIELD_LATCH' if family=='FIELD' else 'LENGTH_EUCLID' if family in ('BEATTY','LENGTH_REMAINDER') else 'TAIL_PALINDROME' if family=='END_DISTANCE' else 'ROW_SEAM'),
           parameter_scope='Deterministic ordered public recipe extension, not a fitted key. Each variant has its own prospective freeze, fresh plants and root cohort.')
    d['kind']=d['name'] # unique cache namespace, not a new state/key parameter
    MODELS[d['name']]=d
    return d
def boundaries(d,b):
    if d['family']=='FIELD':
        # Increasing bitmask coalesces the nine global header boundaries.
        # BOS stays fixed. This has no body-specific passage entrance.
        n=d['parameter'];return tuple([0]+[x for j,x in enumerate(fields()[1:]) if not (n>>j)&1])
    return (0,28,36)
def phase(d,b,t):
    family=d['family'];n=d['parameter']
    if family=='FIELD':return t-max(x for x in boundaries(d,b) if x<=t)
    if t<49:return t-max(x for x in (0,28,36) if x<=t)
    u=t-49
    if family=='BEATTY':return (u*(L[(b+n)%9]+n)//L[b])%137
    if family=='END_DISTANCE':return (pow(L[b]-1-t,1+n%5,137)+n*u)%137
    if family=='LENGTH_REMAINDER':return (u+(u%max(2,n+1))*(L[b]%83))%137
    co=layout()[b][t];rs=[r for r,c in co];cs=[c for r,c in co]
    if family=='ROW_STITCH':return (u+n*min(rs)+sum((j+1)*c for j,c in enumerate(cs)))%137
    if family=='ROW_TURN':return (u+n*(max(rs)-min(rs))+cs[0]-cs[-1]+sum(rs))%137
    raise ValueError(family)
def context(d,b,t,s):
    p=s//3;r=s%3;q=(p+2*r+p*r)%3
    if d['family']=='FIELD':q=(q+field(t))%3
    if d['family']=='ROW_TURN' and t>=49:
        co=layout()[b][t];q=(q+d['parameter']*(max(r for r,c in co)-min(r for r,c in co)))%3
    return q
def advance(d,b,t,s,a):return 3*(a%3)+s//3
def before(d,b,t,s):return 0 if t in boundaries(d,b) else s
def emit(d,k,b,t,s,a):return atlas(d['atlas_index'],k,phase(d,b,t))[3*a+context(d,b,t,s)]
defs(ROOT/'scripts/m110_1228_models.py',{'encode'},globals())
def replay(d,k,sigma,pt):
    out=[]
    for b,row in enumerate(pt):
        p=r=0;rr=[]
        for t,a in enumerate(row):
            if t in boundaries(d,b):p=r=0
            q=(p+2*r+p*r)%3
            if d['family']=='FIELD':q=(q+field(t))%3
            if d['family']=='ROW_TURN' and t>=49:
                co=layout()[b][t];q=(q+d['parameter']*(max(x[0] for x in co)-min(x[0] for x in co)))%3
            rr.append(sigma[atlas(d['atlas_index'],k,phase(d,b,t))[3*a+q]])
            p,r=a%3,p
        out.append(rr)
    return out
@lru_cache(maxsize=100000)
def tail_cellmap(name,key,b,t):
    d=MODELS[name];qset=(context(d,b,t,0),) if t in boundaries(d,b) else (0,1,2)
    # After one free source symbol, older=0 is reachable and q runs through
    # all three residues. Later older=0 remains reachable. Thus this exact
    # unrestricted occupied-image set needs no repeated history expansion.
    aa=atlas(d['atlas_index'],key,phase(d,b,t));out=[-1]*83;im=0
    for a in range(27):
        for q in qset:out[aa[3*a+q]]=a;im|=1<<aa[3*a+q]
    return tuple(out),im
FULL=(1<<83)-1
defs(ROOT/'scripts/m108_1216_root.py',{'matching'},globals())
src=(ROOT/'scripts/m110_1228_root.py').read_text().replace("cellmap(d['atlas_index'],d['kind'],key,b,t)","tail_cellmap(d['name'],key,b,t)")
nodes=[x for x in ast.parse(src).body if isinstance(x,ast.FunctionDef) and x.name in {'keyroot','root'}]
exec(compile(ast.Module(body=nodes,type_ignores=[]),'owned1228tail_root','exec'),globals())
def install_solver_protocol():
    # The exact encoding is shared code, but all model callbacks are task-local
    # and pinned by each prospective mini-round freeze.
    import m110_1228_solver as solver
    for n in ('phase','context','advance','before','boundaries','replay','root'):setattr(solver,n,globals()[n])
    return solver
