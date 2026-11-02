"""Pinned detector/merger, excluded-book language prior and source audit."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common874 import *
import ctypes as C, ast, collections
import numpy as np
from source874 import BOOKFILE, PLAN
class Hit(C.Structure):
    _fields_=[(x,C.c_int) for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
def detector(cipher):
    lib=C.CDLL(str(G/'core751.dylib'));lib.discover.argtypes=[C.POINTER(C.c_int),C.POINTER(Hit),C.c_int]
    hs=(Hit*4096)();v=(C.c_int*1027)(*sum(cipher,[]));n=lib.discover(v,hs,4096);assert n>=0
    hits=[dict(i=h.i,j=h.j,offset=h.d,start=h.s,end=h.t) for h in hs[:n]]
    # Execute only the exact pure merge function; none of its module imports.
    path=ROOT/'results/restart_anatomy_20261031/kernel768.py';tree=ast.parse(path.read_text());fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='merge')
    ns=dict(collections=collections);exec(compile(ast.Module(body=[fn],type_ignores=[]),str(path),'exec'),ns)
    merged=ns['merge'](hits)
    eq=sorted({(h['i'],t,h['j'],t+h['offset']) for h in merged for t in range(h['start'],h['end'])})
    return dict(hits=hits,merged=merged,eq=[list(x) for x in eq])
def constraints(p,config):
    if config in ('BASE','P'):return []
    if config=='PO':
        out=[]
        def pos(i):return next((b,i-o) for b,(o,n) in enumerate(zip(OFF,L)) if o<=i<o+n)
        for group in PLAN['groups']:
            for t in group[1:]:out.append([*pos(group[0]),*pos(t)])
        return out
    return p.get('detected',detector(p['cipher'])['eq'])
MODELS={}
def model_for(p,wrong=False,leak=False):
    books=read(BOOKFILE);lang=p['source_language'];lang=('fi' if lang=='en' else 'en') if wrong else lang
    selected=[b for b in books if b['language']==lang and (b['book']==p['source_book'] if leak else b['book']!=p['source_book'])]
    if not selected:raise ValueError('empty training split')
    split=[b['book'] for b in selected];name=digest([lang,p['source_book'],split])[:16];path=G/'models'/(name+'.bin')
    if path.exists():return path
    A=27;counts=[np.zeros((A,)*n,dtype=np.int64) for n in range(1,5)];alphabet='abcdefghijklmnopqrstuvwxyz '
    for b in selected:
        text=b['text'].lower().translate(str.maketrans({'ä':'a','ö':'o','å':'a'}));seq=np.fromiter((alphabet.index(c) for c in text),np.int32)
        for n in range(1,5):
            code=np.zeros(len(seq)-n+1,np.int64)
            for j in range(n):code=code*A+seq[j:j+len(code)]
            counts[n-1]+=np.bincount(code,minlength=A**n).reshape((A,)*n)
    prob=(counts[0]+.1)/(counts[0].sum()+.1*A)
    for n in range(2,5):prob=(counts[n-1]+10*np.expand_dims(prob,0))/(counts[n-1].sum(axis=-1,keepdims=True)+10)
    path.parent.mkdir(parents=True,exist_ok=True);np.log(prob).astype(np.float64).tofile(path)
    write(path.with_suffix('.json'),dict(source_book=p['source_book'],source_language=p['source_language'],training_language=lang,training_books=split,excluded=not leak,order=3,smoothing='recursive pseudocount10, unigram .1',pin=filepin(path)))
    return path
def language_score(p,pt,wrong=False):
    path=model_for(p,wrong);a=np.fromfile(path,dtype=np.float64).reshape((27,)*4);v=[float(a[tuple(b[t-3:t+1])]) for b in pt for t in range(3,len(b))]
    return sum(v)/len(v) if v else -100.
def information():
    from study874 import make,solve,seal_grade
    clock('information_before');rows=[];den=sum(len(g)*(len(g)-1)//2 for g in PLAN['groups'])
    for i in range(16):
        p=make('info'+str(i),874100000+i,i);d=detector(p['cipher']);p['detected']=d['eq'];write(G/'inputs'/(p['id']+'.json'),p)
        flat=sum(read(G/'answers'/(p['id']+'.json'))['source']['pt'],[]);ids=PLAN['ids'];edges=[(OFF[b]+t,OFF[c]+u) for b,t,c,u in d['eq']]
        good=sum(flat[x]==flat[y] for x,y in edges);planned=sum(ids[x]==ids[y] for x,y in edges)
        parent=list(range(1027))
        def root(x):
            while parent[x]!=x:x=parent[x]
            return x
        for x,y in edges:parent[root(x)]=root(y)
        recovered=sum(root(x)==root(y) for group in PLAN['groups'] for j,x in enumerate(group) for y in group[j+1:])
        mp=model_for(p);truth=read(G/'answers'/(p['id']+'.json'))
        rows.append(dict(id=p['id'],language=p['source_language'],book=p['source_book'],hits=len(d['hits']),merged=len(d['merged']),edges=len(edges),correct=good,precision=good/len(edges) if edges else 1.,plan_edge_precision=planned/len(edges) if edges else 1.,recall=recovered/den,recall_pairs=recovered,plan_pairs=den,model=filepin(mp),model_split=read(mp.with_suffix('.json')),source_score=language_score(p,truth['source']['pt'])))
    hard=all(r['precision']==1 for r in rows)
    write(D/'INFORMATION.json',dict(rows=rows,hard_equalities=hard,choice_fixed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),precision_definition='direct detected edges true in sampled text; plan-edge precision also shown',recall_definition='fraction of all source-plan pairwise equalities in detector transitive closure',Gibbs_flatters_language=True))
    checkpoint('information_complete',hard_equalities=hard,plants=16)
if __name__=='__main__':information()
