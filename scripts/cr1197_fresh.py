"""Use the frozen1186 generator functions with task-local public source routing.

These functions serve Stage3 only. The wider bands use cr1197_sources instead.
AST extraction avoids old module imports and their administrative writes.
"""
import ast, functools, itertools, json, random, re, unicodedata
from cr1197_common import *
from cr1197_sources import body_text
from cr1197_stat import geometry
from cr1197_cipher import encode

def functions(path,names,ns):
    nodes=[n for n in ast.parse(path.read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)

def generator():
    books=[]
    for row in json.loads((OUT/'SOURCES1197.json').read_text())['books']:
        if row['role']!='prose':continue
        path=BULK/f'books/PG{row["book"]}.body.txt';path.write_text(body_text(row['book']))
        books.append(dict(book=row['book'],language=row['language'],body=dict(path=str(path.relative_to(ROOT)))))
    _,forks,_=geometry()
    def read(path):
        assert Path(path).name=='SOURCES1186.json',path
        return dict(books=books)
    ns=dict(lru_cache=functools.lru_cache,ABC='abcdefghijklmnopqrstuvwxyz ',ROOT=ROOT,R=OUT,
            re=re,unicodedata=unicodedata,itertools=itertools,random=random,read=read,
            L=[98,102,117,101,136,123,118,119,113],fork=lambda a,b:forks[min(a,b),max(a,b)],
            TREE=[(a,b,f) for (a,b),f in forks.items()],MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13)
    functions(ROOT/'scripts/cd1186_sources.py',{'Corpus','source_packet'},ns)
    functions(ROOT/'scripts/cd1186_model.py',{'draw'},ns)
    return ns

def plant(ns,seed,cfg,lang,tag):
    pt,provenance=ns['source_packet'](lang,seed);key,sigma=ns['draw'](seed,cfg)
    ct=encode(cfg,key,sigma,pt)
    a=dict(config=cfg,key=key,sigma=sigma,plaintext=pt,ciphertext=ct,seed=seed,language=lang,provenance=provenance)
    ap=BULK/f'answers/{tag}.json';ip=BULK/f'inputs/packet_{tag}.json'
    ap.write_text(json.dumps(a,indent=2)+'\n');ip.write_text(json.dumps(dict(ct=ct),indent=2)+'\n')
    return dict(answer=pin(ap),packet=pin(ip),seed=seed,language=lang,r=cfg['r'])
