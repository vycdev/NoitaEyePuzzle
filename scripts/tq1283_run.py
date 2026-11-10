"""Frozen, sealed synthetic ladder; at most two active numerical workers."""
from tq1283_common import *
from tq1283_model import make,lm_score
CAP=1200
def freeze():
    clock('stage0_freeze_before')
    assert read(R/'STAGE0.json')['status']=='PASS'
    owned=sorted((ROOT/'scripts').glob('tq1283_*'))
    deps=[ROOT/p for p in ('scripts/rx1254_soft.py','scripts/nh1266_soft.py','scripts/m74g_1014_v3.py','scripts/fs1076_readability.py','scripts/rw1264_sources.py','results/eyegeom_1279_20261110/EYE_GEOMETRY.json','results/eyegeom_1279_20261110/RECIPE.md')]
    dump('PROTOCOL',dict(frozen_utc=utc(),start_utc=START.isoformat(),initial_head='aeb471ade2932f11dfe26310195ba98d62f34aba',law='L1249 uniform even endpoint defect <=2; identity letter0; +1 pull; all729 no-double; reset shared deck',p_ladder=[29,37,47,59,71,83],letters=ABC,readers='floor(p*a/27), except pinned83 uses3a',lengths=L,source='P independent narrative suffixes on the public opening tree, full S3-copy component projection, two different-letter edits; exact public1279 geometry',decoder='Metropolis search over legal keys with physical glyph-location decoding. Reader misses are projected by the best LM next letter and penalized12 nats; supplied prefix hits gain20 and mismatches cost .3 times circular distance. Score is four-gram log probability plus these terms. Legal endpoint conjugation/resampling and name swaps; Hungarian conditional name proposal every2048. Temperature8 to .2 every100k proposals; 3 best-key restarts then1 fresh. Retain highest-LM complete legal candidate if any, else best penalized projection. No projection is a certificate.',known_prefix_proposal='At 50/75% only: up to120s/480 iterations of pinned1266 soft names/move smoother on supplied prefix observations only, then exhaustive maximum-score legal endpoint rounding. Same physical search for remaining budget.',inclusive_case_seconds=CAP,internal_search_reserve_seconds=3,max_active_numerical_workers=2,stage1=[dict(tag=f'p29_{lang}',p=29,language=lang,seed=1283000029000+i,kind='plant',book_index=i) for i,lang in enumerate(('en','fi'))]+[dict(tag='p29_shuffle',p=29,language='en',seed=1283000029010,kind='shuffled',book_index=0),dict(tag='p29_free',p=29,language='fi',seed=1283000029011,kind='free',book_index=1)],stage2_seed_rule='1283000000000+1000*p+i; i=0 EN,1 FI,10 shuffled; books0 EN/1 FI; null language alternates by ladder index',stage3_seed_rule='1283010000000+100*p+i; i0,1 EN;2,3 FI;10 EN shuffled,11 FI free; plant book_index=i%2',fallback='If both p29 ciphertext-only plants fail, same two dev plants with first floor(50%*length), then floor(75%*length) supplied per message; no card names. Stop climbing. Both fractions run, including if50% passes.',success='>=1007/1027 correct; legal key independently re-encrypts all9 ciphertexts exactly; every residual character difference certified ciphertext-equivalent by the returned legal witness. A unique plaintext needs exact recovery. >=1/2 at each dev p to climb; four fresh at largest passing p, k/4; owner gate requires>=3/4 and matched readable-null success.',null_readability=read(R/'READABILITY.json'),null_rule='EN unchanged A27v3, features independently recounted on the selected projected text too; any valid readable null is a failure. FI v4 ready:false means no formal bilingual readable-null/owner-gate pass can be claimed; report EN-rule FI diagnostic and physical validity explicitly.',sealing='Generate answers in ignored answers/; solver sees only input packet and public LM, with no answer file or source seed. Seal all batch outputs before opening any answer; procedural separation, not OS blinding.',timeout='CAPPED; UNKNOWN for family exclusion. Every launched numerical child has a shared inclusive deadline, is killed if needed, and reaped. Free disk>=6GiB before every solver child.',pins=[pin(p) for p in owned+deps],binary=pin(G/'search'),LM=pin(R/'LM.json'),sources=pin(R/'SOURCES.json'),prohibited='No Eye file read/hash/fit, sealed1279 dev answers, private fixture, tf1281/tcfix1281 or af1282/affinerep1282 writes, game/account access, external post/contact, other-process intervention or settings change.'))
    dump('STAGES',dict(stage0='PASS',stage1='PENDING',stage2='CONDITIONAL',stage3='CONDITIONAL'))
    clock('stage0_frozen_after');checkpoint('correctness and frozen ciphertext-only ladder')
