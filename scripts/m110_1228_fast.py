"""Native implementation of unchanged necessary root semantics."""
from m110_1228_root import *
import ctypes as C
_lib=None
def library():
    global _lib
    if _lib is None:
        _lib=C.CDLL(str(G/'root1228.dylib'));_lib.root1228.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p]
    return _lib
@lru_cache(None)
def fastcell(index,kind,k,b,t):
    d=dict(atlas_index=index,kind=kind)
    qq=(context(d,b,t,0),) if t in boundaries(d,b) else (0,1,2)
    aa=atlas(index,k,phase(d,b,t));mp=[-1]*83;im=0
    for a in range(27):
        for q in qq:mp[aa[3*a+q]]=a;im|=1<<aa[3*a+q]
    return tuple(mp),im
@lru_cache(None)
def allmaps(index,kind,k):return (C.c_int*(1027*83))(*(a for b,n in enumerate(L) for t in range(n) for a in fastcell(index,kind,k,b,t)[0]))
def native_keyroot(d,k,ct):
    flat=sum(ct,[]);arr=(C.c_int*1027)(*flat);off=list(itertools.accumulate([0]+L))[:-1];classes=s3()['classes'];cs=[off[b]+t for cl in classes for b,t in cl];oo=list(itertools.accumulate([0]+[len(c) for c in classes]));fixed=[-1]*83
    if d['route']=='c':
        for z,g in enumerate(fixed_sigma(d)):fixed[g]=z
    out=(C.c_uint64*166)();ass=(C.c_int*83)();fail=(C.c_int*4)()
    ok=library().root1228(arr,1027,allmaps(d['atlas_index'],d['kind'],k),(C.c_int*len(oo))(*oo),len(classes),(C.c_int*len(cs))(*cs),(C.c_int*83)(*fixed),out,ass,fail)
    dom={g:int(out[2*g])|(int(out[2*g+1])<<64) for g in set(flat)}
    if ok:return dict(status='SURVIVES',key=k,minimum_domain=min(v.bit_count() for v in dom.values()),inverse_names={g:ass[g] for g in dom}),dom
    def coord(i):return next([b,i-o] for b,o in reversed(list(enumerate(off))) if i>=o)
    typ=fail[0]
    if typ==1:r=dict(constraint='EMPTY_INVERSE_NAME',cell=coord(fail[1]),glyph=fail[2])
    elif typ in (2,3):r=dict(constraint='S3_EMPTY_COMMON_RANK' if typ==2 else 'S3_SHARED_GLYPH_EMPTY',tie_class=fail[1],cells=classes[fail[1]],first_cell=coord(fail[2]),glyph=fail[3])
    else:r=dict(constraint='HALL_NAME_FAILURE',unmatched=fail[1])
    return dict(status='REJECTS',key=k,**r),dom
def keyroot(d,key,ct,source_ties=True):
    assert source_ties;return native_keyroot(d,key,ct)
defs(ROOT/'scripts/m110_1228_root.py',{'root'},globals())
def reference(d,key,ct):
    ns=globals().copy();ns['cellmap']=fastcell
    defs(ROOT/'scripts/m110_1228_root.py',{'keyroot'},ns)
    return ns['keyroot'](d,key,ct)
def checks():
    rows=[]
    for i,d in enumerate(designs()):
        pt,_=legal_source(d,'EN',1228679000+i,iid=True);k,ss=draw(1228689000+i,d);ct=encode(d,k,ss,pt)
        for key in (k,(k+1)%16) if d['route']=='a' else (0,):
            a,ad=native_keyroot(d,key,ct);b,bd=reference(d,key,ct);assert a['status']==b['status'] and ad==bd,(d['name'],key,a,b)
            rows.append(dict(name=d['name'],key=key,status=a['status'],exact_domain_agreement=True))
    dump('NATIVE_ROOT_EQUIVALENCE1228',dict(utc=utc(),rows=rows,passed=len(rows),q_proof='At a reset there is exactly state0. After one symbol, older residue0 and all three recent residues are reachable, so q takes all3values; this remains reachable later. Header checksum resets at36and all subsequent field weights are9=0mod3, so latched h=0. Every atlas is bijective. Images are exactly the original unrestricted union.',library=pin(G/'root1228.dylib')))
