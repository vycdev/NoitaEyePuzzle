"""Rebuild all reported grades and replay completed witnesses independently."""
from common867 import *
from physical867 import encrypt,legal,reachability_certificate
import argparse,importlib.util

def decoder():
    p=ROOT/'results/arc_parity_20261101/decoder788.py'
    spec=importlib.util.spec_from_file_location('independent788',p)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m.decode

def inverse_key(k):
    n=k['N'];actions=[]
    for pairs in k['swaps']:
        p=list(range(n))
        for x,y in pairs:p[x],p[y]=p[y],p[x]
        actions.append([(v+1)%n for v in p])
    return dict(deck=k['D'],read=k['read'],actions=actions,S=[(p+1)%n for p in range(n)],
                d=3,kind='IRREG',guard=False)

def verify(regenerate=False):
    clock('validation_before',regenerate=regenerate)
    pins=read(D/'INPUTS.json')
    for name in ('source_plan','corpora'):
        assert filepin(pins[name]['path'])==pins[name]
    historical=pins['historical_source_plan']
    if pathlib.Path(historical['path']).exists():assert filepin(historical['path'])==historical
    if (D/'SOURCE_RECIPE.json').exists():
        assert filepin(D/'SOURCE_RECIPE.json')['sha256']==pins['source_plan']['sha256']
    dec=decoder();receipts=[];rebuilt=[];null_certificates=[]
    names=['r0pilot','r0fresh','r0null','r1pilot','r1fresh','r1null','scale23','scale41']
    for name in names:
        path=D/(name.upper()+'.json')
        if not path.exists():continue
        cohort=read(path);seal=read(D/(name.upper()+'_SEAL.json'))
        for pin in seal['outputs']:
            assert filepin(pin['path'])==pin
        for row in cohort['rows']:
            ident=row['id'];folder=G/'cohorts'/name
            p=read(folder/'inputs'/(ident+'.json'))
            a=read(folder/'answers'/(ident+'.json'))
            z=read(folder/(ident+'.output.json'))
            # C++ file is the sealed selected output. The row's hash also
            # includes the separately measured controller launch-wall field.
            z['launch_wall_s']=row['launch_wall_s']
            assert digest(p)==row['input_hash']==a['packet_hash']
            assert digest(z)==row['output_hash']
            assert list(map(len,p['cipher']))==L
            assert all(x!=y for b in p['cipher'] for x,y in zip(b,b[1:]))
            truek=a['key'];legal(truek)
            certificate=reachability_certificate(p)
            if not p['null']:assert certificate is None
            elif certificate is not None:null_certificates.append(dict(id=ident,certificate=certificate))
            if regenerate:
                from source867 import draw,topology
                from run867 import null_draw
                s=a['source'];s2=draw(s['trial'],s['index'],p['A'])
                assert s==s2
                k2=build_key(867000000000+s['trial'],p['N'],p['A'])
                assert k2==truek
                c=[encrypt(k2,b) for b in s2['pt']]
                if p['null']:c=null_draw(c,s['trial']+987654321,topology())
                assert c==p['cipher']
            if p['null']:
                # Exact shared-opening and first-fork audit from the source
                # recipe; no Eye values are read.
                from source867 import topology
                original=[encrypt(truek,b) for b in a['source']['pt']]
                for i,j,f in topology():
                    assert p['cipher'][i][:f]==original[i][:f]==p['cipher'][j][:f]
                    assert p['cipher'][i][f]!=p['cipher'][j][f]
            else:
                assert [encrypt(truek,b) for b in a['source']['pt']]==p['cipher']
                correct=sum(x==y for b,ref in zip(z['plaintext'],a['source']['pt']) for x,y in zip(b,ref))
                assert correct==row['traced_correct']
            if z['status']=='SAT':
                k=read(G/'recovered'/(ident+'.json'))['key'];legal(k)
                assert [encrypt(k,b) for b in z['plaintext']]==p['cipher']
                assert [dec(c,inverse_key(k))[0] for c in p['cipher']]==z['plaintext']
                assert row['exact_reencryption']
                if not p['null']:assert correct==row['correct_characters']
            else:
                assert not row['complete'] and not row['exact_reencryption']
                assert row['correct_characters'] is None and not z['T']
            receipts.append(dict(id=ident,status=z['status'],complete=row['complete'],replay=True,regenerated=regenerate))
            rebuilt.append(row)
    # Supplied-action probes use the original input/answer pairs and separate
    # sealed output paths, and pass through the same independent witnesses.
    for unknown in (0,1,2,4,8):
        path=D/f'ORACLE{unknown}.json'
        if not path.exists():continue
        r=read(path);seal=read(D/f'ORACLE{unknown}_SEAL.json')
        for pin in seal['outputs']:assert filepin(pin['path'])==pin
        for index,row in enumerate(r['rows']):
            ident=row['id'];f=G/'cohorts'/'r1pilot';p=read(f/'inputs'/(ident+'.json'))
            a=read(f/'answers'/(ident+'.json'));z=read(G/f'oracle{unknown}_{index}.json')
            z['launch_wall_s']=row['launch_wall_s']
            assert digest(z)==row['output_hash']
            if z['status']=='SAT':
                k=read(G/'recovered'/(f'oracle{unknown}_'+ident+'.json'))['key']
                assert [encrypt(k,b) for b in z['plaintext']]==p['cipher']
                assert [dec(c,inverse_key(k))[0] for c in p['cipher']]==z['plaintext']
            receipts.append(dict(id=f'oracle{unknown}/{index}',status=z['status'],replay=True))
    controls=read(D/'CONTROLS.json');assert controls['passed']
    assert len(controls['full_key'])==12 and len(controls['tiny_exhaustive'])==4
    assert controls['corrupt_fullkey']=='UNSAT'
    write(D/('REGENERATION.json' if regenerate else 'VALIDATION.json'),dict(passed=True,rows=receipts,
          controls=controls,null_reachability_certificates=null_certificates,independent_decoder='unchanged decoder788 label-location inverse action',
          independent_reencryption='physical867 card positions; no U table',row_digest=digest(rebuilt)))
    checkpoint('regeneration_complete' if regenerate else 'validation_complete',rows=len(receipts),passed=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--regenerate',action='store_true');a=p.parse_args();verify(a.regenerate)
