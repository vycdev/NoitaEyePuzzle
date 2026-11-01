"""Production verdict/render/parser/independent physical consumer, including faults."""
import json
from math import factorial
from pathlib import Path
from transfer831 import canonical,digest
import recipes831

FILES=('SEMANTIC.json','VERDICT.json','REPORT.json')

def verify(q,result):
    n,f=q['n'],q['f'];count=int(result['count']);assert count>=0
    assert result['status']==('SUPPORTED' if count else 'ZERO')
    if not count:
        assert result['witness'] is None and result['zero'] is not None
        return 0
    assert result['zero'] is None
    w=result['witness'];assert w is not None
    initial=w['initial'];assert 0<=initial<n and (q['initial'] is None or q['initial']==initial)
    assert len(w['path'])==f+1 and len(w['ranks'])==f and len(w['wire'])==n*f
    assert w['path'][0]==initial
    inv={v:i for i,v in enumerate(q['names'])};carry=initial;wire=[]
    c=(n-1)*factorial(n-1);t=1<<(c.bit_length()-1)
    for j in range(f):
        frame=w['wire'][j*n:(j+1)*n];rel=[(inv[x]-carry)%n for x in frame]
        assert sorted(rel)==list(range(n)) and rel[0]!=0,'physical inventory/first'
        # Inversion count and separate full-order factoradic unrank, no counter.
        rank=sum(sum(y<x for y in rel[i+1:])*factorial(n-i-1) for i,x in enumerate(rel))-factorial(n-1)
        assert 0<=rank<t and rank==int(w['ranks'][j]),'retained rank'
        assert recipes831.unrank_literal(n,rank)==rel,'independent unrank'
        assert w['path'][j]==carry
        out=[q['names'][(carry+x)%n] for x in rel];wire+=out
        carry=inv[out[-1]];assert w['path'][j+1]==carry,'shared physical carry'
    assert q['final'] is None or q['final']==carry
    assert wire==w['wire'] and wire[q['start']:q['start']+len(q['crop'])]==q['crop']
    return f

def seal(root):
    data={name:dict(bytes=(root/name).stat().st_size,sha256=digest((root/name).read_bytes())) for name in FILES}
    (root/'SEAL.json').write_bytes(canonical(data));return data

def write(root,rows,discrepancy=False,capped=False):
    root.mkdir(parents=True,exist_ok=False)
    obj=dict(rows=rows,discrepancy=discrepancy,capped=capped)
    verdict=dict(status='EXACT_COMPLETION_COMPLETE',rows=len(rows),
        supported=sum(int(x['result']['count'])>0 for x in rows),
        zeros=sum(int(x['result']['count'])==0 for x in rows),
        count_sum=str(sum(int(x['result']['count']) for x in rows)),
        discrepancy=discrepancy,capped=capped)
    report=dict(verdict=verdict,rows=[dict(id=x['input']['id'],count=x['result']['count'],
                status=x['result']['status'],witness=x['result']['witness'],zero=x['result']['zero']) for x in rows])
    (root/'SEMANTIC.json').write_bytes(canonical(obj));(root/'VERDICT.json').write_bytes(canonical(verdict))
    (root/'REPORT.json').write_bytes(canonical(report));return seal(root)

def consume(root,expected):
    pins=json.loads((root/'SEAL.json').read_bytes())
    for name in FILES:
        data=(root/name).read_bytes();assert pins[name]==dict(bytes=len(data),sha256=digest(data))
    obj=json.loads((root/'SEMANTIC.json').read_bytes());v=json.loads((root/'VERDICT.json').read_bytes())
    report=json.loads((root/'REPORT.json').read_bytes())
    assert obj==dict(rows=expected,discrepancy=False,capped=False),'full semantic/input/count/zero/multiplicity comparison'
    assert v['status']=='EXACT_COMPLETION_COMPLETE' and not v['discrepancy'] and not v['capped']
    ev=dict(status='EXACT_COMPLETION_COMPLETE',rows=len(expected),supported=sum(int(x['result']['count'])>0 for x in expected),
        zeros=sum(int(x['result']['count'])==0 for x in expected),count_sum=str(sum(int(x['result']['count']) for x in expected)),
        discrepancy=False,capped=False)
    assert v==ev and report['verdict']==ev,'verdict/report discrepancy'
    er=[dict(id=x['input']['id'],count=x['result']['count'],status=x['result']['status'],
        witness=x['result']['witness'],zero=x['result']['zero']) for x in expected]
    assert report==dict(verdict=ev,rows=er),'parsed report count/zero/witness mismatch'
    checks=sum(verify(x['input'],x['result']) for x in expected)
    return dict(rows=len(expected),supported=ev['supported'],zeros=ev['zeros'],witness_frame_checks=checks)