def launch_batch(tags):
    children=[];rows=[]
    for tag in tags:
        clock('launch_'+tag,solver=True)
        assert 14400-clock('remaining_'+tag)>CAP+600,'CLOSEOUT_RESERVE_10_MIN'
        ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');assert not op.exists()
        fd=op.with_suffix('.log').open('w');started=time.monotonic();env=os.environ.copy();env['TQ1283_STARTED_MONO']=str(started)
        child=subprocess.Popen([PY,'-B','scripts/tq1283_child.py',str(ip),str(op),str(CAP)],stdout=fd,stderr=subprocess.STDOUT,env=env)
        children.append(dict(tag=tag,child=child,fd=fd,start=started,op=op,reason=None))
        event('CHILDREN',dict(event='launch',tag=tag,pid=child.pid,cap=CAP))
    assert len(children)<=2
    try:
        while any(c['child'].poll() is None for c in children):
            for c in children:
                if c['child'].poll() is None and time.monotonic()-c['start']>=CAP and not c['reason']:
                    c['reason']='STRICT_INCLUSIVE_CAP';c['child'].terminate()
            time.sleep(.5)
        for c in children:
            rc=c['child'].wait();c['fd'].close();seconds=time.monotonic()-c['start'];op=c['op']
            if rc or not op.exists() or c['reason']:
                if op.exists():op.rename(op.with_suffix('.uncredited.json'))
                write(op,dict(status='CAPPED',reason=c['reason'] or 'CHILD_ERROR',returncode=rc,seconds=seconds,certificate=False))
            row=dict(tag=c['tag'],pid=c['child'].pid,returncode=rc,reason=c['reason'],monitor_batch_end_seconds=seconds,output=pin(op),log=pin(op.with_suffix('.log')))
            rows.append(row);event('CHILDREN',dict(event='reap',**row))
    finally:
        for c in children:
            if c['child'].poll() is None:c['child'].terminate();c['child'].wait(timeout=30)
            c['fd'].close()
    # This durable seal precedes every answer read by grade().
    seal=dict(sealed_utc=utc(),rows=rows)
    name='SEAL_'+'_'.join(tags);dump(name,seal)
    return name
def grade(tags,sealname):
    from tq1283_readability import score
    seals=read(R/(sealname+'.json'));assert [r['tag'] for r in seals['rows']]==tags
    rows=[]
    for tag,s in zip(tags,seals['rows']):
        assert pin(G/'outputs'/(tag+'.json'))==s['output']
        p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));out=read(G/'outputs'/(tag+'.json'))
        row=dict(tag=tag,p=p['n'],language=p['language'],status=out['status'],seconds=out['seconds'],known_letters=sum(x is not None for rr in p['crib'] for x in rr),total_characters=1027,names_total=p['n'],certified=False,success=False,seal=sealname)
        if 'key' in out:
            physical=certificate(p,out['key'],out['plaintext']);assert physical==out['certificate']
            correct=sum(x==y for rr,tt in zip(ans['plaintext'],out['plaintext']) for x,y in zip(rr,tt));names=sum(x==y for x,y in zip(ans['key']['q'],out['key']['q']))
            lm=lm_score(out['plaintext'],p['language']);assert abs(lm-out['lm'])<1e-7
            oracle=lm_score(ans['plaintext'],p['language']);features=score(out['plaintext'])
            prefix_oracle=20*row['known_letters']+oracle
            row.update(characters_correct=correct,names_correct=names,certified=physical,success=physical and correct>=1007,residual_equivalence_certified=physical,reader_hits=out['reader_hits'],crib_hits=out['crib_hits'],selected_at_seconds=out['selected_at_native_seconds'],proposals=out['proposals'],selected_LM=lm,oracle_LM=oracle,oracle_minus_selected_LM=oracle-lm,oracle_objective=prefix_oracle,selected_objective=out['objective'],oracle_minus_selected_objective=prefix_oracle-out['objective'],EN_readability_v3=features,readable_valid_output=physical and features['accepted_v3'],FI_readability_validated=False if p['language']=='fi' else None)
            if not physical:row['failure_diagnosis']='Search/constraint failure: selected projection is not a legal complete decode; LM ordering of invalid projections cannot establish a model failure.'
            elif not row['success'] and lm>oracle:row['failure_diagnosis']='Valid wrong text outscores true text in the frozen LM; evidence of model ranking failure on this case.'
            elif not row['success']:row['failure_diagnosis']='True text has higher LM than selected legal text; search failure on this case.'
        else:row.update(characters_correct=None,names_correct=None,failure_diagnosis='Capped child returned no selected candidate; see log.')
        rows.append(row)
    dump('GRADE_'+ '_'.join(tags),dict(seal=sealname,graded_utc=utc(),rows=rows));return rows
def cases(specs):
    for s in specs:make(s['tag'],s['p'],s['language'],s['seed'],s['kind'],book_index=s['book_index'])
