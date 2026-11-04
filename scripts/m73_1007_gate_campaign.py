"""Fresh gate driver, copied from the preserved original pilot driver.

Adds the pre-answer R4priority/dispatch; original pilot code is never edited.
"""
from m73_1007_common import *
from m73_1007_extended import M,V,Native
from m73_1007_prepare import packet
from m73_1007_nulls import null904
from m73_1007_nullcert import certificate,independent_blocks
def compatible():return [r['index']for r in read(R/'SCREEN1007.json')['rows']if r['label']=='MECH_COMPATIBLE']
def eligible():
    rows=read(R/'PILOT1007.json')['rows']+read(R/'R4_PILOT1007.json')['rows']; passed={r['proposal']for r in rows if r['passed']}
    return [j for j in read(R/'PROPOSALS1007_ADDENDUM_R4.json')['gate_priority']if j in passed][:6]
def freeze_pilot():
    assert read(R/'CONTROLS1007.json')['label']=='PASS'
    write(R/'PILOT_FREEZE1007.json',dict(before_pilot_generation=True,proposals=compatible(),calls='2plants/2matched-null calls per compatible proposal, entire11,119,?nominal domain; no best-of-seeds replacement.',domain=M.DOMAIN,selection='Highest frozen training trigram score over complete legal keys; exact integer ties choose lowest numeric key. Retain best8witnesses and exact full legal-key count; never project illegal outputs.',qualification='2/2 recover >=98% with complete legal keys and independent exact all-message re-encryption for every residual; both nulls exhaust zero legal keys. Unique plaintext requires exact. All28outputs sealed before any answer.',seeds=dict(source='1007200000+10*j+i',key='1007210000+10*j+i',null='1007220000+10*j+i',source_feasibility='At most32 source-only attempts +1000*attempt, all failures retained; no encrypted packet redraw.'),books=[4980,2917],seconds_per_call=1200,language=read(R/'LANGUAGE1007.json'),files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('m73_1007_*'))if p.is_file()},binaries=read(R/'BINARIES1007.json'),separation='Separate processes/invocations; input-only consumer never opens answers or source windows. Same executor, no OS or independent-human blindness.'))
def generate(kind):
    assert kind in ('pilot','gate');n=2 if kind=='pilot' else 4;qs=compatible()if kind=='pilot'else eligible()
    assert not (R/f'{kind.upper()}_GENERATED1007.json').exists(),'NO_COHORT_RETRY'
    if kind=='gate':assert (R/'GATE_PUSHED1007.json').exists()
    books=[4980,2917]if kind=='pilot'else read(R/'GATE_SOURCES1007.json')['chosen']
    base=1007200000 if kind=='pilot' else 1007300000;plan=[];certs=[];attempts=[]
    for j in qs:
        for i in range(n):
            src=packet(books[i],base+10*j+i);key=random.Random(base+10000+10*j+i).randrange(M.DOMAINS[j])
            ct=M.encode(j,key,src['plaintext']);assert V.encode(j,key,src['plaintext'])==ct
            f=M.facts(ct,src);assert f['checks']['opening_forks']and f['checks']['no_adjacent_doubles']and f['checks']['shifted_isomorphs']
            name=f'{kind}_{j:02d}_{i}';ip=G/'inputs'/f'{name}.json';ap=G/'answers'/f'{name}.json'
            write(ip,dict(ciphertext=ct,proposal=j));write(ap,dict(key=key,source=src,facts=f))
            plan.append(dict(name=name,proposal=j,kind='plant',input_sha256=sha(ip),answer_sha256=sha(ap)))
            nul,c=null904(ct,base+20000+10*j+i,src['pairs']);assert nul is not None,c
            independent=certificate(ct,nul,c['permutation'],extra_pairs=src['pairs']);assert independent['label']=='NULL_CERTIFIED',independent
            nn=name+'_null';np=G/'inputs'/f'{nn}.json';write(np,dict(ciphertext=nul,proposal=j))
            plan.append(dict(name=nn,proposal=j,kind='null',input_sha256=sha(np)))
            certs.append(dict(name=nn,parent=name,proposal=j,seed=base+20000+10*j+i,independent=independent,builder=c))
            attempts.append(dict(name=name,actual_source_seed=src['seed'],attempt=src['construction_attempt'],failures=src['failures']))
    write(R/f'{kind.upper()}_NULL_CERTIFICATES1007.json',dict(rows=certs))
    write(R/f'{kind.upper()}_GENERATED1007.json',dict(before_consumer=True,plan=plan,proposals=qs,source_attempts=attempts,source_and_key_fields_not_in_consumer_inputs=True))
def solve(kind):
    gen=read(R/f'{kind.upper()}_GENERATED1007.json');eng=Native();outputs=[]
    assert not (R/f'{kind.upper()}_OUTPUT_SEAL1007.json').exists()
    for row in gen['plan']:
        name=row['name'];ip=G/'inputs'/f'{name}.json';assert sha(ip)==row['input_sha256']
        z=eng.run(name,row['proposal'],read(ip)['ciphertext'],1200)
        outputs.append(dict(name=name,path=str((G/'outputs'/f'{name}.json').relative_to(ROOT)),sha256=sha(G/'outputs'/f'{name}.json'),complete=z['complete'],kind=row['kind'],proposal=row['proposal']))
        write(R/f'{kind.upper()}_SOLVE_PROGRESS1007.json',dict(completed=len(outputs),planned=len(gen['plan']),rows=outputs))
    write(R/f'{kind.upper()}_OUTPUT_SEAL1007.json',dict(rows=outputs,sealed_before_any_answer_read=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),generated_sha256=sha(R/f'{kind.upper()}_GENERATED1007.json')))
