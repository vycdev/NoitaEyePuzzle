"""One coherence auditor, applied to every kind of pre-production fixture."""
from core738 import *
from controls738 import fixtures,independent_roots
from fractions import Fraction
def coherent(f):
    kind=f['kind'];result=dict(id=f['id'],kind=kind)
    if kind in ('physical','metric'):
        truth=f['truth'];other=f.get('other',truth);A=f['A']
        assert list(map(len,truth))==list(map(len,other))
        assert set(x for b in truth+other for x in b)<=set(range(A))
        d,naming=alignment([x for b in truth for x in b],[x for b in other for x in b],A)
        assert metric(truth,other,A)['changed']==d
        if 'changed' in f:assert d==f['changed']
        if 'key' in f:
            assert legal(f['key']) and encode(f['key'],truth)==physical(f['key'],truth)
        if 'other_key' in f:
            assert legal(f['other_key']) and physical(f['other_key'],other)==encode(f['key'],truth)
        result.update(changed=d,total=sum(map(len,truth)))
    elif kind=='verdict':assert finalize(f['data'])==f['expected']
    elif kind=='stage4':assert stage4_label(f['rows'],f['n9'])==f['expected']
    elif kind=='timer':
        out=f['output'];assert out['complete'];ts=[r['found_seconds'] for r in out['classes']]
        assert ts==sorted(ts) and all(out['encoding_seconds']<=t<=out['seconds'] for t in ts)
        assert all(v>=0 for v in out['costs'].values()) and sum(out['costs'].values())<=out['seconds']+.01
    elif kind=='enumeration':
        a,b=f['files'];maps=[]
        for file in (a,b):
            d={}
            for line in Path(file).read_text().splitlines():
                fields=line.split('\t');d[fields[0],fields[1]]=int(fields[2]);assert int(fields[2])>0
            maps.append(d)
        assert maps[0]==maps[1];result['coefficient_cells']=len(maps[0])
    elif kind=='trend':
        from tables738 import exact_rank_growth
        vals=f['short']+f['long'];n=len(vals);ranks=[2*sum(w<v for w in vals)+sum(w==v for w in vals)+1 for v in vals]
        obs=sum(ranks[len(f['short']):]);assign=list(itertools.combinations(range(n),len(f['long'])))
        p=Fraction(sum(sum(ranks[j] for j in ii)>=obs for ii in assign),len(assign))
        assert Fraction(exact_rank_growth(f['short'],f['long'])['p'])==p
    else:raise ValueError(kind)
    return dict(**result,status='PASS')
def main():
    clock('coherence_all_fixtures_before');cases=[]
    for f in fixtures():cases.append(dict(**f,kind='metric'))
    for f in read('FINALIZER_FIXTURES.json'):cases.append(dict(**f,kind='verdict'))
    from source_bounds import old
    for r in read('CONTROLS.json')['root_key_fixtures']:
        A,j=r['A'],r['fixture'];p=old.params(83,A);p.update(f=A,m=1);k=old.make_key(p,random.Random(738010000+A*100+j));a=j%A
        text=[[a]+[(t+b)%A for t in range(1,12)] for b in range(9)]
        assert len(independent_roots(k,a))==r['expected']==r['found']
        cases.append(dict(id=f'root{A}_{j}',kind='physical',truth=text,A=A,key=k))
    for r in read('CONTROLS.json')['planted_twists']:
        j,A=r['id'],r['A'];k=constructed(83,A);rng=random.Random(738020000+j);k['deck']=rng.sample(range(83),83);p=old.params(83,A)
        while True:
            src=old.source(p,rng)
            if src is not None:break
        text=src['pt'];h=symmetry(k,(0,1));kk,pt=twist(k,text,(0,1),h)
        cases.append(dict(id=f'twist{j}',kind='physical',truth=text,other=pt,A=A,key=k,other_key=kk,changed=r['changed']))
    f=read('generated/factory_fixture.json')[0];cases.append(dict(id='factory661',kind='physical',truth=f['plaintext'],A=f['key']['a'],key=f['key']))
    for tag in (463000000,463000006):
        out=read(f'generated/solver/control738_{tag}.output.json');packet=read(f'generated/solver/packet{tag}.input.json')
        cases.append(dict(id=f'timer{tag}',kind='timer',output=out))
        for j,r in enumerate(out['classes']):
            text=split(r['plaintext'],packet['params']['lengths']);assert physical(r['key'],text)==packet['ciphertext']
            cases.append(dict(id=f'SAT{tag}_{j}',kind='physical',truth=text,A=packet['params']['a'],key=r['key']))
    for name in ('tiny738','saved_witness738'):
        cases.append(dict(id=name,kind='enumeration',files=[str(ROOT/f'generated/packets/{name}.tsv'),str(ROOT/f'generated/packets/{name}.brute.tsv')]))
    for i,(short,long) in enumerate([([1,2],[3,4]),([1,1],[2]),([2,2],[2,2]),([5],[1,2,3])]):cases.append(dict(id=f'trend{i}',kind='trend',short=short,long=long))
    for want,count,share in [('COST_IN_CERTIFICATION',6,.8),('FIRST_CLASS_USEFUL',6,.2),('DISCOVERY_CAPPED',2,.8),('MIXED',4,.8)]:
        cases.append(dict(id=want,kind='stage4',rows=[dict(best_G=1 if j<count else .1) for j in range(8)],n9=[dict(after_useful_share=share)],expected=want))
    cases.append(dict(id='NOT_RUN',kind='stage4',rows=[],n9=[],expected='NOT_RUN'))
    receipt=[coherent(f) for f in cases];save('COHERENCE_AUDIT.json',dict(status='PASS',fixtures=len(cases),rows=receipt,checkpoint=clock('coherence_all_fixtures_checkpoint')))
    x=read('CONTROL_CHECKLIST.json');x['items'].append(dict(name='all_fixture_generic_coherence',status='DONE',receipt='COHERENCE_AUDIT.json',sha256=digest(ROOT/'COHERENCE_AUDIT.json')));save('CONTROL_CHECKLIST.json',x)
    print('COHERENCE PASS',len(cases),flush=True)
if __name__=='__main__':main()