def run():
    clock('stage1_before');protocol=read(R/'PROTOCOL.json');allrows=[]
    # Check exact frozen code bytes, excluding run-generated receipts.
    for row in protocol['pins']:assert pin(ROOT/row['path'])==row
    assert pin(G/'search')==protocol['binary']
    cases(protocol['stage1'])
    for tags in (['p29_en','p29_fi'],['p29_shuffle','p29_free']):
        seal=launch_batch(tags);allrows+=grade(tags,seal)
    write(R/'SUMMARY.json',dict(rows=allrows));clock('stage1_after');checkpoint('sealed p29 ciphertext-only pilot and matched nulls')
    passing=[29] if any(r['success'] for r in allrows[:2]) else []
    if not passing:
        clock('stage1_known_letter_fallback_before')
        for frac in (.5,.75):
            tags=[]
            for lang in ('en','fi'):
                base='p29_'+lang;tag=base+'_known'+str(int(100*frac));p=read(G/'inputs'/(base+'.json'));ans=read(G/'answers'/(base+'.json'))
                p['crib']=[[x if t<int(frac*len(rr)) else None for t,x in enumerate(rr)] for rr in ans['plaintext']]
                write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans);tags.append(tag)
                event('INPUTS',dict(tag=tag,n=29,fraction=frac,known=sum(x is not None for rr in p['crib'] for x in rr),input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json')),same_dev_ciphertext_as=base))
            seal=launch_batch(tags);allrows+=grade(tags,seal)
            write(R/'SUMMARY.json',dict(rows=allrows));clock('known_letter_fallback_after',fraction=frac);checkpoint('sealed p29 known-letter '+str(int(frac*100))+' percent rung')
        dump('STAGES',dict(stage0='PASS',stage1='COMPLETE; p29 ciphertext-only 0/2; both known-letter fractions tested',stage2='NOT_ELIGIBLE: first p29 ciphertext-only rung failed both cases',stage3='NOT_ELIGIBLE: no passing ciphertext-only p',owner_gate_credit=0,largest_p_cracked_from_ciphertext_alone=None))
    else:
        clock('stage2_before')
        for ix,n in enumerate((37,47,59,71,83)):
            if 14400-clock('stage2_budget_check',p=n)<2*CAP+3*CAP+600:
                event('LIMITS',dict(stage='stage2',next_p=n,reason='Four-hour task limit; reserve the frozen six-case largest-p check and ten-minute closeout. Higher decks untested, not failed.'))
                break
            specs=[dict(tag=f'p{n}_{lang}',p=n,language=lang,seed=1283000000000+1000*n+i,kind='plant',book_index=i) for i,lang in enumerate(('en','fi'))]
            specs+=[dict(tag=f'p{n}_shuffle',p=n,language=('en','fi')[ix%2],seed=1283000000000+1000*n+10,kind='shuffled',book_index=ix%2)]
            cases(specs);tags=[s['tag'] for s in specs];seal=launch_batch(tags[:2]);rr=grade(tags[:2],seal);seal=launch_batch(tags[2:]);rr+=grade(tags[2:],seal);allrows+=rr
            write(R/'SUMMARY.json',dict(rows=allrows));clock('stage2_after_p',p=n);checkpoint('sealed deck '+str(n)+' rung')
            if not any(r['success'] for r in rr[:2]):break
            passing.append(n)
        n=max(passing);clock('stage3_before',largest_p=n)
        specs=[dict(tag=f'fresh{n}_{i}',p=n,language='en' if i<2 else 'fi',seed=1283010000000+100*n+i,kind='plant',book_index=i%2) for i in range(4)]
        specs+=[dict(tag=f'fresh{n}_shuffle',p=n,language='en',seed=1283010000000+100*n+10,kind='shuffled',book_index=0),dict(tag=f'fresh{n}_free',p=n,language='fi',seed=1283010000000+100*n+11,kind='free',book_index=1)]
        cases(specs);tags=[s['tag'] for s in specs];seals=[]
        for i in range(0,6,2):seals.append(launch_batch(tags[i:i+2]))
        # All six fresh outputs sealed before any fresh answer is opened.
        fresh=[]
        for i,seal in zip(range(0,6,2),seals):fresh+=grade(tags[i:i+2],seal)
        allrows+=fresh;write(R/'SUMMARY.json',dict(rows=allrows));dump('STAGES',dict(stage0='PASS',stage1='COMPLETE',stage2='COMPLETE',stage3='COMPLETE',fresh_k_of_4=sum(r['success'] for r in fresh[:4]),largest_p_cracked_from_ciphertext_alone=n,owner_gate_credit=0,owner_limit='FI readable-null rule unavailable; synthetic task grants no Eye access.'));clock('stage3_after');checkpoint('fresh sealed largest-deck check')
    clock('campaign_complete')
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='freeze':freeze()
    else:run()
