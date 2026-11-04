"""Separate generate, solve, seal and evaluate phases for the finite puzzle gate."""
from m71_996_common import *
import m71_996_models as M
from m71_996_native import Native
import m71_996_reference as V
from m71_996_screen import packet
from m71_996_nulls import null904
from m71_996_nullcert import certificate, independent_blocks
def compatible(): return [r['index'] for r in read(R/'SCREEN996.json')['rows'] if r['label']=='MECH_COMPATIBLE']
def eligible(): return [r['proposal'] for r in read(R/'PILOT996.json')['rows'] if r['label']=='PILOT_PASS']
def freeze_pilot():
    assert read(R/'CONTROLS996.json')['label']=='PASS'
    write(R/'PILOT_FREEZE996.json',dict(before_pilot_generation=True,proposals=compatible(),domain=[0,M.DOMAIN],calls_per_proposal='Two fresh natural-prose plants and one certified matched structural null for each plant; every call covers the entire key domain.',selection='Smallest numeric legal complete key; no crib, corpus identity, source coordinates, language score or post-answer repair.',success='Both plants recover >=98% with every residual independently certified by exact full-packet re-encryption under a legal complete key. Both nulls exhaust with zero legal keys. All four outputs per proposal and the full cohort are sealed before any answer is read. Zero residuals required if plaintext is proved unique.',identifiability='For every scalar model the unrestricted reset phase q leaves the first character of every reset body ambiguous. Choosing a different common first character a_new and q_new=q+m*(step(a_old)-step(a_new)) mod83 keeps the post-first-character state identical. It changes at most9/1027 characters and re-encrypts exactly. Thus the plaintext class is provably nontrivial; numerical-minimum-key selection is frozen before plants.',seeds=dict(source_base=996200000,key_base=996210000,null_base=996220000,formula='base+10*j+i, i=0,1; source-only feasibility retries inherit SCREEN_FREEZE996'),seconds_per_call=1200,cap_survivors=1000,files={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'scripts').glob('m71_996_*')) if p.is_file()},binaries=read(R/'BINARIES996.json'),procedural_separation='Separate invocations and input-only solver data flow within one executor; no OS/human independence claimed.'))
def generate(kind):
    assert kind in ('pilot','gate'); n=2 if kind=='pilot' else 4
    qs=compatible() if kind=='pilot' else eligible()
    assert not (R/f'{kind.upper()}_GENERATED996.json').exists(), 'NO_COHORT_RETRY'
    if kind=='gate':
        assert (R/'GATE_FREEZE996.json').exists()
        assert (R/'PUSHED_GATE_FREEZE996.json').exists()
    plan=[]; certs=[]; rows=[]
    for j in qs:
        alpha='A'+str(M.AA[j]); books=read(R/'SCREEN_SOURCES996.json')['screen_and_pilot_books'][alpha] if kind=='pilot' else read(R/'GATE_SOURCES996.json')['chosen'][alpha]
        for i in range(n):
            base=996200000 if kind=='pilot' else 996300000
            src=packet(alpha,books[i],base+10*j+i)
            key=random.Random(base+10000+10*j+i).randrange(M.DOMAIN)
            ct=M.encode(j,key,src['plaintext']); assert V.encode(j,key,src['plaintext'])==ct
            f=M.facts(ct,src)
            assert f['opening_forks']==36 and f['shifted_copies']==18 and f['doubles']==0
            name=f'{kind}_{j:02d}_{i}'
            write(G/'inputs'/f'{name}.json',dict(ciphertext=ct,proposal=j,ranges=[[0,M.DOMAIN]]))
            write(G/'answers'/f'{name}.json',dict(key=key,source=src))
            null,prod=null904(ct,base+20000+10*j+i,src['pairs'])
            assert null is not None, ('NULL_BUILD_EXTERNAL_FEASIBILITY_FAILURE',name,prod)
            ind=certificate(ct,null,prod['permutation'],extra_pairs=src['pairs'])
            assert ind['label']=='NULL_CERTIFIED', ('NULL_BUILDER_FAULT',name,ind)
            nullname=name+'_null'
            write(G/'inputs'/f'{nullname}.json',dict(ciphertext=null,proposal=j,ranges=[[0,M.DOMAIN]]))
            plan += [dict(name=name,kind='plant',proposal=j),dict(name=nullname,kind='null',proposal=j)]
            certs.append(dict(name=nullname,parent=name,production=prod,independent=ind))
            rows.append(dict(name=name,source_book=books[i],alphabet=alpha,source_seed=src['seed'],source_attempt=src['construction_attempt'],source_failures=src['source_only_failures'],facts=f,input_sha256=sha(G/'inputs'/f'{name}.json'),answer_sha256=sha(G/'answers'/f'{name}.json')))
            clock(kind+'_generation_checkpoint',proposal=j,index=i)
    write(R/f'{kind.upper()}_GENERATED996.json',dict(plan=plan,plants=rows,proposals=qs,source_only_retries=True,answers_not_read_by_solver=True))
    write(R/f'{kind.upper()}_NULL_CERTIFICATES996.json',dict(rows=certs,all_certified=True))
