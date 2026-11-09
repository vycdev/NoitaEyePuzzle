"""Copy-free necessary puzzle roots, plus precisely scoped S3 window addbacks."""
from cf1232_models import *
import ctypes as C, unicodedata
TARGETS={'HEADER_SYNDROME','LENGTH_MIRROR','LENGTH_EUCLID','ROW_SEAM','ROW_BRAID','TAIL_FLETCHER','TAIL_PALINDROME'}
FULL=(1<<83)-1
defs(ROOT/'scripts/m108_1216_root.py',{'matching'},globals())
class DSU:
    def __init__(self):self.p={}
    def find(self,x):
        x=tuple(x);self.p.setdefault(x,x)
        if self.p[x]!=x:self.p[x]=self.find(self.p[x])
        return self.p[x]
    def join(self,a,b):
        a,b=self.find(a),self.find(b)
        if a!=b:self.p[max(a,b)]=min(a,b)
    def classes(self):
        out=collections.defaultdict(list)
        for x in sorted(self.p):out[self.find(x)].append(list(x))
        return sorted(c for c in out.values() if len(c)>1)
def selected():return [d for d in designs() if d['name'] in TARGETS]
@lru_cache(None)
def original_s3():return read(ROOT/'results/coreskel3_1225_20261109/SKELETON1225.json')
def classes_for(windows=(),opening=True,mask=True):
    d=DSU()
    if opening:
        for cl in read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json')['levels']['S1']:
            for cell in cl[1:]:d.join(cl[0],cell)
    if mask:
        for t in list(range(28,32))+list(range(36,49)):d.join([0,t],[1,t])
    for j in windows:
        w=original_s3()['windows'][j]
        for t in range(w['length']):d.join([w['i'],w['start']+t],[w['j'],w['other_start']+t])
    return d.classes()
@lru_cache(None)
def cellmap(index,kind,k,b,t):
    d=dict(atlas_index=index,kind=kind)
    qq=(context(d,b,t,0),) if t in boundaries(d,b) else (0,1,2)
    aa=atlas(index,k,phase(d,b,t));mp=[-1]*83;im=0
    for a in range(27):
        for q in qq:mp[aa[3*a+q]]=a;im|=1<<aa[3*a+q]
    return tuple(mp),im
@lru_cache(None)
def allmaps(index,kind,k):return (C.c_int*(1027*83))(*(a for b,n in enumerate(L) for t in range(n) for a in cellmap(index,kind,k,b,t)[0]))
_lib=None
def library():
    global _lib
    if _lib is None:
        _lib=C.CDLL(str(G/'root1232.dylib'));_lib.root1232.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p]
    return _lib
def native_keyroot(d,k,ct,classes):
    flat=sum(ct,[]);arr=(C.c_int*1027)(*flat);off=list(itertools.accumulate([0]+L))[:-1]
    cells=[off[b]+t for cl in classes for b,t in cl];offsets=list(itertools.accumulate([0]+[len(c) for c in classes]));fixed=[-1]*83
    out=(C.c_uint64*166)();ass=(C.c_int*83)();fail=(C.c_int*4)()
    ok=library().root1232(arr,1027,allmaps(d['atlas_index'],d['kind'],k),(C.c_int*len(offsets))(*offsets),len(classes),(C.c_int*len(cells))(*cells),(C.c_int*83)(*fixed),out,ass,fail)
    dom={g:int(out[2*g])|(int(out[2*g+1])<<64) for g in set(flat)}
    if ok:return dict(status='SURVIVES',key=k,minimum_domain=min(v.bit_count() for v in dom.values())),dom
    def coord(i):return next([b,i-o] for b,o in reversed(list(enumerate(off))) if i>=o)
    typ=fail[0]
    if typ==1:r=dict(constraint='EMPTY_INVERSE_NAME',cell=coord(fail[1]),glyph=fail[2])
    elif typ in (2,3):r=dict(constraint='SOURCE_EMPTY_COMMON_RANK' if typ==2 else 'SOURCE_SHARED_GLYPH_EMPTY',tie_class=fail[1],cells=classes[fail[1]],first_cell=coord(fail[2]),glyph=fail[3])
    else:r=dict(constraint='HALL_NAME_FAILURE',unmatched=fail[1])
    return dict(status='REJECTS',key=k,**r),dom
def root(d,ct,classes,cap=600):
    tick=time.monotonic();rows=[]
    for k in d['keys']:
        if time.monotonic()-tick>=cap:return dict(status='UNKNOWN',reason='ROOT_CAP',seconds=time.monotonic()-tick,rows=rows)
        rr,_=native_keyroot(d,k,ct,classes);rows.append(rr)
    return dict(status='SURVIVES' if any(x['status']=='SURVIVES' for x in rows) else 'REJECTS',seconds=time.monotonic()-tick,keys_tested=len(rows),rows=rows,necessary_only=True)
def reference(d,k,ct,classes):
    dom={g:FULL for row in ct for g in row};maps={}
    for b,row in enumerate(ct):
        for t,g in enumerate(row):
            mp,im=cellmap(d['atlas_index'],d['kind'],k,b,t);maps[b,t]=mp;dom[g]&=im
            if not dom[g]:return False,dom
    changed=True
    while changed:
        changed=False
        for cl in classes:
            common=(1<<27)-1
            for b,t in cl:
                g=ct[b][t];mp=maps[b,t];poss=0
                for z in range(83):
                    if dom[g]>>z&1 and mp[z]>=0:poss|=1<<mp[z]
                common&=poss
                if not common:return False,dom
            for b,t in cl:
                g=ct[b][t];old=dom[g];mp=maps[b,t]
                dom[g]=sum(1<<z for z in range(83) if old>>z&1 and mp[z]>=0 and common>>mp[z]&1)
                changed|=dom[g]!=old
                if not dom[g]:return False,dom
    names,bad=matching(dom);return names is not None,dom
def checksum(d,pt):
    if d['kind']=='FLETCHER':
        for row in pt:row[-2]=sum(row[:-2])%27;row[-1]=sum((t+1)*a for t,a in enumerate(row[:-2]))%27
    return pt
def source(lang,seed,classes):
    rng=random.Random(seed);books=[b for b in read(R/'SOURCES1232.json')['books'] if b['language']==lang]
    b=books[seed%len(books)];s=(ROOT/b['body']['path']).read_text().lower();s=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode()).strip();pt=[];prov=[]
    for n in L:
        off=rng.randrange(len(s)-n);pt.append([ABC.index(a) for a in s[off:off+n]]);prov.append(dict(book=b['book'],offset=off))
    for cl in classes:
        b,t=cl[0];a=pt[b][t]
        for b,t in cl:pt[b][t]=a
    return pt,prov
def load_packets(freeze):
    pushed(freeze);meta=read(R/'PINS1232.json');out=[]
    for name,p in [('Eye',meta['Eye_metadata_only'])]+[(f'parent{i}',p) for i,p in enumerate(meta['parents_metadata_only'])]:
        pp=Path(p['path'])
        if not pp.is_absolute():pp=ROOT/pp
        raw=pp.read_bytes();assert len(raw)==p['bytes'] and sha(raw)==p['sha256']
        x=json.loads(raw);ct=x.get('ct',x.get('ciphertext'));assert list(map(len,ct))==L;out.append((name,ct))
    return out