def grade(kind):
    gen=read(R/f'{kind.upper()}_GENERATED1007.json');seal=read(R/f'{kind.upper()}_OUTPUT_SEAL1007.json')
    assert len(seal['rows'])==len(gen['plan'])and all(sha(ROOT/s['path'])==s['sha256']for s in seal['rows'])
    n=2 if kind=='pilot' else 4;rows=[];allgrades=[]
    for j in gen['proposals']:
        grades=[];nulls=[]
        for i in range(n):
            name=f'{kind}_{j:02d}_{i}';ans=read(G/'answers'/f'{name}.json');inp=read(G/'inputs'/f'{name}.json');z=read(G/'outputs'/f'{name}.json');nul=read(G/'outputs'/f'{name}_null.json')
            ct=inp['ciphertext'];assert V.source_replay(ans['source'])==1027
            assert V.encode(j,ans['key'],ans['source']['plaintext'])==ct
            for h in z['top']:
                assert V.encode(j,h['key'],h['plaintext'])==ct
                assert V.decode(j,h['key'],ct)==h['plaintext']
                assert V.score(h['plaintext'])==h['score']
            assert z['top']==sorted(z['top'],key=lambda h:(-h['score'],h['key']))
            selected=z['top'][0]if z['top']else None
            correct=sum(a==b for a,b in zip(flatten(selected['plaintext']),flatten(ans['source']['plaintext'])))if selected else 0
            residual=[dict(body=b,position=t,planted=a,recovered=c)for b,(x,y)in enumerate(zip(ans['source']['plaintext'],selected['plaintext']))for t,(a,c)in enumerate(zip(x,y))if a!=c]if selected else[]
            qualifies=bool(z['complete']and selected and correct>=1007)
            # Any nonexact qualifying selection and the independently verified
            # planted text give an explicit nontrivial equivalence witness.
            equiv=bool(selected and V.encode(j,selected['key'],selected['plaintext'])==ct)
            grade=dict(name=name,proposal=j,book=ans['source']['book'],correct=correct,total=1027,accuracy=correct/1027,exact=correct==1027,qualifies=qualifies,complete=z['complete'],legal_keys=z['legal_keys'],selected_key=selected['key']if selected else None,planted_key=ans['key'],exact_original_key=bool(selected and selected['key']==ans['key']),residual_count=len(residual),all_residuals_certified_ciphertext_equivalent=equiv,selected_score=selected['score']if selected else None,planted_score=V.score(ans['source']['plaintext']),returned_witnesses_reencrypted=len(z['top']))
            if selected:write(R/f'{kind.upper()}_EQUIVALENCE_{j:02d}_{i}_1007.json',dict(grade=grade,residuals=residual,planted_and_selected_complete_legal_keys_both_reencrypt_every_message=True,ciphertext_sha256=digest(ct),nontrivial_plaintext_class=bool(residual)or any(h['plaintext']!=selected['plaintext']for h in z['top']),proof='Two explicit legal complete keys and exact separate-code re-encryption of both complete plaintexts; no approximate character projection.'))
            grades.append(grade);nulls.append(dict(name=name+'_null',complete=nul['complete'],legal_keys=nul['legal_keys'],readable=False if not nul['legal_keys']else'UNREVIEWED'))
        passes=sum(g['qualifies']for g in grades);nullclean=all(z['complete']and z['legal_keys']==0 for z in nulls)
        passed=passes>=(2 if kind=='pilot' else 3)and nullclean
        row=dict(proposal=j,id='M73-'+M.IDS[j],label=('PILOT_PASS'if passed else'PILOT_FAIL')if kind=='pilot'else('GATE_PASS'if passed else'GATE_FAIL'),passed=passed,qualifying=passes,exact=sum(g['exact']for g in grades),grades=grades,nulls=nulls,null_keys=sum(z['legal_keys']for z in nulls));rows.append(row);allgrades+=grades
        clock(kind+'_grade_mechanism_checkpoint',proposal=j,qualifying=passes,passed=passed)
    write(R/f'{kind.upper()}1007.json',dict(rows=rows,all_answers_opened_after_full_cohort_seal=True,output_seal_sha256=sha(R/f'{kind.upper()}_OUTPUT_SEAL1007.json'),returned_witnesses_reencrypted=sum(g['returned_witnesses_reencrypted']for g in allgrades),rule='98%+exact legal-key ciphertext equivalence; zero-null-key stronger rule; unique plaintext needs exact recovery.',eye_authorized=[r['proposal']for r in rows if r['passed']]if kind=='gate'else[]))
if __name__=='__main__':
    action=sys.argv[1];kind=sys.argv[2]if len(sys.argv)>2 else'pilot'
    stage('stage3_'+action+'_'+kind,{'freeze':freeze_pilot,'generate':lambda:generate(kind),'solve':lambda:solve(kind),'grade':lambda:grade(kind)}[action])