def solve(kind):
    assert not (R/f'{kind.upper()}_OUTPUT_SEAL996.json').exists(), 'NO_SECOND_COHORT_SOLVE'
    eng=Native(); plan=read(R/f'{kind.upper()}_GENERATED996.json')['plan']; seals=[]; calls=[]
    for p in plan:
        name=p['name']; inp=read(G/'inputs'/f'{name}.json'); outpath=G/'outputs'/f'{name}.json'
        assert not outpath.exists(), ('NO_REPEATED_CALL',name)
        write(R/f'{kind.upper()}_CALLS996.json',dict(calls=calls,pending=name))
        z=eng.run(p['proposal'],inp['ciphertext'],inp['ranges'],outpath,seconds=1200)
        assert z['complete'], ('TIME_LIMIT',name)
        selected=min(z['hits']) if z['hits'] else None
        z['selected_key']=selected
        z['selected_plaintext']=eng.codec(p['proposal'],selected,inp['ciphertext'],True) if selected is not None else None
        z['survivor_plaintext_hashes']=[digest(eng.codec(p['proposal'],k,inp['ciphertext'],True)) for k in z['hits']]
        assert selected is None or z['selected_plaintext'] is not None
        write(outpath,z); seals.append(dict(path=str(outpath.relative_to(ROOT)),sha256=sha(outpath),name=name))
        calls.append(dict(name=name,proposal=p['proposal'],kind=p['kind'],keys=len(z['hits']),seed_count=sum(r['seed_count'] for r in z['rows']),seconds=z['seconds'],complete=z['complete'],input_sha256=sha(G/'inputs'/f'{name}.json'),output_sha256=sha(outpath)))
        write(R/f'{kind.upper()}_CALLS996.json',dict(calls=calls,pending=None))
    write(R/f'{kind.upper()}_OUTPUT_SEAL996.json',dict(before_any_answer_reveal=True,procedural_separation_only=True,rows=seals,calls=len(calls),all_complete=True))
def grade(kind):
    assert not (R/f'{kind.upper()}996.json').exists(), 'NO_REGRADING'
    seals=read(R/f'{kind.upper()}_OUTPUT_SEAL996.json')
    assert all(sha(ROOT/s['path'])==s['sha256'] for s in seals['rows'])
    gen=read(R/f'{kind.upper()}_GENERATED996.json'); rows=[]
    for j in gen['proposals']:
        grades=[]; nulls=[]
        for p in gen['plan']:
            if p['proposal']!=j: continue
            name=p['name']; inp=read(G/'inputs'/f'{name}.json'); z=read(G/'outputs'/f'{name}.json')
            if p['kind']=='null':
                nulls.append(dict(name=name,keys=len(z['hits']),readable=0 if not z['hits'] else None,complete=z['complete'])); continue
            ans=read(G/'answers'/f'{name}.json'); truth=ans['source']['plaintext']; recovered=z['selected_plaintext']; k=z['selected_key']
            hits=z['hits']; independent_all=True
            for key in hits:
                text=V.decode(j,key,inp['ciphertext'])
                assert text is not None and V.encode(j,key,text)==inp['ciphertext']
            correct=sum(a==b for a,b in zip(flatten(truth),flatten(recovered))) if recovered is not None else 0
            diffs=[[b,t] for b in range(9) for t in range(L[b]) if recovered is None or recovered[b][t]!=truth[b][t]]
            reencryption=recovered is not None and V.encode(j,k,recovered)==inp['ciphertext']
            assert V.source_replay(ans['source'])==1027
            assert V.encode(j,ans['key'],truth)==inp['ciphertext']
            qualifies=correct*100>=98*1027 and reencryption and z['complete']
            # Construct a separate legal key with a changed common first letter.
            m,q,b=M.unpack(ans['key']); old=truth[0][0]; new=(old+1)%M.AA[j]
            q2=(q+m*(M.STEPS[j][old]-M.STEPS[j][new]))%83; altkey=((m-1)*83+q2)*83+b
            alt=[body[:] for body in truth]
            for body in alt: assert body[0]==old; body[0]=new
            assert V.encode(j,altkey,alt)==inp['ciphertext']
            grades.append(dict(name=name,correct=correct,total=1027,accuracy=correct/1027,exact_plaintext=correct==1027,original_key_selected=k==ans['key'],selected_key=k,legal_keys=len(hits),selected_key_in_complete_census=k in hits,independent_all_survivor_replay=independent_all,reencryption=reencryption,all_residuals_certified_ciphertext_equivalent=reencryption,residual_coordinates=diffs,qualifies=qualifies,nontrivial_plaintext_equivalence_witness=dict(key=altkey,differing_positions=9,changes_body_first_character_only=True,independent_reencryption=True)))
        passed=sum(g['qualifies'] for g in grades)
        null_ok=all(z['complete'] and z['keys']==0 for z in nulls)
        label=('PILOT_PASS' if passed==2 and null_ok else 'PILOT_FAIL') if kind=='pilot' else ('GATE_PASS' if passed>=3 and null_ok else 'GATE_FAIL')
        if not null_ok: label='LEGALITY_LOOSE'
        rows.append(dict(id='M71-'+M.IDS[j],proposal=j,label=label,qualifying=passed,exact=sum(g['exact_plaintext'] for g in grades),grades=grades,nulls=nulls,null_keys=sum(z['keys'] for z in nulls)))
        clock(kind+'_grade_checkpoint',proposal=j,label=label,qualifying=passed,exact=rows[-1]['exact'])
    write(R/f'{kind.upper()}996.json',dict(rows=rows,output_seal_sha256=sha(R/f'{kind.upper()}_OUTPUT_SEAL996.json'),all_answers_opened_after_full_cohort_seal=True,protocol='98%+provable equivalence, legal complete key, independent exact re-encryption, zero-null-key stronger rule. No retries.'))
if __name__=='__main__':
    action=sys.argv[1]
    if action=='freeze_pilot': stage('stage3_pilot_freeze',freeze_pilot)
    else: stage('stage3_'+action+'_'+sys.argv[2],lambda:{'generate':generate,'solve':solve,'grade':grade}[action](sys.argv[2]))
