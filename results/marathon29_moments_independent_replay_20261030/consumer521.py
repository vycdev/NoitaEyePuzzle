"""Frozen scoring, semantic verification, prose and comparison consumers."""
import json, math, hashlib
from fractions import Fraction
from model521 import IDS,build

def summary(curves,books,exact=False):
    F=Fraction if exact else float
    data={}
    for name in IDS:
        lang={}
        for label in ('en','fi'):
            rows=[curves[f'{name}:{b["book"]}'] for b in books if b['language']==label]
            lang[label]=[sum((F(row[i]) for row in rows),F(0))/len(rows) for i in range(64 if not exact else 8)]
        balanced=[(x+y)/2 for x,y in zip(lang['en'],lang['fi'])]
        def stats(x):
            e=sum(x[:4])/4;l=sum(x[4:8])/4
            return {'early':e,'late':l,'ratio':None if e==0 else l/e,'status': 'PASS' if e<=F(1)/20 and ((e>0 and l*2>=e*3) or (e==0 and l>0)) else 'FAIL'}
        row={'en':stats(lang['en']),'fi':stats(lang['fi']),'balanced':stats(balanced)}
        if not exact: row.update(S2=36*sum(balanced[:32]),tail=sum(balanced[32:64])/32)
        data[name]=row
    return data

def encode(x):
    if isinstance(x,Fraction): return str(x)
    raise TypeError(type(x))
def dumps(x):return json.dumps(x,sort_keys=True,indent=2,default=encode)+'\n'
def prose(rows):
    lines=[]
    for name in IDS:
        x=rows[name];b=x['balanced'];f=x['fi']
        lines.append(f"{name}: early {b['early']:.12f}; late {b['late']:.12f}; ratio {b['ratio'] if b['ratio'] is not None else 'undefined'}; {b['status']}; S2 {x['S2']:.9f}; tail {x['tail']:.12f}; Finnish ratio {f['ratio'] if f['ratio'] is not None else 'undefined'}.")
    return '\n'.join(lines)+'\n'

def verify(snapshot,curves,exact_curves,rows,exact_rows,txt, calc, source):
    books=snapshot['books']; assert books==source(); assert len(books)==9 and len(curves)==len(exact_curves)==108
    for name in IDS:
        for A in (27,30):
            u,r=build(name,A); key=f'{name}:{A}'
            assert snapshot['actions'][key]=={'readers':r.tolist(),'actions':u.tolist()}
        for book in books:
            key=f'{name}:{book["book"]}'; assert len(curves[key])==64 and len(exact_curves[key])==8
            u,r=build(name,len(book['counts'])); f,e=calc(u,r,book)
            assert all(abs(a-b)<1e-11 for a,b in zip(curves[key],f))
            assert exact_curves[key]==[str(x) for x in e]
            for a,b in zip(curves[key],exact_curves[key]): assert abs(a-float(Fraction(b)))<1e-11
    assert dumps(summary(curves,books))==dumps(rows)
    assert dumps(summary(exact_curves,books,True))==dumps(exact_rows)
    assert txt==prose(rows)
    for n in IDS: assert rows[n]['balanced']['status']==exact_rows[n]['balanced']['status']
    return True

def compare(expected,actual,tol=1e-11):
    """Canonical historical schema: identity keyed books/arms, curves, summaries, exact."""
    assert expected.keys()==actual.keys()
    def walk(x,y,path=''):
        if isinstance(x,dict):
            assert isinstance(y,dict) and x.keys()==y.keys(),path
            for k in x: walk(x[k],y[k],path+'/'+k)
        elif isinstance(x,list):
            assert len(x)==len(y),path
            for i,(a,b) in enumerate(zip(x,y)): walk(a,b,path+'/'+str(i))
        elif isinstance(x,float): assert isinstance(y,(float,int)) and math.isfinite(y) and abs(x-y)<=tol,(path,x,y)
        else: assert x==y,(path,x,y)
    walk(expected,actual);return True
