"""Fresh-destination synthetic replay; never reopens Eye-derived inputs."""
from cm1164_common import *
def normalized(x):return json.loads(json.dumps(x,sort_keys=True))
def main():
    (G/'.gitignore').write_text('*\n')
    clock('stage4_replay_before')
    from cm1164_cohort import packet,emit as cohort_emit,independent_emit as cohort_independent
    from cm1164_measure import measure
    from cm1164_inputs import parent_null,plaintext
    from cm1164_z83 import draw,emit,independent_emit,verify
    rows=[];chars=0
    for row in read(R/'COMMUTENULL1164.json')['rows']:
        p=ROOT/row['artifact']['path'];old=read(p);new=packet(row['family'],row['index']);ms,detail=measure(new['ciphertext'])
        assert normalized(new|dict(measures=ms,detector=detail))==old
        assert new['ciphertext']==cohort_emit(new['key'],new['plaintext'])==cohort_independent(new['key'],new['plaintext'])
        rp=G/f'replay/cohort/{row["family"]}_{row["index"]}.json';write(rp,new|dict(measures=ms,detector=detail));assert pin(rp)['sha256']==row['artifact']['sha256']
        rows.append(dict(family=row['family'],index=row['index'],seed=row['seed'],exact_file_hash_replayed=True,characters=1027));chars+=1027
    planted=[];nulls=[];reflections=[]
    books=read(R/'SOURCES1164.json')['books']
    for stage in ('ladder','gate'):
        p=R/f'{stage.upper()}_INPUT_SEAL1164.json'
        if not p.exists():continue
        for row in read(p)['rows']:
            old=read(ROOT/row['answer']['path']);book=next(x for x in books if x['book']==row['book']);pt,windows=plaintext(row['seed'],(ROOT/book['normalized']['path']).read_text());key=draw(row['seed']);ct=emit(key,pt)
            assert old==dict(plaintext=pt,key=key,windows=windows,seed=row['seed'],book=row['book']);assert read(ROOT/row['input']['path'])['ciphertext']==ct==independent_emit(key,pt);verify(key,pt,ct)
            null=parent_null(ct,row['null_seed']);assert normalized(null)==read(ROOT/row['null']['path'])
            mirror=dict(n=83,A=27,reset=[key['reset'][(78-x)%83] for x in range(83)],shifts=[(-key['shifts'][26-a])%83 for a in range(27)]);mirrored=[[26-a for a in body] for body in pt];verify(mirror,mirrored,ct)
            reflections.append(dict(stage=stage,case=row['case'],correct_under_reflected_names=sum(a==b for a,b in zip(sum(pt,[]),sum(mirrored,[]))),characters=1027,exact_reencryption=True,all_shift_domains_legal=True))
            planted.append(dict(stage=stage,case=row['case'],seed=row['seed'],plaintext_and_key_replayed=True,characters=1027));nulls.append(dict(stage=stage,case=row['case'],seed=row['null_seed'],exact_replayed=True,status=null['status']));chars+=1027
    control=[]
    for case in range(6):
        seed=1164010000+case;r=random.Random(seed);k=draw(seed,5,2);pt=[[r.randrange(2) for _ in range(6)],[r.randrange(2) for _ in range(5)]];ct=emit(k,pt);verify(k,pt,ct);control.append(dict(case=case,kind='reduced',characters=11));chars+=11
    r=random.Random(1164020000);k=draw(1164020000);pt=[[r.randrange(27) for _ in range(n)] for n in L];ct=emit(k,pt);verify(k,pt,ct);chars+=1027;control.append(dict(case=0,kind='mechanism_parent',characters=1027))
    for case in range(2):
        k=draw(1164030000+case);pt=[[r.randrange(27) for _ in range(n)] for n in L];ct=emit(k,pt);verify(k,pt,ct);chars+=1027;control.append(dict(case=case,kind='full_key',characters=1027))
    pins=read(R/'PINS1164.json')['files'];supp=read(R/'PINS_SUPPLEMENT1164.json')['files'];assert all(pin(ROOT/p['path'])['sha256']==p['sha256'] for p in pins+supp)
    # Every emitted full-size solver witness is independently re-encrypted.
    witnesses=[]
    for ip in sorted((G/'inputs').glob('ladder_*_solver.json'))+sorted((G/'inputs').glob('gate_*_solver.json')):
        tag=ip.name[:-len('_solver.json')];op=G/f'outputs/{tag}.json'
        if not op.exists():continue
        o=read(op)
        if o['status']=='SAT':
            spec=read(ip);verify(o['key'],o['plaintext'],spec['ciphertext'],spec.get('crib'));witnesses.append(dict(tag=tag,characters=sum(map(len,spec['ciphertext']))))
    write(R/'REFLECTION_EQUIVALENCE1164.json',dict(status='PROVED_AND_REPLAYED',law='a maps to26-a; sigma_prime[x]=sigma[(78-x)mod83]; d_prime[a]=-d[26-a]mod83; accumulatedstate maps tos_prime=-s. Every output remains identical and all legal no-double shift domains are preserved.',proof='B[26-a]=78-B[a]. Thus sigma_prime[B[26-a]-s]=sigma[B[a]+s]. Negating and renaming every shift preserves this relation by induction. Reflection of the whole bank proves the inverse-image avoidance rule invariant.',rows=reflections,scope='Named-plaintext symmetry of ciphertext feasibility, not an all-text key alias under a fixed named source. COUNTGATEkeycountunchanged. The original frozen first-witness selector is retained; frozenA27v3isreportonly, so no posthoc orientation choice or gate regrading is performed.',Eye_not_read=True))
    write(R/'REPLAY1164.json',dict(status='PASS',cohort=rows,cohort_packets=len(rows),plants=planted,nulls=nulls,controls=control,physical_characters=chars,solver_witnesses=witnesses,reflection_certificates=reflections,original_pins_preserved=len(pins),supplement_pins_preserved=len(supp),Eye_not_reopened=True,Eye_parent_seed_replay='Performed twice inside each originalStage3constructor; its committed certificates are reused, not rerun in closeout.',command=PY+' scripts/cm1164_replay.py'))
    clock('stage4_replay_complete',physical_characters=chars,cohort_packets=len(rows))
if __name__=='__main__':main()
