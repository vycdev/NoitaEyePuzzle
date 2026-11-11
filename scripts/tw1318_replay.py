"""Read-only replay of sealed READERBR puzzle receipts; no solver or time gate."""
import os,sys
sys.dont_write_bytecode=True
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[name]='1'
import ast,hashlib,json,math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/tw1318';R=ROOT/'results/readerbr_1318_20261111'
def read(p):return json.loads(Path(p).read_text())
def pin(p):
    p=Path(p);return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def extract(path,names):
    nodes=[v for v in ast.parse(Path(path).read_text()).body if isinstance(v,(ast.FunctionDef,ast.ClassDef)) and v.name in names]
    assert {v.name for v in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
def run():
    for p in read(ROOT/'results/tcreaders_1313_20261111/PROTOCOL.json')['pins']:assert pin(ROOT/p['path'])==p
    for protocol in ('STAGE1_PROTOCOL','STAGE2_PROTOCOL'):
        for item in read(R/(protocol+'.json'))['pins']:assert pin(ROOT/item['path'])==item
    extract(ROOT/'scripts/tq1283_common.py',{'readers','inverse','defect'})
    extract(ROOT/'scripts/tr1313_common.py',{'legal','encrypt','decrypt','rotate_key'})
    extract(ROOT/'scripts/tw1318_common.py',{'certificate'})
    extract(ROOT/'scripts/tr1313_audit.py',{'physical','projection'})
    checked=0;chars=0
    for stage in ('STAGE1','STAGE2'):
        seals=read(R/(stage+'_SEAL.json'))['rows'];grades=read(R/(stage+'.json'))['rows']
        for row in grades:
            tag=row['tag'];seal=next(v for v in seals if v['tag']==tag);ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json')
            assert pin(ip)==seal['input'] and pin(op)==seal['output']
            p=read(ip);out=read(op)
            if 'key' not in out:assert not row['certified'];continue
            assert physical(p,out['key'],out['plaintext'])==certificate(p,out['key'],out['plaintext'])==row['certified']==out['certificate']
            if stage=='STAGE2':
                z=projection(p,out['key']);assert z['plaintext']==out['plaintext']
                for f in ('lm','objective'):assert abs(z[f]-out[f])<1e-7
                for f in ('reader_hits','crib_hits'):assert z[f]==out[f]
            i=int(tag.split('_')[1]);ap=G/'answers'/(f'exact_{i}.json' if stage=='STAGE1' else f's1_{i}_{"en" if i<2 else "fi"}_unknown.json');ans=read(ap)
            correct=sum(x==y for t,r in zip(out['plaintext'],ans['plaintext']) for x,y in zip(t,r));assert correct==row['characters_correct']
            hit=max(sum((x+h)%43==y for x,y in zip(out['key']['readers'],ans['key']['readers'])) for h in range(43));assert hit==row['readers_up_to_rotation']
            assert row['success']==(row['certified'] and correct>=1007)
            checked+=1;chars+=1027
    for row in read(R/'READER_EQUIVALENCE.json')['rows']:
        i=row['plant'];p=read(G/'inputs'/f'exact_{i}_supplied.json');ans=read(G/'answers'/f'exact_{i}.json');out=read(G/'outputs'/f'equivalence_{i}.json')
        assert physical(p,out['key'],out['plaintext']) and certificate(p,out['key'],out['plaintext'])
        assert out['key']['q']==ans['key']['q'] and out['key']['T']==ans['key']['T']
        absent=set(range(27))-set(sum(ans['plaintext'],[]));assert 0 not in absent
        assert math.factorial(len(absent))==row['certified_reader_layout_lower_bound']
        assert all(j in absent for j in range(27) if out['key']['readers'][j]!=ans['key']['readers'][j])
        checked+=1;chars+=1027
    for p in read(R/'BULK_MANIFEST.json')['files']:assert pin(ROOT/p['path'])==p
    print(json.dumps(dict(status='PASS',sealed_or_equivalent_keys=checked,characters=chars,read_only=True,solver_calls=0)))
if __name__=='__main__':run()
