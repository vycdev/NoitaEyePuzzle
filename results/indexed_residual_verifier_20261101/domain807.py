"""Only frozen supplied paths; no input discovery by directory traversal."""
from itertools import product
from common807 import *
from fixtures807 import construct
OLD=ROOT/'results/interval_incidence_validator_20261101'
def supplied():
    freeze=read(OLD/'DOMAIN_FREEZE.json');out=[]
    for pin in freeze['native_pins']:
        assert digest(pin['path'])==pin
        old=read(pin['path']);out.append((old['id']+'_s'+str(old['s']),old['case'],old['L'],old['s'],old))
    for item in freeze['scaling']:
        pin=item['input_pin'];assert digest(pin['path'])==pin
        case=read(pin['path']);assert sha(case)==item['case_sha256']
        out.append(('k_'+str(item['k'])+'_s'+str(item['s']),case,item['L'],item['s'],None))
    return out
def binary_units():
    strings=[''.join(x) for n in range(6) for x in product('AB',repeat=n)]
    assert len(strings)==63
    for z,(a,b) in enumerate(product(strings,repeat=2)):
        case=construct([a,b])
        for L,s in product((1,2,3),(0,1)):yield f'b{z}_L{L}_s{s}',case,L,s
def adversarial(pilot=False):
    for m in ((48,) if pilot else (48,192)):
        shapes=[('disjoint',['A'*m,'B'*m]),('equal',['A'*m,'A'*m]),
                ('same_body',['AB'*(m//2),'','C'*m]),
                ('short',['A'*11+'B','A'*11+'C'])]
        for name,bodies in shapes:
            if name=='short':bodies=[b*(m//12) for b in bodies]
            for s in (0,3):yield f'{name}_{m}_s{s}',construct(bodies),24,s
def semantic(cert):
    fields=('runs','forced_runs','context','islands','edges','blocks','weights','links','weighted_components','parts','categories','metrics','forced_metrics')
    return {k:cert[k] for k in fields}
def historical(old,cert):
    if old is None:return
    off=[0]
    for b in old['case']['bodies']:off.append(off[-1]+len(b))
    assert sorted([i,j,a,a+d,b-a] for i,j,d,a,b in cert['runs'])==old['runs']
    for k in 'FCBOU':
        expected=sorted((off[i]+p,off[j]+q) for ((i,p),(j,q)) in old['category_edges'][k])
        assert expected==[(u,v) for u,v,label in cert['edges'] if label==k]
    convert=lambda parts:sorted(sorted(off[i]+p for i,p in g) for g in parts)
    assert [g for g in cert['parts'] if len(g)>1]==convert(old['literal_parts'])
    assert [g for g in cert['blocks'] if len(g)>1]==convert(old['forced_parts'])
    assert cert['metrics']=={k:old['row'][k] for k in ('R','J','M','largest')}
    assert cert['forced_metrics']==old['forced_metrics']
