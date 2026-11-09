"""Pinned1216 source law plus separately identified full-S3 legal controls."""
from m110_1228_models import *
import unicodedata
PUBLIC_PATH=ROOT/'results/famdiv2_1148_20261106/OPENINGTREE1148.json'
defs(ROOT/'scripts/ic1219_stat.py',{'geometry','components','eligible'},globals())
NAMES,FORKS,EDGES=geometry()
def fork(a,b):return FORKS[min(a,b),max(a,b)]
TREE=[(a,b,f) for (a,b),f in FORKS.items()]
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
ALIGN=[54,57,60,50,52,54,56,58,60]
text=(ROOT/'scripts/ic1219_sources.py').read_text().replace('SOURCES1219.json','SOURCES1228.json')
nodes=[x for x in ast.parse(text).body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in {'Corpus','source_packet'}]
exec(compile(ast.Module(body=nodes,type_ignores=[]),'owned1228pinned_source','exec'),globals())
def book(lang,role,j=0):
    bs=[x['book'] for x in read(R/'SOURCES1228.json')['books'] if x['language']==lang and x['role']==role]
    if not bs:bs=[x['book'] for x in read(R/'SOURCES1228.json')['books'] if x['language']==lang]
    return bs[j%len(bs)]
@lru_cache(None)
def s3():return read(ROOT/'results/coreskel3_1225_20261109/SKELETON1225.json')
def checksums(d,pt):
    if d['kind']=='FLETCHER':
        for row in pt:
            row[-2]=sum(row[:-2])%27;row[-1]=sum((t+1)*a for t,a in enumerate(row[:-2]))%27
    return pt
def legal_source(d,lang,seed,role='panel',iid=False):
    rng=random.Random(seed)
    if iid:pt=[[rng.randrange(27) for _ in range(n)] for n in L];prov=dict(iid=True)
    else:pt,prov=source_packet(lang,seed,book=book(lang,role,seed))
    for cl in s3()['classes']:
        b,t=cl[0];a=pt[b][t]
        for b,t in cl:pt[b][t]=a
    checksums(d,pt)
    assert all(len({pt[b][t] for b,t in cl})==1 for cl in s3()['classes'])
    return pt,prov
