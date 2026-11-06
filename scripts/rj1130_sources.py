"""Inherited1054/1076 prose builder and strict null law in owned paths."""
from rj1130_engine import *
import urllib.request,unicodedata,shutil,ctypes
import numpy as np
ALPH='abcdefghijklmnopqrstuvwxyz '
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8] and j in [4,6,7,8] else 5
TREE=[(i,j,fork(i,j)) for i in range(9) for j in range(i+1,9)]
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def pattern(xs):
    d={};return [d.setdefault(x,len(d)) for x in xs]
ABC=ALPH
defs(ROOT/'scripts/ct1085_sources.py',{'fetch'},globals())
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
def base_source(seed,corpus):
    ns=dict(globals());tree=ast.parse((ROOT/'scripts/rt1065_controls.py').read_text())
    nodes=[z for z in tree.body if isinstance(z,ast.FunctionDef) and z.name in ['opening','lcp','plaintext'] or isinstance(z,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='COPIES' for t in z.targets)]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'inherited1054_builder1125','exec'),ns)
    return ns['plaintext'](seed,corpus),ns['COPIES']
def strict_null(parent,seed):
    hits=independent_detect(parent);fixed=[set(range(max(fork(min(i,j),max(i,j)) for j in range(9) if i!=j)+1)) for i in range(9)]
    for b in [0,1]:fixed[b].update(range(49))
    for h in hits:
        for b,t in [(h['i'],h['s']),(h['j'],h['u'])]:fixed[b].update(range(max(0,t-1),min(len(parent[b]),t+h['n']+1)))
    locked=[dict(body=b,clocks=[t,t+1],glyph=a) for b,row in enumerate(parent) for t,(a,c) in enumerate(zip(row,row[1:])) if a==c and {t,t+1}<=fixed[b]]
    if locked:raise ValueError(json.dumps(dict(status='NULL_LAW_INFEASIBLE',seed=seed,locked_double_witnesses=locked,no_redraw=True)))
    ns=dict(globals());defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns)
    return ns['make_null'](None,parent,seed,truth=None)
def fresh_sources():
    res=read(R/'RESERVATIONS1130.json');inv=read(G/'freshness_inventory.json');old=set(inv['hashes']);chosen=[];rejected=[]
    for bid in res['reserved_ids'][:80]:
        clock('source_preflight',book=bid);assert bid not in inv['ids']
        try:
            b=fetch(bid);assert not {b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']}&old,'Previously used public source hash';chosen.append(b)
        except Exception as e:rejected.append(dict(book=bid,error=repr(e)))
        write(R/'PILOT_SOURCES1130.json',dict(books=chosen,used_ids=[b['book'] for b in chosen],rejected=rejected,before_plants=True))
        if len(chosen)==4:break
    if len(chosen)!=4:raise RuntimeError('PUBLIC_SOURCE_PREFLIGHT_EXHAUSTED')
    res['used_ids']=[b['book'] for b in chosen];write(R/'RESERVATIONS1130.json',res);return chosen
def language():
    def locate(rel):
        for lane in [3,1,2,*range(4,16)]:
            root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}');p=root/rel
            if p.exists():return p
        fallback=ROOT/rel.replace('generated/fs1076/books/','generated/m91w1117/books/');
        if fallback.exists():return fallback
        raise FileNotFoundError(rel)
    sel=read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json');source=locate(sel['table']['path']);expected=read(R/'PINS1130.json')['selector_table_sha256'];assert sha(source)==expected;shutil.copyfile(source,G/'selector27.bin')
    sr=read(ROOT/'results/free_select_1076_20261105/SCORER1076.json');pins=[]
    for bid in [11,84]:
        src=locate(f'generated/fs1076/books/TRAIN{bid}.txt');shutil.copyfile(src,G/f'books/TRAIN{bid}.txt');pins.append(dict(source=str(src),copy=pin(G/f'books/TRAIN{bid}.txt')))
    src=locate(sr['table']['path']);assert sha(src)==sr['table']['sha256'];shutil.copyfile(src,G/'lm27.npy')
    write(R/'LANGUAGE1130.json',dict(selector_metadata=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),selector_table=pin(G/'selector27.bin'),A27_v3_metadata=pin(ROOT/'results/free_select_1076_20261105/SCORER1076.json'),A27_v3_table=pin(G/'lm27.npy'),training=pins,report_only=True))
_READ=None
def model():
    global _READ
    if _READ is None:
        texts=[(G/f'books/TRAIN{b}.txt').read_text() for b in [11,84]];counts=collections.Counter(w for text in texts for w in text.split());pairs=collections.Counter((a,b) for text in texts for a,b in zip(text.split(),text.split()[1:]))
        _READ=dict(counts=counts,pairs=pairs,total=sum(counts.values()),V=len(counts),lp=np.load(G/'lm27.npy'),base=dict(ngram_floor=-2007.5453470565105,word_ceiling=2076.646370214399),rule=dict(alpha=1,llr_floor=-2.5039815487179156,repeat_ceiling=.07380952380952381,ascending_ceiling=.6561797752808989))
    return _READ
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())

def plant(m,case,seed,free=False):
    books=read(R/'PILOT_SOURCES1130.json')['books'];b=books[case%4];corpus=(ROOT/b['normalized']['path']).read_text().strip()
    (pt,windows),copies=base_source(seed,corpus)
    feasible=[r for r in read(R/'REJOIN1130.json')['rows']if r['model']==m and r['strong']['status']=='FEASIBLE']
    rng=random.Random(seed);k=feasible[case%len(feasible)]['mechanical'] if feasible else case%4
    if feasible:
        witness=next(r['strong']['first49_plaintext']for r in feasible if r['mechanical']==k)
        for j in [0,1]:pt[j][:49]=witness[j]
        pt[2][:24]=pt[0][:24];pt[2][24]=next(a for a in range(27)if a not in [pt[0][24],pt[1][24]])
        for j in range(3,9):pt[j][:2]=pt[0][:2];pt[j][2]=next(a for a in range(27)if a!=pt[0][2])
    assert all(lcp(pt[i],pt[j])==f for i,j,f in TREE)
    key=[k,rng.randrange(1,83),rng.randrange(83)];ct=encode(m,key,pt)
    assert not feasible or [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK
    assert literal_encode(m,key,pt)==ct and literal(m,key,ct)==pt
    if free:
        naming=list(range(83));rng.shuffle(naming);base=encode(m,[k,1,0],pt);ct=[[naming[g]for g in row]for row in base];key=dict(mechanical=k,naming=naming)
    return dict(model=m,seed=seed,key=key,plaintext=pt,ciphertext=ct,book=b['book'],windows=windows,copies=copies,source_qualification='Natural-prose windows and inherited1054copied spans; first49 E1/W1 replaced by independently verified synthetic REJOIN1130 witness, other opening prefixes repaired literally. Not unedited prose and not a language-recovery gate.')
